"""Structured content specs (plain-English + verified live metrics + second-by-second
voice-over lines) for standalone AlloyDB Express Hackathon category kits 1, 2, and 3.
All examples feature Aarav Sharma (San Francisco 47°F, Warm Autumn, nut-free).
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
IMGS = ROOT / "docs" / "images"
KIT_IMGS = ROOT / "docs" / "presentation-kit" / "images"
FP_DIR = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/"
    "d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video/fullpages"
)

# Each track defines 8 slides:
#   1: Title & Track Pitch
#   2: Live Demo 1 — Aarav User Experience (Video 1 embedded)
#   3: Plain-English Concept, Analogy & Architecture
#   4: Exact AlloyDB Features & WHERE Used on Screen + Real SQL
#   5: Live Demo 2 — Live Feature Deep-Dive (Video 2 embedded)
#   6: Live Demo 3 — Under-the-Hood Proof / EXPLAIN / Scale (Video 3 embedded)
#   7: Verified Benchmarks + Track-Specific Friction Log (Cat. 5 Bonus)
#   8: Business Value, Submission Checklist & Live Q&A

TRACKS: list[dict] = [
    # =========================================================================
    # CATEGORY 1: AI SEARCH
    # =========================================================================
    {
        "slug": "01-ai-search",
        "num": 1,
        "base_name": "AuraRec_Cat1_AI_Search",
        "short_label": "Cat 1 · AI Search",
        "badge": "ALLOYDB EXPRESS HACKATHON  ·  CATEGORY 1: AI SEARCH (+ CAT 5 FRICTION LOG)",
        "brand_title": "AuraRec AI · Search",
        "hero_tagline": "Search Outfits, Restaurants & Activities by Photo, Meaning, Exact Words & GPS — In One SQL Query",
        "hero_desc": (
            "Unified multimodal hybrid retrieval combining ScaNN 768-dim text + image vectors "
            "(gemini-embedding-2), native PG 18 BM25 keywords, PostGIS 3.6.4 exact GPS distance, "
            "3-Way Reciprocal Rank Fusion & ai.rank() reranking — 100% serverless on AlloyDB Express."
        ),
        "accent_hex": "#10b981",
        "accent_light": "#6ee7b7",
        "accent2_hex": "#38bdf8",
        "accent2_light": "#7dd3fc",
        "accent_rgb": (16, 185, 129),
        "accent_light_rgb": (110, 231, 183),
        "accent2_rgb": (56, 189, 248),
        "accent_cls": "",  # green default
        "live_strip": "LIVE (us-west1 · rev 00006-jb4): 29 ms Stored Top-100 · 268.7 ms Hybrid SQL · 768d MRL ScaNN + BM25 + PostGIS · $0 Idle",
        "hero_img_top": (SHOTS / "aarav_fy_01_review_item.png", "aarav_fy_01_review_item.png", True, "Aarav (/for-you): 3-Way RRF Search -> '89% for you'"),
        "hero_img_bot": (FP_DIR / "fp_hybrid_food.png", "hybrid_food_bench.png", False, "Live Hybrid Bench: 268.7 ms · 72.5% ScaNN + 20.861 BM25"),
        "walkthrough": [
            ("DEMO 1", "Aarav UX", "29 ms picks", 1),
            ("CONCEPT", "4 -> 1 Search", "RRF + analogy", 2),
            ("FEATURES", "Exact SQL", "WHERE used", 3),
            ("DEMOS 2–3", "Photo & Bench", "268.7 ms live", 4),
        ],
        # Slide 3: Concept & Architecture
        "s3_eyebrow": "Concept & Architecture · Why 4 Search Superpowers Beat 1",
        "s3_title": "One SQL Engine Replaces Vector DB + Search Engine + Geo Server",
        "s3_sub": "Shoppers think in vibes, photos, exact allergies & distance — traditional apps glue 3–4 separate search tools together.",
        "s3_diagram": (IMGS / "recommendation-pipeline.jpg", "recommendation-pipeline.jpg", "Stage 2–3: Unified Text Vector + Image Vector + Native BM25 + PostGIS -> 3-Way RRF Fusion"),
        "s3_cards": [
            ("The Problem With Single Search", "#f59e0b", "Keyword-only search misses vibes ('cozy rooftop jacket' won't match 'suede trucker'). Vector-only search misses exact strict words like 'nut-free' or 'Thai'. Neither knows if a restaurant is 1.5 km or 500 km away!"),
            ("Everyday Analogy (3 Judges + GPS)", "#10b981", "ScaNN is a stylist who gets your vibe. Image embedding is showing a photo to a friend. BM25 is a cookbook index for exact words. PostGIS is a GPS tape measure. RRF averages their scorecards into one fair Top-100."),
            ("No External Sync Needed", "#38bdf8", "120 items (outfits, restaurants, activities) carry their text, 768d vector, BM25 index & WGS84 GPS pin in ONE catalog_items table — zero Pinecone, zero Elasticsearch, zero stale sync lag."),
            ("Kitchen Prep Speed Boost", "#a78bfa", "We also run our hybrid query ahead of time per user & trip, caching 1,000 ranked rows (10×100) so Aarav's /for-you & /lookbook load in 29–38.7 ms DB while live ad-hoc search runs in 268.7–492 ms!"),
        ],
        "s3_kpis": [
            ("29 ms", "Aarav Top-100 DB", "38.7 ms baseline", "g"),
            ("268.7 ms", "Live Hybrid SQL", "492 ms warm HTTP", "b"),
            ("768-dim", "MRL Vectors", "Text + Photo shared", "p"),
            ("1 Table", "4 Index Types", "ScaNN·BM25·GiST·GIN", "a"),
        ],
        # Slide 4: Features & WHERE Used
        "s4_eyebrow": "AlloyDB AI Search Features · Detailed Screen-to-SQL Mapping",
        "s4_title": "Every AI Search Feature & Exactly WHERE It Runs in AuraRec",
        "s4_sub": "Zero external vector DBs or search clusters — every retrieval primitive runs natively inside AlloyDB Express PG 18.4.",
        "s4_rows": [
            ["alloydb_scann\n(cosine + inline filter)", "Finds items by meaning & vibe even with zero shared words; inline filter honors domain/budget cleanly.", "A boutique stylist who understands your style.", "/for-you ('89% for you') · /lookbook · / Hybrid tab", "120/120 embedded\nSub-ms ANN scan"],
            ["ai.text_embedding\n(gemini-embedding-2)", "Turns profile notes, city weather & search text into 768-dim Matryoshka L2 vectors inside SQL.", "Placing taste notes onto a 768-D style map.", "Search box · Live Recommend · Future Travel sync", "207 ms warm\nHelper: embed_text_768()"],
            ["ai.image_embedding\n(gemini-embedding-2)", "Projects raw uploaded photos (bytea) into the EXACT same 768-dim vector space as catalog text!", "Showing a picture on your phone to a friend.", "/ Studio photo upload (POST /recommend/upload)", "5.76 s full photo +\n3-way RRF + PostGIS"],
            ["pg_textsearch\n(Native PG 18 BM25)", "Exact TF-IDF/BM25 keyword ranking (<@>) so words like 'suede', 'Thai', 'nut-free' never slip through.", "Alphabetical index at the back of a cookbook.", "/ Hybrid Search (BM25 col: 20.861) · Top-100", "Built into PG 18\nidx_catalog_bm25"],
            ["3-Way RRF Fusion\n+ ai.rank() Rerank", "Blends Text ScaNN (1.0) + BM25 (0.85) + Photo ScaNN (0.45) via 1/(60+rank); optional LLM rerank.", "Combining 3 judges' scorecards + head judge.", "#1–#100 Ranked List · 'Rerank w/ ai.rank()' box", "268.7 ms SQL · 492 ms\nHTTP · ai.rank 9.5/10"],
            ["PostGIS 3.6.4\n(GiST ST_DWithin)", "True Earth-curved WGS84 radius filtering & exact km distances from user's lat/lon coordinates.", "Built-in GPS tape measure inside SQL.", "'1.7 km' SF · '1.51 km East Austin' · Local filter", "6 US hubs + 13 travel\npresets + browser GPS"],
        ],
        "s4_sql": (
            "-- ACTUAL 3-WAY MULTIMODAL HYBRID SEARCH + POSTGIS INSIDE ALLOYDB EXPRESS (db/02_schema.sql & recommender.py):\n"
            "WITH vec AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY embedding <=> embed_text_768(:q))  AS r_vec FROM catalog_items WHERE domain=:d),\n"
            "     img AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY embedding <=> embed_image_768(:p)) AS r_img FROM catalog_items WHERE :p IS NOT NULL),\n"
            "     bm  AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY search_document <@> to_bm25query(:q, 'idx_catalog_bm25')) AS r_bm FROM catalog_items)\n"
            "SELECT c.title, ROUND((ST_Distance(c.location, ST_MakePoint(:lon,:lat)::geography)/1000.0)::numeric, 2) AS km,\n"
            "       COALESCE(1.0/(60+vec.r_vec),0) + COALESCE(0.85/(60+bm.r_bm),0) + COALESCE(0.45/(60+img.r_img),0) AS rrf_score\n"
            "FROM catalog_items c LEFT JOIN vec USING(item_id) LEFT JOIN bm USING(item_id) LEFT JOIN img USING(item_id)\n"
            "WHERE c.domain='dress' OR ST_DWithin(c.location, ST_MakePoint(:lon,:lat)::geography, :radius_m) ORDER BY rrf_score DESC;"
        ),
        # Video slides (2, 5, 6)
        "video_slides": [
            {
                "slide_num": 2,
                "clip_idx": 0,
                "eyebrow": "Live Demo 1 of 3 · Everyday User Experience (/for-you & /lookbook)",
                "title": "Meet Aarav: Instant Hybrid Search Without a Drop of Jargon",
                "sub": "Watch what 3-way RRF + ScaNN + BM25 + PostGIS feel like to a real shopper in San Francisco (47°F) — silent clip ready for your voice-over.",
                "poster": (SHOTS / "aarav_fy_01_review_item.png", "aarav_fy_01_review_item.png", True),
                "cue_cls": "",
                "cues": [
                    ("0:04", 4.0, "Morning Pick", "SF 47°F, Cognac Suede '89% for you' (Warm Autumn · nut-free)"),
                    ("0:14", 14.0, "Cross-Domain Plan", "Wear ($310) + Saffron Cypress (1.7 km) + Golden Gate (7.7 km)"),
                    ("0:24", 24.5, "Browse All Wall", "ScaNN inline filtering across Wear / Eat / Go"),
                    ("0:33", 33.5, "Lookbook 29 ms DB", "100 stored ranked picks + palette/local/weather facet pills"),
                    ("0:43", 43.5, "Ranked #1–#100", "45 ms DB — PostGIS km (0.5 km, 1.7 km) + ScaNN cosine %"),
                    ("0:53", 53.5, "Trip Geo-Search", "3-field 'Going somewhere?' sheet re-ranks for any new city"),
                ],
                "callout": ("Why Judges Love This:", "Real shoppers never want to tune BM25 weights — Aarav just sees '89% for you' and '1.7 km away' in 29 ms!"),
                "footer_route": "http://127.0.0.1:8080/for-you & /lookbook",
            },
            {
                "slide_num": 5,
                "clip_idx": 1,
                "eyebrow": "Live Demo 2 of 3 · Multimodal Photo + Text + PostGIS GPS (/)",
                "title": "Search Dresses With a Raw Photo & Restaurants by Exact GPS km",
                "sub": "Uploading a flatlay triggers in-DB ai.image_embedding('gemini-embedding-2') joined with text ScaNN, BM25 & PostGIS ST_DWithin.",
                "poster": (SHOTS / "05_recommend_food_postgis.png", "05_recommend_food_postgis.png", False),
                "cue_cls": "b",
                "cues": [
                    ("0:04", 4.0, "Studio Landing", "Live green badge: AlloyDB Express PG 18.4, us-west1"),
                    ("0:12", 12.0, "Photo Upload", "Raw JPEG -> ai.image_embedding('gemini-embedding-2') 768d"),
                    ("0:22", 22.0, "Outfit Scores", "59.9% ScaNN cosine + 16.84 BM25 + ai.rank() 7.5/10"),
                    ("0:33", 33.0, "PostGIS Distances", "1.51 km East Austin · 4.96 km Mueller · 75.5% ScaNN · 9.5/10"),
                    ("0:44", 44.5, "Real SQL EXPLAIN", "Inspect exact 3-way RRF math (v.r_vec + bm25 + iv.r_img)"),
                    ("0:56", 56.5, "Pipeline Recap", "Unified multimodal retrieval — zero separate search stack"),
                ],
                "callout": ("768-dim MRL Trick:", "Because ai.image_embedding() ignored out_dimensions=>768 (Friction Log F4), our SQL helper slices & L2-normalizes to 768d for instant ScaNN indexing!"),
                "footer_route": "http://127.0.0.1:8080/ (Recommend Studio + EXPLAIN)",
            },
            {
                "slide_num": 6,
                "clip_idx": 2,
                "eyebrow": "Live Demo 3 of 3 · Direct Hybrid Search Bench & Geo-Shift",
                "title": "268.7 ms Live Hybrid SQL: ScaNN Cosine + BM25 Tokens + RRF",
                "sub": "Smooth scroll across two real queries, plus Austin geo-shifted search, live PG 18 extensions & OpenAPI search endpoints.",
                "poster": (FP_DIR / "fp_hybrid_food.png", "hybrid_food_bench.png", False),
                "cue_cls": "",
                "cues": [
                    ("0:04", 4.0, "Query 1 (All Domains)", "'breathable emerald linen outfit for rooftop dinner'"),
                    ("0:17", 17.0, "Query 2 (268.7 ms!)", "'spicy gluten-free peanut-free Thai Indian curry' -> 72.5% + 20.86 BM25"),
                    ("0:33", 33.5, "Austin Geo-Shift", "Aarav's Austin Summit (66°F): PostGIS promotes local dining"),
                    ("0:44", 44.5, "PG 18 Extensions", "alloydb_scann, pg_textsearch, vector, postgis 3.6.4 live"),
                    ("0:54", 54.5, "OpenAPI /docs", "POST /api/v1/search/hybrid, /recommend/upload & /catalog"),
                    ("1:03", 63.5, "Verified Chart", "29 ms Top-100 · 207 ms embed · 268.7–492 ms Hybrid Search"),
                ],
                "callout": ("Key Proof Point:", "In Query 2, BOTH ScaNN (72.5%) AND BM25 (20.861) light up together — plus 1 checkbox enables LLM ai.rank() reranking on top!"),
                "footer_route": "http://127.0.0.1:8080/ · Hybrid Search Tab & /docs",
            },
        ],
        # Slide 7: Benchmarks + Track-Specific Friction Log
        "s7_eyebrow": "Proof & Category 5 Friction Log · Real Search Measurements",
        "s7_title": "Verified Live Search Latencies + Actionable Engineering Findings",
        "s7_sub": "Measured live on aurarec-express-v2 (PG 18.4, 1 vCPU, us-west1) & Cloud Run rev 00006-jb4 — full repros in FRICTION_LOG.md.",
        "s7_bench_rows": [
            ["Pooled mTLS Connector (warm)", "1.2 ms", "Zero static IP exposure"],
            ["Aarav Stored Top-100 Read", "29 ms DB", "38.7 ms baseline · ~600× faster"],
            ["Ranked List #1–#100 (w/ km & cos)", "45 ms DB", "ScaNN + BM25 + PostGIS pre-joined"],
            ["gemini-embedding-2 (768d MRL)", "207 ms", "Warm in-DB SQL text embedding"],
            ["Live Hybrid Search (SQL Bench)", "268.7 ms", "Food query: 72.5% cos + 20.86 BM25"],
            ["Live Hybrid Search (Cloud Run e2e)", "492 ms HTTP", "397.8 ms DB incl. live embedding"],
            ["Future-Travel Geo-Search Recompute", "0.94–1.30 s", "120 items ScaNN+BM25+PostGIS"],
            ["Photo Upload + Multimodal 3-Way RRF", "5.76 s", "Vision + ai.image_embedding + Geo"],
        ],
        "s7_explain": (
            "-- LIVE EXPLAIN: hybrid_search_dress (06_live_sql_and_explain.png)\n"
            "Limit (cost=397.83..448.48 rows=4 width=829)\n"
            "  -> Sort Key: (COALESCE(1.0/(60.0 + v.r_vec), 0.0)\n"
            "              + COALESCE(0.85/(60.0 + ROW_NUMBER() OVER bm25), 0.0)\n"
            "              + COALESCE(0.45/(60.0 + iv.r_img), 0.0)\n"
            "              + Warm Autumn palette + climate + PostGIS boost)\n"
            "-- INDEXES ON catalog_items (120 rows, 768d MRL):\n"
            "--   idx_catalog_scann (USING scann cosine, inline_filtering=on)\n"
            "--   idx_catalog_bm25  (USING bm25, pg_textsearch native)\n"
            "--   idx_catalog_geo   (USING gist geography WGS84)"
        ),
        "s7_friction": [
            ["F4", "HIGH", "ai.text_embedding & ai.image_embedding ignored out_dimensions=>768 and always returned 3072 dims.", "Built SQL Matryoshka helper: l2_normalize(subvector(vec,1,768)::vector(768))."],
            ["F8", "MEDIUM", "ScaNN index build on 3072 dims timed out on 1-vCPU Express; opclass name differed from vector_cosine_ops.", "768d MRL + verified ScaNN cosine opclass built cleanly in <1 second."],
            ["F18", "MEDIUM", "Sync pg8000 Connector inside FastAPI async def stalled event loop on concurrent search & media hits.", "Wrapped in asyncio.to_thread + column projection + Top-100 read table (29 ms)."],
            ["F7", "LOW", "First-ever embedding call after Express wake-up hit ~20s cold session initialization latency.", "Keep pooled warm connections & precompute Top-100 ahead of shopper visits."],
        ],
        # Slide 8: Value & Checklist
        "s8_eyebrow": "Customer Value & Category 1 Submission Summary",
        "s8_title": "Better Relevance. Zero Sync Pipelines. $0 When Idle.",
        "s8_sub": "Prototype multimodal hybrid search on AlloyDB Express in 6 seconds, then scale seamlessly to HA AlloyDB in production.",
        "s8_use_cases": [
            ("Retail & Visual Fashion Search", "Snap a street-style photo, filter by budget & 'nut-free / linen / camel' exact tags, and rank by taste — no separate Pinecone + Algolia cluster."),
            ("Local Dining, Travel & Super-Apps", "Fuse semantic cravings ('cozy candlelit hearth') with strict allergy tokens and exact PostGIS walking radius across any city or future trip."),
            ("Enterprise Catalog Discovery", "Instant migration path for teams on PostgreSQL: add ScaNN + BM25 + PostGIS right onto existing product tables with ACID guarantees."),
            ("Why AlloyDB Express Wins", "6-second spin-up · PG 18.4 native BM25 + ScaNN inline filtering · auto-pauses to $0 idle · 1.2 ms pooled mTLS connector."),
        ],
        "s8_preview_img": (SHOTS / "aarav_lb_03_ranked_100.png", "aarav_lb_03_ranked_100.png", "Aarav Ranked #1–#100 (45 ms DB · PostGIS km + ScaNN + Links)"),
        "s8_preview_img2": (SHOTS / "12_openapi_swagger.png", "12_openapi_swagger.png", "OpenAPI 3.1: /search/hybrid, /recommend/upload & 22 more"),
        "s8_checklist": [
            "Silent Full Video (03:15 — inside 3–5 min rule!): videos/00_cat1_ai_search_full_silent.mp4",
            "3 Modular Silent Clips: 01_aarav_search (1:02) · 02_photo_multimodal (1:03) · 03_hybrid_bench (1:10)",
            "Focused 8-Slide Decks: AuraRec_Cat1_AI_Search.pptx + interactive HTML (Press-N notes)",
            "Plain-English Voice-Over Script: SPEAKER_NOTES_VOICEOVER.md (second-by-second sync)",
            "Bonus Cat. 5 Friction Log: attach repo root FRICTION_LOG.md (18 verified findings, F1–F18)",
        ],
        # Layman Slide Speaker Notes (8 slides)
        "slide_notes": [
            "Hello! I'm submitting AuraRec Search for Category 1: AI Search. The big idea is simple: when people look for an outfit, a restaurant, or something to do, they don't just type keywords — they think in vibes, photos, strict dietary terms like 'nut-free', and exact GPS distance. Normally building that needs three or four separate search engines. We built ALL four search superpowers inside ONE single AlloyDB Express PostgreSQL 18.4 database. Let's start with a quick 1-minute demo through the eyes of Aarav in San Francisco.",
            "[PLAY VIDEO 1 — 01:02] Meet Aarav, a Cloud Architect waking up to a cool 47-degree morning in San Francisco. On our '/for-you' page, notice zero search jargon — just a Cognac Suede Chelsea Jacket scored '89% for you'. On 'Today's Plan', the exact same search table gives him a complete evening: what to wear, Saffron Cypress restaurant 1.7 km away, and Lands End trail 7.7 km away. Switching to '/lookbook', all 100 pre-ranked hybrid search hits load in just 29 milliseconds! Click Ranked List (#1–#100) and in 45 ms you see exact PostGIS distances (0.5 km, 1.7 km) and ScaNN vector scores side-by-side. Even tapping 'Going somewhere?' re-runs the whole hybrid geo-search for any city on Earth.",
            "Why did we combine four search methods? Because any single one has a blind spot. Keyword-only search fails when you ask for a 'breezy rooftop vibe' and the jacket says 'cognac suede'. Vector-only search gets the vibe right, but can miss critical exact words like 'peanut-free' or 'Thai'. And neither knows if a restaurant is 1.5 km away or across the country! Think of our solution like three judges plus a GPS tape measure: ScaNN judges meaning, Image Embedding lets you show a photo, BM25 acts like a cookbook index for exact words, and PostGIS measures real kilometers. Reciprocal Rank Fusion combines their scorecards fairly — all on ONE table, with zero Pinecone or Elasticsearch to keep in sync.",
            "Here is the exact checklist of every AlloyDB AI Search feature and WHERE it runs on screen: (1) alloydb_scann with cosine similarity and inline filtering powers every vibe match. (2) ai.text_embedding with gemini-embedding-2 runs in 207 ms warm. (3) ai.image_embedding projects raw uploaded photos into the EXACT same 768-dimension space as text — true multimodal search in SQL! (4) Native PostgreSQL 18 pg_textsearch BM25 catches exact keywords using the <@> operator. (5) 3-Way RRF blends all three rankings, with optional ai.rank() reranking. (6) PostGIS 3.6.4 enforces exact GPS radius. Look at the bottom — that entire 4-in-1 hybrid search is one clean SQL query!",
            "[PLAY VIDEO 2 — 01:03] Now let's watch live multimodal photo + GPS search in our Developer Studio. We upload a raw flatlay JPEG. AlloyDB converts the photo directly in SQL using ai.image_embedding('gemini-embedding-2') into 768 numbers and matches it against our 120 catalog items. On the dress cards, you can see ScaNN cosine (59.9%), BM25 score (16.84), and ai.rank() (7.5/10). Scroll to food and PostGIS tags exact walking/driving distances — 1.51 km East Austin, 4.96 km Mueller — alongside 75.5% ScaNN and 16.55 BM25. Finally, we open the live PostgreSQL EXPLAIN plan and verify the exact 3-way RRF sort formula: text vector + BM25 + image vector!",
            "[PLAY VIDEO 3 — 01:10] Here is our dedicated Hybrid AI Search Bench running live SQL. Query 1 searches across all domains for 'breathable emerald linen outfit for rooftop dinner' and surfaces ranked ScaNN + BM25 + RRF scores cleanly. Query 2 filters Food for 'spicy gluten-free peanut-free rooftop Thai Indian curry' — watch that latency pill: 268.7 milliseconds! #1 Siam Ember Rooftop hits 72.5% ScaNN AND 20.861 BM25, followed by Deccan Spice Room (68.1% / 17.636) — and notice the 'Rerank w/ ai.rank()' toggle right next to it! Next we see Aarav's Austin Summit trip (66°F), where shifting GPS automatically re-ranks Austin spots to #1, verify our live PG 18 extensions, and finish on the 24 documented OpenAPI endpoints.",
            "Every number on this slide was measured live on our 1-vCPU AlloyDB Express instance in us-west1: 1.2 ms pooled mTLS connector, 29 ms Aarav Top-100 DB read, 207 ms warm embedding, 268.7 ms live SQL hybrid query (492 ms warm HTTP end-to-end), and 5.76 seconds for full raw photo upload + multimodal RRF. On the bottom right are the real search-related rough edges we logged for Category 5 (Best Friction Log) — most notably F4, where gemini-embedding-2 ignored out_dimensions=>768 and returned 3072 dims, which caused F8 (ScaNN build timeout on 1 vCPU). Writing a 3-line Matryoshka L2-normalization SQL helper fixed both and dropped index build under a second!",
            "To wrap up: for any retail, travel, or marketplace customer already running PostgreSQL, AlloyDB Express turns a fragile 4-service search architecture into one clean SQL query — with zero sync lag, 6-second setup, and $0 idle auto-pause. Inside this folder you'll find the full 3-minute-15-second silent video, 3 modular short clips, this deck, and our full Friction Log. Thank you — happy to run any live search query you'd like!",
        ],
        # Glossary for SPEAKER_NOTES_VOICEOVER.md
        "glossary": [
            ("ScaNN (`alloydb_scann`)", 'Pronounced "scan"', "Searches by meaning & vibe, like a stylist who gets what you mean even with different words."),
            ("Multimodal Embedding (`gemini-embedding-2`)", "768-dim MRL", "Turns BOTH text and raw photos into the same 768-number map so a picture can search text!"),
            ("BM25 (`pg_textsearch`)", '"B-M twenty-five"', "Native PG 18 exact-keyword index, like the alphabetical index in a cookbook."),
            ("3-Way RRF", '"R-R-F" (Reciprocal Rank Fusion)', "Combines 3 judges' ranked lists (text + photo + exact words) fairly into one score."),
            ("PostGIS (`ST_DWithin`)", '"Post-Jiss"', "Built-in GPS tape measure calculating true Earth-curved distances in kilometers."),
            ("`ai.rank()`", '"A-I dot rank"', "Optional LLM head-judge that double-checks and re-orders the top search hits."),
        ],
        # Second-by-second script lines per clip (aligned 1-to-1 with video_timings.json steps!)
        "vo_lines": [
            [
                "Welcome to AuraRec Search! Let's start with what an everyday shopper experiences — zero tech jargon.",
                "Meet Aarav. It's a cool 47-degree morning in San Francisco. Our hybrid search surfaces a Cognac Suede Chelsea Jacket scored '89% for you' — matching his Warm Autumn colors and cool weather.",
                "Tap 'Today's Plan': the exact same AlloyDB search table returns three domains at once — what to wear, Saffron Cypress restaurant 1.7 km away, and Lands End trail 7.7 km away.",
                "Tap 'Browse All' to scan clean visual cards using ScaNN inline filtering across Wear, Eat, and Go.",
                "Now let's open the Full Lookbook: all 100 pre-ranked hybrid search results load from AlloyDB in just 29 milliseconds, with instant facet pills for Local Only, Palette, and Weather.",
                "Switch to Ranked List (#1–#100) — in 45 milliseconds DB time, you see exact PostGIS distances like 0.5 km and 1.7 km alongside ScaNN vector match percentages for all 100 rows.",
                "Going on a trip? Aarav types a new city into 'Going somewhere?' and AlloyDB re-runs ScaNN + BM25 + PostGIS for his destination automatically.",
            ],
            [
                "Now let's go under the hood and watch live multimodal photo, text, and GPS search run inside one SQL query.",
                "Here's our live Developer Studio — the green pill confirms we're talking to AlloyDB Express PostgreSQL 18.4 in us-west1.",
                "Watch what happens when we upload a raw fashion flatlay photo. SQL calls ai.image_embedding('gemini-embedding-2') directly on the image bytes to place it in the same 768-dimension space as our text catalog.",
                "Here are the matched outfits: notice each card exposes its exact ScaNN vector cosine (54%–60%), native BM25 keyword score (9.6–16.8), and ai.rank() rerank score (7.5/10).",
                "Now scroll down to food: PostGIS filters strictly inside our GPS radius and tags exact kilometers — 4.96 km Mueller, 1.51 km East Austin — with 75.5% ScaNN, 16.55 BM25, and 9.5/10 ai.rank()!",
                "Open the live PostgreSQL EXPLAIN plan and there's no magic hidden in Python — you can literally read our 3-way RRF sort formula: text vector + BM25 + image vector in one query!",
                "That single PostgreSQL table replaces a separate vector DB, a keyword search cluster, and a geospatial microservice.",
            ],
            [
                "Finally, let's test our dedicated Hybrid AI Search Bench side-by-side — plus live geo-shifting and our APIs.",
                "Query 1 searches all domains for 'breathable emerald linen outfit for rooftop dinner'. Even across mixed domains, ScaNN cosine and BM25 combine cleanly into a ranked RRF score (note #2 Saffron Cypress!).",
                "Now look at Query 2 — 'spicy gluten-free peanut-free rooftop Thai Indian curry' in Food. 268.7 milliseconds! #1 Siam Ember Rooftop hits 72.5% ScaNN AND 20.861 BM25, #2 Deccan Spice Room hits 68.1% and 17.636. And one checkbox turns on ai.rank() reranking!",
                "Back on Aarav's Lookbook, one click switches his location from San Francisco to his Austin Summit trip (66°F) — PostGIS and climate weights instantly promote local Austin dining to the top.",
                "In System Introspection, you can verify all four search extensions running live: alloydb_scann, pg_textsearch (BM25), vector, and PostGIS 3.6.4.",
                "Every capability is exposed via clean OpenAPI 3.1 endpoints — /api/v1/search/hybrid, /recommend/upload, and /catalog — ready for any web or mobile app.",
                "Summary of verified live metrics: 29 ms stored Top-100, 207 ms warm embedding, 268.7 ms SQL hybrid search, and $0 idle auto-pause. Thanks for watching!",
            ],
        ],
        "live_steps": [
            "Open `http://127.0.0.1:8080/for-you` → point at `89% for you`, then click **Today's Plan** (`1.7 km`, `7.7 km`).",
            "Open `http://127.0.0.1:8080/lookbook` → select **Aarav Sharma** → point at `29 ms DB` → click **Ranked List (#1–#100)** (`45 ms DB`, PostGIS km + ScaNN%).",
            "Click **Austin, TX TRIP** pill → show instant geo-shifted ranking for `66°F`.",
            "Open `http://127.0.0.1:8080/` → click **Hybrid AI Search (ScaNN + BM25)** tab → type `spicy gluten-free peanut-free rooftop Thai Indian curry` → Domain: `Food` → click **Run Hybrid Search** (check `Rerank w/ ai.rank()` on a second run!).",
            "Optionally show **Recommend Studio** → upload `docs/images/sample-demo-look.jpg` → expand **Live SQL & EXPLAIN** to show 3-way RRF.",
        ],
        "qna": [
            ("Why use BOTH ScaNN and BM25 instead of just vector search?", "Vector search understands meaning/vibes ('breezy evening'), while BM25 guarantees exact matches on critical words like 'nut-free', 'suede', or 'Thai'. RRF gives you the best of both without hand-tuning incompatible score scales."),
            ("How do you search text catalog items with a raw uploaded photo?", "We use `gemini-embedding-2` for both `ai.text_embedding()` and `ai.image_embedding()`. Both project into one shared vector space, so the ScaNN cosine operator `<=>` compares a photo directly against text descriptions inside SQL."),
            ("Why 768 dimensions instead of 3072?", "We caught a real bug (Friction Log F4/F8): `out_dimensions=>768` was ignored and returned 3072 dims, causing ScaNN build timeouts on 1-vCPU Express. Using Matryoshka truncation + L2 normalization to 768 dims cut memory 4× and made ScaNN build in <1s."),
            ("Why is Query 1 `2181 ms` while Query 2 is `268.7 ms`?", "Query 1 was the cold embedding/session hit; Query 2 was warm (and we also measured `492 ms` HTTP / `397.8 ms` DB end-to-end on Cloud Run). Even better, precomputed Top-100 reads serve shoppers in `29–38.7 ms`!"),
            ("Do you need to configure ScaNN inline filtering?", "Yes — we set `scann.enable_inline_filtering=on` so filtering by `domain` or `budget_tier` doesn't suffer from post-filter recall drop."),
            ("How does this compare to Pinecone + Elasticsearch + Postgres?", "All 4 indexes (ScaNN, BM25, PostGIS GiST, GIN tags) live on ONE ACID PostgreSQL 18 table — zero ETL sync lag, one security boundary, one backup, and auto-pauses to `$0` when idle."),
        ],
    },

    # =========================================================================
    # CATEGORY 2: AI FUNCTIONS (+ SMART BATCHING BONUS!)
    # =========================================================================
    {
        "slug": "02-ai-functions",
        "num": 2,
        "base_name": "AuraRec_Cat2_AI_Functions",
        "short_label": "Cat 2 · AI Functions",
        "badge": "ALLOYDB EXPRESS HACKATHON  ·  CATEGORY 2: AI FUNCTIONS + SMART BATCHING BONUS",
        "brand_title": "AuraRec AI · SQL Brain",
        "hero_tagline": "All 7 Built-In Gemini AI SQL Functions + Smart Batching (25× Lower Cost) + Instant Virtual Try-On",
        "hero_desc": (
            "Zero LangChain glue — ai.extract(), ai.classify(), ai.if(), ai.rank(), ai.generate(), "
            "ai.analyze_sentiment(), and ai.summarize() run natively in AlloyDB Express PG 18.4 SQL, "
            "accelerated by Smart Batching (AIFunctionApply), tiered gemini-4-neon ($3/$15) & 3.71s Try-On."
        ),
        "accent_hex": "#a78bfa",
        "accent_light": "#ddd6fe",
        "accent2_hex": "#f59e0b",
        "accent2_light": "#fcd34d",
        "accent_rgb": (167, 139, 250),
        "accent_light_rgb": (221, 214, 254),
        "accent2_rgb": (245, 158, 11),
        "accent_cls": "p",
        "live_strip": "LIVE (us-west1 · rev 00006-jb4): 7/7 SQL AI Fns · 25× Lower EXPLAIN Cost · Flat O(1) 6–50 Rows · gemini-4-neon (Zero 2.5!) · 3.71s Try-On",
        "hero_img_top": (SHOTS / "aarav_lb_04_tryon_cognac.png", "aarav_lb_04_tryon_cognac.png", False, "Aarav Virtual Try-On: 3.1-flash-lite-image (3.71s) + AI Stylist Note"),
        "hero_img_bot": (SHOTS / "08_smart_batching_explain.png", "08_smart_batching_explain.png", False, "BONUS: Smart Batching EXPLAIN — 500K vs 6.25M (25× @ 100 Rows!)"),
        "walkthrough": [
            ("DEMO 1", "Aarav & Try-On", "3.71s Gemini Img", 1),
            ("CONCEPT", "Express Bus", "Smart Batch + Prep", 2),
            ("FEATURES", "7 SQL AI Fns", "Tiered Gemini 4", 3),
            ("DEMOS 2–3", "Live + 25× Proof", "O(1) scaling lab", 4),
        ],
        # Slide 3: Concept & Architecture
        "s3_eyebrow": "Concept & Design · The Express Bus & Restaurant Kitchen Patterns",
        "s3_title": "Move AI Into SQL — Batch 100 Items Offline, Serve in 29 ms Online",
        "s3_sub": "Two breakthroughs make in-database AI both production-fast and 25% cheaper: Smart Batching + Adaptive Tiered Models.",
        "s3_diagram": (KIT_IMGS / "precompute_vs_realtime_diagram.png", "precompute_vs_realtime_diagram.png", "Restaurant Kitchen Prep: 100-row Smart Batching (AIFunctionApply) in background -> 29–38.7 ms online reads (~600× faster)"),
        "s3_cards": [
            ("Traditional AI Glue Is Painful", "#f59e0b", "Pulling rows from Postgres into Python, looping 100 LLM HTTP calls, parsing flaky JSON, checking retries, and writing back wastes code, network hops & latency."),
            ("Smart Batching = Express Bus!", "#a78bfa", "Row-by-row ai.if() sends 100 tiny taxis (~12.5M planner cost). Turning on enable_ai_function_acceleration puts ALL 100 rows on ONE express bus: Custom Scan (AIFunctionApply) = 500K cost (25× lower!) & flat ~21s from 6 to 50 rows!"),
            ("Our Adaptive Batching Rule", "#10b981", "Because we benchmarked ~20s fixed startup overhead (Friction Log F5), AuraRec chooses automatically: direct scalar SQL (797 ms) for ≤25 interactive rows, and AIFunctionApply for >25 bulk / 100-row Top-100!"),
            ("Smart Tiered Gemini 4 Stack", "#38bdf8", "Zero legacy 2.5 anywhere! We discovered GA gemini-4-neon ($3/$15 — 25% cheaper than deprecated argon $4/$20!) works natively in SQL with ZERO create_model(), paired with 3.5-flash-lite (797 ms) & 3.1-flash-lite-image (3.71s, 3.1× faster)!"),
        ],
        "s3_kpis": [
            ("7 / 7", "SQL AI Functions", "No LangChain glue", "p"),
            ("25×", "Lower EXPLAIN Cost", "500K vs 12.5M @ 100", "g"),
            ("25%", "Cheaper Gemini 4", "Neon $3/$15 vs Argon", "a"),
            ("3.71 s", "Live Virtual Try-On", "3.1× faster than 2.5", "b"),
        ],
        # Slide 4: Features & WHERE Used
        "s4_eyebrow": "All 7 AlloyDB AI SQL Functions + Tiered Vertex AI Models",
        "s4_title": "Exact SQL AI Function Map — What Each Does & WHERE It Appears",
        "s4_sub": "Every function uses AlloyDB PG 18's native google_ml_integration ai.* syntax — zero external orchestration SDKs.",
        "s4_rows": [
            ["ai.extract()", "Pulls structured JSON (colors, fabrics, cuisines, allergens) out of messy free text.", "A highlighter organizing a scribbled note.", "/ Studio persona card & AI Enrich JSON table", "4.80 s combined\n(3 fns in 1 SQL)"],
            ["ai.classify()", "Labels vibe & cuisine into clean categories (Smart Casual, Resort, Spicy/Bold).", "Sorting mail into neat labeled bins.", "Style & Cuisine badges + Catalog Enrich tags", "gemini-4-neon\n4.38 s in SQL"],
            ["ai.if()\n(+ Smart Batch!)", "Plain-English TRUE/FALSE gate for allergen safety & weather/occasion fit.", "A careful waiter double-checking allergies.", "Green 'ai.if() ✓' / Red 'flagged' + 100-row batch", "797 ms scalar · 20.9s\n50-row flat batch!"],
            ["ai.rank()", "Scores each candidate 1–10 with natural-language nuance & user preferences.", "A personal stylist ranking final picks.", "'ai.rank 9.5/10' pill + Hybrid Search checkbox", "gemini-4-neon\n5.20 s in SQL"],
            ["ai.generate()", "Writes cohesive personalized Day Plan & human stylist explanations in SQL.", "A concierge writing a custom itinerary.", "Personalized Day Plan box + 'Why picked for Aarav'", "gemini-4-neon\n5.03 s in SQL"],
            ["ai.analyze_sentiment()", "Instantly tags Like/Save/Skip feedback & comments as positive / neutral / negative.", "A mood ring for customer reactions.", "Live toast on click -> user_feedback table", "771 ms full OLTP\nwrite + AI tag"],
            ["ai.summarize()", "Writes crisp editorial marketing taglines for catalog items inside SQL.", "Turning a paragraph into a sharp headline.", "/ AI Enrich tab tagline column (drs-001..003)", "1 SQL query w/\nclassify + extract"],
        ],
        "s4_sql": (
            "-- 1) SMART BATCHING 100-ROW PRECOMPUTE (flat single-table WHERE unlocks Custom Scan AIFunctionApply! — see F6):\n"
            "SET LOCAL google_ml_integration.enable_ai_function_acceleration = on;\n"
            "SELECT item_id FROM catalog_items WHERE item_id = ANY(:ids_100)\n"
            "  AND ai.if('Suitable for Aarav (Warm Autumn, nut-free, 47F SF smart-casual)? ' || title || ' - ' || subtitle, model_id => 'gemini-4-neon');\n"
            "-- 2) 3 AI FUNCTIONS IN ONE SQL QUERY (Catalog Enrichment, 4.80s live):\n"
            "SELECT title, ai.classify(description, ARRAY['Smart Casual','Formal Classic','Minimalist','Resort']) AS style,\n"
            "       ai.extract(description, ARRAY['primary_fabric','vibe_adjectives','best_time_of_day']) AS attrs, ai.summarize(description) AS tagline\n"
            "FROM catalog_items WHERE item_id = ANY(:ids);"
        ),
        # Video slides (2, 5, 6)
        "video_slides": [
            {
                "slide_num": 2,
                "clip_idx": 0,
                "eyebrow": "Live Demo 1 of 3 · AI-Styled Picks & Virtual Try-On (/for-you, /lookbook)",
                "title": "Meet Aarav: Plain-English AI Styling + 1-Tap Virtual Try-On",
                "sub": "See the human-friendly payoff of our AI Functions & upgraded Gemini image stack — silent clip ready for your live voice-over.",
                "poster": (SHOTS / "aarav_lb_04_tryon_cognac.png", "aarav_lb_04_tryon_cognac.png", False),
                "cue_cls": "p",
                "cues": [
                    ("0:04", 4.0, "AI Stylist Note", "Aarav /for-you: Warm Autumn rationale in plain English"),
                    ("0:12", 12.5, "1-Tap 'On Me' ✨", "Seamless flip onto Aarav on a San Francisco street!"),
                    ("0:24", 24.0, "Smart-Batch Button", "/lookbook hero: 1-click 'Smart-Batch AI (100)' trigger"),
                    ("0:33", 33.5, "Cognac Try-On", "3.1-flash-lite-image (3.71s raw) + 3-model live picker"),
                    ("0:46", 46.5, "4-Look Gallery", "All 4 Aarav renders cached in AlloyDB + GCS (255 ms warm)"),
                    ("0:57", 57.5, "Olive Field Jacket", "Quick-switch (92% match · Banana Republic · zero 2.5!)"),
                ],
                "callout": ("Zero Legacy 2.5 Models:", "3.1-flash-lite-image is 3.1× faster than removed 2.5 (3.71s vs 11.4s), with 3.1-flash-image HD & nano-banana-3 selectable right in the modal!"),
                "footer_route": "http://127.0.0.1:8080/for-you & /lookbook",
            },
            {
                "slide_num": 5,
                "clip_idx": 1,
                "eyebrow": "Live Demo 2 of 3 · All 7 In-SQL Gemini AI Functions (/)",
                "title": "Watch All 7 Native ai.* SQL Functions Run Live — Zero AI Glue",
                "sub": "From raw messy free text to structured JSON, allergen gating, 1–10 ranking, Day Plan prose, mood scoring & taglines.",
                "poster": (SHOTS / "09_catalog_enrich_ai.png", "09_catalog_enrich_ai.png", False),
                "cue_cls": "a",
                "cues": [
                    ("0:04", 4.0, "Messy User Note", "Free text: 'love spicy Thai, strictly avoid peanuts!'"),
                    ("0:12", 12.5, "extract+classify+gen", "ai.extract() JSON · ai.classify() tags · ai.generate() Day Plan"),
                    ("0:26", 26.0, "if + rank + sentiment", "Green 'ai.if() ✓' vs Red 'flagged' · ai.rank · mood toast!"),
                    ("0:38", 38.5, "Allergy Safety Gate", "Food cards: ai.if() strict allergen check + ai.rank 9.5/10"),
                    ("0:50", 50.0, "ai.summarize() Trio", "classify + extract JSON + summarize in ONE SQL query!"),
                ],
                "callout": ("Wait — Count Them!", "1) extract  2) classify  3) generate  4) if  5) rank  6) analyze_sentiment  7) summarize — ALL 7 live on AlloyDB Express PG 18.4!"),
                "footer_route": "http://127.0.0.1:8080/ (Studio & AI Enrichment Tab)",
            },
            {
                "slide_num": 6,
                "clip_idx": 2,
                "eyebrow": "Live Demo 3 of 3 · BONUS: Smart Batching (AIFunctionApply)",
                "title": "Side-by-Side Smart Batching Lab: Flat O(1) Scaling & 25× Lower Cost",
                "sub": "Proof that toggling one PostgreSQL flag turns row-by-row LLM loops into a single batched Custom Scan operator.",
                "poster": (SHOTS / "08_smart_batching_explain.png", "08_smart_batching_explain.png", False),
                "cue_cls": "",
                "cues": [
                    ("0:04", 4.0, "Live 50-Row Bench", "Smooth scroll: Smart Batching ON vs OFF + 19 matched pills"),
                    ("0:20", 20.5, "EXPLAIN Proof", "cost=500,029 (ON) vs 6,250,111 (OFF) — 12.5× @ 50, 25× @ 100"),
                    ("0:32", 32.5, "Kitchen Prep Pattern", "Offline 100-row batch -> 29–38.7 ms online reads (~600×!)"),
                    ("0:42", 42.0, "Aarav Batch Audit", "20 ms DB: every batch job + EXPLAIN stored in AlloyDB"),
                    ("0:53", 53.0, "O(1) Scaling Curve", "6/12/36/50 rows = 20.9s flat! Crossover at ~33 rows"),
                ],
                "callout": ("Critical Discovery (F6):", "Wrapping rows in FROM (SELECT ... LIMIT n) silently disables AIFunctionApply! Flat WHERE item_id = ANY(ARRAY[...]) unlocks it reliably."),
                "footer_route": "http://127.0.0.1:8080/ · Smart Batching Lab & /lookbook Audit",
            },
        ],
        # Slide 7: Benchmarks + Track-Specific Friction Log
        "s7_eyebrow": "Proof & Category 5 Friction Log · Tiered Gemini 4 + Smart Batching",
        "s7_title": "O(1) Scaling Curve, Global Pricing Matrix & 5 High-Value Findings",
        "s7_sub": "Zero guessing — we benchmarked 6, 12, 36, 50 & 100 rows plus every Gemini 4 & 3.1 image model live in SQL & Vertex AI.",
        "s7_bench_rows": [
            ["gemini-4-neon (ACTIVE)", "$3 / $15", "3.52 s SQL · 25% < Argon!"],
            ["gemini-4-hydrogen (GA alt)", "$1.50 / $7.50", "4.02 s SQL · free tier avail"],
            ["gemini-4-argon (DEPRECATED)", "$4 / $20", "2.05 s SQL -> Carbon"],
            ["gemini-3.5-flash-lite (ACTIVE)", "Low-cost", "797 ms interactive scalar SQL"],
            ["3.1-flash-lite-image (ACTIVE)", "Image tier", "3.71 s raw (3.1× < old 2.5!)"],
            ["Smart Batch (6/12/36/50 rows)", "Flat O(1)!", "20.9 / 20.8 / 21.0 / 20.97 s"],
            ["50-Row Warm Speedup", "1.51× faster", "20.97 s vs 31.7 s scalar"],
            ["100-Row Smart-Batch Precompute", "25× cost ↓", "42.7 s cold · 500K vs 12.5M"],
        ],
        "s7_explain": (
            "-- VERIFIED EXPLAIN: 100-ROW SMART BATCHING (recommendation_batch_jobs)\n"
            "ON:  Custom Scan (AIFunctionApply)  (cost=500044.06..500045.05 rows=33)\n"
            "       Filter: ai.if(..., model_id => 'gemini-4-neon')  [100 rows]\n"
            "OFF: Index Scan + Filter: ai.if()   (cost=~12,500,000)  => 25× LOWER!\n"
            "\n"
            "-- 50-ROW LIVE LAB (08_smart_batching_explain.png):\n"
            "ON:  Custom Scan (AIFunctionApply)  (cost=500028.86..500029.39)  [12.5× ↓]\n"
            "OFF: Index Scan (item_id = ANY(..)) (cost=0.14..6250111.94)"
        ),
        "s7_friction": [
            ["F16", "HIGH", "model_info_view ONLY listed deprecated gemini-4-argon ($4/$20), hiding cheaper GA neon ($3/$15) & hydrogen.", "Passed model_id=>'gemini-4-neon' directly — zero setup, saved 25%!"],
            ["F5", "HIGH", "AIFunctionApply incurs ~20.0s fixed setup overhead (6 rows=20.9s, 50 rows=20.97s; <1s actual inference).", "Built Adaptive Batching: scalar ≤25 rows, AIFunctionApply >25 rows."],
            ["F6", "HIGH", "Subquery FROM (SELECT ... LIMIT n) silently disables AIFunctionApply and falls back to scalar scan.", "Rewrote as flat single-table WHERE item_id = ANY(ARRAY[...])."],
            ["F3", "HIGH", "Retired gemini-2.5-flash still shown as GOOGLE_AVAILABLE in model_info_view -> HTTP 404.", "Removed all 2.5 references; standardized on 4-neon + 3.5-flash-lite."],
            ["F17", "MEDIUM", "Gemini 4 rejects thinking_level=MINIMAL/NONE & returns empty text on small max_output_tokens; NB3 rejects temp.", "Set thinking_level=LOW + 1536 tokens; omitted temperature on NB3."],
        ],
        # Slide 8: Value & Checklist
        "s8_eyebrow": "Customer Value & Category 2 Submission Summary",
        "s8_title": "Write SQL, Not AI Glue — 25× Lower Planner Cost, 25% Lower Token Spend",
        "s8_sub": "Every SQL analyst can safely run allergy filtering, tagging, ranking & batch enrichment directly inside PostgreSQL governance.",
        "s8_use_cases": [
            ("Nightly Catalog Enrichment at Scale", "Run ai.classify() + ai.extract() + ai.summarize() over thousands of SKUs in ONE SQL job — no Airflow + Python LLM workers to patch."),
            ("Safety-Critical Semantic Filtering", "Enforce dietary, compliance, or policy rules via Smart-Batched ai.if() with full SQL EXPLAIN & auditability inside recommendation_batch_jobs."),
            ("Closed-Loop Customer Sentiment", "Every Like, Save, review, or support note auto-scores with ai.analyze_sentiment() inside the same OLTP transaction."),
            ("Why AlloyDB Express Wins", "All 7 ai.* functions built in · Smart Batching bonus proven · direct Gemini 4 Neon support · 6s setup & $0 idle auto-pause."),
        ],
        "s8_preview_img": (IMGS / "live-benchmarks-chart.png", "live-benchmarks-chart.png", "Measured O(1) Smart Batching Curve (Crossover ~33 Rows)"),
        "s8_preview_img2": (SHOTS / "aarav_lb_06_gallery.png", "aarav_lb_06_gallery.png", "Aarav's 4-Look Cached Try-On Gallery (3.1-flash-lite-image)"),
        "s8_checklist": [
            "Silent Full Video (03:20 — inside 3–5 min rule!): videos/00_cat2_ai_functions_full_silent.mp4",
            "3 Modular Silent Clips: 01_aarav_tryon (1:08) · 02_seven_sql_fns (1:06) · 03_smart_batching_25x (1:06)",
            "Focused 8-Slide Decks: AuraRec_Cat2_AI_Functions.pptx + interactive HTML (Press-N notes)",
            "Plain-English Voice-Over Script: SPEAKER_NOTES_VOICEOVER.md (with Express Bus analogy!)",
            "Bonus Cat. 5 Friction Log: attach repo root FRICTION_LOG.md (F3, F5, F6, F16, F17 + 13 more)",
        ],
        "slide_notes": [
            "Hello! I'm submitting AuraRec's SQL AI Brain for Category 2: AI Functions — including the Smart Batching bonus! Most apps pull data out of PostgreSQL, loop through slow Python LLM calls, and try to write results back. We did the exact opposite: we run ALL SEVEN native Gemini AI functions directly inside AlloyDB Express PostgreSQL 18.4 SQL, accelerate 100-row batches with Smart Batching (25× lower planner cost!), and upgraded cleanly to GA Gemini 4 Neon (25% cheaper than deprecated Argon, zero legacy 2.5!). Let's start by seeing what it feels like for Aarav.",
            "[PLAY VIDEO 1 — 01:08] Meet Aarav in San Francisco (47°F). On '/for-you', AI wrote a clean one-sentence stylist note tailored to his Warm Autumn palette. He taps 'On Me' — and Gemini 3.1 Flash-Lite Image renders Aarav wearing the Cognac Suede jacket right on a San Francisco street! On '/lookbook', notice the 'Smart-Batch AI (100)' button — one click validates 100 catalog rows with ai.if() in SQL. Open the Try-On modal: 3.1-flash-lite-image generates fresh looks in 3.71 seconds (3.1× faster than old 2.5!), with a 3-model live picker right inside the dialog. All 4 of Aarav's looks stay cached in AlloyDB + Cloud Storage for 255 ms warm reloads.",
            "Here are the two big design ideas that make in-SQL AI genuinely practical for real apps. First, Smart Batching — think of the 'Express Bus' analogy. Checking 100 items row-by-row sends 100 tiny taxis to the AI endpoint (~12.5 million planner cost). Turning on one AlloyDB flag puts all 100 items on ONE express bus: Custom Scan (AIFunctionApply) — dropping planner cost 25× and running 6, 12, 36, or 50 rows in a flat ~21 seconds! Second, we combine that with the 'Restaurant Kitchen Prep' pattern (above) and Adaptive Batching: direct scalar SQL (797 ms) for ≤25 interactive rows, Smart Batching for bulk 100-row Top-100 prep offline, so Aarav's clicks take just 29 ms!",
            "Here is every single one of our 7 SQL AI functions and exactly WHERE it powers the UI: (1) ai.extract() pulls structured JSON (colors, fabrics, allergens) from messy user notes; (2) ai.classify() tags Smart Casual / Spicy-Bold; (3) ai.if() is our allergy & weather safety gate (and runs in 100-row Smart Batching!); (4) ai.rank() scores picks 1–10; (5) ai.generate() writes the full personalized Day Plan; (6) ai.analyze_sentiment() tags every Like/Save/Skip right inside the OLTP feedback write; and (7) ai.summarize() writes editorial taglines! Look at the bottom SQL — zero LangChain, zero JSON parsing boilerplate, pure PostgreSQL 18.",
            "[PLAY VIDEO 2 — 01:06] Let's watch all 7 SQL AI functions execute live on Google Cloud. First, we upload a photo and a messy note: 'love spicy Thai, strictly avoid peanuts!'. Right away you see ai.extract() JSON pills, ai.classify() Style & Cuisine tags, and ai.generate() writing a cohesive personalized Day Plan. Scroll down to outfits: ai.if() passes matching items in green and FLAGS an unsuitable outfit in red, ai.rank() scores 7.5/10, and clicking Like fires ai.analyze_sentiment() = 'positive' live! Scroll to food: strict allergen gating + ai.rank() 9.5/10. Finally, open AI Enrichment: ai.classify() + ai.extract() JSON + ai.summarize() tagline — three Gemini functions in ONE single SQL SELECT!",
            "[PLAY VIDEO 3 — 01:06] Now for the Smart Batching bonus! On our Smart Batching Lab, we evaluate 50 catalog rows with enable_ai_function_acceleration ON versus OFF — exact same SQL! Look at the side-by-side EXPLAIN: ON uses Custom Scan (AIFunctionApply) at cost 500,029; OFF uses row-by-row Index Scan at 6,250,111 — 12.5× lower at 50 rows, and 25× lower at 100 rows! Combined with Kitchen Prep, offline batching gives Aarav 29 ms storefront reads, and every batch job + EXPLAIN plan is audited inside AlloyDB (20 ms query). Look at our measured scaling curve: 6, 12, 36, and 50 rows are completely flat at ~20.9 seconds, crossing over scalar around 33 rows!",
            "Here's the full empirical matrix we verified live on Dec 14, 2026 — including every Gemini 4 tier (`neon` at $3/$15 is 25% cheaper than deprecated `argon` at $4/$20, and `hydrogen` is $1.50/$7.50!). Notice our 5 biggest AI-function Friction Log discoveries on the right: F16 (model_info_view only listed deprecated Argon, hiding cheaper GA Neon — yet Neon worked directly in SQL with zero create_model()!), F5 (~20s fixed batch startup overhead -> Adaptive Batching), F6 (subquery LIMIT silently kills AIFunctionApply!), F3 (retired 2.5-flash still listed -> 404), and F17 (Gemini 4 thinking_level=LOW + 1536 token floor). That's real engineering telemetry for the AlloyDB AI team.",
            "Bottom line: AlloyDB Express turns every SQL engineer into an AI engineer — no glue pipelines, full governance, 25× lower batch planner cost, 25% cheaper Gemini 4 Neon tokens, and $0 idle auto-pause. Inside this folder you have the 3-minute-20-second silent video, 3 short focused clips, this deck, plain-English voice-over script, and our Friction Log. Thank you — happy to toggle Smart Batching live!",
        ],
        "glossary": [
            ("`google_ml_integration`", "AlloyDB AI SQL extension", "Adds `ai.if()`, `ai.rank()`, `ai.extract()`, `ai.classify()`, `ai.generate()`, `ai.summarize()`, `ai.analyze_sentiment()` straight into SQL."),
            ("Smart Batching (`AIFunctionApply`)", '"A-I Function Apply"', "Like an express bus: sends 100 rows to Gemini in one parallel batch instead of 100 separate calls."),
            ("Adaptive Batching", "AuraRec design pattern", "Uses fast direct SQL (797 ms) for ≤25 rows, and Smart Batching for >25 bulk rows (crossover ~33 rows)."),
            ("O(1) Scaling", '"Big-O of one" (flat time)', "6, 12, 36, and 50 rows ALL took ~20.9 seconds — practically zero extra time per added row!"),
            ("`gemini-4-neon`", "GA Gemini 4 tier ($3/$15)", "25% cheaper than deprecated `gemini-4-argon` ($4/$20); works directly in SQL with no `create_model()`."),
            ("`gemini-3.1-flash-lite-image`", "Fast Virtual Try-On model", "Generates realistic Try-On renders in 3.71s raw — 3.1× faster than removed Gemini 2.5 (11.4s)."),
        ],
        "vo_lines": [
            [
                "Welcome to AuraRec's SQL AI Brain — showing all 7 AlloyDB AI functions, the Smart Batching bonus, and Virtual Try-On!",
                "First, the shopper experience: Aarav opens '/for-you' on a cool 47-degree morning in San Francisco. Notice the natural plain-English styling explanation tailored to his Warm Autumn colors.",
                "He taps 'On Me' — right inside the card, Gemini 3.1 Flash-Lite Image renders Aarav wearing the exact Cognac Suede jacket on a cobblestone San Francisco street!",
                "In our Admin Lookbook, look at the purple button on the right: 'Smart-Batch AI (100)'. One click runs a 100-row ai.if() validation directly inside AlloyDB Express!",
                "Open the Before/After Try-On modal: fresh renders run in 3.71 seconds (3.1× faster than old Gemini 2.5), and you can switch across 3 image models right from the dropdown.",
                "Aarav's 4-Look Gallery caches every Try-On render in AlloyDB + Cloud Storage so repeat opens load in 255 ms warm!",
                "One tap switches to the Olive Waxed Field Jacket (92% match) — with zero legacy Gemini 2.5 anywhere in our stack.",
            ],
            [
                "Now let's watch ALL SEVEN built-in Gemini AI functions execute natively inside PostgreSQL 18 SQL.",
                "We upload a flatlay photo and type a messy natural-language note: 'love spicy Thai, strictly avoid peanuts!'",
                "Watch the top of the result: (1) ai.extract() pulls clean structured JSON (jewel-tone, breathable, avoid peanuts), (2) ai.classify() tags Smart Casual and Spicy/Bold, and (3) ai.generate() writes a complete personalized Day Plan — all in SQL!",
                "On the dress cards: (4) ai.if() marks suitable outfits with a green check and flags an unsuitable one in red! (5) ai.rank() scores 7.5/10! And look at the bottom-right toast: clicking Like triggered (6) ai.analyze_sentiment() = 'positive'!",
                "On food cards, ai.if() acts as a strict allergen safety gate while ai.rank() elevates exact matches to 9.5/10.",
                "Now switch to Catalog Enrichment for function #7: ai.summarize() writes crisp marketing taglines right beside ai.classify() and ai.extract() JSON — three Gemini calls inside ONE single SQL query!",
            ],
            [
                "Finally, our Smart Batching bonus proof — turning 100 slow row-by-row AI calls into one parallel express bus.",
                "In our live Smart Batching Lab, we check 50 catalog rows with one flag toggled: enable_ai_function_acceleration ON versus OFF — zero SQL changes! Notice 19 matching items returned in one shot.",
                "Zoom in on the PostgreSQL EXPLAIN plan: ON plans Custom Scan (AIFunctionApply) at cost 500,029. OFF plans row-by-row Index Scan at 6,250,111 — 12.5× lower at 50 rows, and 25× lower at 100 rows!",
                "Combined with our Restaurant Kitchen Prep pattern, we run Smart Batching offline so Aarav's storefront opens in 29 to 38.7 ms — roughly 600× faster than live request-time AI.",
                "Every batch run, its exact SQL EXPLAIN, and every Try-On model is recorded in AlloyDB's Audit Dashboard, readable in 20 milliseconds.",
                "And here's our favorite benchmark: 6, 12, 36, and 50 rows all run in a flat ~20.9 seconds! Because setup is ~20s, our Adaptive Batching uses fast scalar SQL (797 ms) below 25 rows and Smart Batching above — cutting 100-row planner cost 25×. Thank you!",
            ],
        ],
        "live_steps": [
            "Open `http://127.0.0.1:8080/for-you` → click **✨ On Me** on Aarav's Cognac Suede card.",
            "Open `http://127.0.0.1:8080/lookbook` → click **Aarav** → open a Try-On modal (point at `gemini-3.1-flash-lite-image` & 3-model picker) → point at **`⚡ Smart-Batch AI (100)`** button.",
            "Open `http://127.0.0.1:8080/` → click **Smart Batching & AI Enrichment** tab → click **Run Smart Batching Bench** → compare **ON (`AIFunctionApply`, 500K)** vs **OFF (6.25M)** EXPLAIN plans!",
            "Scroll down → click **Enrich Catalog (Dry Run)** → show `ai.classify()` + `ai.extract()` JSON + `ai.summarize()` in 1 SQL query.",
            "Click **Recommend Studio** → click Like on any card → point at the live `ai.analyze_sentiment() = \"positive\"` toast!",
        ],
        "qna": [
            ("Why didn't 6 rows run faster with Smart Batching ON?", "Our benchmark (F5) revealed a ~20.0s fixed channel-setup cost per `AIFunctionApply` op — 6 rows = 20.9s, 50 rows = 20.97s (<1s actual parallel inference!). So scalar wins below ~33 rows and Smart Batching dominates above (1.51× faster warm at 50 rows, ~3× est. at 100)."),
            ("How did you ensure PostgreSQL actually picks `AIFunctionApply`?", "Crucial catch (F6): wrapping rows in `FROM (SELECT ... LIMIT n)` silently disables Smart Batching! Using a flat single-table `WHERE item_id = ANY(ARRAY[...])` guarantees `Custom Scan (AIFunctionApply)` every time."),
            ("Did you have to run `google_ml.create_model()` for `gemini-4-neon`?", "No! Even though `model_info_view` only listed deprecated `gemini-4-argon` ($4/$20) — which we reported as F16 — passing `model_id => 'gemini-4-neon'` directly in SQL worked out of the box and saves 25% ($3/$15)!"),
            ("Why keep `gemini-3.5-flash-lite` for interactive scalar SQL instead of `gemini-4-neon` everywhere?", "Speed! `gemini-3.5-flash-lite` runs scalar `ai.if()` in `797 ms` vs `3.52 s` for `gemini-4-neon` (4.4× faster for interactive clicks), while `gemini-4-neon` handles high-quality vision color analysis and bulk offline SQL."),
            ("Did you completely remove Gemini 2.5?", "Yes — zero `gemini-2.5` anywhere in code, `.env`, or DB. Old `gemini-2.5-flash` actually returned 404 (F3), and switching Try-On to `3.1-flash-lite-image` dropped latency from `11.4s` to `3.71s` (3.1× faster!)."),
            ("Do you also support `ai.forecast()`?", "We used all 7 semantic/generative AI functions (`extract`, `classify`, `if`, `rank`, `generate`, `analyze_sentiment`, `summarize`) because they fit lifestyle styling & allergen safety; `ai.forecast()` is a natural next step over our 50K Iceberg time-series!"),
        ],
    },

    # =========================================================================
    # CATEGORY 3: DIRECT APACHE ICEBERG ACCESS
    # =========================================================================
    {
        "slug": "03-apache-iceberg",
        "num": 3,
        "base_name": "AuraRec_Cat3_Apache_Iceberg",
        "short_label": "Cat 3 · Apache Iceberg",
        "badge": "ALLOYDB EXPRESS HACKATHON  ·  CATEGORY 3: DIRECT APACHE ICEBERG ACCESS (+ CAT 5)",
        "brand_title": "AuraRec AI · Iceberg HTAP",
        "hero_tagline": "Zero-ETL Live Joins Over 50,000 Cloud Storage Iceberg Parquet Events — Inside Operational SQL",
        "hero_desc": (
            "Two live Apache Iceberg v2 tables on GCS (50,000 interaction events + 1,560 regional trends) "
            "read straight from Cloud Storage via USING iceberg + AlloyDB's 400 MB Columnar Engine — "
            "joined live with operational PostgreSQL tables in 583.7 ms to boost Aarav's real-time picks."
        ),
        "accent_hex": "#38bdf8",
        "accent_light": "#7dd3fc",
        "accent2_hex": "#14b8a6",
        "accent2_light": "#5eead4",
        "accent_rgb": (56, 189, 248),
        "accent_light_rgb": (125, 211, 252),
        "accent2_rgb": (20, 184, 166),
        "accent_cls": "b",
        "live_strip": "LIVE (us-west1 · rev 00006-jb4): 51,560 GCS Iceberg v2 Rows · 301.5 ms Agg · 583.7 ms 3-Way HTAP Join · 400 MB Columnar · Zero ETL",
        "hero_img_top": (SHOTS / "10_iceberg_htap_trends.png", "10_iceberg_htap_trends.png", False, "LIVE: 50,000 GCS Rows · 583.7 ms 3-Way Join · #1 Espresso Overshirt (81.6% CTR)"),
        "hero_img_bot": (SHOTS / "aarav_lb_07_austin_trip.png", "aarav_lb_07_austin_trip.png", False, "Aarav Austin Summit (66°F): 890 Live Iceberg Cohort Events!"),
        "walkthrough": [
            ("DEMO 1", "Aarav Trends", "UI lift badges", 1),
            ("CONCEPT", "Library Analogy", "Zero-ETL HTAP", 2),
            ("FEATURES", "USING iceberg", "DDL + SQL join", 3),
            ("DEMOS 2–3", "Travel & 50K Join", "583.7 ms live", 4),
        ],
        # Slide 3: Concept & Architecture
        "s3_eyebrow": "Concept & Architecture · The Public Library Zero-ETL Analogy",
        "s3_title": "Read 50,000 Parquet Rows Straight Off GCS — No ETL, No Copies, No Lag",
        "s3_sub": "Keep fast everyday data in AlloyDB OLTP, keep huge shared history in open Iceberg v2 on Cloud Storage — join BOTH live in one SQL query!",
        "s3_diagram": (IMGS / "iceberg-htap-diagram.jpg", "iceberg-htap-diagram.jpg", "Direct Apache Iceberg v2 (Snappy Parquet on GCS) -> AlloyDB Columnar Engine (400 MB) -> Live 3-Way HTAP Join w/ OLTP"),
        "s3_cards": [
            ("The Old Way: Slow, Stale ETL", "#f59e0b", "Normally your clickstream history sits in a GCS lakehouse while your app lives in Postgres. Merging them meant nightly Spark/Dataflow ETL jobs, duplicate storage bills, schema drift & 24-hour-stale 'Trending' badges."),
            ("Public Library Analogy", "#38bdf8", "Instead of photocopying 50,000 books onto your desk every night, AlloyDB Express walks straight to the GCS shelf (USING iceberg), flips right to the right city/season chapter (predicate pushdown), and quotes it live!"),
            ("Clean Two-Tier Storage Split", "#14b8a6", "AlloyDB OLTP (9 tables): live catalog, Aarav's profile, trips, Top-100, cached Try-Ons & fresh clicks. GCS Iceberg (2 tables): 50,000 interactions (1.0 MB Parquet) + 1,560 seasonal trends (39 KB Parquet) — shared openly w/ BigQuery & Spark!"),
            ("Real Customer Payoff", "#10b981", "When Aarav switches from San Francisco (47°F winter) to Austin (66°F spring) or plans Tokyo, AlloyDB queries that exact cohort slice from GCS (797 -> 890 events) and refreshes his Top-100 in 0.94–1.30s — zero ETL!"),
        ],
        "s3_kpis": [
            ("51,560", "Zero-Copy GCS Rows", "50K events + 1,560 trends", "b"),
            ("301.5 ms", "50K Filtered Agg", "513 ms full COUNT(*)", "g"),
            ("583.7 ms", "3-Way HTAP Join", "Iceberg + Catalog + OLTP", "p"),
            ("0 ETL", "Sync Jobs Needed", "400 MB Columnar Engine", "a"),
        ],
        # Slide 4: Features & WHERE Used
        "s4_eyebrow": "Direct Apache Iceberg Features · Exact Screen-to-SQL Mapping",
        "s4_title": "Every Iceberg & Columnar Feature — And WHERE Aarav Sees It",
        "s4_sub": "Standard PostgreSQL CREATE TABLE ... USING iceberg pointing at gs://pso-query-benchmark-aurarec-usw1/iceberg/.",
        "s4_rows": [
            ["USING iceberg\n(iceberg_user_interactions)", "50,000 historical views, likes, saves & purchases (1.0 MB v2 Snappy Parquet, Avro manifests, 0 delete files).", "50,000 past shopper receipts kept in cheap GCS.", "Aarav Lookbook ('797 SF / 890 Austin / 831 CHI events') · / Iceberg tab", "301.5 ms filtered agg\n513 ms COUNT(*)"],
            ["USING iceberg\n(iceberg_regional_trends)", "1,560 pre-aggregated city × season × style × age cohort trend scores & demand indexes (39 KB Parquet).", "Seasonal fashion & dining trend almanac.", "'Trending in San Francisco' · '+26% to +56.5% Surging' badges", "Zero copies in PG\nOpen Iceberg v2"],
            ["Columnar Engine\n(400 MB Express Cache)", "Scans only needed Parquet columns (city, season, item_id, event_type) using vectorized columnar reads.", "Reading only the 'Total' column of a spreadsheet.", "Transparently accelerates every Iceberg SELECT & HTAP join", "Fixed 400 MB flag\n(no force-load: F14!)"],
            ["Predicate Pushdown\n(iceberg_predicate_pushdown)", "Pushes city='Austin, TX' AND season='spring' down to skip irrelevant Parquet row groups immediately.", "Jumping straight to Chapter 4 via the tabs.", "Instant travel cohort switch (SF -> Austin -> Chicago -> Tokyo)", "0.94–1.30 s full\ntravel recompute"],
            ["Live 3-Way HTAP Join\n(Iceberg + 2 OLTP Tables)", "Joins GCS Iceberg 50K + live catalog_items + live user_feedback (clicks from 2 seconds ago!) in 1 query.", "Blending 5-year history with what sold just now.", "/ Iceberg HTAP right table (#1 Espresso Overshirt 81.6% CTR!)", "583.7 ms live\n3-way SQL join"],
            ["Per-Cluster SA IAM\n(UBLA + PAP + CSEK-off)", "Least-privilege roles/storage.objectViewer granted directly to cluster service account on private GCS bucket.", "Read-only library card for one database only.", "Secured gs://pso-query-benchmark-aurarec-usw1 (us-west1)", "Auto-discovered\n(Friction Log F12)"],
        ],
        "s4_sql": (
            "-- 1) ATTACH ZERO-ETL APACHE ICEBERG v2 TABLE ON GCS (db/03_iceberg_tables.sql — zero data copied!):\n"
            "CREATE TABLE iceberg_user_interactions (event_id BIGINT NOT NULL, item_id TEXT NOT NULL, domain TEXT NOT NULL, city TEXT NOT NULL,\n"
            "  season TEXT NOT NULL, age_band TEXT NOT NULL, event_type TEXT NOT NULL, spend_usd DOUBLE PRECISION NOT NULL, event_ts TIMESTAMPTZ NOT NULL)\n"
            "USING iceberg WITH (uri = 'gs://pso-query-benchmark-aurarec-usw1/iceberg/user_interaction_history');\n"
            "-- 2) LIVE 3-WAY HTAP JOIN (583.7 ms! GCS Iceberg 50K + Operational catalog_items + Real-Time user_feedback):\n"
            "SELECT c.title, COUNT(i.event_id) AS iceberg_events,\n"
            "       ROUND(100.0 * COUNT(*) FILTER (WHERE i.event_type <> 'impression') / COUNT(*), 1) AS ctr_pct,\n"
            "       ROUND(SUM(i.spend_usd)::numeric, 0) AS hist_rev, COUNT(DISTINCT f.feedback_id) AS live_oltp_fb\n"
            "FROM iceberg_user_interactions i JOIN catalog_items c USING(item_id) LEFT JOIN user_feedback f USING(item_id)\n"
            "WHERE i.city = 'Austin, TX' AND i.season = 'winter' GROUP BY c.title ORDER BY ctr_pct DESC LIMIT 10;"
        ),
        # Video slides (2, 5, 6)
        "video_slides": [
            {
                "slide_num": 2,
                "clip_idx": 0,
                "eyebrow": "Live Demo 1 of 3 · Iceberg Signals Inside Aarav's Live App",
                "title": "Meet Aarav: How 50,000 GCS Parquet Rows Power Real UI Badges",
                "sub": "Watch lakehouse history come alive as simple 'Trending in San Francisco', '+50% · 64% CTR' & 'Iceberg Surging' pills — silent clip for your voice-over.",
                "poster": (SHOTS / "aarav_lb_02_cards_links.png", "aarav_lb_02_cards_links.png", False),
                "cue_cls": "b",
                "cues": [
                    ("0:04", 4.0, "Trending Badge", "/for-you: 'Trending in San Francisco' comes straight from GCS!"),
                    ("0:14", 13.5, "Today's Plan", "Wear + Eat + Do all boosted by real winter-SF cohort demand"),
                    ("0:23", 23.0, "797 Cohort Events", "/lookbook banner + 1-click 'Iceberg Surging' filter pill"),
                    ("0:34", 34.5, "Card Lift & CTR", "Live badges: '+26% · 37% CTR' & '+50% · 64% CTR' per outfit"),
                    ("0:47", 47.0, "Ranked #1–#100", "45 ms DB: dedicated ICEBERG LIFT column (+48%, +26%)"),
                ],
                "callout": ("Notice the Connection:", "The exact same lakehouse Parquet files stay open in GCS for BigQuery/Spark analytics — zero duplicate copy jobs required for the storefront!"),
                "footer_route": "http://127.0.0.1:8080/for-you & /lookbook",
            },
            {
                "slide_num": 5,
                "clip_idx": 1,
                "eyebrow": "Live Demo 2 of 3 · Dynamic City Cohorts & Travel Refresh",
                "title": "Switch Cities -> Predicate Pushdown Slices a New Iceberg Cohort Live",
                "sub": "From San Francisco (797 events) to Austin Summit (890 events) to Tokyo — zero-ETL recompute in 0.94–1.30s with full audit.",
                "poster": (SHOTS / "aarav_lb_07_austin_trip.png", "aarav_lb_07_austin_trip.png", False),
                "cue_cls": "",
                "cues": [
                    ("0:04", 4.0, "SF Home Cohort", "47°F winter · 797 Iceberg cohort events (29 ms DB read)"),
                    ("0:14", 13.5, "Austin Summit Trip", "66°F spring · 1-click switch -> 890 Austin cohort events!"),
                    ("0:26", 26.5, "Add Future Travel", "Tokyo / any GPS -> re-joins GCS Iceberg live in ~1 sec"),
                    ("0:38", 38.5, "20 ms Audit Log", "Chicago 0.94s (831) · Austin 1.02s (890) · SF 1.30s (797)"),
                    ("0:51", 51.0, "Commerce Modal", "'+26.4% Iceberg Lift' next to Try-On & 4 online stores"),
                ],
                "callout": ("Zero-ETL Travel Math:", "Each trip refreshes 120 items against 50K GCS Iceberg rows + live weather + atomic 100-row insert in 0.94s–1.30s — no ETL wait!"),
                "footer_route": "http://127.0.0.1:8080/lookbook (Travel Switch & Audit)",
            },
            {
                "slide_num": 6,
                "clip_idx": 2,
                "eyebrow": "Live Demo 3 of 3 · Live 50K Direct Iceberg HTAP Join & EXPLAIN",
                "title": "583.7 ms Live 3-Way Join: GCS Parquet + Catalog + Live Feedback",
                "sub": "Inspect both USING iceberg tables, Aarav's #1 Espresso Overshirt (81.6% CTR!), live Hash Left Join EXPLAIN & Columnar flags.",
                "poster": (SHOTS / "10_iceberg_htap_trends.png", "10_iceberg_htap_trends.png", False),
                "cue_cls": "b",
                "cues": [
                    ("0:04", 4.0, "HTAP Architecture", "GCS Iceberg v2 Parquet -> Columnar Engine -> PG OLTP"),
                    ("0:13", 13.0, "583.7 ms Live Join!", "#1 Espresso Overshirt: 49 events · 81.6% CTR · $672 rev!"),
                    ("0:28", 28.0, "Full Page Scroll", "Both Iceberg tables + regional trends (+66.2%) + system flags"),
                    ("0:42", 42.0, "Live Food Boost", "'+56.5% · 72% across 25 events' + fresh OLTP sentiment!"),
                    ("0:52", 52.0, "SQL EXPLAIN Join", "Hash Left Join on ic.cohort_ctr, it.trend_lift_pct & feedback"),
                    ("1:01", 61.0, "Columnar Flags", "columnar_engine=on (400 MB) + iceberg_reads + pushdown"),
                ],
                "callout": ("Look at Row #1!", "In the live 3-way HTAP join, #1 is literally Aarav's own Espresso Tech-Wool Overshirt — 49 Iceberg events, 81.6% CTR, $672 historical revenue!"),
                "footer_route": "http://127.0.0.1:8080/ · Direct Iceberg HTAP & System Tab",
            },
        ],
        # Slide 7: Benchmarks + Track-Specific Friction Log (Features CRITICAL F14!)
        "s7_eyebrow": "Proof & Category 5 Friction Log · Critical 1-vCPU Iceberg Discovery!",
        "s7_title": "Verified Zero-ETL Iceberg Latencies + Our #1 Critical Bug Report (F14)",
        "s7_sub": "Every latency measured directly against gs://pso-query-benchmark-aurarec-usw1 in us-west1 — zero data imported into Postgres!",
        "s7_bench_rows": [
            ["iceberg_user_interactions (GCS)", "50,000 rows", "1.0 MB v2 Snappy Parquet"],
            ["iceberg_regional_trends (GCS)", "1,560 rows", "39 KB v2 Snappy Parquet"],
            ["50K Filtered Aggregate (city/season)", "301.5 ms", "Predicate pushdown + Columnar"],
            ["Full Table COUNT(*) Over GCS", "513 ms", "Direct v2 manifest/Parquet read"],
            ["Live 3-Way HTAP Join (Iceberg+2 PG)", "583.7 ms", "50K + catalog_items + feedback"],
            ["Chicago Trip Recompute (831 ev)", "0.94 s", "944.5 ms incl. 100-row write"],
            ["Austin Trip Recompute (890 ev)", "1.02 s", "1,016.4 ms incl. 100-row write"],
            ["SF Home Recompute (797 ev)", "1.30 s", "1,301.3 ms -> 29 ms online read"],
        ],
        "s7_explain": (
            "-- REQUIRED INSTANCE FLAGS (verified live on aurarec-primary):\n"
            "google_columnar_engine.enabled = on                      -- fixed 400 MB on Express\n"
            "google_columnar_engine.enable_iceberg_reads = on\n"
            "google_columnar_engine.enable_iceberg_predicate_pushdown = on\n"
            "\n"
            "-- LIVE EXPLAIN HTAP JOIN (06_live_sql_and_explain.png):\n"
            "-> Hash Left Join (c.domain=it.domain AND c.category=it.category)  [iceberg_regional_trends]\n"
            "  -> Hash Left Join (c.item_id = ic.item_id)                       [iceberg_user_interactions]\n"
            "    -> + SUM(user_feedback live OLTP events: like/save/purchase)   [3-way HTAP!]\n"
            "-- GCS URI: gs://pso-query-benchmark-aurarec-usw1/iceberg/* (0 delete files, v2)"
        ),
        "s7_friction": [
            ["F14", "CRITICAL", "google_columnar_engine_add(iceberg, force_foreground=>true) spawns 2 workers on 1-vCPU Express, wedges PG (state stays READY!) & fails restart!", "Skip force_foreground! Normal SELECT already uses Columnar Engine (301.5 ms). Full C++ logs & op IDs in FRICTION_LOG.md."],
            ["F12", "HIGH", "Direct Iceberg authenticates as per-cluster SA (c-...@gcp-sa-alloydb), NOT project agent service-<NUM>@ (caused 403).", "Auto-discover via gcloud clusters describe --format='value(serviceAccountEmail)'."],
            ["F13", "MEDIUM", "Iceberg NOT NULL schema parity is deferred until SELECT time — CREATE TABLE succeeded then queries failed!", "Match NOT NULL strictly against Iceberg required=true Avro fields in DDL."],
            ["F15", "LOW", "Enabling google_columnar_engine.enable_iceberg_reads triggered a ~55s warm-pool flag restart; no CLI flags list (F11).", "Provision flags up-front in create_express.py; verify via SHOW commands."],
        ],
        # Slide 8: Value & Checklist
        "s8_eyebrow": "Customer Value & Category 3 Submission Summary",
        "s8_title": "Operational Speed Meets Open Lakehouse Scale — Zero ETL Forever",
        "s8_sub": "Keep petabyte-ready history in open Apache Iceberg on Cloud Storage while giving every app instant HTAP joins inside PostgreSQL.",
        "s8_use_cases": [
            ("Real-Time Personalization Without ETL", "Join months of GCS clickstream history (50K+ -> billions of rows) with live product stock & clicks from 2 seconds ago inside one SQL query."),
            ("Multi-Engine Open Lakehouse (No Lock-In)", "Write Iceberg v2 Parquet once from Spark, Dataflow, or BigQuery — query the EXACT same files live in AlloyDB Express with zero duplication."),
            ("Dynamic Pricing, Fraud & Travel Apps", "Predicate pushdown slices just the customer's city, season, or risk cohort on demand — 301.5 ms aggregates without importing cold data into SSD!"),
            ("Why AlloyDB Express Wins", "Native USING iceberg in PG 18.4 · 400 MB Columnar Engine built in · 6s setup · auto-pauses to $0 idle · seamless HA upgrade."),
        ],
        "s8_preview_img": (SHOTS / "aarav_lb_09_audit.png", "aarav_lb_09_audit.png", "Aarav Audit (20 ms DB): CHI 0.94s · ATX 1.02s · SF 1.30s"),
        "s8_preview_img2": (SHOTS / "11_system_introspection.png", "11_system_introspection.png", "Live PG 18.4 Columnar Engine & Iceberg Read Flags Verified"),
        "s8_checklist": [
            "Silent Full Video (03:10 — inside 3–5 min rule!): videos/00_cat3_apache_iceberg_full_silent.mp4",
            "3 Modular Silent Clips: 01_aarav_trends (1:00) · 02_travel_cohorts (1:02) · 03_50k_htap_join (1:08)",
            "Focused 8-Slide Decks: AuraRec_Cat3_Apache_Iceberg.pptx + interactive HTML (Press-N notes)",
            "Plain-English Voice-Over Script: SPEAKER_NOTES_VOICEOVER.md (with Library analogy!)",
            "Bonus Cat. 5 Friction Log: attach repo root FRICTION_LOG.md (CRITICAL F14 + F12/F13/F15!)",
        ],
        "slide_notes": [
            "Hello! I'm submitting AuraRec Lakehouse HTAP for Category 3: Direct Apache Iceberg Access. Every real recommendation engine hits the same wall: live data (users, products, clicks from 2 seconds ago) lives in PostgreSQL, while massive historical clickstreams live in a Cloud Storage data lake. Usually merging them requires fragile nightly ETL pipelines and duplicate storage. With AlloyDB Express's Direct Apache Iceberg Access, we read 50,000+ Iceberg v2 Parquet rows straight off Cloud Storage — zero ETL, zero copies — and join them live with operational PostgreSQL tables in 583.7 milliseconds! Let's see how that shows up for Aarav first.",
            "[PLAY VIDEO 1 — 01:00] Meet Aarav in San Francisco (47°F). On his calm '/for-you' page, see that emerald pill in the corner — 'Trending in San Francisco'? That wasn't hardcoded or ETL'd; it comes directly from Apache Iceberg v2 Parquet files sitting in Google Cloud Storage! Every item in his 'Today's Plan' trio is boosted by real cohort demand. Now open the Admin Lookbook: right in the header it shows 'Iceberg HTAP (797 cohort events)' plus a one-click 'Iceberg Surging' filter pill. Look at the shoppable cards — real lakehouse lift and CTR badges right next to Buy links (+26% / 37% CTR, +50% / 64% CTR), and in Ranked List (#1–#100), every row shows its Iceberg lift in 45 ms DB!",
            "Here's the simplest way to explain Direct Apache Iceberg Access — think of a Public Library. The old ETL way is like photocopying 50,000 books onto your desk every single night: slow, expensive, and already out of date by morning! With AlloyDB Express, we simply point a PostgreSQL table at our Cloud Storage bucket using `USING iceberg`. AlloyDB acts like a smart reader: it opens the book straight off the shelf, jumps directly to the right city and season chapter using predicate pushdown, scans only the columns it needs inside the 400 MB Columnar Engine, and merges it with live clicks from 2 seconds ago. Plus those open Parquet files stay 100% shareable with BigQuery and Spark!",
            "Here is our exact Iceberg configuration and WHERE each feature shows up: We host two live Iceberg v2 Snappy Parquet tables (with Avro manifests and zero delete files) in a private us-west1 GCS bucket: `iceberg_user_interactions` (50,000 rows, 1.0 MB) and `iceberg_regional_trends` (1,560 rows, 39 KB). We enable three flags: the 400 MB Columnar Engine, `enable_iceberg_reads`, and `enable_iceberg_predicate_pushdown`, secured via read-only IAM on the cluster's own service account. Look at the real SQL at the bottom — standard `CREATE TABLE ... USING iceberg`, then a completely ordinary 3-way JOIN across GCS Iceberg, `catalog_items`, and live `user_feedback`!",
            "[PLAY VIDEO 2 — 01:02] One of the coolest things about zero-ETL Iceberg is watching the cohort slice shift when a user travels. At home in San Francisco (47°F winter), Aarav's picks are backed by 797 winter-SF Iceberg cohort events. Click once onto his Austin, TX Summit trip (66°F mild spring): instantly the active cohort shifts to 890 Austin Iceberg events and surfaces local Austin conference & dining favorites! Tap 'Plan Future Travel' — enter Tokyo or any city, and AlloyDB queries GCS Iceberg live and writes a brand-new Top-100 in around one second. Check the Audit Log (20 ms DB): Chicago took 0.94s, Austin 1.02s, SF 1.30s — zero ETL batch pipelines! And even the Virtual Try-On modal displays '+26.4% Iceberg Lift' right above the 4 store links.",
            "[PLAY VIDEO 3 — 01:08] Now let's look directly under the hood at the live 50K Iceberg HTAP tab! First, the architecture diagram: GCS Parquet -> USING iceberg -> 400 MB Columnar Engine -> live PG OLTP join. Now the real live screen: 50,000 zero-ETL rows · 583.7 ms 3-way HTAP join · 400 MB Columnar Engine! Look at Row #1 in the Live HTAP Join table on the right: 'Espresso Tech-Wool Overshirt & Terracotta Tee' — 49 Iceberg events, 81.6% CTR, $672 historical revenue — that's literally one of Aarav's own Try-On outfits! Scroll down to inspect all seasonal trends (+66.2% surging) and live database flags. Then see the '+56.5% · 72% engagement' boost fused with fresh OLTP sentiment, and verify the real PostgreSQL EXPLAIN showing Hash Left Joins on both Iceberg tables!",
            "Here are our verified live GCS measurements — remember, ZERO of those 51,560 rows live inside PostgreSQL storage: 301.5 ms for a 50K filtered aggregate, 513 ms full `COUNT(*)`, 583.7 ms for our live 3-way HTAP join, and 0.94s–1.30s for complete city-travel recomputation! Also don't miss our Category 5 Friction Log on the right — we hit a CRITICAL production-grade bug (F14) while stress-testing Iceberg on 1-vCPU Express: calling `google_columnar_engine_add(..., force_foreground=>true)` spawns 2 workers, wedges Postgres while status still reads READY, and blocks restarts! Our workaround — simply skip force-load because normal SELECT already uses the Columnar Engine at 301.5 ms — plus F12 (per-cluster SA IAM) and F13 (deferred NOT NULL parity) are fully documented with C++ logs and GCP op IDs!",
            "To summarize: Direct Apache Iceberg Access on AlloyDB Express eliminates an entire layer of ETL infrastructure. Store shared open Parquet history once in Cloud Storage, join it live with operational PostgreSQL transactions in half a second, spin it up in 6 seconds, and pay $0 when idle. This folder includes our full 3-minute-10-second silent video, 3 short clips, this deck, plain-English voice-over script, and we've attached our Friction Log with CRITICAL finding F14. Thank you — happy to run a live Iceberg query for any city and season!",
        ],
        "glossary": [
            ("Apache Iceberg (`USING iceberg`)", '"Ice-berg" open table format', "An open way to store huge analytics tables as Parquet files in Cloud Storage — readable by BigQuery, Spark AND AlloyDB."),
            ("Parquet (v2 Snappy)", '"Par-kay"', "Compressed column-oriented file format — stores 50,000 rows in just 1.0 MB!"),
            ("Zero-ETL", '"Zero E-T-L" (Extract-Transform-Load)', "No nightly copying jobs! AlloyDB reads the GCS files straight off the shelf like a library book."),
            ("HTAP (3-Way Join)", '"H-tap" (Hybrid Transactional + Analytical)', "Mixing huge historical analytics (50K Iceberg) with live operational rows (catalog + clicks from 2 seconds ago) in ONE SQL query."),
            ("Columnar Engine (400 MB)", "Fixed cache on Express", "Reads only the columns a query actually needs (instead of entire rows) for fast analytics."),
            ("Predicate Pushdown", "Smart chapter-skipping", "Sends filters like `city='Austin'` straight into the Parquet reader to skip unrelated data immediately."),
        ],
        "vo_lines": [
            [
                "Welcome to AuraRec Lakehouse HTAP — showing zero-ETL Direct Apache Iceberg Access on AlloyDB Express!",
                "Let's start with what Aarav sees on '/for-you' in San Francisco. That simple 'Trending in San Francisco' badge comes straight from 50,000 Apache Iceberg Parquet rows living in Cloud Storage — never copied into Postgres!",
                "Every piece of his 'Today's Plan' — outfit, Saffron Cypress dinner, and Golden Gate trail — is boosted by real seasonal cohort trends.",
                "Switch to our Admin Lookbook: right in the banner, AlloyDB reports 'Iceberg HTAP (797 cohort events)' plus a one-click 'Iceberg Surging' filter pill — loaded in 29 ms!",
                "Look at the shoppable outfit cards: real cohort lift and click-through rate straight from GCS Parquet — '+26% · 37% CTR' and '+50% · 64% CTR' right beside online purchase links.",
                "Open the Ranked List (#1–#100) — in 45 ms DB time, every single row displays its dedicated Iceberg Lift score (+48%, +26%) computed over our open lakehouse.",
            ],
            [
                "Now watch how effortlessly Iceberg cohort slices update whenever Aarav changes city or plans a future trip.",
                "At home in San Francisco (47°F cool winter), Aarav's recommendations join 797 winter-SF cohort events from GCS.",
                "One click switches to his Austin, TX Summit trip (66°F mild spring): instantly the banner shows 890 Austin Iceberg cohort events, and local Austin dining and conference layers rise to the top!",
                "Click 'Plan Future Travel' — pick Tokyo or any GPS location, and AlloyDB queries the matching Iceberg slice live with predicate pushdown and saves a fresh Top-100 in ~1 second!",
                "Open Aarav's Audit Dashboard (20 ms DB): look at those real zero-ETL recompute times — Chicago 0.94s (831 events), Austin 1.02s (890 events), San Francisco 1.30s (797 events). Zero ETL pipelines!",
                "Even inside the Virtual Try-On modal, '+26.4% Iceberg Lift' sits right alongside the 4 online retailer links — connecting lakehouse history straight to shopper revenue.",
            ],
            [
                "Now let's prove it under the hood with our live 50,000-row Direct Iceberg HTAP join and PostgreSQL EXPLAIN plan!",
                "Here's the zero-ETL architecture: open Iceberg v2 Snappy Parquet on GCS -> `USING iceberg` table -> 400 MB Columnar Engine -> joined live with operational PostgreSQL tables.",
                "Here is the live tab running on Cloud Run: 50,000 GCS rows · 583.7 ms 3-way HTAP join · 400 MB Columnar Engine! Look at Row #1 on the right: Espresso Tech-Wool Overshirt — 49 Iceberg events, 81.6% CTR, $672 historical revenue — literally Aarav's own Try-On jacket!",
                "Scrolling down shows BOTH live Iceberg tables — regional trends surging up to +66.2% plus the 50K interaction join — alongside our verified database configuration.",
                "Back on our live recommend cards, you see '+56.5% · 72% engagement across 25 Iceberg events' fused directly with a brand-new OLTP Like click saved 2 seconds earlier (bottom right)!",
                "And here's the PostgreSQL EXPLAIN proof: native Hash Left Joins connecting `iceberg_regional_trends`, `iceberg_user_interactions`, and live `user_feedback` in a single query!",
                "Finally, System Introspection confirms our Columnar Engine (400 MB), `enable_iceberg_reads=on`, and predicate pushdown — all running on $0-idle AlloyDB Express. Thank you!",
            ],
        ],
        "live_steps": [
            "Open `http://127.0.0.1:8080/for-you` → point at `Trending in San Francisco` badge.",
            "Open `http://127.0.0.1:8080/lookbook` → select **Aarav** → point at `Iceberg HTAP (797 cohort events)` → click **Iceberg Surging** filter pill → switch to **Austin, TX TRIP** (`890 cohort events`) → open **Recorded Activity & Batch Jobs** (`0.94s–1.30s`!).",
            "Open `http://127.0.0.1:8080/` → click **Direct Iceberg HTAP & System** tab → pick **Austin, TX / Winter** (or **San Francisco, CA / Winter**) → click **Query Iceberg** → show **`50,000` rows · `583.7 ms` 3-way join · `400 MB` Columnar Engine · #1 Espresso Overshirt (`81.6%` CTR)**!",
            "Like any item in **Recommend Studio** → re-query Iceberg tab → watch `LIVE FB` column increment in real time (true HTAP!).",
            "Scroll down to **System Introspection** → confirm `google_columnar_engine.enabled=on`, `enable_iceberg_reads=on`, and `enable_iceberg_predicate_pushdown=on`.",
        ],
        "qna": [
            ("Is ANY of the 50,000 Iceberg data imported into PostgreSQL disk?", "Zero! Both tables use `CREATE TABLE ... USING iceberg WITH (uri = 'gs://pso-query-benchmark-aurarec-usw1/iceberg/...')`. The 1.0 MB + 39 KB Snappy Parquet files stay in Cloud Storage and are read live."),
            ("What Iceberg format and catalog did you use?", "Standard Apache Iceberg v2 with Snappy Parquet data files, Avro manifest lists, JSON metadata, `version-hint.text`, and zero delete files — generated reproducibly via `scripts/generate_iceberg.py` and attached via `db/03_iceberg_tables.sql`."),
            ("What was the CRITICAL F14 bug you discovered?", "Calling `google_columnar_engine_add('iceberg_user_interactions', force_foreground => true)` on 1-vCPU Express spawned 2 parallel workers, wedged Postgres while Cloud Console still showed `READY`, and caused `instances restart` to fail! Skipping force-load fixes it — direct `SELECT` already executes in `301.5 ms` via the Columnar Engine."),
            ("Did you hit any IAM issues connecting AlloyDB Express to GCS?", "Yes (F12)! The docs often mention the project service agent `service-<NUM>@gcp-sa-alloydb`, but Express authenticates Direct Iceberg as the **per-cluster SA** (`c-...@gcp-sa-alloydb`). Granting `roles/storage.objectViewer` to that exact SA fixed 403 immediately."),
            ("How is this true HTAP and not just cold analytics?", "Our 3-way query (`583.7 ms`) joins 50,000 historical GCS Parquet rows with live operational `catalog_items` AND real-time `user_feedback` rows written seconds earlier — powering live ranking and UI badges."),
            ("Can BigQuery or Spark read the exact same GCS files?", "Yes — because it's standard open Apache Iceberg v2 on GCS, BigQuery BigLake, Dataproc Spark, and AlloyDB Express all share one single source of truth with zero ETL copies."),
        ],
    },
]
