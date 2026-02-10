"""YouTube OAuth 2.0 authentication flow."""

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

from app.config import get_settings
from app.services.token_encryption import decrypt_token

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/yt-analytics-monetary.readonly",
]


def create_oauth_flow() -> Flow:
    """Create a Google OAuth flow for YouTube API access."""
    settings = get_settings()
    flow = Flow.from_client_config(
        client_config={
            "web": {
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.google_redirect_uri],
            }
        },
        scopes=SCOPES,
    )
    flow.redirect_uri = settings.google_redirect_uri
    return flow


def get_authorization_url() -> tuple[str, str]:
    """Generate the OAuth authorization URL.

    Returns (authorization_url, state) tuple.
    """
    flow = create_oauth_flow()
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    return authorization_url, state


def exchange_code_for_tokens(code: str) -> dict:
    """Exchange the authorization code for access and refresh tokens.

    Returns dict with access_token, refresh_token, and token metadata.
    """
    flow = create_oauth_flow()
    flow.fetch_token(code=code)
    credentials = flow.credentials
    return {
        "access_token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": list(credentials.scopes or []),
    }


def build_credentials_from_db(
    access_token_encrypted: str,
    refresh_token_encrypted: str,
) -> Credentials:
    """Reconstruct Google Credentials from encrypted DB tokens."""
    settings = get_settings()
    return Credentials(
        token=decrypt_token(access_token_encrypted),
        refresh_token=decrypt_token(refresh_token_encrypted),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        scopes=SCOPES,
    )
