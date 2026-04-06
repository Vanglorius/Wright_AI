"""
Main orchestrator for Zenith Melodics content pipeline.
Reads from the production calendar and runs the full pipeline:
  audio generation -> visual generation -> video composition -> upload
"""

import argparse
import json
import os
import sys
from datetime import datetime

import yaml


def load_config(config_path: str = "config/default.yaml") -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_calendar(calendar_path: str) -> list[dict]:
    with open(calendar_path) as f:
        return json.load(f)


def get_todays_entry(calendar: list[dict], date_str: str | None = None) -> dict | None:
    """Find the calendar entry for today (or a specified date)."""
    target = date_str or datetime.now().strftime("%Y-%m-%d")
    for entry in calendar:
        if entry["date"] == target:
            return entry
    return None


def run_pipeline(
    entry: dict,
    config: dict,
    dry_run: bool = False,
    skip_upload: bool = False,
) -> dict:
    """
    Execute the full content pipeline for a calendar entry.

    Args:
        entry: Calendar entry dict with title, audio_prompt, visual_prompt, etc.
        config: Configuration dict
        dry_run: If True, print what would happen without executing
        skip_upload: If True, skip YouTube upload step

    Returns:
        Dict with paths to generated assets
    """
    title = entry["title"]
    date = entry["date"]
    result = {"title": title, "date": date}

    print(f"\n{'='*60}")
    print(f"  Zenith Melodics Pipeline")
    print(f"  Track: {title}")
    print(f"  Date:  {date}")
    print(f"  Mode:  {'DRY RUN' if dry_run else 'PRODUCTION'}")
    print(f"{'='*60}\n")

    if dry_run:
        print(f"[DRY RUN] Would generate audio: {entry['audio_prompt']}")
        print(f"[DRY RUN] Would generate visual: {entry['visual_prompt']}")
        print(f"[DRY RUN] Would compose video")
        print(f"[DRY RUN] Would upload to YouTube")
        return result

    # Step 1: Generate audio
    print("\n[1/4] Generating audio...")
    from src.audio.generate import generate_track

    audio_path = generate_track(
        prompt=entry["audio_prompt"],
        title=title,
        config=config,
    )
    result["audio_path"] = audio_path

    # Step 2: Generate visual
    print("\n[2/4] Generating visual...")
    from src.visual.generate import generate_visual

    image_path = generate_visual(
        prompt=entry["visual_prompt"],
        track_title=title,
        config=config,
    )
    result["image_path"] = image_path

    # Step 3: Compose video
    print("\n[3/4] Composing video...")
    from src.video.compose import compose_video

    safe_title = title.lower().replace(" ", "_").replace("'", "")
    video_path = os.path.join(config["paths"]["video_output"], f"{safe_title}.mp4")
    compose_video(image_path, audio_path, video_path, config)
    result["video_path"] = video_path

    # Step 4: Upload to YouTube
    if not skip_upload:
        print("\n[4/4] Uploading to YouTube...")
        from src.upload.youtube import upload_video

        scheduled_time = entry.get("scheduled_time")
        video_id = upload_video(
            video_path=video_path,
            title=title,
            config=config,
            thumbnail_path=image_path,
            scheduled_time=scheduled_time,
        )
        result["video_id"] = video_id
    else:
        print("\n[4/4] Upload skipped (--skip-upload)")

    print(f"\nPipeline complete for '{title}'")
    return result


def main():
    parser = argparse.ArgumentParser(description="Zenith Melodics Content Pipeline")
    parser.add_argument(
        "--date",
        type=str,
        default=None,
        help="Target date (YYYY-MM-DD). Defaults to today.",
    )
    parser.add_argument(
        "--calendar",
        type=str,
        default="content/calendar/production_calendar.json",
        help="Path to production calendar JSON",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/default.yaml",
        help="Path to config YAML",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would happen without executing",
    )
    parser.add_argument(
        "--skip-upload",
        action="store_true",
        help="Skip YouTube upload step",
    )
    parser.add_argument(
        "--all-week",
        action="store_true",
        help="Process all entries for the current week",
    )

    args = parser.parse_args()
    config = load_config(args.config)
    calendar = load_calendar(args.calendar)

    if args.all_week:
        # Process all entries that haven't been processed yet
        today = datetime.now().strftime("%Y-%m-%d")
        week_entries = [e for e in calendar if e["date"] >= today and e.get("status") != "done"]
        if not week_entries:
            print("No pending entries found for this week.")
            sys.exit(0)
        for entry in week_entries[:5]:  # Max 5 (Mon-Fri)
            run_pipeline(entry, config, args.dry_run, args.skip_upload)
    else:
        entry = get_todays_entry(calendar, args.date)
        if entry is None:
            print(f"No calendar entry found for {args.date or 'today'}")
            sys.exit(1)
        run_pipeline(entry, config, args.dry_run, args.skip_upload)


if __name__ == "__main__":
    main()
