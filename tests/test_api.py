"""End-to-end integration tests for AuraRec Recommendation API against live AlloyDB Express."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest
from PIL import Image
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.main import app


@pytest.fixture(scope="module")
def client():
    """Share one warm connection pool across the test suite (mirrors Cloud Run / Uvicorn)."""
    with TestClient(app) as c:
        yield c


def _make_sample_jpeg(rgb=(16, 120, 87)) -> bytes:
    """Create a small synthetic emerald-and-gold fashion swatch JPEG for upload testing."""
    img = Image.new("RGB", (256, 256), color=rgb)
    for y in range(100, 156):
        for x in range(0, 256):
            img.putpixel((x, y), (212, 175, 55))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def test_health_and_features(client: TestClient):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    d = r.json()
    assert d["status"] == "healthy"
    assert "PostgreSQL 18" in d["alloydb_express"]["pg_version"]
    assert d["capabilities"]["scann_index"] is True
    assert d["capabilities"]["bm25_index"] is True
    assert d["capabilities"]["postgis"] is True
    assert d["capabilities"]["smart_batching_enabled"] is True
    assert sum(c["cnt"] for c in d["catalog_counts"]) == 90

    sf = client.get("/api/v1/system/features")
    assert sf.status_code == 200
    ext_names = {e["name"] for e in sf.json()["extensions"]}
    assert {
        "vector", "alloydb_scann", "google_ml_integration",
        "google_columnar_engine", "pg_textsearch", "postgis",
    }.issubset(ext_names)


def test_hybrid_search(client: TestClient):
    r = client.post(
        "/api/v1/catalog/search",
        json={
            "query": "emerald linen wrap dress rooftop dinner",
            "domain": "dress",
            "limit": 5,
            "use_ai_rerank": False,
        },
    )
    assert r.status_code == 200
    d = r.json()
    assert d["count"] == 5
    assert d["results"][0]["item_id"] == "drs-001"
    assert d["results"][0]["vector_similarity"] > 0.3
    assert d["results"][0]["bm25_score"] > 1.0
    print(f"\n  [hybrid_search] {d['elapsed_ms']}ms | top1={d['results'][0]['title']}")


def test_recommend_full_ai_combo(client: TestClient):
    payload = {
        "location": {"latitude": 30.2672, "longitude": -97.7431, "city_hint": "Austin, TX", "radius_km": 25},
        "demographics": {"age": 31, "height_cm": 168, "weight_kg": 62, "complexion": "warm olive", "style_fit": "womenswear"},
        "preferences": {
            "interests": ["architecture", "live music", "coffee culture"],
            "hobbies": ["photography", "hiking"],
            "favorite_cuisines": ["Thai", "Indian", "Mediterranean"],
            "dietary_restrictions": ["gluten-free"],
            "occasion": "smart-casual dinner",
            "budget_tier": "any",
            "free_text_notes": "Want breathable jewel-tone outfits for a gallery walk to rooftop dinner. Love spicy Thai but strictly avoid peanuts.",
        },
        "options": {
            "top_k_per_domain": 3,
            "domains": ["dress", "food", "activity"],
            "use_ai_functions": True,
            "use_smart_batching": True,
            "use_iceberg_trends": True,
            "include_sql_trace": True,
            "include_explain": True,
            "user_id": "pytest-maya",
        },
    }
    r = client.post("/api/v1/recommend", json=payload)
    assert r.status_code == 200
    d = r.json()
    assert len(d["recommendations"]["dress"]) == 3
    assert len(d["recommendations"]["food"]) == 3
    assert len(d["recommendations"]["activity"]) == 3
    assert d["curated_day_plan"]
    for fn in ("ai.extract()", "ai.classify()", "ai.if()", "ai.rank()", "ai.generate()"):
        assert fn in d["alloydb_features_used"], f"Missing {fn}"
    assert all(it["distance_km"] is not None and it["distance_km"] <= 25 for it in d["recommendations"]["food"])
    assert "AIFunctionApply" in d["explain_plans"].get("smart_batching_ai_if_dress", "")
    print(
        f"\n  [recommend_full_ai_combo] {d['total_elapsed_ms']}ms | "
        f"style={d['persona']['classified_style_archetype']} | "
        f"dress#1={d['recommendations']['dress'][0]['title']} | "
        f"food#1={d['recommendations']['food'][0]['title']} ({d['recommendations']['food'][0]['distance_km']} km)"
    )


def test_recommend_multipart_photo_upload(client: TestClient):
    payload = {
        "location": {"latitude": 47.6062, "longitude": -122.3321, "city_hint": "Seattle, WA", "radius_km": 25},
        "demographics": {"age": 29, "height_cm": 182, "weight_kg": 79, "complexion": "cool fair", "style_fit": "menswear"},
        "preferences": {
            "interests": ["coffee culture", "tech"],
            "hobbies": ["hiking", "photography"],
            "favorite_cuisines": ["Japanese", "Seafood"],
            "dietary_restrictions": [],
            "occasion": "outdoor hike",
            "budget_tier": "upscale",
        },
        "options": {
            "top_k_per_domain": 2,
            "domains": ["dress", "food"],
            "use_ai_functions": False,
            "include_sql_trace": True,
        },
    }
    r = client.post(
        "/api/v1/recommend/upload",
        files={"photo": ("swatch.jpg", _make_sample_jpeg(), "image/jpeg")},
        data={"payload": json.dumps(payload)},
    )
    assert r.status_code == 200
    d = r.json()
    assert d["photo_analysis"]["source"] == "gemini_vision"
    assert len(d["recommendations"]["dress"]) == 2
    assert len(d["recommendations"]["food"]) == 2
    print(
        f"\n  [recommend_photo_upload] {d['total_elapsed_ms']}ms | "
        f"vision={d['photo_analysis']['color_season']} {d['photo_analysis']['recommended_colors'][:3]} | "
        f"features={d['alloydb_features_used']}"
    )


def test_ui_feedback_enrich_and_trends(client: TestClient):
    ui = client.get("/")
    assert ui.status_code == 200
    assert "AuraRec" in ui.text

    tr = client.get("/api/v1/analytics/trends", params={"city": "Austin, TX", "season": "winter"})
    assert tr.status_code == 200
    assert tr.json()["iceberg_status"] in ("direct_iceberg_gcs", "not_attached_pending_gcs")

    en = client.post("/api/v1/catalog/enrich", json={"limit": 2, "dry_run": True})
    assert en.status_code == 200
    assert len(en.json()["items"]) == 2
    assert en.json()["items"][0]["ai_classified_archetype"]
    print(f"\n  [catalog_enrich] {en.json()['elapsed_ms']}ms | #1={en.json()['items'][0]['ai_classified_archetype']} | '{en.json()['items'][0]['ai_tagline']}'")

    fb = client.post(
        "/api/v1/feedback",
        json={
            "user_id": "pytest-maya",
            "item_id": "drs-001",
            "event_type": "like",
            "rating": 5,
            "comment": "Stunning emerald drape and ultra comfortable all evening!",
        },
    )
    assert fb.status_code == 200
    assert fb.json()["feedback"]["ai_sentiment"] is not None
    print(f"  [feedback_sentiment] {fb.json()['ai_sentiment_ms']}ms | sentiment={fb.json()['feedback']['ai_sentiment']}")
