"""
Visual generation module for Zenith Melodics.
Uses Stable Diffusion to generate lofi-aesthetic backgrounds,
then applies branding overlays.
"""

import os
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont


def load_config(config_path: str = "config/default.yaml") -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def generate_background(
    prompt: str,
    config: dict,
    output_path: str | None = None,
) -> str:
    """Generate a background image using Stable Diffusion."""
    import torch
    from diffusers import StableDiffusionXLPipeline

    vis_cfg = config["visual"]

    pipe = StableDiffusionXLPipeline.from_pretrained(
        vis_cfg["model"],
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
    )
    pipe = pipe.to("cuda" if torch.cuda.is_available() else "cpu")

    # Enable memory-efficient attention if available
    if hasattr(pipe, "enable_xformers_memory_efficient_attention"):
        try:
            pipe.enable_xformers_memory_efficient_attention()
        except Exception:
            pass

    image = pipe(
        prompt=prompt,
        negative_prompt=vis_cfg["negative_prompt"],
        width=vis_cfg["width"],
        height=vis_cfg["height"],
        guidance_scale=vis_cfg["guidance_scale"],
        num_inference_steps=vis_cfg["num_inference_steps"],
    ).images[0]

    if output_path is None:
        output_path = os.path.join(config["paths"]["image_output"], "background.png")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    image.save(output_path)
    print(f"Background saved: {output_path}")
    return output_path


def apply_overlay(
    image_path: str,
    track_title: str,
    config: dict,
    output_path: str | None = None,
) -> str:
    """Apply channel branding and track title overlay to background image."""
    overlay_cfg = config["visual"]["overlay"]
    img = Image.open(image_path).convert("RGBA")

    # Create transparent overlay for text
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Load font (fallback to default if custom font not found)
    font_size = overlay_cfg["font_size"]
    try:
        font = ImageFont.truetype(overlay_cfg["font"], font_size)
        font_small = ImageFont.truetype(overlay_cfg["font"], font_size // 2)
    except (OSError, IOError):
        font = ImageFont.load_default()
        font_small = font

    color = overlay_cfg["font_color"]
    w, h = img.size

    # Semi-transparent bar at bottom
    bar_height = 120
    bar = Image.new("RGBA", (w, bar_height), (0, 0, 0, 140))
    img.paste(bar, (0, h - bar_height), bar)

    draw_final = ImageDraw.Draw(img)

    # Channel name
    if overlay_cfg.get("channel_name"):
        channel_text = config["channel"]["name"]
        bbox = draw_final.textbbox((0, 0), channel_text, font=font_small)
        text_w = bbox[2] - bbox[0]
        x = (w - text_w) // 2
        y = h - bar_height + 15
        draw_final.text((x, y), channel_text, fill=color, font=font_small)

    # Track title
    if overlay_cfg.get("track_title"):
        bbox = draw_final.textbbox((0, 0), track_title, font=font)
        text_w = bbox[2] - bbox[0]
        x = (w - text_w) // 2
        y = h - bar_height + 50
        draw_final.text((x, y), track_title, fill=color, font=font)

    if output_path is None:
        output_path = image_path.replace(".png", "_branded.png")

    img = img.convert("RGB")
    img.save(output_path)
    print(f"Branded image saved: {output_path}")
    return output_path


def generate_visual(
    prompt: str,
    track_title: str,
    config: dict,
    output_dir: str | None = None,
) -> str:
    """
    Full visual pipeline: generate background -> apply branding overlay.
    Returns path to the final branded image.
    """
    output_dir = output_dir or config["paths"]["image_output"]
    os.makedirs(output_dir, exist_ok=True)

    safe_title = track_title.lower().replace(" ", "_").replace("'", "")
    bg_path = os.path.join(output_dir, f"{safe_title}_bg.png")
    final_path = os.path.join(output_dir, f"{safe_title}.png")

    # Generate background
    generate_background(prompt, config, bg_path)

    # Apply overlay
    apply_overlay(bg_path, track_title, config, final_path)

    # Cleanup raw background
    if os.path.exists(bg_path):
        os.remove(bg_path)

    return final_path


if __name__ == "__main__":
    config = load_config()
    generate_visual(
        prompt="cozy anime bedroom at night, rain on window, warm lamp light, lofi aesthetic, digital art",
        track_title="Midnight Rain",
        config=config,
    )
