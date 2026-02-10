"""Authentication and YouTube OAuth API routes."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models.user import User, UserResponse
from app.services.stripe_service import create_customer
from app.services.token_encryption import encrypt_token
from app.services.youtube_auth import exchange_code_for_tokens, get_authorization_url

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()


@router.get("/google/login")
async def google_login():
    """Initiate Google OAuth flow for YouTube API access."""
    authorization_url, state = get_authorization_url()
    return {"authorization_url": authorization_url, "state": state}


@router.get("/google/callback")
async def google_callback(
    code: str,
    state: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Handle the Google OAuth callback after user approves access."""
    try:
        tokens = exchange_code_for_tokens(code)
    except Exception as e:
        logger.error(f"OAuth token exchange failed: {e}")
        raise HTTPException(status_code=400, detail="Failed to exchange authorization code")

    # Get user info from Google
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    credentials = Credentials(token=tokens["access_token"])

    # Get YouTube channel info
    youtube = build("youtube", "v3", credentials=credentials)
    channel_response = youtube.channels().list(part="snippet", mine=True).execute()

    if not channel_response.get("items"):
        raise HTTPException(status_code=400, detail="No YouTube channel found for this account")

    channel = channel_response["items"][0]
    channel_id = channel["id"]
    channel_title = channel["snippet"]["title"]

    # Get email from Google userinfo
    from googleapiclient.discovery import build as build_service

    oauth2 = build_service("oauth2", "v2", credentials=credentials)
    user_info = oauth2.userinfo().get().execute()
    email = user_info.get("email")
    google_id = user_info.get("id")
    name = user_info.get("name")

    if not email:
        raise HTTPException(status_code=400, detail="Could not retrieve email from Google")

    # Encrypt tokens for storage
    access_encrypted = encrypt_token(tokens["access_token"])
    refresh_encrypted = encrypt_token(tokens["refresh_token"]) if tokens.get("refresh_token") else None

    # Upsert user
    result = await db.execute(select(User).where(User.google_id == google_id))
    user = result.scalar_one_or_none()

    if user:
        # Update existing user
        user.access_token_encrypted = access_encrypted
        if refresh_encrypted:
            user.refresh_token_encrypted = refresh_encrypted
        user.youtube_channel_id = channel_id
        user.youtube_channel_title = channel_title
        user.email = email
        user.name = name
    else:
        # Create new user
        stripe_customer_id = await create_customer(email, name)
        user = User(
            email=email,
            name=name,
            google_id=google_id,
            youtube_channel_id=channel_id,
            youtube_channel_title=channel_title,
            access_token_encrypted=access_encrypted,
            refresh_token_encrypted=refresh_encrypted,
            subscription_tier="free",
            stripe_customer_id=stripe_customer_id,
        )
        db.add(user)

    await db.flush()

    # Generate a session token (simple JWT-like approach for MVP)
    import hashlib
    import time

    session_token = hashlib.sha256(
        f"{user.id}:{time.time()}:{settings.secret_key}".encode()
    ).hexdigest()

    # Store session in Redis
    from app.services.cache import cache_set

    await cache_set(f"session:{session_token}", {"user_id": str(user.id)}, ttl_seconds=86400 * 7)

    # Redirect to frontend with session token
    redirect_url = f"{settings.frontend_url}/dashboard?token={session_token}"
    return {"redirect_url": redirect_url, "token": session_token, "user": UserResponse.from_orm_user(user)}


@router.get("/me")
async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Get the currently authenticated user."""
    user = await _get_user_from_request(request, db)
    return UserResponse.from_orm_user(user)


async def _get_user_from_request(request: Request, db: AsyncSession) -> User:
    """Extract and validate the user from the request Authorization header."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    token = auth_header.split(" ")[1]

    from app.services.cache import cache_get

    session = await cache_get(f"session:{token}")
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    user_id = session["user_id"]
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


# Dependency for other routes
async def get_current_user_dep(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """FastAPI dependency for getting the authenticated user."""
    return await _get_user_from_request(request, db)
