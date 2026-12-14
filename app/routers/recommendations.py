"""Recommendation endpoints: JSON, multipart photo upload, photo-only analyzer, and history."""
from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from app.db import query_all
from app.models import (
    DemographicsInput,
    LocationInput,
    PhotoStyleAnalysis,
    PreferencesInput,
    RecommendationOptions,
    RecommendationRequest,
    RecommendationResponse,
)
from app.services.recommender import generate_recommendations
from app.services.vision import analyze_photo_style, decode_base64_photo

router = APIRouter(prefix="/api/v1", tags=["Recommendations"])


@router.post(
    "/recommend",
    response_model=RecommendationResponse,
    summary="Generate multimodal dress, food & activity recommendations (JSON)",
    description=(
        "Full AlloyDB Express combo pipeline: Gemini Vision photo color-season analysis, "
        "live weather + PostGIS geospatial radius filtering, hybrid search (`scann` + `bm25` RRF), "
        "Direct Iceberg Access cohort & trend boost via Columnar Engine, and native SQL AI Functions "
        "(`ai.extract`, `ai.classify`, `ai.if` with Smart Batching, `ai.rank`, `ai.generate`)."
    ),
)
async def recommend_json(req: RecommendationRequest) -> RecommendationResponse:
    photo_bytes: Optional[bytes] = None
    if req.photo_base64:
        try:
            photo_bytes = decode_base64_photo(req.photo_base64)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid base64 photo: {exc}") from exc
    return await generate_recommendations(req, photo_bytes=photo_bytes, photo_mime_type=req.photo_mime_type)


@router.post(
    "/recommend/upload",
    response_model=RecommendationResponse,
    summary="Generate recommendations with multipart photo file upload",
    description=(
        "Accepts an uploaded image file (`photo`) alongside a JSON `payload` string matching "
        "`RecommendationRequest` (or individual form fields for convenience)."
    ),
)
async def recommend_upload(
    photo: Optional[UploadFile] = File(None, description="Optional portrait/outfit photo (JPEG, PNG, WEBP, max 10 MB)"),
    payload: Optional[str] = Form(None, description="JSON string matching RecommendationRequest"),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    city_hint: Optional[str] = Form(None),
    age: Optional[int] = Form(None),
    height_cm: Optional[float] = Form(None),
    weight_kg: Optional[float] = Form(None),
    complexion: Optional[str] = Form(None),
    style_fit: str = Form("all"),
    interests: Optional[str] = Form(None, description="Comma-separated interests"),
    hobbies: Optional[str] = Form(None, description="Comma-separated hobbies"),
    favorite_cuisines: Optional[str] = Form(None, description="Comma-separated cuisines"),
    dietary_restrictions: Optional[str] = Form(None, description="Comma-separated dietary tags"),
    occasion: str = Form("smart-casual dinner"),
    budget_tier: str = Form("any"),
    free_text_notes: Optional[str] = Form(None),
    use_ai_functions: bool = Form(True),
    use_smart_batching: bool = Form(True),
    use_iceberg_trends: bool = Form(True),
    include_explain: bool = Form(False),
) -> RecommendationResponse:
    photo_bytes: Optional[bytes] = None
    photo_mime: Optional[str] = None
    if photo is not None and photo.filename:
        photo_bytes = await photo.read()
        if len(photo_bytes) > 10 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Uploaded photo exceeds 10 MB limit.")
        photo_mime = photo.content_type or "image/jpeg"

    if payload:
        try:
            req = RecommendationRequest.model_validate(json.loads(payload))
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid JSON in payload field: {exc}") from exc
    else:
        if latitude is None or longitude is None:
            raise HTTPException(status_code=422, detail="Provide either `payload` JSON or `latitude` and `longitude`.")
        split_csv = lambda s: [x.strip() for x in (s or "").split(",") if x.strip()]
        req = RecommendationRequest(
            location=LocationInput(latitude=latitude, longitude=longitude, city_hint=city_hint),
            demographics=DemographicsInput(
                age=age, height_cm=height_cm, weight_kg=weight_kg,
                complexion=complexion, style_fit=style_fit,  # type: ignore[arg-type]
            ),
            preferences=PreferencesInput(
                interests=split_csv(interests),
                hobbies=split_csv(hobbies),
                favorite_cuisines=split_csv(favorite_cuisines),
                dietary_restrictions=split_csv(dietary_restrictions),
                occasion=occasion,
                budget_tier=budget_tier,  # type: ignore[arg-type]
                free_text_notes=free_text_notes,
            ),
            options=RecommendationOptions(
                use_ai_functions=use_ai_functions,
                use_smart_batching=use_smart_batching,
                use_iceberg_trends=use_iceberg_trends,
                include_explain=include_explain,
            ),
        )

    return await generate_recommendations(req, photo_bytes=photo_bytes, photo_mime_type=photo_mime)


@router.post(
    "/analyze-photo",
    response_model=PhotoStyleAnalysis,
    summary="Analyze uploaded photo for seasonal color palette & style cues",
)
async def analyze_photo_only(
    photo: UploadFile = File(...),
    complexion: Optional[str] = Form(None),
    height_cm: Optional[float] = Form(None),
    weight_kg: Optional[float] = Form(None),
    occasion: str = Form("smart-casual dinner"),
) -> PhotoStyleAnalysis:
    raw = await photo.read()
    if len(raw) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Photo exceeds 10 MB limit.")
    demo = DemographicsInput(complexion=complexion, height_cm=height_cm, weight_kg=weight_kg)
    return await analyze_photo_style(raw, photo.content_type, demo, occasion=occasion)


@router.get(
    "/recommend/history",
    summary="List recent recommendation sessions logged in AlloyDB",
)
async def list_history(limit: int = Query(15, ge=1, le=50)) -> dict:
    rows, elapsed = query_all(
        """
        SELECT request_id, user_id, city, occasion, age_band, color_season,
               classified_style, classified_cuisine_vibe, iceberg_status,
               total_elapsed_ms, result_count, created_at
        FROM recommendation_logs
        ORDER BY created_at DESC
        LIMIT %s
        """,
        (limit,),
    )
    return {"elapsed_ms": elapsed, "count": len(rows), "sessions": rows}
