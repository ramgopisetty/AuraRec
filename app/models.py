"""Pydantic v2 request and response schemas for AuraRec Recommendation API."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, field_validator


class LocationInput(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, examples=[30.2672], description="WGS84 latitude")
    longitude: float = Field(..., ge=-180, le=180, examples=[-97.7431], description="WGS84 longitude")
    city_hint: Optional[str] = Field(None, examples=["Austin, TX"], description="Optional city label")
    radius_km: float = Field(25.0, ge=1.0, le=500.0, description="Max search radius for local venues (PostGIS)")


class DemographicsInput(BaseModel):
    """Optional, consent-based profile attributes translated into styling & fit parameters."""
    age: Optional[int] = Field(None, ge=13, le=120, examples=[31], description="Optional age (mapped to cohort band)")
    height_cm: Optional[float] = Field(None, ge=100, le=240, examples=[172], description="Height in cm (for fit & proportion styling)")
    weight_kg: Optional[float] = Field(None, ge=30, le=250, examples=[68], description="Weight in kg (optional, for silhouette comfort)")
    complexion: Optional[str] = Field(
        None,
        examples=["warm olive"],
        description="Complexion / skin undertone (mapped to seasonal color palette)",
    )
    style_fit: Optional[Literal["womenswear", "menswear", "unisex", "all"]] = Field(
        "all", description="Preferred garment fit expression"
    )
    fit_preference: Optional[Literal["tailored", "regular", "relaxed", "oversized", "petite", "tall"]] = Field(
        None, description="Preferred cut / silhouette fit"
    )


class PreferencesInput(BaseModel):
    interests: list[str] = Field(default_factory=list, examples=[["live music", "architecture", "coffee culture"]])
    hobbies: list[str] = Field(default_factory=list, examples=[["hiking", "photography", "cooking"]])
    favorite_cuisines: list[str] = Field(default_factory=list, examples=[["Thai", "Mediterranean", "Tex-Mex"]])
    dietary_restrictions: list[str] = Field(default_factory=list, examples=[["gluten-free"]])
    occasion: str = Field("smart-casual dinner", examples=["weekend brunch", "smart-casual dinner", "conference", "outdoor hike", "cocktail evening"])
    budget_tier: Literal["budget", "moderate", "upscale", "luxury", "any"] = Field("any")
    free_text_notes: Optional[str] = Field(
        None,
        max_length=1000,
        examples=["Looking for breathable jewel-tone outfits that work from an afternoon gallery walk into a lively rooftop dinner. I love bold spices but avoid peanuts."],
        description="Free-form notes parsed natively in AlloyDB via ai.extract()",
    )


class RecommendationOptions(BaseModel):
    top_k_per_domain: int = Field(4, ge=1, le=10, description="Number of results returned per domain")
    domains: list[Literal["dress", "food", "activity"]] = Field(
        default=["dress", "food", "activity"], description="Recommendation domains to include"
    )
    use_ai_functions: bool = Field(
        True, description="Enable live AlloyDB AI Functions (ai.extract, ai.classify, ai.if, ai.rank, ai.generate)"
    )
    use_smart_batching: bool = Field(
        True, description="Enable AlloyDB Smart Batching (google_ml_integration.enable_ai_function_acceleration)"
    )
    use_iceberg_trends: bool = Field(
        True, description="Join Direct Iceberg Access lakehouse history & regional trends via Columnar Engine"
    )
    include_sql_trace: bool = Field(
        True, description="Return executed AlloyDB SQL statements, feature badges, and stage timings"
    )
    include_explain: bool = Field(
        False, description="Include live PostgreSQL EXPLAIN plan for hybrid search & AI filtering"
    )
    user_id: Optional[str] = Field(None, description="Optional user identifier for saving profile & personalization")

    @field_validator("domains")
    @classmethod
    def non_empty_domains(cls, v):
        return v or ["dress", "food", "activity"]


class RecommendationRequest(BaseModel):
    location: LocationInput
    demographics: DemographicsInput = Field(default_factory=DemographicsInput)
    preferences: PreferencesInput = Field(default_factory=PreferencesInput)
    options: RecommendationOptions = Field(default_factory=RecommendationOptions)
    photo_base64: Optional[str] = Field(
        None, description="Optional base64-encoded image (JPEG/PNG/WEBP) for Gemini Vision style/color extraction"
    )
    photo_mime_type: Optional[str] = Field("image/jpeg")


class PhotoStyleAnalysis(BaseModel):
    source: Literal["gemini_vision", "demographics_inferred", "none"]
    model_used: Optional[str] = None
    color_season: str = Field(..., examples=["Deep Autumn"])
    undertone: str = Field(..., examples=["warm-olive"])
    contrast_level: str = Field(..., examples=["medium-high"])
    recommended_colors: list[str] = Field(default_factory=list, examples=[["emerald", "terracotta", "ivory", "warm gold", "espresso"]])
    colors_to_avoid: list[str] = Field(default_factory=list, examples=[["icy pastel pink", "stark neon yellow"]])
    detected_style_vibe: str = Field(..., examples=["Effortless Smart Casual"])
    silhouette_guidance: str = Field(..., examples=["Structured waist or monochrome column layering for balanced vertical proportion"])
    visual_search_keywords: list[str] = Field(default_factory=list)
    confidence_note: str = ""
    stored_gcs_uri: Optional[str] = None


class WeatherContext(BaseModel):
    source: Literal[
        "open_meteo_live",
        "open_meteo_forecast",
        "seasonal_climate_projection",
        "seasonal_estimate",
    ]
    nearest_hub_city: str
    temperature_c: float
    temperature_f: float
    condition: str
    season: Literal["spring", "summer", "fall", "winter"]
    climate_band: Literal["cold", "cool", "mild", "warm", "hot"]
    humidity_pct: Optional[int] = None
    styling_cue: str


class RecommendedItem(BaseModel):
    item_id: str
    domain: Literal["dress", "food", "activity"]
    title: str
    subtitle: str
    description: str
    category: str
    style_archetype: Optional[str] = None
    price_tier: str
    price_usd: Optional[float] = None
    colors: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    dietary_tags: list[str] = Field(default_factory=list)
    city: Optional[str] = None
    neighborhood: Optional[str] = None
    distance_km: Optional[float] = None
    rating: float = 4.5
    image_accent: Optional[str] = None
    # Transparent scoring breakdown
    vector_similarity: float = 0.0
    bm25_score: float = 0.0
    rrf_score: float = 0.0
    iceberg_cohort_ctr: Optional[float] = None
    iceberg_trend_lift_pct: Optional[float] = None
    iceberg_interactions: int = 0
    ai_if_passed: Optional[bool] = None
    ai_rank_score: Optional[float] = None
    final_score: float = 0.0
    # In-DB generated rationale
    why_recommended: str = ""
    iceberg_insight: Optional[str] = None
    data_sources: list[str] = Field(default_factory=list)


class SqlTraceEntry(BaseModel):
    stage: str
    feature: str
    elapsed_ms: float
    rows_returned: int
    sql: str
    note: Optional[str] = None


class PersonaSummary(BaseModel):
    age_band: str
    fit_profile: str
    color_season: str
    undertone: str
    classified_style_archetype: str
    classified_cuisine_vibe: str
    extracted_notes: dict[str, Any] = Field(default_factory=dict)
    semantic_query_text: str
    keyword_query_text: str


class RecommendationResponse(BaseModel):
    request_id: str
    generated_at: datetime
    total_elapsed_ms: float
    persona: PersonaSummary
    photo_analysis: PhotoStyleAnalysis
    weather: WeatherContext
    recommendations: dict[str, list[RecommendedItem]]
    curated_day_plan: str
    alloydb_features_used: list[str]
    iceberg_status: Literal["direct_iceberg_gcs", "not_attached_pending_gcs", "disabled"]
    sql_trace: list[SqlTraceEntry] = Field(default_factory=list)
    explain_plans: dict[str, str] = Field(default_factory=dict)


class HybridSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500, examples=["breathable emerald dress for rooftop dinner"])
    domain: Optional[Literal["dress", "food", "activity"]] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    radius_km: float = Field(50.0, ge=1.0, le=5000.0)
    budget_tier: Optional[Literal["budget", "moderate", "upscale", "luxury"]] = None
    limit: int = Field(10, ge=1, le=30)
    use_ai_rerank: bool = False


class FeedbackRequest(BaseModel):
    user_id: Optional[str] = "demo-user"
    request_id: Optional[str] = None
    item_id: str
    event_type: Literal["view", "click", "like", "save", "dismiss", "purchase"]
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=500)


class CatalogEnrichRequest(BaseModel):
    item_ids: Optional[list[str]] = Field(None, description="Specific item IDs to enrich (defaults to 5 items)")
    limit: int = Field(5, ge=1, le=15)
    dry_run: bool = Field(True, description="If false, writes ai.classify() labels back to catalog_items")
