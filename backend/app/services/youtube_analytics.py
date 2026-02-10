"""YouTube Analytics and Data API integration for fetching channel data."""

import logging
from datetime import datetime, timedelta
from typing import Any

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)


class YouTubeDataFetcher:
    """Fetches and normalizes YouTube analytics data for a channel."""

    def __init__(self, credentials: Credentials):
        self.credentials = credentials
        self.youtube = build("youtube", "v3", credentials=credentials)
        self.youtube_analytics = build("youtubeAnalytics", "v2", credentials=credentials)

    async def fetch_all_channel_data(self, channel_id: str) -> dict[str, Any]:
        """Fetch all data needed for analysis pipeline.

        Collects 90 days of analytics, video catalog, and channel metadata.
        Returns a normalized dict ready for the AI pipeline.
        """
        end_date = datetime.utcnow().strftime("%Y-%m-%d")
        start_date = (datetime.utcnow() - timedelta(days=90)).strftime("%Y-%m-%d")

        channel_info = self._get_channel_info(channel_id)
        videos = self._get_recent_videos(channel_id, max_results=50)
        video_ids = [v["id"] for v in videos]

        # Fetch analytics data
        overview_stats = self._get_overview_stats(channel_id, start_date, end_date)
        demographics = self._get_demographics(channel_id, start_date, end_date)
        traffic_sources = self._get_traffic_sources(channel_id, start_date, end_date)
        geography = self._get_geography(channel_id, start_date, end_date)
        device_types = self._get_device_types(channel_id, start_date, end_date)
        top_videos = self._get_top_videos(channel_id, start_date, end_date)

        # Revenue data (may be empty if not monetized)
        revenue_data = self._get_revenue_data(channel_id, start_date, end_date)

        # Per-video detailed stats
        video_details = self._get_video_details(video_ids) if video_ids else []

        return {
            "channel": channel_info,
            "videos": videos,
            "video_details": video_details,
            "analytics": {
                "period": {"start": start_date, "end": end_date},
                "overview": overview_stats,
                "demographics": demographics,
                "traffic_sources": traffic_sources,
                "geography": geography,
                "device_types": device_types,
                "top_videos": top_videos,
                "revenue": revenue_data,
            },
        }

    def _get_channel_info(self, channel_id: str) -> dict:
        """Get channel metadata."""
        response = self.youtube.channels().list(
            part="snippet,statistics,contentDetails,brandingSettings",
            id=channel_id,
        ).execute()

        if not response.get("items"):
            raise ValueError(f"Channel {channel_id} not found")

        channel = response["items"][0]
        return {
            "id": channel["id"],
            "title": channel["snippet"]["title"],
            "description": channel["snippet"].get("description", ""),
            "subscriber_count": int(channel["statistics"].get("subscriberCount", 0)),
            "video_count": int(channel["statistics"].get("videoCount", 0)),
            "view_count": int(channel["statistics"].get("viewCount", 0)),
            "published_at": channel["snippet"].get("publishedAt"),
            "country": channel["snippet"].get("country"),
            "keywords": channel.get("brandingSettings", {}).get("channel", {}).get("keywords", ""),
        }

    def _get_recent_videos(self, channel_id: str, max_results: int = 50) -> list[dict]:
        """Get the most recent videos from the channel."""
        # First get the uploads playlist
        response = self.youtube.channels().list(
            part="contentDetails",
            id=channel_id,
        ).execute()

        if not response.get("items"):
            return []

        uploads_playlist = response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

        # Get videos from uploads playlist
        videos = []
        next_page = None
        while len(videos) < max_results:
            request = self.youtube.playlistItems().list(
                part="snippet,contentDetails",
                playlistId=uploads_playlist,
                maxResults=min(50, max_results - len(videos)),
                pageToken=next_page,
            )
            response = request.execute()

            for item in response.get("items", []):
                videos.append({
                    "id": item["contentDetails"]["videoId"],
                    "title": item["snippet"]["title"],
                    "description": item["snippet"].get("description", "")[:500],
                    "published_at": item["snippet"]["publishedAt"],
                    "thumbnail": item["snippet"].get("thumbnails", {}).get("high", {}).get("url"),
                })

            next_page = response.get("nextPageToken")
            if not next_page:
                break

        return videos

    def _get_video_details(self, video_ids: list[str]) -> list[dict]:
        """Get detailed stats for specific videos."""
        details = []
        # API allows max 50 IDs per request
        for i in range(0, len(video_ids), 50):
            batch = video_ids[i : i + 50]
            response = self.youtube.videos().list(
                part="statistics,contentDetails",
                id=",".join(batch),
            ).execute()

            for item in response.get("items", []):
                stats = item.get("statistics", {})
                details.append({
                    "id": item["id"],
                    "duration": item["contentDetails"].get("duration"),
                    "view_count": int(stats.get("viewCount", 0)),
                    "like_count": int(stats.get("likeCount", 0)),
                    "comment_count": int(stats.get("commentCount", 0)),
                })

        return details

    def _get_overview_stats(self, channel_id: str, start: str, end: str) -> dict:
        """Get overview analytics for the channel."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost,likes,comments,shares,averageViewPercentage",
                dimensions="day",
                sort="day",
            ).execute()

            rows = response.get("rows", [])
            headers = [h["name"] for h in response.get("columnHeaders", [])]
            return {
                "headers": headers,
                "rows": rows,
                "total_days": len(rows),
            }
        except Exception as e:
            logger.warning(f"Failed to get overview stats: {e}")
            return {"headers": [], "rows": [], "error": str(e)}

    def _get_demographics(self, channel_id: str, start: str, end: str) -> dict:
        """Get audience demographics (age, gender)."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="viewerPercentage",
                dimensions="ageGroup,gender",
            ).execute()

            return {
                "headers": [h["name"] for h in response.get("columnHeaders", [])],
                "rows": response.get("rows", []),
            }
        except Exception as e:
            logger.warning(f"Failed to get demographics: {e}")
            return {"headers": [], "rows": [], "error": str(e)}

    def _get_traffic_sources(self, channel_id: str, start: str, end: str) -> dict:
        """Get traffic source breakdown."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="views,estimatedMinutesWatched",
                dimensions="insightTrafficSourceType",
                sort="-views",
            ).execute()

            return {
                "headers": [h["name"] for h in response.get("columnHeaders", [])],
                "rows": response.get("rows", []),
            }
        except Exception as e:
            logger.warning(f"Failed to get traffic sources: {e}")
            return {"headers": [], "rows": [], "error": str(e)}

    def _get_geography(self, channel_id: str, start: str, end: str) -> dict:
        """Get viewer geography breakdown."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="views,estimatedMinutesWatched",
                dimensions="country",
                sort="-views",
                maxResults=25,
            ).execute()

            return {
                "headers": [h["name"] for h in response.get("columnHeaders", [])],
                "rows": response.get("rows", []),
            }
        except Exception as e:
            logger.warning(f"Failed to get geography: {e}")
            return {"headers": [], "rows": [], "error": str(e)}

    def _get_device_types(self, channel_id: str, start: str, end: str) -> dict:
        """Get device type breakdown."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="views,estimatedMinutesWatched",
                dimensions="deviceType",
                sort="-views",
            ).execute()

            return {
                "headers": [h["name"] for h in response.get("columnHeaders", [])],
                "rows": response.get("rows", []),
            }
        except Exception as e:
            logger.warning(f"Failed to get device types: {e}")
            return {"headers": [], "rows": [], "error": str(e)}

    def _get_top_videos(self, channel_id: str, start: str, end: str) -> dict:
        """Get top performing videos with detailed metrics."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments",
                dimensions="video",
                sort="-views",
                maxResults=50,
            ).execute()

            return {
                "headers": [h["name"] for h in response.get("columnHeaders", [])],
                "rows": response.get("rows", []),
            }
        except Exception as e:
            logger.warning(f"Failed to get top videos: {e}")
            return {"headers": [], "rows": [], "error": str(e)}

    def _get_revenue_data(self, channel_id: str, start: str, end: str) -> dict:
        """Get revenue and monetization data."""
        try:
            response = self.youtube_analytics.reports().query(
                ids=f"channel=={channel_id}",
                startDate=start,
                endDate=end,
                metrics="estimatedRevenue,estimatedAdRevenue,estimatedRedPartnerRevenue,grossRevenue,cpm,playbackBasedCpm,monetizedPlaybacks",
                dimensions="day",
                sort="day",
            ).execute()

            return {
                "headers": [h["name"] for h in response.get("columnHeaders", [])],
                "rows": response.get("rows", []),
            }
        except Exception as e:
            logger.warning(f"Failed to get revenue data (channel may not be monetized): {e}")
            return {"headers": [], "rows": [], "error": str(e)}
