"""
Video composition module for Zenith Melodics.
Combines a static background image with an audio track using FFmpeg.
"""

import os
import subprocess

import yaml


def load_config(config_path: str = "config/default.yaml") -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def get_audio_duration(audio_path: str) -> float:
    """Get duration of an audio file in seconds using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def compose_video(
    image_path: str,
    audio_path: str,
    output_path: str,
    config: dict,
) -> str:
    """
    Compose a video from a static image and audio track.
    The image is looped for the duration of the audio.
    """
    video_cfg = config["video"]
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    duration = get_audio_duration(audio_path)

    cmd = [
        "ffmpeg", "-y",
        # Input: loop image for duration of audio
        "-loop", "1",
        "-i", image_path,
        # Input: audio track
        "-i", audio_path,
        # Video settings
        "-c:v", video_cfg["codec"],
        "-preset", video_cfg["preset"],
        "-crf", str(video_cfg["crf"]),
        "-pix_fmt", video_cfg["pixel_format"],
        # Audio settings
        "-c:a", video_cfg["audio_codec"],
        "-b:a", video_cfg["audio_bitrate"],
        # Duration: match audio length
        "-t", str(duration),
        # End on shortest stream
        "-shortest",
        output_path,
    ]

    print(f"Composing video ({duration:.0f}s)...")
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"Video saved: {output_path}")
    return output_path


def compose_from_calendar_entry(entry: dict, config: dict) -> str:
    """
    Compose video from a production calendar entry.
    Expects entry to have: title, audio_path, image_path
    """
    safe_title = entry["title"].lower().replace(" ", "_").replace("'", "")
    output_dir = config["paths"]["video_output"]
    output_path = os.path.join(output_dir, f"{safe_title}.mp4")

    return compose_video(
        image_path=entry["image_path"],
        audio_path=entry["audio_path"],
        output_path=output_path,
        config=config,
    )


if __name__ == "__main__":
    config = load_config()
    compose_video(
        image_path="assets/images/test.png",
        audio_path="assets/audio/test.wav",
        output_path="assets/videos/test.mp4",
        config=config,
    )
