"""Stripe billing and webhook API routes."""

import logging

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.api.auth import get_current_user_dep
from app.models.user import User
from app.services.stripe_service import (
    TIER_PRICE_MAP,
    create_billing_portal_session,
    create_checkout_session,
    create_single_analysis_checkout,
    get_tier_from_price_id,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/billing", tags=["billing"])
settings = get_settings()


@router.post("/checkout")
async def create_checkout(
    tier: str,
    user: User = Depends(get_current_user_dep),
    db: AsyncSession = Depends(get_db),
):
    """Create a Stripe Checkout session for a subscription."""
    if tier not in TIER_PRICE_MAP:
        raise HTTPException(status_code=400, detail=f"Invalid tier: {tier}")

    if not user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="No Stripe customer associated")

    price_id = TIER_PRICE_MAP[tier]
    if not price_id:
        raise HTTPException(status_code=400, detail=f"Price not configured for tier: {tier}")

    url = await create_checkout_session(
        customer_id=user.stripe_customer_id,
        price_id=price_id,
        success_url=f"{settings.frontend_url}/dashboard?checkout=success",
        cancel_url=f"{settings.frontend_url}/pricing?checkout=cancelled",
    )
    return {"checkout_url": url}


@router.post("/checkout/single")
async def create_single_checkout(
    user: User = Depends(get_current_user_dep),
):
    """Create a Stripe Checkout for a single $4.99 analysis."""
    if not user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="No Stripe customer associated")

    url = await create_single_analysis_checkout(
        customer_id=user.stripe_customer_id,
        success_url=f"{settings.frontend_url}/dashboard?checkout=success&type=single",
        cancel_url=f"{settings.frontend_url}/pricing?checkout=cancelled",
    )
    return {"checkout_url": url}


@router.post("/portal")
async def create_portal(
    user: User = Depends(get_current_user_dep),
):
    """Create a Stripe billing portal session for subscription management."""
    if not user.stripe_customer_id:
        raise HTTPException(status_code=400, detail="No Stripe customer associated")

    url = await create_billing_portal_session(
        customer_id=user.stripe_customer_id,
        return_url=f"{settings.frontend_url}/settings",
    )
    return {"portal_url": url}


@router.post("/webhooks")
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Handle Stripe webhook events."""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_type = event["type"]
    data = event["data"]["object"]

    if event_type == "checkout.session.completed":
        await _handle_checkout_completed(data, db)
    elif event_type == "customer.subscription.updated":
        await _handle_subscription_updated(data, db)
    elif event_type == "customer.subscription.deleted":
        await _handle_subscription_deleted(data, db)
    elif event_type == "invoice.payment_failed":
        logger.warning(f"Payment failed for customer {data.get('customer')}")

    return {"status": "ok"}


async def _handle_checkout_completed(data: dict, db: AsyncSession):
    """Handle successful checkout — activate subscription or credit single analysis."""
    customer_id = data.get("customer")
    mode = data.get("mode")

    result = await db.execute(
        select(User).where(User.stripe_customer_id == customer_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        logger.error(f"Webhook: no user found for Stripe customer {customer_id}")
        return

    if mode == "subscription":
        subscription_id = data.get("subscription")
        # Get the subscription to find the price/tier
        sub = stripe.Subscription.retrieve(subscription_id)
        price_id = sub["items"]["data"][0]["price"]["id"]
        tier = get_tier_from_price_id(price_id)

        user.subscription_tier = tier
        user.stripe_subscription_id = subscription_id
        logger.info(f"User {user.id} upgraded to {tier}")

    elif mode == "payment":
        # Single analysis purchase — add 1 to their allowance
        current = int(user.analyses_this_month or "0")
        user.analyses_this_month = str(max(0, current - 1))  # Give back one slot
        logger.info(f"User {user.id} purchased single analysis")


async def _handle_subscription_updated(data: dict, db: AsyncSession):
    """Handle subscription updates (plan changes, etc)."""
    customer_id = data.get("customer")
    result = await db.execute(
        select(User).where(User.stripe_customer_id == customer_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        return

    price_id = data["items"]["data"][0]["price"]["id"]
    tier = get_tier_from_price_id(price_id)
    user.subscription_tier = tier
    user.stripe_subscription_id = data["id"]


async def _handle_subscription_deleted(data: dict, db: AsyncSession):
    """Handle subscription cancellation — downgrade to free."""
    customer_id = data.get("customer")
    result = await db.execute(
        select(User).where(User.stripe_customer_id == customer_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        return

    user.subscription_tier = "free"
    user.stripe_subscription_id = None
    logger.info(f"User {user.id} subscription cancelled, downgraded to free")
