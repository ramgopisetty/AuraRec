"""Analytics endpoints: Direct Iceberg HTAP trends & Smart Batching live EXPLAIN benchmark."""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Query

from app.services.recommender import get_iceberg_trends, run_smart_batching_benchmark

router = APIRouter(prefix="/api/v1/analytics", tags=["Iceberg HTAP & Smart Batching"])


@router.get(
    "/trends",
    summary="Query regional & seasonal trends via Direct Iceberg Access + live HTAP join",
)
async def trends_endpoint(
    city: Optional[str] = Query(None, examples=["Austin, TX"]),
    season: Optional[Literal["spring", "summer", "fall", "winter"]] = None,
    domain: Optional[Literal["dress", "food", "activity"]] = None,
    limit: int = Query(18, ge=1, le=60),
) -> dict:
    return get_iceberg_trends(city=city, season=season, domain=domain, limit=limit)


@router.get(
    "/smart-batching-demo",
    summary="Live Smart Batching benchmark: EXPLAIN plan + timing with AI acceleration ON vs OFF",
    description=(
        "Executes an `ai.if()` semantic filter across `catalog_items` with "
        "`google_ml_integration.enable_ai_function_acceleration = on` vs `off`, "
        "returning both PostgreSQL `EXPLAIN` plans (showing `AIFunctionApply` Smart Batching) "
        "and real wall-clock timings."
    ),
)
async def smart_batching_demo_endpoint(
    criteria: str = Query(
        "Is this item suitable for a smart-casual rooftop evening in warm or mild weather?",
        max_length=300,
    ),
    domain: Literal["all", "dress", "food", "activity"] = Query("all"),
    sample_size: int = Query(50, ge=6, le=90),
    run_comparison: bool = Query(
        True, description="If true, also executes row-by-row (acceleration=off) on a small subset for real timing comparison"
    ),
) -> dict:
    return run_smart_batching_benchmark(
        criteria=criteria,
        domain=domain,
        sample_size=sample_size,
        run_comparison=run_comparison,
    )
