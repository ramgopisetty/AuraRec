"""FastAPI entry point for AuraRec — Serverless Recommendation API on AlloyDB Express."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import close_pool, init_pool
from app.routers import analytics, catalog, feedback, lookbook, recommendations, system

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_pool()
    yield
    close_pool()


app = FastAPI(
    title="AuraRec — Multimodal Lifestyle Recommendation API",
    version="1.0.0",
    description=(
        "Built for the **AlloyDB Express Hackathon (Category 4: Best Combo)**.\n\n"
        "Upload a photo + optional demographics (age, height, weight, complexion) + "
        "location (lat/lon) + interests, hobbies & favorite cuisines to receive curated "
        "**Outfit/Dress**, **Food & Local Restaurant**, and **Local Experience** recommendations "
        "powered end-to-end by **AlloyDB Express (PostgreSQL 18)**:\n\n"
        "- **AI Search:** `alloydb_scann` vector search + `pg_textsearch` native BM25 fused via RRF + `PostGIS` geospatial radius filtering\n"
        "- **AI Functions (+ Smart Batching):** `ai.extract()`, `ai.classify()`, `ai.if()`, `ai.rank()`, `ai.generate()`, `ai.analyze_sentiment()`, `ai.summarize()`\n"
        "- **Direct Iceberg Access:** Native `USING iceberg` queries over 50,000+ historical interaction rows & regional seasonal trends in GCS via the Columnar Engine\n"
        "- **Serverless:** Cloud Run (`min-instances=0`) + AlloyDB Express (auto-pause to $0)"
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recommendations.router)
app.include_router(catalog.router)
app.include_router(analytics.router)
app.include_router(feedback.router)
app.include_router(lookbook.router)
app.include_router(system.router)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def demo_studio():
    """Serve the interactive AuraRec Demo Studio & Live SQL Inspector."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/lookbook", include_in_schema=False)
async def instant_lookbook():
    """Serve the Instant Precomputed Top-100 Lookbook, Virtual Try-On & Travel Planner."""
    return FileResponse(STATIC_DIR / "lookbook.html")


@app.get("/for-you", include_in_schema=False)
@app.get("/persona", include_in_schema=False)
async def consumer_persona_review():
    """Serve the minimalist consumer User Persona & Quick Recommendation Review page."""
    return FileResponse(STATIC_DIR / "for_you.html")
