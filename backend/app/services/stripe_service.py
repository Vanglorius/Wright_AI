"""Stripe billing integration for subscription management."""

import logging
from typing import Optional

import stripe

from app.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()
stripe.api_key = settings.stripe_secret_key

# Subscription tier to analyses-per-month mapping
TIER_LIMITS = {
    "free": 1,
    "creator": 4,
    "pro": 100,
    "agency": 1000,
}

TIER_PRICE_MAP = {
    "creator": settings.stripe_price_creator,
    "pro": settings.stripe_price_pro,
    "agency": settings.stripe_price_agency,
}


async def create_customer(email: str, name: Optional[str] = None) -> str:
    """Create a Stripe customer and return the customer ID."""
    customer = stripe.Customer.create(email=email, name=name)
    return customer.id


async def create_checkout_session(
    customer_id: str,
    price_id: str,
    success_url: str,
    cancel_url: str,
) -> str:
    """Create a Stripe Checkout session and return the URL."""
    session = stripe.checkout.Session.create(
        customer=customer_id,
        payment_method_types=["card"],
        line_items=[{"price": price_id, "quantity": 1}],
        mode="subscription",
        success_url=success_url,
        cancel_url=cancel_url,
    )
    return session.url


async def create_single_analysis_checkout(
    customer_id: str,
    success_url: str,
    cancel_url: str,
) -> str:
    """Create a Stripe Checkout for a single $4.99 analysis."""
    session = stripe.checkout.Session.create(
        customer=customer_id,
        payment_method_types=["card"],
        line_items=[{"price": settings.stripe_price_single, "quantity": 1}],
        mode="payment",
        success_url=success_url,
        cancel_url=cancel_url,
    )
    return session.url


async def create_billing_portal_session(customer_id: str, return_url: str) -> str:
    """Create a Stripe billing portal session for managing subscriptions."""
    session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=return_url,
    )
    return session.url


async def get_subscription_status(subscription_id: str) -> dict:
    """Get the current status of a subscription."""
    sub = stripe.Subscription.retrieve(subscription_id)
    return {
        "id": sub.id,
        "status": sub.status,
        "current_period_end": sub.current_period_end,
        "cancel_at_period_end": sub.cancel_at_period_end,
    }


def get_tier_from_price_id(price_id: str) -> str:
    """Map a Stripe price ID to a subscription tier."""
    for tier, pid in TIER_PRICE_MAP.items():
        if pid == price_id:
            return tier
    return "free"


def get_analysis_limit(tier: str) -> int:
    """Get the monthly analysis limit for a tier."""
    return TIER_LIMITS.get(tier, 1)
