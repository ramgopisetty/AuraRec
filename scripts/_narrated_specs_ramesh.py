"""4-minute (~03:50–04:10) feature-rich, plain-English 4-part narrated presentation
specs for all 4 AlloyDB Express Hackathon category submissions — voiced in
Ramesh Gopisetty's voice.

Structure (NO Pros/Cons slide; Thank You slide displayed with brief 'Thank you.'):
  Part 1 · Intro & Live App Demo (real cropped live /for-you video in Cat 1 & Cat 4!)
  Part 2 · Simple Concept & Serverless Architecture (AlloyDB Express PG 18.4 core features)
  Part 3 · Features Deep Dive + Full Live App, Admin Lookbook & SQL EXPLAIN Walkthrough
  Part 4 · Thank You & GitHub Reference (displayed cleanly with brief 'Thank you.')
"""
from __future__ import annotations

import copy
from pathlib import Path

import _narrated_specs as base_specs
from _narrated_specs import DARK, FP_DIR, IMGS, IVORY, KIT_IMGS, SHOTS

RVOICE = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/"
    "d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/ramesh_voice"
)
LIVE_FOR_YOU = RVOICE / "live_for_you_cropped.mp4"
TY_SHORT_WAV = RVOICE / "synth_audio" / "ty_short_01-ai-search.wav"


def _find_card(orig_track: dict, kind: str) -> dict:
    for sc in orig_track["scenes"]:
        for v in sc["visuals"]:
            if v["kind"] == kind:
                c = copy.deepcopy(v)
                c["weight"] = 1.0
                return c
    raise KeyError(f"Card {kind} not found in {orig_track['slug']}")


def _build_tracks() -> list[dict]:
    by_slug = {t["slug"]: copy.deepcopy(t) for t in base_specs.NARRATED_TRACKS}
    out: list[dict] = []

    # =========================================================================
    # CATEGORY 1: AI SEARCH  (target ~04:00 · 54.6s cached + ~390 new words)
    # =========================================================================
    t1 = by_slug["01-ai-search"]
    t1_title = _find_card(t1, "card_title")
    t1_concept = _find_card(t1, "card_concept")
    t1_methods = _find_card(t1, "card_methods")
    t1_thanks = _find_card(t1, "card_thankyou")
    t1_methods["sql"] = (
        t1_methods["sql"]
        .replace("embed_text_768", "aurarec_embed_text")
        .replace("embed_image_768", "aurarec_embed_image")
    )
    t1_methods["rows"] = [
        (a, b.replace("embed_text_768", "aurarec_embed_text").replace("embed_image_768", "aurarec_embed_image"), c)
        for (a, b, c) in t1_methods["rows"]
    ]
    t1["scenes"] = [
        {
            "id": "01_intro",
            "part": "PART 1 · INTRO",
            "pause_after": 0.35,
            "use_real_ref": True,
            "narration": (
                "Hi everyone, this is Ramesh Gopisetty. "
                "I'm from Google Cloud PSO, Strategic Cloud Engineer. "
                "Today I'm going to present you on AuraRec AI Search."
            ),
            "visuals": [t1_title],
        },
        {
            "id": "02_live_demo_trip",
            "part": "PART 1 · LIVE DEMO",
            "pause_after": 0.35,
            "narration": (
                "AuraRec helps users pick the right outfits, restaurants, and local places using their profile and trips. "
                "Let's jump right into the live app. "
                "Meet Aarav, currently in cool 47-degree San Francisco, with a Warm Autumn palette and a nut-free diet. "
                "Now suppose Aarav switches to his upcoming Austin trip at 66 degrees. "
                "Instantly, his recommendations update to an Espresso Overshirt matched at 88 percent for Austin weather. "
                "He taps On Me to preview the outfit on himself, saves it with one click, and checks Today's Plan "
                "for nearby food and activities, all loading from AlloyDB in 29 milliseconds."
            ),
            "visuals": [
                {"weight": 0.25, "kind": "video_clip", "video": LIVE_FOR_YOU, "t0": 1.0, "t1": 28.0,
                 "route": "/for-you · Live", "caption": "Live App: Aarav in San Francisco (47°F · Warm Autumn · nut-free) — 92% match"},
                {"weight": 0.26, "kind": "video_clip", "video": LIVE_FOR_YOU, "t0": 29.0, "t1": 57.5,
                 "route": "/for-you · Trip Switch", "caption": "Live Trip Switch: Selecting Austin (66°F) updates picks to Espresso Overshirt (88%)"},
                {"weight": 0.27, "kind": "video_clip", "video": LIVE_FOR_YOU, "t0": 58.0, "t1": 74.5,
                 "route": "/for-you · On Me", "caption": "1-Tap 'On Me' Virtual Try-On + Save feedback stored straight into AlloyDB"},
                {"weight": 0.22, "kind": "fit", "img": SHOTS / "aarav_fy_03_todays_plan.png", "bg": IVORY,
                 "route": "/for-you · Today's Plan", "caption": "Today's Plan: Wear + Eat (1.7 km) + Go (7.7 km) — loaded in 29 ms"},
            ],
        },
        {
            "id": "03_architecture_deep",
            "part": "PART 2 · ARCHITECTURE",
            "pause_after": 0.35,
            "narration": (
                "First, let's look at the simple concept. "
                "Single-method search always has a blind spot: keywords miss style vibes, vectors miss strict "
                "allergy words like nut-free, and neither knows street distance. "
                "Normally, teams stitch together four tools — Pinecone for vectors, Elasticsearch for keywords, "
                "a map server for GPS, and Postgres for app data — plus brittle sync jobs. "
                "AuraRec replaces all four with one serverless AlloyDB Express PG 18.4 database in US west one. "
                "It starts in six seconds, connects over 1.2-millisecond mTLS, includes a free tier, "
                "and auto-pauses to zero dollars when idle."
            ),
            "visuals": [
                {**t1_concept, "weight": 0.28},
                {"weight": 0.24, "kind": "fit", "img": IMGS / "before-after-consolidation.jpg", "bg": DARK,
                 "route": "4 Tools -> 1 DB", "caption": "Consolidates vector DB, keyword engine, geo service & OLTP into one PG 18.4 engine"},
                {"weight": 0.25, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                 "route": "us-west1 · Serverless", "caption": "Cloud Run -> AlloyDB Express (6s setup, 1.2 ms mTLS, $0 auto-pause) + Vertex AI + GCS"},
                {"weight": 0.23, "kind": "fit", "img": IMGS / "recommendation-pipeline.jpg", "bg": DARK,
                 "route": "3-Way Pipeline", "caption": "End-to-end multimodal flow: Text ScaNN + Image ScaNN + Native BM25 + PostGIS -> RRF"},
            ],
        },
        {
            "id": "04_features_deep_dive",
            "part": "PART 3 · FEATURES",
            "pause_after": 0.35,
            "narration": (
                "Now let's review all six AI Search features on one ACID table, catalog_items. "
                "One: shared multimodal embeddings with ai.text_embedding and ai.image_embedding using Gemini Embedding 2. "
                "Text and raw photos share the same vector space, so pictures search product text directly, "
                "sliced and L2-normalized to 768 Matryoshka dimensions in 207 milliseconds. "
                "Two: the alloydb_scann cosine index for fast meaning search, with inline filtering keeping high recall across city or category filters. "
                "Three: native pg_textsearch BM25 indexing for exact words like peanut-free, gluten-free, or suede. "
                "Four: PostGIS 3.6 geography using ST_DWithin for radius and ST_Distance for exact kilometers. "
                "Five: four GIN array indexes filtering dietary rules, colors, tags, and climate instantly. "
                "Six: three-way Reciprocal Rank Fusion blending every list fairly in SQL, plus optional ai.rank reranking."
            ),
            "visuals": [
                {**t1_methods, "weight": 0.42},
                {"weight": 0.29, "kind": "fit", "img": KIT_IMGS / "alloydb_feature_map_visual.png", "bg": DARK,
                 "route": "Feature Map", "caption": "All 4 index families live on one catalog_items table — zero sync pipelines!"},
                {"weight": 0.29, "kind": "fit", "img": KIT_IMGS / "precompute_vs_realtime_diagram.png", "bg": DARK,
                 "route": "2 Search Modes", "caption": "Mode 1: Pre-calculated Top-100 (29 ms) · Mode 2: Real-time Hybrid SQL (268.7 ms)"},
            ],
        },
        {
            "id": "05_live_demo_and_sql",
            "part": "PART 3 · LIVE SQL PROOF",
            "pause_after": 0.35,
            "narration": (
                "Now let's see every feature running live in two smart modes. "
                "First, in our Admin Lookbook, Aarav's pre-calculated top-100 picks load in 29 milliseconds, "
                "and the full ranked table lists cosine scores, kilometers, and online shopping links in 45 milliseconds. "
                "Switching future trips like Chicago or Austin refreshes the full ranked set on demand. "
                "Second, in Developer Studio for real-time search: uploading a raw outfit flatlay runs ai.image_embedding in SQL, "
                "matching outfits at 59.9 percent ScaNN similarity and 16.84 BM25. "
                "Dining cards show PostGIS distances — 1.51 kilometers in East Austin and 4.96 kilometers in Mueller — with ai.rank 9.5 out of 10. "
                "In our live Hybrid Search Bench, spicy gluten-free peanut-free Thai Indian curry completes in 268.7 milliseconds, "
                "scoring Siam Ember Rooftop at 72.5 percent ScaNN and 20.86 BM25. "
                "Dress hybrid search runs the same way, and live EXPLAIN proves the entire three-way RRF fusion executes in one SQL query."
            ),
            "visuals": [
                {"weight": 0.14, "kind": "fit", "img": SHOTS / "aarav_lb_01_hero.png", "bg": DARK,
                 "route": "/lookbook", "caption": "Admin Lookbook: 100 pre-ranked AI Search picks loaded in 29 ms from AlloyDB"},
                {"weight": 0.13, "kind": "fit", "img": SHOTS / "aarav_lb_03_ranked_100.png", "bg": DARK,
                 "route": "/lookbook · Top-100", "caption": "Ranked Top-100 table: cosine scores, km distance & online store links (45 ms)"},
                {"weight": 0.12, "kind": "fit", "img": SHOTS / "aarav_fy_06_trip_sheet.png", "bg": IVORY,
                 "route": "/for-you · Trips", "caption": "Location & future trip picker: SF 47°F, Austin 66°F, Chicago 27°F"},
                {"weight": 0.12, "kind": "fit", "img": SHOTS / "02_photo_uploaded.png", "bg": DARK,
                 "route": "/ · Photo Search", "caption": "Real-time Photo Search: raw upload -> ai.image_embedding() -> text catalog match"},
                {"weight": 0.12, "kind": "fit", "img": SHOTS / "05_recommend_food_postgis.png", "bg": DARK,
                 "route": "/ · PostGIS Food", "caption": "PostGIS distances (1.51 km · 4.96 km) + 75.5% ScaNN + ai.rank 9.5/10"},
                {"weight": 0.14, "kind": "scroll", "img": FP_DIR / "fp_hybrid_food.png", "y0": 0, "y1": 560, "bg": DARK,
                 "route": "/ · Hybrid Food Bench", "caption": "Live Hybrid Bench: 'spicy gluten-free peanut-free Thai Indian curry' -> 268.7 ms!"},
                {"weight": 0.11, "kind": "scroll", "img": FP_DIR / "fp_hybrid_dress.png", "y0": 0, "y1": 480, "bg": DARK,
                 "route": "/ · Hybrid Dress Bench", "caption": "Outfit Hybrid Bench: blends fashion vibe (ScaNN) + exact fabric/color (BM25)"},
                {"weight": 0.12, "kind": "fit", "img": SHOTS / "06_live_sql_and_explain.png", "bg": DARK,
                 "route": "/ · Live EXPLAIN", "caption": "PostgreSQL EXPLAIN proves 3-Way RRF fusion + single-table index scans in 1 SQL query"},
            ],
        },
        {
            "id": "06_thank_you",
            "part": "PART 4 · THANK YOU",
            "pause_after": 2.2,
            "use_wav": str(TY_SHORT_WAV),
            "narration": "Thank you.",
            "visuals": [t1_thanks],
        },
    ]
    out.append(t1)

    # =========================================================================
    # CATEGORY 2: AI FUNCTIONS  (target ~04:00 · 56.3s cached + ~410 new words)
    # =========================================================================
    t2 = by_slug["02-ai-functions"]
    t2_title = _find_card(t2, "card_title")
    t2_concept = _find_card(t2, "card_concept")
    t2_methods = _find_card(t2, "card_methods")
    t2_thanks = _find_card(t2, "card_thankyou")
    t2["scenes"] = [
        {
            "id": "01_intro",
            "part": "PART 1 · INTRO",
            "pause_after": 0.35,
            "narration": (
                "Hi everyone, this is Ramesh Gopisetty from Google Cloud PSO, Strategic Cloud Engineer. "
                "Today I'm presenting AuraRec AI for Category Two: AlloyDB AI Functions and Smart Batching."
            ),
            "visuals": [t2_title],
        },
        {
            "id": "02_live_demo_concept",
            "part": "PART 1 · LIVE DEMO",
            "pause_after": 0.35,
            "narration": (
                "Let's see the user experience first. "
                "When Aarav opens AuraRec in San Francisco, AI explains why this jacket fits his Warm Autumn tone, "
                "and one tap on On Me previews him wearing it in under four seconds, with four shopping links ready. "
                "In our Admin Lookbook, one button evaluates 100 items straight inside SQL using Smart Batching. "
                "The simple idea is like restaurant kitchen prep: instead of calling Gemini one slow row at a time from Python, "
                "we run AI directly in SQL and prep top picks ahead of time — so users browse in 29 milliseconds instead of waiting 23 seconds."
            ),
            "visuals": [
                {"weight": 0.22, "kind": "fit", "img": SHOTS / "aarav_fy_01_review_item.png", "bg": IVORY,
                 "route": "/for-you", "caption": "Calm shopper view: AI-written stylist note tailored to Aarav's Warm Autumn tone"},
                {"weight": 0.22, "kind": "fit", "img": SHOTS / "aarav_fy_02_on_me.png", "bg": IVORY,
                 "route": "/for-you · On Me", "caption": "1-Tap Virtual Try-On powered by gemini-3.1-flash-lite-image (3.71s, 255ms cached)"},
                {"weight": 0.26, "kind": "fit", "img": SHOTS / "aarav_lb_04_tryon_cognac.png", "bg": DARK,
                 "route": "/lookbook · Try-On", "caption": "Admin Lookbook: Before/After Try-On, 3-model picker & Smart-Batch AI 100 button"},
                {"weight": 0.30, "kind": "fit", "img": KIT_IMGS / "precompute_vs_realtime_diagram.png", "bg": DARK,
                 "route": "Kitchen Prep Pattern", "caption": "Batch AI prep offline once -> 29 ms instant storefront loads (600x faster)"},
            ],
        },
        {
            "id": "03_architecture_deep",
            "part": "PART 2 · ARCHITECTURE",
            "pause_after": 0.35,
            "narration": (
                "Here is our serverless architecture — zero LangChain glue, zero Python retry loops, and zero manual model registration. "
                "Cloud Run connects over 1.2-millisecond mTLS to AlloyDB Express PG 18.4 with google_ml_integration and AI function acceleration enabled, "
                "calling Vertex AI global endpoints straight from SQL with full EXPLAIN visibility. "
                "We route across three next-gen Gemini models with zero legacy 2.5 left: "
                "Gemini 4 Neon for vision and bulk SQL at 25 percent lower cost than Argon, "
                "Gemini 3.5 Flash Lite for 797-millisecond interactive SQL, "
                "and Gemini 3.1 Flash Lite Image for 3.71-second Virtual Try-On, cached in Cloud Storage for 255-millisecond reloads."
            ),
            "visuals": [
                {"weight": 0.34, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                 "route": "us-west1 · Serverless", "caption": "Zero LangChain glue: Cloud Run -> AlloyDB Express google_ml_integration -> Vertex AI"},
                {**t2_concept, "weight": 0.34},
                {"weight": 0.32, "kind": "fit", "img": KIT_IMGS / "alloydb_feature_map_visual.png", "bg": DARK,
                 "route": "3-Tier Gemini Routing", "caption": "Gemini 4 Neon (-25% cost) + 3.5 Flash Lite (797 ms) + 3.1 Image (3.71s Try-On)"},
            ],
        },
        {
            "id": "04_features_deep_dive",
            "part": "PART 3 · 7 AI FUNCTIONS",
            "pause_after": 0.35,
            "narration": (
                "Let's walk through all seven native SQL AI functions inside Postgres. "
                "One: ai.extract pulls clean JSON colors, skin tone, and allergies from free text. "
                "Two: ai.classify assigns consistent labels like Smart Casual or Spicy Bold. "
                "Three: ai.if runs a true-or-false reasoning gate for weather fit and nut-free safety — accelerated by Smart Batching. "
                "Four: ai.rank scores top candidates from one to ten. "
                "Five: ai.generate writes Aarav's Wear, Eat, and Go itinerary and stylist notes right inside SQL. "
                "Six: ai.analyze_sentiment scores every Love, Save, or Skip inside the live feedback write. "
                "Seven: ai.summarize builds sharp catalog taglines — chained three-in-one with classify and extract! "
                "Finally, Smart Batching works like one express bus instead of 100 taxis, paired with adaptive routing: "
                "scalar mode up to 25 rows, and Smart Batching above 25 using flat WHERE ANY arrays."
            ),
            "visuals": [
                {**t2_methods, "weight": 0.44},
                {"weight": 0.28, "kind": "fit", "img": SHOTS / "03_recommend_persona_and_dress.png", "bg": DARK,
                 "route": "/ · Extract + Classify + Generate", "caption": "ai.extract() JSON pills + ai.classify() tags + ai.generate() Day Plan in SQL"},
                {"weight": 0.28, "kind": "fit", "img": SHOTS / "04_recommend_cards_iceberg.png", "bg": DARK,
                 "route": "/ · If + Rank + Sentiment", "caption": "ai.if() green pass badges, ai.rank() 1–10 scores & live ai.analyze_sentiment()"},
            ],
        },
        {
            "id": "05_live_demo_and_sql",
            "part": "PART 3 · SMART BATCH PROOF",
            "pause_after": 0.35,
            "narration": (
                "Now let's see these features and Smart Batching proven live. "
                "In Catalog Enrichment, one click executes ai.classify, ai.extract, and ai.summarize together in one SQL query, "
                "turning raw descriptions into tags, structured fields, and taglines. "
                "Next, our Smart Batching Benchmark tab toggles enable_ai_function_acceleration OFF versus ON. "
                "The PostgreSQL plan transforms from a row-by-row Index Scan at 6.25 million cost on 50 rows "
                "to Custom Scan AI Function Apply at 500 thousand — 12.5 times lower at 50 rows, and 25 times lower at 100 rows! "
                "Our measured US west one benchmark curve proves flat constant-time scaling: 6, 12, 36, and 50 rows all finish in 20.9 seconds, "
                "beating scalar past 33 rows. "
                "Back in the Lookbook, our Try-On studio supports three Gemini image models, previews Aarav in both Cognac Suede and Olive Field jackets, "
                "and keeps four cached Try-Ons alongside direct online store links and 20-millisecond audit logs."
            ),
            "visuals": [
                {"weight": 0.14, "kind": "fit", "img": SHOTS / "09_catalog_enrich_ai.png", "bg": DARK,
                 "route": "/ · 3-in-1 Enrichment", "caption": "1 SQL Query runs ai.classify() + ai.extract() + ai.summarize() together"},
                {"weight": 0.18, "kind": "scroll", "img": FP_DIR / "fp_smart_batching.png", "y0": 0, "y1": 580, "bg": DARK,
                 "route": "/ · Smart Batching Bonus", "caption": "Toggle enable_ai_function_acceleration: ON vs OFF side-by-side live test"},
                {"weight": 0.15, "kind": "fit", "img": SHOTS / "08_smart_batching_explain.png", "bg": DARK,
                 "route": "/ · EXPLAIN Proof", "caption": "Custom Scan (AI Function Apply): 12.5x lower cost @ 50 rows, 25x @ 100 rows!"},
                {"weight": 0.15, "kind": "fit", "img": IMGS / "live-benchmarks-chart.png", "bg": DARK,
                 "route": "Measured Curve", "caption": "Flat 20.9s scaling across 6, 12, 36 & 50 rows — crosses over scalar at 33 rows"},
                {"weight": 0.13, "kind": "fit", "img": SHOTS / "aarav_lb_05_tryon_olive.png", "bg": DARK,
                 "route": "/lookbook · Try-On", "caption": "Live Virtual Try-On: Aarav in Olive Waxed Field Jacket (3-model picker)"},
                {"weight": 0.13, "kind": "fit", "img": SHOTS / "aarav_lb_06_gallery.png", "bg": DARK,
                 "route": "/lookbook · Gallery", "caption": "4 cached GCS Virtual Try-Ons (255 ms reload) + before/after comparisons"},
                {"weight": 0.12, "kind": "fit", "img": SHOTS / "aarav_lb_02_cards_links.png", "bg": DARK,
                 "route": "/lookbook · Shop Links", "caption": "AI-scored cards with 4 online purchase links & persistent batch audit logs"},
            ],
        },
        {
            "id": "06_thank_you",
            "part": "PART 4 · THANK YOU",
            "pause_after": 2.2,
            "use_wav": str(TY_SHORT_WAV),
            "narration": "Thank you.",
            "visuals": [t2_thanks],
        },
    ]
    out.append(t2)

    # =========================================================================
    # CATEGORY 3: APACHE ICEBERG  (target ~04:00 · 51.2s cached + ~405 new words)
    # =========================================================================
    t3 = by_slug["03-apache-iceberg"]
    t3_title = _find_card(t3, "card_title")
    t3_concept = _find_card(t3, "card_concept")
    t3_methods = _find_card(t3, "card_methods")
    t3_thanks = _find_card(t3, "card_thankyou")
    t3["scenes"] = [
        {
            "id": "01_intro",
            "part": "PART 1 · INTRO",
            "pause_after": 0.35,
            "narration": (
                "Hi everyone, this is Ramesh Gopisetty from Google Cloud PSO, Strategic Cloud Engineer. "
                "Today I'm presenting AuraRec AI for Category Three: Direct Apache Iceberg Access with zero ETL."
            ),
            "visuals": [t3_title],
        },
        {
            "id": "02_live_demo_concept",
            "part": "PART 1 · LIVE DEMO",
            "pause_after": 0.35,
            "narration": (
                "See that green badge on Aarav's jacket — Trending in San Francisco? "
                "In our Lookbook, every card displays live trend surge percentages, click-through rates, "
                "and 797 local cohort events — all computed over 50,000 historical rows sitting in Cloud Storage, "
                "without copying a single byte into Postgres. "
                "Think of a public library. Traditional ETL photocopies 50,000 books onto your desk every night. "
                "Direct Iceberg lets AlloyDB read open Parquet straight off the shelf and mix it live with clicks from seconds ago."
            ),
            "visuals": [
                {"weight": 0.28, "kind": "fit", "img": SHOTS / "aarav_fy_01_review_item.png", "bg": IVORY,
                 "route": "/for-you", "caption": "'Trending in San Francisco' badge powered live by GCS Apache Iceberg — zero ETL"},
                {"weight": 0.34, "kind": "fit", "img": SHOTS / "aarav_lb_02_cards_links.png", "bg": DARK,
                 "route": "/lookbook", "caption": "Live surge & CTR badges (+26% · 37% CTR, +50% · 64% CTR) from 50K Parquet rows"},
                {**t3_concept, "weight": 0.38},
            ],
        },
        {
            "id": "03_architecture_deep",
            "part": "PART 2 · ARCHITECTURE",
            "pause_after": 0.35,
            "narration": (
                "Our zero-ETL architecture is 100 percent serverless and co-located in US west one for zero cross-region egress. "
                "A private Cloud Storage bucket with Uniform Bucket Level Access and Public Access Prevention stores open Apache Iceberg v2 data: "
                "Snappy-compressed Parquet files, Avro manifests, and snapshot metadata with zero delete files. "
                "Because the format stays open, BigQuery, Spark, and AlloyDB share the exact same bucket with zero duplication. "
                "Read-only Storage Object Viewer IAM goes straight to AlloyDB's per-cluster service account, "
                "and AlloyDB Express PG 18.4 bridges cold lakehouse history with hot operational tables using its 400-megabyte Columnar Engine and zero-dollar auto-pause."
            ),
            "visuals": [
                {"weight": 0.40, "kind": "fit", "img": IMGS / "iceberg-htap-diagram.jpg", "bg": DARK,
                 "route": "Zero-ETL HTAP", "caption": "Private GCS Iceberg v2 (Snappy Parquet + Avro manifests) <-> AlloyDB Columnar Engine"},
                {"weight": 0.32, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                 "route": "us-west1 · Open Storage", "caption": "Co-located in us-west1: zero egress, shared across AlloyDB, BigQuery & Spark"},
                {"weight": 0.28, "kind": "fit", "img": IMGS / "before-after-consolidation.jpg", "bg": DARK,
                 "route": "No ETL Pipelines", "caption": "Eliminates nightly batch ETL, duplicate Postgres storage & stale warehouse copies"},
            ],
        },
        {
            "id": "04_features_deep_dive",
            "part": "PART 3 · ICEBERG FEATURES",
            "pause_after": 0.35,
            "narration": (
                "Let's walk through all six Direct Iceberg features we use. "
                "One: native CREATE TABLE USING iceberg DDL pointing directly to a GCS metadata URI, with zero foreign data wrappers. "
                "We mount two tables: iceberg_user_interactions with 50,000 events in one megabyte of Parquet, "
                "and iceberg_regional_trends with 1,560 city-and-season rows, matching required Avro fields with NOT NULL. "
                "Two: the 400-megabyte Columnar Engine scanning only needed columns in vectorized batches on standard SELECT queries. "
                "Three: enable_iceberg_reads parsing Iceberg v2 snapshots natively inside Postgres. "
                "Four: enable_iceberg_predicate_pushdown filtering by city, season, and domain so unrelated Parquet row groups are skipped before reading. "
                "Five: three-way live HTAP SQL using COUNT FILTER for click-through rate and SUM for revenue across GCS Iceberg, catalog_items, and real-time user_feedback. "
                "Six: dynamic travel cohort scoring powering each user's saved top-100 picks."
            ),
            "visuals": [
                {**t3_methods, "weight": 0.44},
                {"weight": 0.28, "kind": "fit", "img": SHOTS / "11_system_introspection.png", "bg": DARK,
                 "route": "/ · Active DB Flags", "caption": "Verified flags: columnar_engine=on (400 MB), enable_iceberg_reads, predicate_pushdown"},
                {"weight": 0.28, "kind": "fit", "img": KIT_IMGS / "alloydb_feature_map_visual.png", "bg": DARK,
                 "route": "Lakehouse -> UI", "caption": "Cold GCS Iceberg trends merge directly with hot Postgres clicks inside 1 SQL query"},
            ],
        },
        {
            "id": "05_live_demo_and_sql",
            "part": "PART 3 · LIVE HTAP PROOF",
            "pause_after": 0.35,
            "narration": (
                "Now let's watch Direct Iceberg live. "
                "In Studio's Iceberg HTAP tab, a filtered 50,000-row aggregate finishes in 301.5 milliseconds, "
                "and the full three-way HTAP join — GCS interactions, regional trends, live catalog, and fresh clicks — finishes in 583.7 milliseconds! "
                "Regional surges reach plus 66.2 percent, and Row Number One is Aarav's Espresso Tech-Wool Overshirt: "
                "49 events, 81.6 percent click-through rate, and 672 dollars historical revenue. "
                "In the Admin Lookbook, users get a one-click Iceberg Surging filter, starting with 797 San Francisco events. "
                "Clicking Aarav's Austin Summit trip at 66 degrees — or adding any future city — shifts predicate pushdown to 890 Austin events in 1.02 seconds! "
                "Our 20-millisecond Audit Log confirms every zero-ETL refresh: Chicago 0.94 seconds, Austin 1.02, and San Francisco 1.30 — "
                "while PostgreSQL EXPLAIN proves native Hash Left Joins over both open Iceberg tables."
            ),
            "visuals": [
                {"weight": 0.17, "kind": "fit", "img": SHOTS / "10_iceberg_htap_trends.png", "bg": DARK,
                 "route": "/ · Iceberg HTAP Tab", "caption": "301.5 ms aggregate · 583.7 ms 3-way HTAP join · Espresso Overshirt #1 (81.6% CTR, $672)"},
                {"weight": 0.17, "kind": "scroll", "img": FP_DIR / "fp_iceberg_system.png", "y0": 0, "y1": 560, "bg": DARK,
                 "route": "/ · Full Iceberg View", "caption": "Live regional surge (+66.2%), cohort CTR breakdowns & zero-ETL GCS metadata"},
                {"weight": 0.13, "kind": "fit", "img": SHOTS / "aarav_lb_01_hero.png", "bg": DARK,
                 "route": "/lookbook · SF 797", "caption": "San Francisco baseline: 797 Iceberg cohort events + 1-click 'Iceberg Surging' filter"},
                {"weight": 0.14, "kind": "fit", "img": SHOTS / "aarav_lb_07_austin_trip.png", "bg": DARK,
                 "route": "/lookbook · Austin 890", "caption": "Trip switch -> predicate pushdown jumps to 890 Austin Iceberg events in 1.02s!"},
                {"weight": 0.12, "kind": "fit", "img": SHOTS / "aarav_lb_08_travel_modal.png", "bg": DARK,
                 "route": "/lookbook · Plan Trip", "caption": "Add any destination city & date to recompute live Iceberg trends automatically"},
                {"weight": 0.14, "kind": "fit", "img": SHOTS / "aarav_lb_09_audit.png", "bg": DARK,
                 "route": "/lookbook · Audit Log", "caption": "20 ms Audit Log: Chicago 0.94s · Austin 1.02s · SF 1.30s — zero ETL!"},
                {"weight": 0.13, "kind": "fit", "img": SHOTS / "06_live_sql_and_explain.png", "bg": DARK,
                 "route": "/ · SQL EXPLAIN", "caption": "Native Hash Left Joins over both GCS Iceberg v2 tables in 1 PostgreSQL query"},
            ],
        },
        {
            "id": "06_thank_you",
            "part": "PART 4 · THANK YOU",
            "pause_after": 2.2,
            "use_wav": str(TY_SHORT_WAV),
            "narration": "Thank you.",
            "visuals": [t3_thanks],
        },
    ]
    out.append(t3)

    # =========================================================================
    # CATEGORY 4: BEST COMBO  (target ~04:00 · 55.7s cached + ~385 new words)
    # =========================================================================
    t4 = by_slug["04-best-combo"]
    t4_title = _find_card(t4, "card_title")
    t4_methods = _find_card(t4, "card_methods")
    t4_thanks = _find_card(t4, "card_thankyou")
    t4_methods["sql"] = (
        t4_methods["sql"]
        .replace("embed_text_768", "aurarec_embed_text")
        .replace("embed_image_768", "aurarec_embed_image")
    )
    t4["scenes"] = [
        {
            "id": "01_intro",
            "part": "PART 1 · INTRO",
            "pause_after": 0.35,
            "narration": (
                "Hi everyone, this is Ramesh Gopisetty from Google Cloud PSO, Strategic Cloud Engineer. "
                "Welcome to AuraRec AI for Category Four: Best Combo — uniting AI Search, AI Functions, "
                "and Direct Apache Iceberg in one serverless database."
            ),
            "visuals": [t4_title],
        },
        {
            "id": "02_live_demo_concept",
            "part": "PART 1 · LIVE DEMO",
            "pause_after": 0.35,
            "narration": (
                "Let's see how effortless it feels for Aarav. "
                "He starts in cool 47-degree San Francisco, seeing personalized outfit, dining, and activity picks on one simple screen. "
                "He switches to his Austin trip at 66 degrees — instantly getting an Espresso Overshirt trending in Austin — "
                "taps On Me to try it on virtually, and saves it. "
                "Behind the scenes, our idea is simple: replace five separate backend tools with one AlloyDB Express database, "
                "and prepare heavy AI ahead of time like restaurant kitchen prep, so pages load in 29 milliseconds."
            ),
            "visuals": [
                {"weight": 0.24, "kind": "video_clip", "video": LIVE_FOR_YOU, "t0": 1.0, "t1": 28.0,
                 "route": "/for-you · Live", "caption": "Live App: Aarav in SF (47°F) — AI Search + AI Note + Iceberg Trend badge"},
                {"weight": 0.25, "kind": "video_clip", "video": LIVE_FOR_YOU, "t0": 29.5, "t1": 74.5,
                 "route": "/for-you · Austin & On Me", "caption": "Live Trip Switch to Austin (66°F) -> 1-Tap 'On Me' Virtual Try-On -> Save"},
                {"weight": 0.26, "kind": "fit", "img": IMGS / "before-after-consolidation.jpg", "bg": DARK,
                 "route": "5 -> 1 Consolidation", "caption": "Replaces 5 separate systems with 1 serverless AlloyDB Express PG 18.4 DB"},
                {"weight": 0.25, "kind": "fit", "img": KIT_IMGS / "precompute_vs_realtime_diagram.png", "bg": DARK,
                 "route": "Kitchen Prep Pattern", "caption": "Prepare heavy AI ahead -> 29 ms storefront loads (600x faster)"},
            ],
        },
        {
            "id": "03_architecture_deep",
            "part": "PART 2 · ARCHITECTURE",
            "pause_after": 0.35,
            "narration": (
                "Here is the complete serverless platform in US west one. "
                "Cloud Run serves three web apps and 24 FastAPI endpoints: a calm For You shopper screen, "
                "an Admin Lookbook for top-100 curation and shopping links, and a Developer SQL Studio with live EXPLAIN plans. "
                "AlloyDB Express PG 18.4 sits at the center — six-second setup, 1.2-millisecond mTLS, zero-dollar auto-pause — "
                "storing nine live tables, 1,000 ranked top-100 rows, cached Try-Ons, and audit logs. "
                "Vertex AI supplies Gemini right from SQL, Cloud Storage holds 51,560 open Iceberg rows, and every UI badge maps straight to an AlloyDB feature."
            ),
            "visuals": [
                {"weight": 0.32, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                 "route": "us-west1 · Serverless", "caption": "4 Serverless Blocks: Cloud Run (3 UIs, 24 APIs) + AlloyDB Express + Vertex AI + GCS"},
                {"weight": 0.28, "kind": "fit", "img": KIT_IMGS / "alloydb_feature_map_visual.png", "bg": DARK,
                 "route": "UI -> DB Feature Map", "caption": "Every visible UI badge maps directly to a native AlloyDB Express capability"},
                {"weight": 0.20, "kind": "fit", "img": SHOTS / "aarav_fy_03_todays_plan.png", "bg": IVORY,
                 "route": "/for-you · Today's Plan", "caption": "Shopper UI: Wear + Eat (1.7 km) + Go (7.7 km) — zero technical jargon"},
                {"weight": 0.20, "kind": "fit", "img": SHOTS / "aarav_lb_01_hero.png", "bg": DARK,
                 "route": "/lookbook · Admin UI", "caption": "Admin Lookbook: Top-100 rankings, travel plans, Try-On studio & audit trail"},
            ],
        },
        {
            "id": "04_pillars_1_and_2_deep",
            "part": "PART 3 · PILLARS 1 & 2",
            "pause_after": 0.35,
            "narration": (
                "Now let's review all three pillars, starting with Pillars One and Two. "
                "Pillar One, Multimodal AI Search: one catalog_items table hosts four index families — "
                "alloydb_scann cosine vectors with inline filtering, shared 768-dimension Gemini Embedding 2 text and photo vectors, "
                "native pg_textsearch BM25 for strict words like peanut-free, PostGIS 3.6 exact kilometers, plus four GIN array indexes. "
                "Fused via three-way RRF in SQL, our live Hybrid Bench answers a spicy allergy query in 268.7 milliseconds with 72.5 percent ScaNN and 20.86 BM25. "
                "Pillar Two, In-SQL AI Functions plus Smart Batching: all seven functions run inside Postgres — "
                "extract, classify, ai.if, rank, generate, ai.analyze_sentiment, and summarize, including three-in-one enrichment. "
                "Smart Batching triggers Custom Scan AI Function Apply for 25 times lower EXPLAIN cost at 100 rows and flat 20.9-second scaling — "
                "powered by Gemini 4 Neon (25 percent cheaper), 3.5 Flash Lite, and 3.1 Image for 3.71-second Try-Ons with four store links."
            ),
            "visuals": [
                {**t4_methods, "weight": 0.24},
                {"weight": 0.13, "kind": "fit", "img": SHOTS / "02_photo_uploaded.png", "bg": DARK,
                 "route": "Pillar 1 · Photo Embed", "caption": "Raw photo -> ai.image_embedding() -> shared 768d ScaNN vector space"},
                {"weight": 0.16, "kind": "scroll", "img": FP_DIR / "fp_hybrid_food.png", "y0": 0, "y1": 520, "bg": DARK,
                 "route": "Pillar 1 · Hybrid SQL", "caption": "ScaNN + BM25 + PostGIS + 3-Way RRF: 268.7 ms live (72.5% ScaNN, 20.86 BM25)"},
                {"weight": 0.15, "kind": "fit", "img": SHOTS / "09_catalog_enrich_ai.png", "bg": DARK,
                 "route": "Pillar 2 · 7 ai.* Fns", "caption": "All 7 SQL AI functions — 3-in-1 classify + extract + summarize in 1 query"},
                {"weight": 0.17, "kind": "fit", "img": SHOTS / "08_smart_batching_explain.png", "bg": DARK,
                 "route": "Pillar 2 · Smart Batch", "caption": "Custom Scan (AI Function Apply): 25x lower cost @ 100 rows, flat 20.9s!"},
                {"weight": 0.15, "kind": "fit", "img": SHOTS / "aarav_lb_04_tryon_cognac.png", "bg": DARK,
                 "route": "Pillar 2 · Try-On", "caption": "Gemini 3.1 Image Try-On (3.71s, 255 ms cached) + 4 direct retailer links"},
            ],
        },
        {
            "id": "05_pillar_3_and_combo",
            "part": "PART 3 · PILLAR 3 & COMBO",
            "pause_after": 0.35,
            "narration": (
                "Pillar Three is Direct Apache Iceberg Access with zero ETL. "
                "Two open GCS Iceberg v2 Parquet tables — 50,000 interactions and 1,560 regional trends — mount natively via CREATE TABLE USING iceberg. "
                "With the 400-megabyte Columnar Engine and predicate pushdown, 50,000-row aggregates run in 301.5 milliseconds "
                "and our live three-way HTAP join completes in 583.7 milliseconds, ranking Aarav's Espresso Overshirt number one at 81.6 percent click-through rate. "
                "Together, all three pillars compound on one single user action: switching to Aarav's Austin Summit trip refreshes weather, "
                "PostGIS dining, 890 pushed-down Iceberg events, hybrid RRF scores, and AI stylist notes in 1.02 seconds — "
                "while Smart Batching checks 100 items, feedback logs sentiment, every job audits in 20 milliseconds, "
                "and 24 OpenAPI endpoints serve 29-millisecond pages, 600 times faster than live LLM loops."
            ),
            "visuals": [
                {"weight": 0.16, "kind": "fit", "img": IMGS / "iceberg-htap-diagram.jpg", "bg": DARK,
                 "route": "Pillar 3 · Zero-ETL", "caption": "Private GCS Iceberg v2 Parquet (51,560 rows) -> 400 MB Columnar Engine"},
                {"weight": 0.18, "kind": "fit", "img": SHOTS / "10_iceberg_htap_trends.png", "bg": DARK,
                 "route": "Pillar 3 · HTAP Join", "caption": "583.7 ms 3-way HTAP join: Espresso Overshirt #1 (81.6% CTR, $672 rev)"},
                {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_lb_07_austin_trip.png", "bg": DARK,
                 "route": "All 3 Pillars · Austin", "caption": "1 trip click updates weather + PostGIS + 890 Iceberg events + AI picks in 1.02s"},
                {"weight": 0.15, "kind": "fit", "img": SHOTS / "aarav_lb_09_audit.png", "bg": DARK,
                 "route": "/lookbook · Audit Log", "caption": "20 ms Audit Log: Chicago 0.94s · Austin 1.02s · SF 1.30s + feedback sentiment"},
                {"weight": 0.18, "kind": "fit", "img": IMGS / "live-benchmarks-chart.png", "bg": DARK,
                 "route": "Verified Benchmarks", "caption": "Live us-west1: 29 ms Lookbook (600x) · 268.7 ms Hybrid · 20.9s Batch · 583.7 ms HTAP"},
                {"weight": 0.16, "kind": "fit", "img": SHOTS / "12_openapi_swagger.png", "bg": DARK,
                 "route": "/docs · 24 APIs", "caption": "Full serverless FastAPI Swagger layer: 24 documented OpenAPI endpoints"},
            ],
        },
        {
            "id": "06_thank_you",
            "part": "PART 4 · THANK YOU",
            "pause_after": 2.2,
            "use_wav": str(TY_SHORT_WAV),
            "narration": "Thank you.",
            "visuals": [t4_thanks],
        },
    ]
    out.append(t4)
    return out


NARRATED_TRACKS = _build_tracks()

if __name__ == "__main__":
    cached_s = {
        "01-ai-search": 54.6,
        "02-ai-functions": 56.3,
        "03-apache-iceberg": 51.2,
        "04-best-combo": 55.7,
    }
    wps_est = {
        "01-ai-search": 2.12,
        "02-ai-functions": 2.25,
        "03-apache-iceberg": 2.16,
        "04-best-combo": 2.10,
    }
    missing = []
    for tr in NARRATED_TRACKS:
        slug = tr["slug"]
        new_w = 0
        for sc in tr["scenes"]:
            if sc["id"].startswith(("03_", "04_", "05_")):
                new_w += len(sc["narration"].split())
            for v in sc["visuals"]:
                for k in ("img", "video"):
                    if k in v and not Path(v[k]).exists():
                        missing.append(f"{slug}/{sc['id']}: {v[k]}")
        est = cached_s[slug] + new_w / wps_est[slug] + 1.05
        mm, ss = divmod(int(round(est)), 60)
        tot_w = sum(len(s["narration"].split()) for s in tr["scenes"])
        print(f"{slug:20s}: {len(tr['scenes'])} scenes | {tot_w:3d} total w ({new_w:3d} new w) | est {mm:02d}:{ss:02d} ({est:.0f}s)")
    print("Missing assets:", len(missing), missing)
