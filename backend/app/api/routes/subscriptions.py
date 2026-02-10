"""Stripe subscription management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import stripe

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, SubscriptionTier
from app.models.subscription import Subscription, SubscriptionStatus

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])

stripe.api_key = settings.STRIPE_SECRET_KEY

PRICE_TO_TIER = {
    settings.STRIPE_PRICE_PREMIUM_MONTHLY: SubscriptionTier.PREMIUM,
    settings.STRIPE_PRICE_PREMIUM_YEARLY: SubscriptionTier.PREMIUM,
    settings.STRIPE_PRICE_PRO_MONTHLY: SubscriptionTier.PRO,
    settings.STRIPE_PRICE_PRO_YEARLY: SubscriptionTier.PRO,
}


@router.post("/create-checkout")
async def create_checkout_session(
    price_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a Stripe checkout session for subscription purchase."""
    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(status_code=503, detail="Payment processing is not configured")

    # Get or create Stripe customer
    sub_result = await db.execute(
        select(Subscription).where(Subscription.user_id == user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if subscription and subscription.stripe_customer_id:
        customer_id = subscription.stripe_customer_id
    else:
        customer = stripe.Customer.create(
            email=user.email,
            metadata={"user_id": str(user.id)},
        )
        customer_id = customer.id
        if not subscription:
            subscription = Subscription(
                user_id=user.id,
                stripe_customer_id=customer_id,
                tier="free",
            )
            db.add(subscription)
        else:
            subscription.stripe_customer_id = customer_id
        await db.flush()

    checkout_session = stripe.checkout.Session.create(
        customer=customer_id,
        payment_method_types=["card"],
        line_items=[{"price": price_id, "quantity": 1}],
        mode="subscription",
        success_url=f"{settings.CORS_ORIGINS[0]}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.CORS_ORIGINS[0]}/subscription/cancel",
        metadata={"user_id": str(user.id)},
    )

    return {"checkout_url": checkout_session.url, "session_id": checkout_session.id}


@router.post("/cancel")
async def cancel_subscription(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel the current subscription."""
    sub_result = await db.execute(
        select(Subscription).where(Subscription.user_id == user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    if not subscription or not subscription.stripe_subscription_id:
        raise HTTPException(status_code=404, detail="No active subscription found")

    stripe.Subscription.modify(
        subscription.stripe_subscription_id,
        cancel_at_period_end=True,
    )

    subscription.status = SubscriptionStatus.CANCELLED
    await db.flush()

    return {"message": "Subscription will be cancelled at end of current billing period"}


@router.get("/status")
async def get_subscription_status(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current subscription status."""
    sub_result = await db.execute(
        select(Subscription).where(Subscription.user_id == user.id)
    )
    subscription = sub_result.scalar_one_or_none()

    return {
        "tier": user.subscription_tier.value,
        "status": subscription.status.value if subscription else "inactive",
        "current_period_end": subscription.current_period_end if subscription else None,
    }


@router.post("/webhook")
async def stripe_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Handle Stripe webhook events."""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if not settings.STRIPE_WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="Webhook not configured")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.error.SignatureVerificationError):
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        user_id = int(session["metadata"]["user_id"])
        stripe_subscription_id = session.get("subscription")

        if stripe_subscription_id:
            stripe_sub = stripe.Subscription.retrieve(stripe_subscription_id)
            price_id = stripe_sub["items"]["data"][0]["price"]["id"]
            tier = PRICE_TO_TIER.get(price_id, SubscriptionTier.PREMIUM)

            # Update subscription record
            sub_result = await db.execute(
                select(Subscription).where(Subscription.user_id == user_id)
            )
            subscription = sub_result.scalar_one_or_none()
            if subscription:
                subscription.stripe_subscription_id = stripe_subscription_id
                subscription.tier = tier.value
                subscription.status = SubscriptionStatus.ACTIVE

            # Update user tier
            user_result = await db.execute(select(User).where(User.id == user_id))
            user = user_result.scalar_one_or_none()
            if user:
                user.subscription_tier = tier

    elif event["type"] == "customer.subscription.deleted":
        stripe_sub = event["data"]["object"]
        sub_result = await db.execute(
            select(Subscription).where(
                Subscription.stripe_subscription_id == stripe_sub["id"]
            )
        )
        subscription = sub_result.scalar_one_or_none()
        if subscription:
            subscription.status = SubscriptionStatus.INACTIVE
            subscription.tier = "free"
            user_result = await db.execute(
                select(User).where(User.id == subscription.user_id)
            )
            user = user_result.scalar_one_or_none()
            if user:
                user.subscription_tier = SubscriptionTier.FREE

    await db.commit()
    return {"status": "ok"}
