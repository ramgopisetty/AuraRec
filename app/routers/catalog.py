"""Catalog browse, hybrid ScaNN + BM25 search, and in-DB ai.classify()/ai.extract() enrichment."""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Query

from app.db import query_all
from app.models import CatalogEnrichRequest, HybridSearchRequest
from app.services.recommender import enrich_catalog_items, run_hybrid_search

router = APIRouter(prefix="/api/v1/catalog", tags=["Catalog & AI Search"])


@router.get("", summary="Browse curated catalog items (dresses, food, activities)")
async def list_catalog(
    domain: Optional[Literal["dress", "food", "activity"]] = None,
    city: Optional[str] = None,
    price_tier: Optional[Literal["budget", "moderate", "upscale", "luxury"]] = None,
    limit: int = Query(30, ge=1, le=100),
) -> dict:
    clauses = ["TRUE"]
    params: list = []
    if domain:
        clauses.append("domain = %s")
        params.append(domain)
    if city:
        clauses.append("city ILIKE %s")
        params.append(f"%{city}%")
    if price_tier:
        clauses.append("price_tier = %s")
        params.append(price_tier)
    params.append(limit)
    rows, elapsed = query_all(
        f"""
        SELECT item_id, domain, title, subtitle, category, style_archetype,
               price_tier, price_usd, style_fit, colors, color_seasons,
               climate_bands, occasions, tags, dietary_tags,
               city, neighborhood, rating, image_accent
        FROM catalog_items
        WHERE {' AND '.join(clauses)}
        ORDER BY domain, rating DESC, item_id
        LIMIT %s
        """,
        params,
    )
    return {"elapsed_ms": elapsed, "count": len(rows), "items": rows}


@router.post(
    "/search",
    summary="Direct Hybrid Search (AlloyDB ScaNN + BM25 RRF + PostGIS + optional ai.rank)",
)
async def hybrid_search_endpoint(req: HybridSearchRequest) -> dict:
    return run_hybrid_search(req)


@router.post(
    "/enrich",
    summary="Demonstrate in-DB ai.classify() + ai.extract() + ai.summarize() on catalog rows",
)
async def enrich_catalog_endpoint(req: CatalogEnrichRequest) -> dict:
    return enrich_catalog_items(item_ids=req.item_ids, limit=req.limit, dry_run=req.dry_run)
