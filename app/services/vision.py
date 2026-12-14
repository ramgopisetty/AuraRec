"""Multimodal photo style & seasonal color analysis via Vertex AI Gemini Vision.

Responsible AI design:
- Analyzes uploaded images strictly through a professional fashion stylist &
  12-season color-harmony lens (undertone warmth, contrast, garment palette,
  style vibe, and silhouette balance).
- Photos are processed ephemerally in memory by default (no biometric storage);
  optional GCS upload is opt-in and paired with a 1-day lifecycle auto-delete.
"""
from __future__ import annotations

import asyncio
import base64
import io
import json
import logging
import uuid
from typing import Optional

from PIL import Image

from app.config import get_settings
from app.models import DemographicsInput, PhotoStyleAnalysis

logger = logging.getLogger(__name__)

# Curated seasonal color palettes for deterministic fallback & demographic-only requests
COLOR_SEASON_MAP = {
    "warm": {
        "color_season": "Warm Autumn",
        "undertone": "warm",
        "contrast_level": "medium",
        "recommended_colors": ["terracotta", "olive", "camel", "emerald", "warm ivory", "mustard", "espresso"],
        "colors_to_avoid": ["icy blue", "stark neon pink", "cool silver-grey"],
    },
    "olive": {
        "color_season": "Deep Autumn",
        "undertone": "warm-olive",
        "contrast_level": "medium-high",
        "recommended_colors": ["emerald", "burgundy", "warm gold", "cream", "rust", "forest green", "chocolate"],
        "colors_to_avoid": ["washed-out beige", "pastel lilac", "acid yellow"],
    },
    "deep": {
        "color_season": "Deep Winter",
        "undertone": "neutral-cool",
        "contrast_level": "high",
        "recommended_colors": ["cobalt", "emerald", "crisp white", "crimson", "plum", "saffron", "charcoal"],
        "colors_to_avoid": ["dusty taupe", "muddy khaki", "muted grey-beige"],
    },
    "golden": {
        "color_season": "Warm Spring",
        "undertone": "warm-golden",
        "contrast_level": "medium",
        "recommended_colors": ["coral", "teal", "warm sand", "turquoise", "ivory", "terracotta", "amber"],
        "colors_to_avoid": ["stark black", "icy grey", "faded mauve"],
    },
    "cool": {
        "color_season": "Cool Summer",
        "undertone": "cool",
        "contrast_level": "low-medium",
        "recommended_colors": ["slate blue", "sage", "dusty rose", "navy", "soft white", "lavender", "pewter"],
        "colors_to_avoid": ["bright orange", "mustard yellow", "rust"],
    },
    "fair": {
        "color_season": "Bright Winter",
        "undertone": "cool-neutral",
        "contrast_level": "high",
        "recommended_colors": ["navy", "emerald", "ruby", "crisp white", "sapphire", "charcoal", "blush"],
        "colors_to_avoid": ["sallow ochre", "muted tan"],
    },
    "medium": {
        "color_season": "Soft Autumn",
        "undertone": "neutral-warm",
        "contrast_level": "medium",
        "recommended_colors": ["sage", "terracotta", "navy", "ivory", "warm teal", "camel", "burgundy"],
        "colors_to_avoid": ["harsh fluorescent neon"],
    },
    "tan": {
        "color_season": "Warm Autumn",
        "undertone": "warm-bronze",
        "contrast_level": "medium-high",
        "recommended_colors": ["olive", "crisp ivory", "cobalt", "rust", "warm gold", "espresso", "emerald"],
        "colors_to_avoid": ["pale chalky yellow", "dull putty"],
    },
    "neutral": {
        "color_season": "Balanced Neutral",
        "undertone": "neutral",
        "contrast_level": "medium",
        "recommended_colors": ["navy", "sage", "ivory", "burgundy", "camel", "charcoal", "emerald"],
        "colors_to_avoid": ["overly harsh neons"],
    },
}


def compute_age_band(age: Optional[int]) -> str:
    if age is None:
        return "25-34"
    if age < 25:
        return "18-24"
    if age < 35:
        return "25-34"
    if age < 45:
        return "35-44"
    if age < 55:
        return "45-54"
    return "55+"


def compute_fit_profile(demo: DemographicsInput) -> tuple[str, str]:
    """Translate optional height/weight/preference into constructive proportion & silhouette guidance."""
    parts: list[str] = []
    tips: list[str] = []

    if demo.height_cm is not None:
        if demo.height_cm < 163:
            parts.append("petite")
            tips.append("high-waisted cuts, cropped jackets, and monochrome vertical lines to elongate proportion")
        elif demo.height_cm >= 180:
            parts.append("tall")
            tips.append("full-length coats, wide-leg or long-inseam tailoring, and bold tonal blocking")
        else:
            parts.append("regular-height")
            tips.append("balanced mid-to-high rise silhouettes and versatile layering proportions")

    if demo.fit_preference:
        parts.append(demo.fit_preference)
        tips.append(f"prioritize {demo.fit_preference} cuts with clean shoulder and drape lines")
    elif demo.height_cm and demo.weight_kg:
        bmi = demo.weight_kg / ((demo.height_cm / 100.0) ** 2)
        if bmi < 20.0:
            parts.append("textured-structured")
            tips.append("layered textures, structured knitwear, and crisp tailoring for visual dimension")
        elif bmi <= 27.0:
            parts.append("tailored-balanced")
            tips.append("clean tailored or relaxed-drape garments with subtle waist definition")
        else:
            parts.append("fluid-structured")
            tips.append("breathable fluid-drape fabrics, structured open layers, V/scoop necklines, and comfortable stretch tailoring")
    else:
        parts.append("versatile-tailored")
        tips.append("clean, adaptable cuts with breathable fabric drape")

    if demo.style_fit and demo.style_fit != "all":
        parts.append(demo.style_fit)

    return "-".join(parts), "; ".join(tips).capitalize() + "."


def infer_style_from_demographics(demo: DemographicsInput, note: str = "") -> PhotoStyleAnalysis:
    comp = (demo.complexion or "neutral").lower()
    palette = COLOR_SEASON_MAP["neutral"]
    for key in ("olive", "golden", "deep", "tan", "warm", "cool", "fair", "medium"):
        if key in comp:
            palette = COLOR_SEASON_MAP[key]
            break

    _, silhouette_tip = compute_fit_profile(demo)
    return PhotoStyleAnalysis(
        source="demographics_inferred",
        model_used=None,
        color_season=palette["color_season"],
        undertone=palette["undertone"],
        contrast_level=palette["contrast_level"],
        recommended_colors=palette["recommended_colors"],
        colors_to_avoid=palette["colors_to_avoid"],
        detected_style_vibe="Modern Versatile Smart Casual",
        silhouette_guidance=silhouette_tip,
        visual_search_keywords=palette["recommended_colors"][:4] + ["tailored", "breathable"],
        confidence_note=note or "Inferred from demographic complexion and proportion inputs (no photo supplied).",
    )


def _prepare_image(image_bytes: bytes, max_dim: int = 1024) -> tuple[bytes, str]:
    """Validate & safely downscale image to JPEG for fast, low-cost Gemini Vision inference."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        img = img.convert("RGB")
        img.thumbnail((max_dim, max_dim))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return buf.getvalue(), "image/jpeg"


def _maybe_upload_to_gcs(image_bytes: bytes, mime_type: str) -> Optional[str]:
    settings = get_settings()
    if not settings.store_uploaded_photos:
        return None
    try:
        from google.cloud import storage

        client = storage.Client(project=settings.gcp_project_id)
        bucket = client.bucket(settings.gcs_bucket)
        blob_name = f"uploads/ephemeral-{uuid.uuid4().hex[:12]}.jpg"
        blob = bucket.blob(blob_name)
        blob.upload_from_string(image_bytes, content_type=mime_type)
        return f"gs://{settings.gcs_bucket}/{blob_name}"
    except Exception as exc:
        logger.warning("Optional GCS photo upload skipped: %s", exc)
        return None


async def analyze_photo_style(
    image_bytes: Optional[bytes],
    mime_type: Optional[str],
    demo: DemographicsInput,
    occasion: str = "smart-casual",
) -> PhotoStyleAnalysis:
    """Extract non-sensitive fashion color-season and style keywords using Vertex AI Gemini Vision."""
    if not image_bytes:
        return infer_style_from_demographics(demo)

    try:
        clean_bytes, clean_mime = _prepare_image(image_bytes)
    except Exception as exc:
        logger.warning("Could not decode uploaded image: %s", exc)
        return infer_style_from_demographics(demo, note=f"Image could not be decoded ({exc}); fell back to demographics.")

    gcs_uri = _maybe_upload_to_gcs(clean_bytes, clean_mime)
    _, silhouette_base = compute_fit_profile(demo)
    settings = get_settings()

    prompt = (
        "You are a professional personal fashion stylist and 12-season color analyst. "
        "Analyze the uploaded image strictly for wardrobe color harmony, aesthetic mood, and clothing styling cues. "
        "Do NOT make personal judgments about identity, attractiveness, or health. "
        f"Optional context — occasion: '{occasion}', stated complexion hint: '{demo.complexion or 'unspecified'}', "
        f"style fit: '{demo.style_fit or 'all'}', fit preference: '{demo.fit_preference or 'flexible'}'.\n\n"
        "If the image shows a person, determine their lighting-aware seasonal color palette, undertone, contrast level, "
        "and current clothing vibe. If the image shows an outfit, garment, moodboard, or scene, extract complementary "
        "styling colors, vibe, and pairing keywords.\n\n"
        "Return ONLY valid JSON with these exact keys:\n"
        "{\n"
        '  "color_season": "one of the 12 color seasons e.g. Deep Autumn, Warm Spring, Cool Summer, Bright Winter",\n'
        '  "undertone": "warm | cool | neutral | warm-olive | cool-olive | warm-golden",\n'
        '  "contrast_level": "low | low-medium | medium | medium-high | high",\n'
        '  "recommended_colors": ["5 to 7 specific garment color names"],\n'
        '  "colors_to_avoid": ["2 to 3 clashing colors"],\n'
        '  "detected_style_vibe": "short 2-5 word aesthetic label",\n'
        '  "silhouette_guidance": "1 concise, constructive sentence on cuts, fabrics, and layering",\n'
        '  "visual_search_keywords": ["5 to 8 fashion/fabric/color search keywords for vector retrieval"],\n'
        '  "confidence_note": "short note mentioning lighting or visual cues analyzed"\n'
        "}"
    )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(
            vertexai=True,
            project=settings.gcp_project_id,
            location=settings.vertex_ai_location,
            http_options=types.HttpOptions(timeout=25000),
        )
        cfg_kwargs: dict = {
            "response_mime_type": "application/json",
            "max_output_tokens": 1536,
        }
        # Gemini 4 (hydrogen/neon/argon/carbon) uses thinking_level=LOW for fastest accurate JSON
        if settings.gemini_vision_model.startswith("gemini-4"):
            cfg_kwargs["thinking_config"] = types.ThinkingConfig(thinking_level="LOW")
        else:
            cfg_kwargs["temperature"] = 0.2
        response = await asyncio.to_thread(
            client.models.generate_content,
            model=settings.gemini_vision_model,
            contents=[
                types.Part.from_bytes(data=clean_bytes, mime_type=clean_mime),
                prompt,
            ],
            config=types.GenerateContentConfig(**cfg_kwargs),
        )
        raw = (response.text or "").strip()
        parsed = json.loads(raw)
        return PhotoStyleAnalysis(
            source="gemini_vision",
            model_used=settings.gemini_vision_model,
            color_season=str(parsed.get("color_season", "Warm Autumn")),
            undertone=str(parsed.get("undertone", "neutral-warm")),
            contrast_level=str(parsed.get("contrast_level", "medium")),
            recommended_colors=[str(c) for c in parsed.get("recommended_colors", [])][:7] or ["emerald", "ivory", "navy"],
            colors_to_avoid=[str(c) for c in parsed.get("colors_to_avoid", [])][:4],
            detected_style_vibe=str(parsed.get("detected_style_vibe", "Smart Casual")),
            silhouette_guidance=str(parsed.get("silhouette_guidance") or silhouette_base),
            visual_search_keywords=[str(k) for k in parsed.get("visual_search_keywords", [])][:8],
            confidence_note=str(parsed.get("confidence_note", "Analyzed via Vertex AI Gemini Vision (ephemeral, not stored).")),
            stored_gcs_uri=gcs_uri,
        )
    except Exception as exc:
        logger.warning("Gemini Vision call failed, using demographic color-harmony fallback: %s", exc)
        fallback = infer_style_from_demographics(
            demo,
            note=f"Photo uploaded ({len(clean_bytes)//1024} KB), Gemini Vision unavailable ({type(exc).__name__}); used color-theory inference.",
        )
        fallback.stored_gcs_uri = gcs_uri
        return fallback


def decode_base64_photo(data: Optional[str]) -> Optional[bytes]:
    if not data:
        return None
    if "," in data and data.strip().startswith("data:"):
        data = data.split(",", 1)[1]
    return base64.b64decode(data)
