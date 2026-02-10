"""User profile and subscription routes."""

from fastapi import APIRouter, Depends

from faregenie.app.api.v1.dependencies import get_current_user
from faregenie.app.api.v1.schemas import SubscriptionInfo, UserProfile
from faregenie.app.models.user import User

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/profile", response_model=UserProfile)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get the current user's profile."""
    return current_user


@router.get("/subscription", response_model=SubscriptionInfo)
async def get_subscription(current_user: User = Depends(get_current_user)):
    """Get the current user's subscription details."""
    sub = current_user.subscription
    if sub:
        return sub
    # Return default free tier info
    return SubscriptionInfo(
        plan=current_user.subscription_tier,
        status="active",
        analyses_limit=3,
        monitors_limit=0,
        current_period_start=None,
        current_period_end=None,
    )
