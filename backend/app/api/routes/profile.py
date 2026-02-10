from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.financial_profile import FinancialProfile
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.financial_profile import (
    FinancialProfileCreate,
    FinancialProfileUpdate,
    FinancialProfileResponse,
)

router = APIRouter(prefix="/profile", tags=["User Profile"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(user: User = Depends(get_current_user)):
    """Get the current user's account info."""
    return user


@router.put("/me", response_model=UserResponse)
async def update_user_profile(
    updates: UserUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user account info."""
    if updates.full_name is not None:
        user.full_name = updates.full_name
    if updates.email is not None:
        # Check uniqueness
        existing = await db.execute(
            select(User).where(User.email == updates.email, User.id != user.id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Email already in use")
        user.email = updates.email
    await db.flush()
    return user


@router.get("/financial", response_model=FinancialProfileResponse)
async def get_financial_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the current user's financial profile."""
    result = await db.execute(
        select(FinancialProfile).where(FinancialProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Financial profile not found. Please create one first.")
    return profile


@router.post("/financial", response_model=FinancialProfileResponse, status_code=201)
async def create_financial_profile(
    data: FinancialProfileCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create the user's financial profile."""
    existing = await db.execute(
        select(FinancialProfile).where(FinancialProfile.user_id == user.id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Financial profile already exists. Use PUT to update.")

    profile = FinancialProfile(user_id=user.id, **data.model_dump(exclude_unset=True))
    db.add(profile)
    await db.flush()
    return profile


@router.put("/financial", response_model=FinancialProfileResponse)
async def update_financial_profile(
    data: FinancialProfileUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update the user's financial profile."""
    result = await db.execute(
        select(FinancialProfile).where(FinancialProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Financial profile not found. Please create one first.")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    await db.flush()
    return profile
