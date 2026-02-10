"""Celery tasks for price monitoring and maintenance."""

import asyncio
import logging
from datetime import datetime, timezone

from faregenie.app.workers import celery_app

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Run an async coroutine in a synchronous Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="faregenie.check_price_monitor")
def check_price_monitor(monitor_id: str) -> dict:
    """Execute a clean-search fare check for a single price monitor."""
    logger.info(f"Checking price monitor: {monitor_id}")

    async def _execute():
        import uuid

        from sqlalchemy import select

        from faregenie.app.db import async_session
        from faregenie.app.models.monitor import MonitorCheck, PriceMonitor
        from faregenie.app.services.amadeus_client import amadeus_client
        from faregenie.app.services.email_service import email_service

        async with async_session() as db:
            monitor = await db.get(PriceMonitor, uuid.UUID(monitor_id))
            if not monitor or monitor.status != "active":
                return {"status": "skipped", "reason": "Monitor not active"}

            # Check if expired
            if monitor.expires_at and monitor.expires_at < datetime.now(tz=timezone.utc):
                monitor.status = "expired"
                await db.commit()
                return {"status": "expired"}

            # Fetch current fare
            try:
                cabin_map = {
                    "economy": "ECONOMY",
                    "premium_economy": "PREMIUM_ECONOMY",
                    "business": "BUSINESS",
                    "first": "FIRST",
                }
                result = await amadeus_client.search_flights(
                    origin=monitor.origin_iata,
                    destination=monitor.destination_iata,
                    departure_date=monitor.departure_date,
                    return_date=monitor.return_date,
                    cabin_class=cabin_map.get(monitor.cabin_class, "ECONOMY"),
                    max_results=3,
                )

                offers = result.get("data", [])
                if not offers:
                    return {"status": "no_offers"}

                current_price = float(offers[0]["price"]["total"])
                price_change_pct = (
                    (current_price - monitor.baseline_price) / monitor.baseline_price * 100
                )

                # Check if alert should trigger
                alert_triggered = False
                if price_change_pct <= -monitor.alert_threshold_pct:
                    alert_triggered = True
                if (
                    monitor.alert_threshold_abs
                    and (monitor.baseline_price - current_price) >= monitor.alert_threshold_abs
                ):
                    alert_triggered = True

                # Record the check
                check = MonitorCheck(
                    monitor_id=monitor.id,
                    current_price=current_price,
                    price_change_pct=price_change_pct,
                    alert_triggered=alert_triggered,
                    fare_data={"offers": [o.get("price", {}) for o in offers[:3]]},
                )
                db.add(check)

                if alert_triggered:
                    monitor.status = "triggered"
                    # Send notification
                    if monitor.notify_email:
                        user = await db.get(
                            type(monitor).__mapper__.relationships["user"].mapper.class_,
                            monitor.user_id,
                        )
                        if user:
                            await email_service.send_price_drop_alert(
                                to_email=user.email,
                                origin=monitor.origin_iata,
                                destination=monitor.destination_iata,
                                old_price=monitor.baseline_price,
                                new_price=current_price,
                                savings_pct=abs(price_change_pct),
                            )

                await db.commit()
                return {
                    "status": "checked",
                    "current_price": current_price,
                    "change_pct": price_change_pct,
                    "alert": alert_triggered,
                }

            except Exception as e:
                logger.error(f"Monitor check failed for {monitor_id}: {e}")
                return {"status": "error", "error": str(e)}

    return _run_async(_execute())


@celery_app.task(name="faregenie.app.workers.monitoring_tasks.process_monitor_batch")
def process_monitor_batch() -> dict:
    """Scheduled task: find active monitors due for a check and dispatch tasks."""
    logger.info("Processing monitor batch")

    async def _execute():
        from sqlalchemy import select

        from faregenie.app.db import async_session
        from faregenie.app.models.monitor import PriceMonitor

        async with async_session() as db:
            result = await db.execute(
                select(PriceMonitor).where(PriceMonitor.status == "active")
            )
            monitors = result.scalars().all()

            dispatched = 0
            for monitor in monitors:
                check_price_monitor.delay(str(monitor.id))
                dispatched += 1

            return {"dispatched": dispatched}

    return _run_async(_execute())


@celery_app.task(name="faregenie.app.workers.monitoring_tasks.cleanup_expired")
def cleanup_expired() -> dict:
    """Daily cleanup: expire old monitors and purge stale cache entries."""
    logger.info("Running daily cleanup")

    async def _execute():
        from sqlalchemy import select, update

        from faregenie.app.db import async_session
        from faregenie.app.models.monitor import PriceMonitor

        async with async_session() as db:
            now = datetime.now(tz=timezone.utc)
            result = await db.execute(
                update(PriceMonitor)
                .where(PriceMonitor.status == "active")
                .where(PriceMonitor.expires_at < now)
                .values(status="expired")
            )
            await db.commit()
            return {"expired_monitors": result.rowcount}

    return _run_async(_execute())
