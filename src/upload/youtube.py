"""
YouTube upload module for Zenith Melodics.
Handles authentication and video upload via YouTube Data API v3.
"""

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

load_dotenv("config/.env")


def load_config(config_path: str = "config/default.yaml") -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def get_youtube_client() -> object:
    """Build an authenticated YouTube API client."""
    credentials = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
    )
    return build("youtube", "v3", credentials=credentials)


def format_description(template: str, track_title: str, **kwargs) -> str:
    """Format the video description from template."""
    return template.format(track_title=track_title, **kwargs)


def upload_video(
    video_path: str,
    title: str,
    config: dict,
    description: str | None = None,
    thumbnail_path: str | None = None,
    scheduled_time: str | None = None,
) -> str:
    """
    Upload a video to YouTube.

    Args:
        video_path: Path to the MP4 file
        title: Video title
        config: Configuration dict
        description: Custom description (uses template if None)
        thumbnail_path: Path to custom thumbnail image
        scheduled_time: ISO 8601 datetime for scheduled publish (e.g. "2026-04-13T08:00:00Z")

    Returns:
        YouTube video ID
    """
    yt_cfg = config["youtube"]
    youtube = get_youtube_client()

    if description is None:
        description = format_description(yt_cfg["description_template"], title)

    # Determine privacy status
    privacy = "private" if scheduled_time else yt_cfg["privacy_status"]

    body = {
        "snippet": {
            "title": f"{title} | Zenith Melodics",
            "description": description,
            "tags": yt_cfg["tags"],
            "categoryId": yt_cfg["category_id"],
            "defaultLanguage": yt_cfg["default_language"],
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    # Add scheduled publish time if provided
    if scheduled_time:
        body["status"]["publishAt"] = scheduled_time

    media = MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        resumable=True,
        chunksize=10 * 1024 * 1024,  # 10MB chunks
    )

    print(f"Uploading '{title}'...")
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"Upload complete: https://youtube.com/watch?v={video_id}")

    # Set custom thumbnail if provided
    if thumbnail_path:
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(thumbnail_path, mimetype="image/png"),
        ).execute()
        print(f"  Thumbnail set for {video_id}")

    return video_id


if __name__ == "__main__":
    config = load_config()
    print("YouTube upload module ready. Set credentials in config/.env")
