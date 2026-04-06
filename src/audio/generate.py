"""
Audio generation module for Zenith Melodics.
Uses Meta's MusicGen to generate lofi music segments, then stitches
and post-processes them into full-length tracks.
"""

import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml


def load_config(config_path: str = "config/default.yaml") -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def generate_segments(
    prompt: str,
    num_segments: int,
    duration_per_segment: int = 30,
    model_name: str = "facebook/musicgen-medium",
) -> list[np.ndarray]:
    """Generate multiple audio segments using MusicGen."""
    from audiocraft.models import MusicGen

    model = MusicGen.get_pretrained(model_name)
    model.set_generation_params(duration=duration_per_segment)

    segments = []
    for i in range(num_segments):
        # Vary the prompt slightly for natural variation
        segment_prompt = f"{prompt}, section {i + 1}"
        wav = model.generate([segment_prompt])
        audio = wav[0].cpu().numpy()
        segments.append(audio)
        print(f"  Generated segment {i + 1}/{num_segments}")

    return segments


def crossfade_segments(
    segments: list[np.ndarray],
    sample_rate: int,
    crossfade_seconds: float = 3.0,
) -> np.ndarray:
    """Stitch audio segments together with crossfade transitions."""
    if not segments:
        raise ValueError("No segments to crossfade")
    if len(segments) == 1:
        return segments[0]

    crossfade_samples = int(crossfade_seconds * sample_rate)
    result = segments[0]

    for segment in segments[1:]:
        # Ensure both arrays are the right shape
        if result.ndim == 1:
            result = result.reshape(1, -1)
        if segment.ndim == 1:
            segment = segment.reshape(1, -1)

        overlap = min(crossfade_samples, result.shape[-1], segment.shape[-1])

        # Create fade curves
        fade_out = np.linspace(1.0, 0.0, overlap)
        fade_in = np.linspace(0.0, 1.0, overlap)

        # Apply crossfade
        result_end = result[..., -overlap:] * fade_out
        segment_start = segment[..., :overlap] * fade_in
        crossfaded = result_end + segment_start

        # Concatenate: result (minus overlap) + crossfaded region + segment (after overlap)
        result = np.concatenate(
            [result[..., :-overlap], crossfaded, segment[..., overlap:]], axis=-1
        )

    return result


def apply_lofi_effects(input_path: str, output_path: str, config: dict) -> str:
    """Apply lofi post-processing effects using Pedalboard."""
    from pedalboard import (
        Compressor,
        LowpassFilter,
        Pedalboard,
        Reverb,
    )
    from pedalboard.io import AudioFile

    effects_cfg = config["audio"]["effects"]
    board = Pedalboard()

    # Reverb
    if effects_cfg.get("reverb"):
        board.append(
            Reverb(
                room_size=effects_cfg["reverb"]["room_size"],
                wet_level=effects_cfg["reverb"]["wet_level"],
            )
        )

    # Low-pass filter for that warm lofi sound
    if effects_cfg.get("low_pass_filter_hz"):
        board.append(LowpassFilter(cutoff_frequency_hz=effects_cfg["low_pass_filter_hz"]))

    # Compression
    if effects_cfg.get("compression"):
        board.append(
            Compressor(
                threshold_db=effects_cfg["compression"]["threshold_db"],
                ratio=effects_cfg["compression"]["ratio"],
            )
        )

    # Process audio
    with AudioFile(input_path) as f:
        audio = f.read(f.frames)
        sample_rate = f.samplerate

    processed = board(audio, sample_rate)

    with AudioFile(output_path, "w", sample_rate, processed.shape[0]) as f:
        f.write(processed)

    return output_path


def normalize_audio(input_path: str, output_path: str) -> str:
    """Normalize audio levels using FFmpeg loudnorm filter."""
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-af", "loudnorm=I=-14:TP=-1:LRA=11",
        output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return output_path


def generate_track(
    prompt: str,
    title: str,
    config: dict,
    output_dir: str | None = None,
) -> str:
    """
    Full pipeline: generate segments -> stitch -> apply effects -> normalize.
    Returns path to the final audio file.
    """
    audio_cfg = config["audio"]
    output_dir = output_dir or config["paths"]["audio_output"]
    os.makedirs(output_dir, exist_ok=True)

    target_seconds = audio_cfg["target_duration_minutes"] * 60
    segment_duration = audio_cfg["duration_seconds"]
    num_segments = max(1, target_seconds // segment_duration)

    print(f"Generating '{title}': {num_segments} segments x {segment_duration}s")

    # Step 1: Generate raw segments
    segments = generate_segments(
        prompt=prompt,
        num_segments=num_segments,
        duration_per_segment=segment_duration,
        model_name=audio_cfg["model"],
    )

    # Step 2: Crossfade and stitch
    sample_rate = audio_cfg["sample_rate"]
    stitched = crossfade_segments(segments, sample_rate, audio_cfg["crossfade_seconds"])

    # Save raw stitched audio
    safe_title = title.lower().replace(" ", "_").replace("'", "")
    raw_path = os.path.join(output_dir, f"{safe_title}_raw.wav")
    if stitched.ndim > 1:
        sf.write(raw_path, stitched.T, sample_rate)
    else:
        sf.write(raw_path, stitched, sample_rate)

    # Step 3: Apply lofi effects
    effects_path = os.path.join(output_dir, f"{safe_title}_fx.wav")
    apply_lofi_effects(raw_path, effects_path, config)

    # Step 4: Normalize
    final_path = os.path.join(output_dir, f"{safe_title}.wav")
    normalize_audio(effects_path, final_path)

    # Cleanup intermediates
    for p in [raw_path, effects_path]:
        if os.path.exists(p):
            os.remove(p)

    print(f"Track saved: {final_path}")
    return final_path


if __name__ == "__main__":
    config = load_config()
    generate_track(
        prompt="lofi hip hop beat, jazzy piano chords, vinyl crackle, mellow drums, relaxing",
        title="test_generation",
        config=config,
    )
