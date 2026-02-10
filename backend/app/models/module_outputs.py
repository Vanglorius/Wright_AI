"""Pydantic models for validating AI module outputs."""

from typing import Any, Optional

from pydantic import BaseModel, Field


class ModuleRecommendation(BaseModel):
    action: str
    impact: str  # high, medium, low
    confidence: float = Field(ge=0.0, le=1.0)
    details: Optional[str] = None


class ContentDNAOutput(BaseModel):
    module: str = "content_dna"
    summary: str
    title_patterns: dict[str, Any]
    optimal_length: dict[str, Any]
    topic_clusters: list[dict[str, Any]]
    best_upload_window: dict[str, Any]
    format_analysis: Optional[dict[str, Any]] = None
    retention_patterns: Optional[dict[str, Any]] = None
    recommendations: list[dict[str, Any]]
    confidence: float = Field(ge=0.0, le=1.0)


class RevenueIntelOutput(BaseModel):
    module: str = "revenue_intel"
    summary: str
    adsense_health: dict[str, Any]
    revenue_per_content_type: list[dict[str, Any]]
    missing_revenue_streams: list[dict[str, Any]]
    niche_benchmarks: dict[str, Any]
    revenue_concentration: Optional[dict[str, Any]] = None
    quick_wins: list[dict[str, Any]]
    recommendations: list[dict[str, Any]]
    confidence: float = Field(ge=0.0, le=1.0)


class SponsorshipOutput(BaseModel):
    module: str = "sponsorship"
    summary: str
    base_rate: dict[str, Any]
    tiered_rate_card: list[dict[str, Any]]
    negotiation_framework: dict[str, Any]
    brand_matching: dict[str, Any]
    rate_benchmarking: dict[str, Any]
    media_kit_recommendations: list[str]
    recommendations: list[dict[str, Any]]
    confidence: float = Field(ge=0.0, le=1.0)


class GrowthProjectionOutput(BaseModel):
    module: str = "growth_projection"
    summary: str
    baseline_projection: dict[str, Any]
    optimized_projection: dict[str, Any]
    recommendation_impact_ranking: list[dict[str, Any]]
    quick_wins: list[dict[str, Any]]
    monthly_milestones: list[dict[str, Any]]
    risk_factors: list[dict[str, Any]]
    confidence: float = Field(ge=0.0, le=1.0)


# Map module names to their output models
MODULE_OUTPUT_MODELS = {
    "content_dna": ContentDNAOutput,
    "revenue_intel": RevenueIntelOutput,
    "sponsorship": SponsorshipOutput,
    "growth_projection": GrowthProjectionOutput,
}
