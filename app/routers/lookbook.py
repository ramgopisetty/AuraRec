"""FastAPI router for Precomputed Top-100 Lookbook, Travel Plans, Virtual Try-On & Shopping Audit."""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.services import lookbook as lb

router = APIRouter(prefix="/api/v1/lookbook", tags=["Instant Lookbook & Virtual Try-On"])


class ProfileUpsertRequest(BaseModel):
    user_id: Optional[str] = Field(default=None, description="Unique ID (auto-slugified if omitted)")
    display_name: str = Field(..., min_length=1, max_length=80)
    tagline: Optional[str] = None
    age: Optional[int] = Field(default=30, ge=13, le=100)
    height_cm: Optional[float] = Field(default=170.0, ge=110, le=230)
    weight_kg: Optional[float] = Field(default=68.0, ge=30, le=250)
    complexion: str = Field(default="warm-olive")
    color_season: Optional[str] = None
    style_fit: str = Field(default="all", description="womenswear | menswear | unisex | all")
    fit_preference: str = Field(default="tailored")
    interests: list[str] = Field(default_factory=list)
    hobbies: list[str] = Field(default_factory=list)
    favorite_cuisines: list[str] = Field(default_factory=list)
    dietary_tags: list[str] = Field(default_factory=list)
    budget_tier: Optional[str] = None
    default_occasion: str = Field(default="smart-casual dinner")
    free_text_note: str = Field(default="")
    home_city: str = Field(default="Austin, TX")
    home_latitude: Optional[float] = None
    home_longitude: Optional[float] = None
    use_ai_smart_batching: bool = False


class TravelPlanUpsertRequest(BaseModel):
    city: str = Field(..., min_length=2, max_length=80, examples=["Miami, FL"])
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    travel_start_date: Optional[str] = Field(default=None, description="YYYY-MM-DD for future trips")
    travel_end_date: Optional[str] = Field(default=None, description="YYYY-MM-DD")
    occasion: str = Field(default="smart-casual dinner")
    budget_tier: Optional[str] = None
    trip_notes: str = Field(default="")
    label: Optional[str] = None
    is_home: bool = Field(default=False, description="True to update current home location instead of adding a future trip")
    context_key: Optional[str] = None
    activate: bool = True
    use_ai_smart_batching: bool = Field(
        default=False,
        description="Run AlloyDB Smart Batching AIFunctionApply ai.if() over all 100 items (~21s offline batch vs ~1s HTAP)",
    )


class RecomputeRequest(BaseModel):
    trigger_reason: str = Field(default="manual_refresh")
    use_ai_smart_batching: bool = False
    use_iceberg: bool = True


class TryOnJsonRequest(BaseModel):
    user_id: str
    item_id: str
    context_key: Optional[str] = None
    backdrop: str = Field(default="destination", description="destination | studio")
    image_model: Optional[str] = Field(
        default=None,
        description="gemini-3.1-flash-lite-image (fastest ~3.7s) | gemini-3.1-flash-image (HD ~8s) | gemini-nano-banana-3 (~15s)",
    )
    force_regenerate: bool = False


class ActivityEventRequest(BaseModel):
    user_id: str
    event_type: str = Field(
        ...,
        examples=["purchase_link_click", "booking_link_click", "photo_click", "selection_filter"],
    )
    context_key: Optional[str] = None
    item_id: Optional[str] = None
    retailer_name: Optional[str] = None
    outbound_url: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


@router.get("/profiles", summary="List stored demographic user profiles & travel plans")
def api_list_profiles():
    return lb.list_profiles()


@router.post("/profiles", summary="Create or update a stored demographic profile & precompute Top 100")
async def api_upsert_profile(req: ProfileUpsertRequest):
    try:
        return await lb.upsert_user_profile_and_precompute(req.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/profiles/{user_id}/avatar", summary="Upload/replace user's portrait photo for Virtual Try-On")
async def api_upload_avatar(user_id: str, photo: UploadFile = File(...)):
    raw = await photo.read()
    if not raw or len(raw) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Please upload a valid image under 10 MB.")
    try:
        return lb.save_custom_avatar(user_id, raw)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/profiles/{user_id}/avatar", include_in_schema=False)
def api_get_avatar(user_id: str):
    try:
        data = lb.get_profile_avatar_bytes(user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if not data:
        raise HTTPException(status_code=404, detail="Avatar not found")
    return Response(content=data, media_type="image/jpeg", headers={"Cache-Control": "no-cache"})


@router.get(
    "/profiles/{user_id}/recommendations",
    summary="INSTANT read of precomputed Top-100 recommendations stored in AlloyDB",
)
def api_get_precomputed(
    user_id: str,
    context_key: Optional[str] = Query(default=None, description="'home' or travel context_key"),
    domain: Optional[str] = Query(default=None, description="dress | food | activity"),
    price_tier: Optional[str] = Query(default=None, description="budget | moderate | upscale | luxury"),
    occasion: Optional[str] = Query(default=None),
    color: Optional[str] = Query(default=None),
    selection_tag: Optional[str] = Query(default=None, description="palette-match | weather-fit | iceberg-surging | local-nearby | ai-verified | dietary-safe"),
    style_fit_only: bool = Query(default=False),
    local_only: bool = Query(default=False),
    ai_passed_only: bool = Query(default=False),
    iceberg_surging_only: bool = Query(default=False),
    q: Optional[str] = Query(default=None, description="Instant filter by title, category, city, or color"),
    sort_by: str = Query(default="rank", description="rank | score | ai_rank | price_asc | price_desc | distance | trend"),
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    try:
        return lb.get_precomputed_recommendations(
            user_id=user_id,
            context_key=context_key,
            domain=domain,
            price_tier=price_tier,
            occasion=occasion,
            color=color,
            selection_tag=selection_tag,
            style_fit_only=style_fit_only,
            local_only=local_only,
            ai_passed_only=ai_passed_only,
            iceberg_surging_only=iceberg_surging_only,
            q=q,
            sort_by=sort_by,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/profiles/{user_id}/travel-plans",
    summary="Add a future travel destination (or update current location) & recompute Top 100",
)
async def api_upsert_travel_plan(user_id: str, req: TravelPlanUpsertRequest):
    try:
        return await lb.upsert_travel_plan_and_precompute(user_id=user_id, **req.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/profiles/{user_id}/contexts/{context_key}/activate",
    summary="Switch user's active location/travel context instantaneously",
)
def api_activate_context(user_id: str, context_key: str):
    try:
        return lb.activate_context(user_id, context_key)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/profiles/{user_id}/contexts/{context_key}/recompute",
    summary="Recompute & store fresh Top 100 (fast HTAP or full 100-row Smart Batching ai.if)",
)
def api_recompute(user_id: str, context_key: str, req: RecomputeRequest):
    try:
        return lb.precompute_top_100(
            user_id=user_id,
            context_key=context_key,
            trigger_reason=req.trigger_reason,
            use_ai_smart_batching=req.use_ai_smart_batching,
            use_iceberg=req.use_iceberg,
            top_k=100,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete(
    "/profiles/{user_id}/travel-plans/{context_key}",
    summary="Delete a future travel plan & its stored Top-100 snapshot",
)
def api_delete_travel_plan(user_id: str, context_key: str):
    try:
        return lb.delete_travel_plan(user_id, context_key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post(
    "/try-on",
    summary="Click any photo -> Generate (or serve cached) Vertex AI Virtual Try-On image",
)
async def api_try_on_json(req: TryOnJsonRequest):
    try:
        return await lb.run_virtual_tryon(
            user_id=req.user_id,
            item_id=req.item_id,
            context_key=req.context_key,
            backdrop=req.backdrop,
            image_model=req.image_model,
            force_regenerate=req.force_regenerate,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post(
    "/try-on/upload",
    summary="Virtual Try-On with a freshly uploaded user photo (multipart)",
)
async def api_try_on_upload(
    user_id: str = Form(...),
    item_id: str = Form(...),
    context_key: Optional[str] = Form(default=None),
    backdrop: str = Form(default="destination"),
    image_model: Optional[str] = Form(default=None),
    force_regenerate: bool = Form(default=False),
    save_as_avatar: bool = Form(default=True),
    photo: UploadFile = File(...),
):
    raw = await photo.read()
    if not raw or len(raw) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Please upload a valid image under 10 MB.")
    try:
        if save_as_avatar:
            lb.save_custom_avatar(user_id, raw)
        return await lb.run_virtual_tryon(
            user_id=user_id,
            item_id=item_id,
            context_key=context_key,
            backdrop=backdrop,
            image_model=image_model,
            force_regenerate=force_regenerate,
            custom_photo_bytes=raw,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/try-on/{tryon_id}/image", include_in_schema=False)
def api_get_tryon_image(tryon_id: str):
    res = lb.get_tryon_image_bytes(tryon_id)
    if not res:
        raise HTTPException(status_code=404, detail="Try-on image not found")
    data, mime = res
    return Response(content=data, media_type=mime, headers={"Cache-Control": "public, max-age=86400"})


@router.post("/events", summary="Record photo clicks, outbound purchase/booking link clicks & filters")
def api_record_event(req: ActivityEventRequest):
    return lb.record_activity_event(**req.model_dump())


@router.get(
    "/profiles/{user_id}/activity",
    summary="Full recorded history: Batch Jobs, Try-On Gallery, Purchase Link Clicks & Feedback",
)
def api_get_activity(user_id: str, limit: int = Query(default=30, ge=1, le=100)):
    return lb.get_user_activity_dashboard(user_id=user_id, limit=limit)


@router.get("/item-card/{item_id}.svg", include_in_schema=False)
def api_item_card_svg(item_id: str):
    svg = lb.render_item_svg(item_id)
    return Response(content=svg, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=3600"})
