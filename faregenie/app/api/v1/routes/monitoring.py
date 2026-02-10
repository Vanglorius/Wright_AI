"""Price monitoring routes: CRUD for price watch alerts."""

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from faregenie.app.api.v1.dependencies import get_current_user
from faregenie.app.api.v1.schemas import (
    MonitorCheckResponse,
    MonitorCreateRequest,
    MonitorResponse,
)
from faregenie.app.db import get_db
from faregenie.app.models.monitor import MonitorCheck, PriceMonitor
from faregenie.app.models.user import User

router = APIRouter(prefix="/monitors", tags=["Price Monitoring"])


@router.post("", response_model=MonitorResponse, status_code=status.HTTP_201_CREATED)
async def create_monitor(
    body: MonitorCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new price monitoring alert."""
    # Check monitor limits based on subscription
    result = await db.execute(
        select(PriceMonitor)
        .where(PriceMonitor.user_id == current_user.id)
        .where(PriceMonitor.status == "active")
    )
    active_monitors = result.scalars().all()

    monitor_limits = {"free": 0, "pro": 5, "premium": 20}
    limit = monitor_limits.get(current_user.subscription_tier, 0)
    if len(active_monitors) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Monitor limit reached ({limit}). Upgrade for more monitors.",
        )

    # Default: monitor for 14 days
    expires_at = datetime.now(tz=timezone.utc) + timedelta(days=14)

    monitor = PriceMonitor(
        user_id=current_user.id,
        analysis_id=body.analysis_id,
        origin_iata=body.origin_iata,
        destination_iata=body.destination_iata,
        departure_date=body.departure_date,
        return_date=body.return_date,
        cabin_class=body.cabin_class,
        baseline_price=body.baseline_price,
        alert_threshold_pct=body.alert_threshold_pct,
        alert_threshold_abs=body.alert_threshold_abs,
        notify_email=body.notify_email,
        notify_push=body.notify_push,
        expires_at=expires_at,
        check_schedule={"frequency_minutes": 240, "clean_search": True},
    )
    db.add(monitor)
    await db.flush()
    await db.refresh(monitor)
    return monitor


@router.get("", response_model=list[MonitorResponse])
async def list_monitors(
    status_filter: str | None = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List the current user's price monitors."""
    query = select(PriceMonitor).where(PriceMonitor.user_id == current_user.id)
    if status_filter:
        query = query.where(PriceMonitor.status == status_filter)
    query = query.order_by(PriceMonitor.created_at.desc())

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{monitor_id}", response_model=MonitorResponse)
async def get_monitor(
    monitor_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific price monitor."""
    monitor = await db.get(PriceMonitor, monitor_id)
    if not monitor or monitor.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Monitor not found")
    return monitor


@router.get("/{monitor_id}/checks", response_model=list[MonitorCheckResponse])
async def get_monitor_checks(
    monitor_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get price check history for a monitor."""
    monitor = await db.get(PriceMonitor, monitor_id)
    if not monitor or monitor.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Monitor not found")

    result = await db.execute(
        select(MonitorCheck)
        .where(MonitorCheck.monitor_id == monitor_id)
        .order_by(MonitorCheck.checked_at.desc())
        .limit(100)
    )
    return result.scalars().all()


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_monitor(
    monitor_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel/delete a price monitor."""
    monitor = await db.get(PriceMonitor, monitor_id)
    if not monitor or monitor.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Monitor not found")

    await db.delete(monitor)
