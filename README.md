# AuraRec AI — 3-Page Serverless Multimodal Recommendation Platform on AlloyDB Express

> **AlloyDB Express Hackathon (Dec 7–14, 2026)** · **Target Category:** **#4 Best Combo** *(AI Search + AI Functions + Direct Iceberg Access)* + **#5 Best Friction Log** · **Live Rev:** `aurarec-api-00006-jb4` (`us-west1`)

**AuraRec AI** is a **100% serverless, multimodal lifestyle Recommendation API and 3-page web application** powered by **AlloyDB Express (PostgreSQL 18.4)**, **Direct Apache Iceberg Access on GCS**, **Google Cloud Run**, **`gemini-4-neon`**, and **`gemini-3.1-flash-lite-image`**.

> **Submission Deliverables Ready to View:**  
> 🎥 **Narrated Live Demo Video (MP4):** [AuraRec_Demo_Video.mp4](docs/AuraRec_Demo_Video.mp4) (`04:36`, `11.31 MB`, `1280×720 @ 24fps`, H.264 High + AAC, 14-chapter 3-page walkthrough)  
> 📊 **Pitch Deck (Editable PowerPoint / Google Slides):** [AuraRec_Pitch_Deck.pptx](docs/AuraRec_Pitch_Deck.pptx) (12 slides + speaker notes, `7.22 MB`)  
> 🖥️ **Pitch Deck (Interactive HTML w/ Embedded Video):** [AuraRec_Pitch_Deck.html](docs/AuraRec_Pitch_Deck.html) (13 slides, arrow-key nav, Print/PDF)  
> 🎤 **Presenter & Voice-Over Kit (15-Slide 5-Act Deck + 5 Silent Short Videos + Plain-English Script):** [docs/presentation-kit/](docs/presentation-kit/README.md)  
> 🗂️ **Per-Category Standalone Submission Kits (AI Search · AI Functions · Apache Iceberg · Best Combo):** [docs/category-submissions/](docs/category-submissions/README.md)  
> 📝 **Category 5 Friction Log (18 Verified Findings):** [FRICTION_LOG.md](FRICTION_LOG.md) (`1 Critical · 6 High · 7 Medium · 4 Low`)

It pairs **offline Smart-Batch Top-100 precomputation** (`AIFunctionApply`, **25× lower** planner cost → **38.7 ms** online DB reads, **~600× faster** than request-time AI) with **on-click Virtual Try-On** (`3.71 s` raw / `255 ms` cached), **online purchase & booking links**, **location & future-travel auto-recompute** (`913 ms` warm HTAP), **full audit recording**, and a **real-time SQL & `EXPLAIN` Developer Studio** — zero `gemini-2.5` anywhere in code, environment, or database.

![From 5 Fragmented Services to 1 Serverless AlloyDB Express Engine](docs/images/before-after-consolidation.jpg)

---

## 3-Page Product Experience (One Backend, Three Audiences)

All three cross-linked web apps are served directly from Cloud Run `aurarec-api-00006-jb4` (`0` console errors across all 3 pages verified via Playwright):

| Route | Theme & Audience | Key Capabilities |
| :--- | :--- | :--- |
| **`/for-you`** *(alias `/persona`)* | **Warm-Ivory Minimalist Consumer Persona App** | Zero database/SQL jargon. **Review Picks** one-by-one card (`← Skip`, `S Save`, `→ Love`, `Space Try On`, `Undo`) with in-place **`Item Photo \| ✨ On Me`** toggle, collapsed `More details & stores ▾`, primary `Shop Online ↗` / `Reserve ↗`, **Today's Plan** 3-card evening trio (`What to Wear` + `Where to Eat` + `What to Do`), **Browse All** clean photo wall, **Saved** trip/packing bag with estimated wardrobe budget, and 3-field **`Going somewhere?`** trip sheet. |
| **`/lookbook`** | **Dark Power-User Instant Top-100 Lookbook & Try-On** | 4 stored demographic profiles (led by `Aarav Sharma` — plus `Priya Nair`, `Liam Chen`, etc., + create/edit & avatar upload), **1,000 stored Top-100 recommendations** (`29–38.7 ms` DB), Home + Future Travel pills (13 destination presets + custom lat/lon + GPS, Fast HTAP or 100-row Smart-Batch AI), **`AIFunctionApply` 100-row EXPLAIN toggle**, Photo Grid + **Ranked List (`#1–#100`)**, **Before/After Virtual Try-On Modal** with Destination/Studio backdrop + **live 3-model picker** + quick-switch dressing room + 4 retailer links, **Try-On Gallery**, and **Recorded Activity & Batch Jobs** audit log (`18–22 ms` DB). |
| **`/`** | **Real-Time 4-Tab Developer SQL & AI Studio** | Live request-time **Recommend Studio** (multipart photo upload + full 16-feature Best Combo in `23.14 s` warm), **Hybrid AI Search** (`ScaNN` + `BM25` RRF + `PostGIS` + `ai.rank()`), **Smart Batching Lab** (ON vs OFF side-by-side `EXPLAIN` + `ai.classify`/`extract`/`summarize` enrichment), **Direct Iceberg HTAP & System Introspection** (50K GCS rows + extensions/flags), plus collapsible **Live SQL & `EXPLAIN` Inspector**. |

### Live Screenshots — Consumer `/for-you` Persona Review (Aarav Sharma · San Francisco)
| One-by-One Minimalist Review (`Item Photo`) | Instant In-Place `✨ On Me` Virtual Try-On | `Today's Plan` Evening Trio |
| :---: | :---: | :---: |
| ![For You Review Item — Aarav](docs/screenshots/aarav_fy_01_review_item.png) | ![For You On Me Toggle — Aarav](docs/screenshots/aarav_fy_02_on_me.png) | ![For You Todays Plan — Aarav](docs/screenshots/aarav_fy_03_todays_plan.png) |

### Live Screenshots — Instant Top-100 `/lookbook`, Virtual Try-On & Future Travel (Aarav Sharma)
| Precomputed Top-100 Cards & Retailer Links (`29 ms` DB) | Before/After Try-On (`3.1-flash-lite-image` · 3-Model Picker) |
| :---: | :---: |
| ![Lookbook Cards & Links — Aarav](docs/screenshots/aarav_lb_02_cards_links.png) | ![Lookbook Virtual Try-On — Aarav](docs/screenshots/aarav_lb_04_tryon_cognac.png) |

| Austin Summit Trip Switch (`66°F` · 890 Cohort Events) | Ranked List `#1–#100` (`45 ms` DB) | Recorded Activity & Batch Audit (`20 ms` DB) |
| :---: | :---: | :---: |
| ![Austin Future Travel — Aarav](docs/screenshots/aarav_lb_07_austin_trip.png) | ![Ranked 100 Table — Aarav](docs/screenshots/aarav_lb_03_ranked_100.png) | ![Recorded Audit Log — Aarav](docs/screenshots/aarav_lb_09_audit.png) |

### Live Screenshots — Real-Time Developer Studio (`/`)
| Multimodal Studio: Photo + Persona + Day Plan | Food Cards: PostGIS + `ai.if()` + Iceberg Lift |
| :---: | :---: |
| ![Recommend Studio Persona](docs/screenshots/03_recommend_persona_and_dress.png) | ![Food Cards PostGIS Iceberg](docs/screenshots/05_recommend_food_postgis.png) |

| Smart Batching Lab (`AIFunctionApply` ON vs OFF) | Direct Apache Iceberg Access (50K GCS Rows) |
| :---: | :---: |
| ![Smart Batching EXPLAIN](docs/screenshots/08_smart_batching_explain.png) | ![Direct Iceberg HTAP](docs/screenshots/10_iceberg_htap_trends.png) |

---

## Why AlloyDB Express? (Hackathon Feature Matrix)

Instead of stitching together 5 separate systems (vector DB + full-text engine + geo DB + lakehouse ETL + LLM middleware), AuraRec runs the entire recommendation & precompute stack inside **one auto-pausing PostgreSQL 18.4 database** provisioned in **6 seconds** (3s cluster + 3s instance):

| Hackathon Track | AlloyDB Express Feature Used | Why It Mattered for AuraRec |
| :--- | :--- | :--- |
| **1. AI Search** | `alloydb_scann` (`USING scann (embedding cosine)` + `scann.enable_inline_filtering=on`) | Sub-millisecond semantic retrieval over **120** 768-dim Matryoshka L2-normalized `gemini-embedding-2` vectors |
| **1. AI Search** | **`ai.image_embedding('gemini-embedding-2')`** + **`ai.text_embedding('gemini-embedding-2')`** | Projects **both** uploaded photos and catalog descriptions into the **exact same multimodal vector space** inside SQL |
| **1. AI Search** | `pg_textsearch` **native BM25** (`USING bm25`, `<@>`, `to_bm25query`) + **RRF** | Catches exact color, fabric, cuisine, and allergen terms (`emerald`, `linen`, `peanut-free`) fused via 3-way Reciprocal Rank Fusion |
| **1. AI Search (Bonus)** | **PostGIS 3.6.4** (`GEOGRAPHY(POINT, 4326)` + GiST `ST_DWithin` / `ST_Distance`) | Exact WGS84 geospatial radius filtering and km distance badges across 6 US hub cities + 13 global future-travel presets |
| **2. AI Functions** | `ai.extract()` & `ai.classify()` *(PG 18 preview)* | Parses unstructured free-text notes into structured JSON (`avoid_allergens`, `preferred_colors`, `cuisines`) and strict style/cuisine archetypes in SQL |
| **2. AI Functions** | `ai.if()` + **⚡ Smart Batching** (`enable_ai_function_acceleration=on`) | Semantic climate/occasion & allergen safety gate. Planner emits **`Custom Scan (AIFunctionApply)`** — **9× lower** cost at 36 rows, **12.5×** at 50 rows, and **25× lower** at 100 rows (`500K` vs `12.5M`) powering offline Top-100 precompute (`gemini-4-neon`) |
| **2. AI Functions** | `ai.rank()` & `ai.generate()` | Context-aware 1–10 holistic reranking + per-item rationales and cohesive 3-sentence Day Plans (`gemini-4-neon`) in SQL |
| **2. AI Functions** | `ai.analyze_sentiment()` & `ai.summarize()` | Auto-scores live feedback on `POST /api/v1/feedback` (`771 ms`) and creates 12-word catalog taglines via `/api/v1/catalog/enrich` |
| **3. Direct Iceberg Access** | **`USING iceberg WITH (uri = 'gs://...')`** + **Columnar Engine** (400 MB) | Zero-ETL HTAP join of **50,000 interaction events** + **1,560 regional trend rows** (Apache Iceberg v2 Parquet in GCS) with live `catalog_items` & `user_feedback` in **`583.7 ms`** (`301.5 ms` filtered agg) |
| **5. Friction Log** | [FRICTION_LOG.md](FRICTION_LOG.md) | **18 real, verified engineering findings** (P0 Iceberg `force_foreground` hang, deprecated `gemini-4-argon` in `model_info_view` omitting GA `neon`/`hydrogen`, flat O(1) `AIFunctionApply` overhead, Gemini 4 thinking quirks, per-cluster SA IAM, sync `pg8000` async stall) |
| **Serverless** | **AlloyDB Express** (auto-pause to \$0) + **Cloud Run** (`min-instances=0`) | True scale-to-zero API + DB, pooled `google-cloud-alloydb-connector` mTLS (`1.2 ms` warm) + Secret Manager |

---

## Tiered AI Model & Pricing Stack (Verified Live on `global`, Dec 14, 2026)

Every `gemini-2.5` model has been removed. AuraRec matches each workload to the best cost/latency/accuracy tier (non-global regional Vertex AI endpoints add ~10% uplift, so we pin `VERTEX_AI_LOCATION=global`):

| Role | Model ID | Global Price (in / out per 1M) | Live Measured Latency | Why Chosen |
| :--- | :--- | ---: | ---: | :--- |
| **Vision (12-Season Color) & Rich SQL** *(active)* | **`gemini-4-neon`** *(GA)* | **\$3.00 / \$15.00** | Vision `3.82 s` / SQL `ai.if` `3.52 s`, `ai.generate` `5.03 s` | **25% cheaper** than deprecated `gemini-4-argon` (\$4/\$20, routes to Carbon); accurate `Deep Autumn` palette extraction (`thinking_level="LOW"`) |
| **Interactive High-Fanout Scalar SQL** *(active)* | **`gemini-3.5-flash-lite`** *(AlloyDB default)* | Low-cost | SQL `ai.if` **`797 ms`** | 4.4× faster for interactive top-K `ai.if`/`ai.rank`/`ai.analyze_sentiment` on `/` |
| **Lower-Cost Gemini 4 Alt** *(verified)* | `gemini-4-hydrogen` *(GA, free tier)* | **\$1.50 / \$7.50** | Vision `4.92 s` / SQL `ai.if` `4.02 s` | Drop-in env swap (`GEMINI_VISION_MODEL` / `ALLOYDB_LLM_MODEL`) for 50% further savings |
| **Deprecated Reference** *(not used)* | ~~`gemini-4-argon`~~ | \$4.00 / \$20.00 | SQL `ai.if` `2.05 s` | Deprecated (routes to Carbon); only Gemini 4 listed in `model_info_view` (see **F16**) |
| **Virtual Try-On Default** *(active)* | **`gemini-3.1-flash-lite-image`** | Image tier | **`3.71 s` raw** · `5.27 s` e2e · **`255 ms` cache** | **3.1× faster** than removed `gemini-2.5-flash-image` (`11.4 s`); 6/6 cached renders upgraded |
| **Virtual Try-On Modal Picker** *(optional)* | `gemini-3.1-flash-image` / `gemini-nano-banana-3` | Image tier | `8.10 s` / `15.34 s` | Live quality selector in `/lookbook` modal (NB3 omits unsupported `temperature` per **F17**) |
| **Multimodal Embeddings** *(active)* | **`gemini-embedding-2`** | Embedding tier | **`207 ms`** warm | Unified 768-dim MRL L2-normalized vectors for both text and raw uploaded photos inside SQL |

---

## Architecture

![AuraRec AI — Serverless Architecture on AlloyDB Express](docs/images/architecture-diagram.jpg)

### 3-Way Multimodal Pipeline & Batch-to-Instant Precompute Pattern

![3-Way Multimodal Recommendation and HTAP Pipeline](docs/images/recommendation-pipeline.jpg)

```text
Offline / On-Travel-Change (Batch)                     Online Consumer Serving (/for-you & /lookbook)
──────────────────────────────────                     ──────────────────────────────────────────────
Stored profile + home/future-travel plan               GET /api/v1/lookbook/profiles/{id}/recommendations
  → Live / 14-day / seasonal climate (Open-Meteo)        → Indexed read from user_precomputed_recommendations
  → 120-item ScaNN + BM25 RRF + PostGIS + 50K Iceberg    → 38.7 ms DB (36 ms Miami trip switch · 22 ms audit)
  → 100-row Smart Batch ai.if() (AIFunctionApply)        → Click photo → Virtual Try-On (255 ms cache / 3.71s live)
    cost: 500,045 vs ~12.5M row-by-row (25× lower!)      → Every click, try-on & outbound shop link recorded!
  → Atomic Top-100 snapshot + EXPLAIN audit logged
```

### Direct Apache Iceberg Access (Zero-ETL HTAP)

![Direct Apache Iceberg Access — Zero-ETL HTAP in AlloyDB Express](docs/images/iceberg-htap-diagram.jpg)

### Responsible AI & Privacy-First Design
- **Non-sensitive styling translation:** Optional `complexion` maps strictly to professional 12-season color-harmony undertones (`Deep Autumn`, `Warm Autumn`, etc.); `height_cm` / `weight_kg` map strictly to constructive garment proportion tips; `age` maps to cohort `age_band`.
- **Ephemeral uploads by default:** Real-time `/` studio photos are processed in memory and not persisted (`STORE_UPLOADED_PHOTOS=false`; optional `uploads/` prefix has a **1-day GCS auto-delete TTL**). On `/lookbook` & `/for-you`, users explicitly opt in to save portrait avatars and Virtual Try-On renders (stored in AlloyDB + GCS `tryon/`).
- **No silent fake data:** Direct Iceberg tables are auto-detected via `pg_class` + `pg_am (amname = 'iceberg')`. Every response explicitly states `iceberg_status: "direct_iceberg_gcs"` vs `"not_attached_pending_gcs"`.

---

## Live Provisioned Environment (`pso-query-benchmark`)

| Resource | Value |
| :--- | :--- |
| **GCP Project** | `pso-query-benchmark` (`815285974600`) |
| **Region / Zone** | `us-west1` / `us-west1-a` *(co-located Cloud Run + AlloyDB Express + GCS Iceberg)* |
| **Cloud Run Service** | **`aurarec-api`** · rev **`aurarec-api-00006-jb4`** (`min-instances=0`, `max-instances=10`, 1 vCPU / 1 GiB, timeout 120s, Secret Manager + pooled `google-cloud-alloydb-connector` mTLS, `1.2 ms` connect)<br/>URL: `https://aurarec-api-815285974600.us-west1.run.app` *(IAM-authenticated per org policy)* |
| **Cloud Run Service Account** | `aurarec-run-sa@pso-query-benchmark.iam.gserviceaccount.com` |
| **AlloyDB Express Cluster** | `aurarec-express-v2` (`POSTGRES_18`, PG 18.4, provisioned in **3s**; per-cluster SA: `c-391553837035-9539a974@gcp-sa-alloydb.iam.gserviceaccount.com`) |
| **Primary Instance** | `aurarec-primary` (`1 vCPU`, Public DNS + PSC, `sslMode=ENCRYPTED_ONLY`, 8 extensions, 9 flags, 400 MB Columnar Engine, provisioned in **3s**) |
| **Public DNS** | `c67f11c9-afaa-4b80-a226-94760c8ee739.a.us-west1.alloydb.s.cloud.goog` |
| **Database `aurarec`** | **9 operational PG tables** + **2 live `USING iceberg` tables**: `catalog_items` (**120 embedded**, 86 editorial JPEGs + 4 purchase links each), `user_profiles` (4 + studio portraits), `user_travel_plans` (10 contexts), `user_precomputed_recommendations` (**1,000 rows** = 10 × Top 100), `recommendation_batch_jobs` (w/ stored 100-row `AIFunctionApply` EXPLAIN), `virtual_tryon_history` (**6 cached** `gemini-3.1-flash-lite-image` renders), `user_activity_events`, `user_feedback`, `recommendation_logs` |
| **GCS Bucket** | **`gs://pso-query-benchmark-aurarec-usw1`** (`US-WEST1`, `STANDARD`, UBLA, PAP, 7d soft delete, CSEK restricted, 1d `uploads/` TTL)<br/>• `iceberg/user_interaction_history` (**50,000 rows**, 1.0 MB Snappy Parquet — **LIVE**)<br/>• `iceberg/regional_style_cuisine_trends` (**1,560 rows**, 39 KB Parquet — **LIVE**)<br/>• `tryon/` (persisted Virtual Try-On JPEGs) |
| **Secret Manager** | `aurarec-db-password:latest` |

---

## Repository Structure

```text
├── app/
│   ├── main.py                        # FastAPI entry point, OpenAPI docs, serves /for-you (/persona), /lookbook, /
│   ├── config.py                      # Pydantic Settings (gemini-4-neon, gemini-3.1-flash-lite-image, gemini-embedding-2)
│   ├── db.py                          # Pooled AlloyDB Connector mTLS (pg8000 LifoQueue) + Public DNS TLS + wake retries
│   ├── models.py                      # Pydantic v2 schemas (multimodal request, lookbook, try-on, SQL trace)
│   ├── services/
│   │   ├── vision.py                  # Vertex AI gemini-4-neon (thinking_level=LOW) 12-season color & style analyzer
│   │   ├── weather.py                 # Open-Meteo live + 14-day forecast + seasonal climate projection
│   │   ├── recommender.py             # Real-time 16-feature SQL pipeline (RRF, PostGIS, Iceberg HTAP, AI Fns, Smart Batch)
│   │   ├── lookbook.py                # Stored demographics, Top-100 precompute (HTAP & 100-row Smart Batch), travel plans, audit
│   │   ├── tryon.py                   # Vertex AI Virtual Try-On (3.1-flash-lite-image + 3-model picker, GCS + DB + LRU cache)
│   │   └── shopping.py                # Brand inference & 4 curated online purchase/booking retailer links per item
│   ├── routers/
│   │   ├── lookbook.py                # 11 OpenAPI routes + 3 media routes (/api/v1/lookbook/*)
│   │   ├── recommendations.py         # /api/v1/recommend, /recommend/upload, /analyze-photo, /recommend/history
│   │   ├── catalog.py                 # /api/v1/catalog, /catalog/search, /catalog/enrich
│   │   ├── analytics.py               # /api/v1/analytics/trends, /analytics/smart-batching-demo
│   │   ├── feedback.py                # /api/v1/feedback, /feedback/recent (OLTP + ai.analyze_sentiment)
│   │   └── system.py                  # /api/v1/health, /api/v1/system/features
│   └── static/
│       ├── for_you.html               # Warm-ivory minimalist consumer persona review app (/for-you, /persona)
│       ├── lookbook.html              # Dark precomputed Top-100 Lookbook, Try-On modal, Travel & Audit (/lookbook)
│       ├── index.html                 # 4-tab real-time Developer SQL & EXPLAIN Studio (/)
│       └── assets/lookbook/           # 86 editorial item JPEGs (4.04 MiB) + 4 studio 3/4 avatars
├── db/
│   ├── 01_extensions_and_models.sql   # 8 PG 18 extensions & model checks
│   ├── 02_schema.sql                  # Core tables, MRL 768-dim embed helpers, ScaNN/BM25/PostGIS/GIN indexes
│   ├── 03_iceberg_tables.sql          # Direct Iceberg Access (USING iceberg WITH uri='gs://...')
│   ├── 04_sample_queries.sql          # Copy-paste showcase queries for AlloyDB Studio
│   └── 05_precomputed_lookbook.sql    # Profiles, travel plans, Top-100 snapshots, batch jobs, try-on & activity tables
├── docs/
│   ├── AuraRec_Demo_Video.mp4         # Narrated 1280×720 3-page Cloud Run demo video (H.264 + AAC)
│   ├── AuraRec_Pitch_Deck.pptx        # Editable 12-slide PowerPoint / Google Slides deck + speaker notes
│   ├── AuraRec_Pitch_Deck.html        # Interactive 13-slide HTML keynote deck (embedded video on Slide 12)
│   ├── images/                        # 5 generated architecture/pipeline/HTAP diagrams + live benchmark chart
│   └── screenshots/                   # 27 live HD screenshots captured from Cloud Run across all 3 pages
├── infra/
│   ├── gcs_encryption_enforcement.json  # CSEK restricted
│   └── gcs_lifecycle.json               # 1-day auto-delete on uploads/
├── scripts/
│   ├── local_proxy.py                 # Zero-403 IAM-authenticated local proxy (auto-refreshes ID token every 45m)
│   ├── catalog_seed_data.py           # Original 90 curated items (6 US cities)
│   ├── catalog_expansion_data.py      # +30 curated items (total 120: 50 dress, 46 food, 24 activity)
│   ├── init_db.py                     # Core schema + seed + in-DB gemini-embedding-2 + ScaNN index
│   ├── init_lookbook.py               # Apply 05_precomputed_lookbook.sql, expand to 120, seed 4 profiles & 1,000 Top-100 rows
│   ├── generate_iceberg.py            # PyIceberg v2 generator (50,000 interactions + 1,560 regional trends)
│   ├── attach_iceberg.py              # Grants per-cluster SA IAM + writes Iceberg to GCS + runs 03_iceberg_tables.sql
│   ├── build_benchmark_chart.py       # Generates docs/images/live-benchmarks-chart.png
│   ├── build_demo_video_v2.py         # Builds narrated 3-page 1280×720 MP4 demo from live screenshots & TTS
│   ├── build_pitch_deck.py            # Generates 12-slide PPTX + 13-slide interactive HTML deck
│   ├── record_demo_video.py           # Full Playwright Chrome recorder + reusable 24fps/TTS rendering helpers
│   ├── inspect_alloydb.py             # Live PG 18 extension/flag/pg_proc inspector
│   ├── test_ai_functions.py           # Smoke test for ai.* SQL functions & Gemini Vision
│   ├── provision_alloydb_express.sh   # 6-second AlloyDB Express provisioning script
│   └── deploy_cloud_run.sh            # One-command serverless Cloud Run deploy (Secret Manager + Connector)
├── tests/test_api.py                  # Live pytest integration test suite (5/5 passed)
├── FRICTION_LOG.md                    # Category 5 deliverable (18 verified findings, F1–F18)
├── DEMO_SCRIPT.md                     # Updated 3-page demo script + 12-slide deck outline + live cheat sheet
├── Dockerfile                         # Lean Python 3.12-slim non-root container
├── requirements.txt                   # Production runtime dependencies
└── requirements-iceberg.txt           # Local Iceberg generator & test dependencies
```

---

## Quick Start

> **Note:** Your local DB password is stored in `.env.local` (gitignored). Use `--configuration=default` if you have another gcloud profile active.

### 1. Open the Live Cloud Run App (Zero-403 Authenticated Proxy)

**Option A — Built-in Auto-Refreshing Local Proxy (recommended):**
```bash
# Auto-refreshes gcloud identity token every 45 min and forwards cleanly to Cloud Run rev 00006-jb4
.venv/bin/python scripts/local_proxy.py
```
*(Or use `gcloud --configuration=default run services proxy aurarec-api --region=us-west1 --project=pso-query-benchmark --port=8080`.)*

Then open any of the 3 pages or Swagger docs:
- **Minimalist Consumer Persona App:** `http://127.0.0.1:8080/for-you` *(alias `/persona`)*
- **Precomputed Top-100 Lookbook & Try-On:** `http://127.0.0.1:8080/lookbook`
- **Real-Time Developer SQL & EXPLAIN Studio:** `http://127.0.0.1:8080/`
- **Interactive OpenAPI / Swagger Docs (24 paths):** `http://127.0.0.1:8080/docs`

**Option B — Run FastAPI Locally Against AlloyDB Express:**
```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

### 2. Example API Calls

**Instant Precomputed Top-100 Read (`29–38.7 ms` DB):**
```bash
curl -s "http://127.0.0.1:8080/api/v1/lookbook/profiles/aarav-sharma/recommendations?limit=100" \
  | jq '{db_ms: .db_elapsed_ms, total: .total_stored, city: .active_plan.city, top3: [.items[:3][] | {rank: .rank_position, title, price_usd, has_cached_tryon}]}'
```

**Add Future Travel Plan & Auto-Recompute Top 100 (`~944 ms` warm HTAP):**
```bash
curl -s -X POST "http://127.0.0.1:8080/api/v1/lookbook/profiles/aarav-sharma/travel-plans" \
  -H "Content-Type: application/json" \
  -d '{"label":"Tokyo Spring","city":"Tokyo, Japan","latitude":35.6762,"longitude":139.6503,"start_date":"2027-04-05","end_date":"2027-04-12","use_smart_batch_ai":false}' \
  | jq '{context_key, weather: .travel_plan.weather, rows_stored: .batch_job.rows_stored, elapsed_ms: .batch_job.elapsed_ms}'
```

**Click-Photo Virtual Try-On (`gemini-3.1-flash-lite-image`, `255 ms` warm cache / `3.71 s` raw):**
```bash
curl -s -X POST "http://127.0.0.1:8080/api/v1/lookbook/try-on" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"aarav-sharma","item_id":"drs-045","backdrop":"destination","model_id":"gemini-3.1-flash-lite-image"}' \
  | jq '{cached, elapsed_ms, model_used, image_url}'
```

**Real-Time Full Best-Combo Request (`POST /api/v1/recommend`):**
```bash
curl -s -X POST http://127.0.0.1:8080/api/v1/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "location": { "latitude": 37.7749, "longitude": -122.4194, "city_hint": "San Francisco, CA", "radius_km": 25 },
    "demographics": { "age": 34, "height_cm": 179, "weight_kg": 77, "complexion": "warm-bronze", "style_fit": "menswear" },
    "preferences": {
      "interests": ["architecture", "tech conferences", "live music", "design"],
      "favorite_cuisines": ["Indian", "Mediterranean", "Japanese"],
      "dietary_restrictions": ["nut-free"],
      "occasion": "smart-casual dinner",
      "free_text_notes": "Smart tailored Warm Autumn layers for a design gallery walk to rooftop dinner. Love bold spicy flavors but avoid peanuts!"
    },
    "options": { "top_k_per_domain": 3, "use_ai_functions": true, "use_smart_batching": true, "use_iceberg_trends": true, "include_explain": true }
  }' | jq '{elapsed_ms: .total_elapsed_ms, persona, day_plan: .curated_day_plan}'
```

### 3. Attach Direct Apache Iceberg Tables (Per-Cluster SA!)
```bash
.venv/bin/python scripts/attach_iceberg.py --bucket pso-query-benchmark-aurarec-usw1
```
This discovers the **per-cluster AlloyDB service account** (`gcloud alpha alloydb clusters describe --format="value(serviceAccountEmail)"`, e.g. `c-391553837035-9539a974@gcp-sa-alloydb.iam.gserviceaccount.com` — see **F12**!), grants `roles/storage.objectViewer`, writes 50,000 interaction rows + 1,560 regional trend rows as Iceberg v2 Snappy Parquet, and runs [03_iceberg_tables.sql](db/03_iceberg_tables.sql). Direct `SELECT` queries run natively via `Custom Scan (columnar scan)` — **do not** invoke `google_columnar_engine_add(..., force_foreground => true)` on 1-vCPU Express Iceberg tables (see **F14**).

---

## Verified Live Benchmarks & Smart Batching Proof

![AuraRec AI — Verified Live Benchmarks on AlloyDB Express](docs/images/live-benchmarks-chart.png)

Measured directly on `aurarec-express-v2` (`AlloyDB Express`, `PostgreSQL 18.4`, `1 vCPU`, `us-west1-a`) and Cloud Run `aurarec-api-00006-jb4`:

| Operation | Measured Latency | Highlights |
| :--- | ---: | :--- |
| Cluster + Primary Instance Creation | **6.0 s** | 3s cluster + 3s primary w/ 9 AI & Iceberg flags |
| Pooled AlloyDB Connector (mTLS) | **1.2 ms** | Warm `LifoQueue` + `pg8000` (`4.2 ms` after wake) |
| **Audit Dashboard Read (`/activity`)** | **20–22 ms DB** | Batch jobs + try-ons + outbound shop link clicks (`20 ms` live for Aarav) |
| **Warm Future-Travel Trip Switch** | **36 ms DB** | `189 ms` end-to-end HTTP on Cloud Run |
| **Precomputed Top-100 Read (`/for-you`, `/lookbook`)** | **29–38.7 ms DB** | `~600×` faster than `23.14 s` live AI (`29 ms` Aarav SF · `45 ms` Ranked 100) |
| **Cached Virtual Try-On Modal** | **255–383 ms** | Down from `2.99 s` via `asyncio.to_thread` + LRU (`165 ms` WAN JPEG; **F18**) |
| **Direct Iceberg 50K Filtered Aggregate** | **301.5 ms** | Zero-ETL GCS Parquet, predicate pushdown (`513 ms` `COUNT(*)`) |
| **Warm Hybrid Search (`ScaNN` + `BM25` RRF)** | **492 ms HTTP** | `397.8 ms` DB incl. live `gemini-embedding-2` |
| **Live 3-Way Iceberg HTAP Join** | **583.7 ms** | `iceberg_user_interactions` + `catalog_items` + `user_feedback` |
| Live OLTP Feedback + `ai.analyze_sentiment()` | **771 ms** | Persisted to `user_feedback` with sentiment tag |
| **Warm Future-Travel Top-100 Recompute** | **913 ms – 1.38 s** | 120 items ScaNN+BM25+PostGIS+50K Iceberg+atomic 100-row insert |
| **Live Virtual Try-On (`gemini-3.1-flash-lite-image`)** | **3.71 s raw** | **`5.27 s`** Cloud Run e2e (GCS+DB) — **3.1× faster** than removed 2.5 (`11.4 s`) |
| Catalog Enrichment (`classify` + `extract` + `summarize`) | **4.80 s** | 2 rows × 3 PG 18 AI functions in 1 SQL query |
| Photo Upload + Multimodal RRF + Iceberg | **5.76 s** | Vision + in-DB `ai.image_embedding` + PostGIS + `direct_iceberg_gcs` |
| **Smart Batching `AIFunctionApply` (6 / 12 / 36 / 50 rows)** | **20.9 / 20.8 / 21.0 / 20.97 s** | **Flat O(1) scaling!** **1.51× faster** than warm scalar (`634 ms/row`) at 50 rows |
| **Real-Time 16-Feature Best Combo (`/`)** | **23.14 s warm** | `41.55 s` pytest incl. cold init (down from `153 s` via Adaptive Batching) |
| **100-Row Smart-Batch Precompute (stored `home` job)** | **42.7 s cold** | Full HTAP + 100-row `ai.if()` + Top-100 write · **25× lower EXPLAIN cost!** |

```text
-- 100-ROW PRECOMPUTE SMART BATCHING (stored live in recommendation_batch_jobs):
Custom Scan (AIFunctionApply)  (cost=500044.06..500045.05 rows=33 width=9)
  Filter: ai.if(...)           -- evaluates 100 candidate rows in one batched ML operator!
  ->  Index/Seq Scan on catalog_items (rows=100)
-- vs. Row-by-Row Scalar (accel=off): ~12,500,000 cost  =>  25× LOWER PLANNER COST!

-- 36-ROW SIDE-BY-SIDE PROOF (9× lower cost; 50-row = 12.5× lower, 500K vs 6.25M):
-- ON:  Custom Scan (AIFunctionApply)  (cost=500028.41..500028.76 rows=12 width=59)  [36 rows]
-- OFF: Index Scan + Filter: ai.if()   (cost=0.14..4500086.24     rows=12 width=59)  [36 rows]
```

---

## API Endpoint Reference (24 OpenAPI Paths · 25 Operations + 3 Media + 4 UI Routes)

### Web Pages
- `GET /for-you` *(alias `GET /persona`)* — Minimalist consumer persona review app
- `GET /lookbook` — Precomputed Top-100 Lookbook, Virtual Try-On modal, Travel Planner & Audit
- `GET /` — Real-time 4-tab Developer SQL & `EXPLAIN` Studio
- `GET /docs` — Interactive Swagger UI (OpenAPI 3.1)

### Precomputed Lookbook, Travel, Virtual Try-On & Audit (`/api/v1/lookbook/*`)
| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` / `POST` | `/api/v1/lookbook/profiles` | List stored demographic profiles & travel plans, or create/update profile & precompute Top 100 |
| `POST` | `/api/v1/lookbook/profiles/{user_id}/avatar` | Upload/replace user portrait photo for Virtual Try-On |
| `GET` | `/api/v1/lookbook/profiles/{user_id}/recommendations` | **Instant (`38.7 ms` DB)** read of stored Top-100 recommendations |
| `POST` | `/api/v1/lookbook/profiles/{user_id}/contexts/{context_key}/activate` | Switch active home/travel destination instantaneously (`36 ms` DB) |
| `POST` | `/api/v1/lookbook/profiles/{user_id}/contexts/{context_key}/recompute` | Recompute & store fresh Top 100 (Fast HTAP or 100-row Smart-Batch `ai.if`) |
| `POST` | `/api/v1/lookbook/profiles/{user_id}/travel-plans` | Add future travel destination (or update GPS) & auto-recompute Top 100 |
| `DELETE` | `/api/v1/lookbook/profiles/{user_id}/travel-plans/{context_key}` | Delete a future travel plan & its stored Top-100 snapshot |
| `POST` | `/api/v1/lookbook/try-on` | Click any photo → serve cached (`255 ms`) or generate live (`3.71 s`) Virtual Try-On |
| `POST` | `/api/v1/lookbook/try-on/upload` | Virtual Try-On with freshly uploaded multipart portrait photo |
| `POST` | `/api/v1/lookbook/events` | Record photo clicks, likes/saves/skips & outbound purchase/booking link clicks |
| `GET` | `/api/v1/lookbook/profiles/{user_id}/activity` | Full audit log (`22 ms` DB): batch jobs, `EXPLAIN`, try-on gallery, clicks & feedback |

*(Internal media routes excluded from Swagger: `GET /api/v1/lookbook/try-on/{tryon_id}/image`, `GET /api/v1/lookbook/profiles/{user_id}/avatar`, `GET /api/v1/lookbook/item-card/{item_id}.svg`.)*

### Real-Time Multimodal Studio, AI Search, Iceberg HTAP & System
| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/recommend` | Full 16-feature real-time multimodal Best-Combo pipeline (JSON + optional `photo_base64`) |
| `POST` | `/api/v1/recommend/upload` | Full pipeline via `multipart/form-data` photo upload |
| `POST` | `/api/v1/analyze-photo` | Standalone `gemini-4-neon` 12-season color palette & style extractor |
| `GET` | `/api/v1/recommend/history` | Recent recommendation sessions logged in AlloyDB |
| `GET` | `/api/v1/catalog` | Browse 120 curated items (`domain`, `city`, `price_tier` filters) |
| `POST` | `/api/v1/catalog/search` | Direct Hybrid Search (`ScaNN` + `BM25` RRF + `PostGIS` + optional `ai.rank()`) |
| `POST` | `/api/v1/catalog/enrich` | In-DB `ai.classify()` + `ai.extract()` + `ai.summarize()` demo |
| `GET` | `/api/v1/analytics/trends` | Direct Iceberg Access regional trends + live 3-way HTAP join |
| `GET` | `/api/v1/analytics/smart-batching-demo` | Live `ai.if()` Smart Batching ON vs OFF benchmark & `EXPLAIN` plans |
| `POST` | `/api/v1/feedback` | Save live user feedback (`like`/`save`/`dismiss`/`purchase`) + `ai.analyze_sentiment()` |
| `GET` | `/api/v1/feedback/recent` | Recent live feedback records with AI sentiment labels |
| `GET` | `/api/v1/health` | Health check & AlloyDB Express liveness (handles auto-pause wake) |
| `GET` | `/api/v1/system/features` | Live extensions, flags, indexes, Iceberg tables & Columnar Engine status |

---

## Reproducing From Scratch
1. Provision AlloyDB Express (6s): `DB_PASSWORD="..." ./scripts/provision_alloydb_express.sh`
2. Initialize core DB & embeddings: `.venv/bin/python -u scripts/init_db.py`
3. Attach Direct Iceberg v2 tables on GCS: `.venv/bin/python scripts/attach_iceberg.py --bucket <YOUR_BUCKET>`
4. Expand catalog to 120 items & precompute 1,000 Top-100 rows: `.venv/bin/python -u scripts/init_lookbook.py`
5. Deploy serverless to Cloud Run: `./scripts/deploy_cloud_run.sh`
6. Open locally with zero-403 proxy: `.venv/bin/python scripts/local_proxy.py`
7. Run live pytest suite: `.venv/bin/pytest -v tests/test_api.py`
8. Regenerate benchmark chart, narrated video & pitch decks: `.venv/bin/python scripts/build_benchmark_chart.py && .venv/bin/python scripts/build_demo_video_v2.py && .venv/bin/python scripts/build_pitch_deck.py`
