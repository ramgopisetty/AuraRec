"""Complete 5-part, plain-English, 3–4 minute narrated presentation specs for all 4
AlloyDB Express Hackathon category submissions.

Presented by: Ramesh Gopisetty (PSO – Strategic Cloud Engineer)
GitHub Ref:   https://github.com/ramgopisetty/AuraRec.git
Example User: Aarav Sharma (San Francisco 47°F · Warm Autumn · nut-free)

Every track follows the exact 5-part narrative structure:
  Part 1 — Intro (Title, Presenter, Live App & Simple Everyday Concept)
  Part 2 — Architecture (Serverless Building Blocks in Simple Terms)
  Part 3 — Detailed Methods, Functions & Features Used (+ Live App, SQL & EXPLAIN)
  Part 4 — Pros, Cons (Honest Verified Limitations & Friction Log) & Future Scope
  Part 5 — Thank You & GitHub Reference (https://github.com/ramgopisetty/AuraRec.git)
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

PRESENTER_NAME = "Ramesh Gopisetty"
PRESENTER_TITLE = "PSO – Strategic Cloud Engineer"
GITHUB_URL = "https://github.com/ramgopisetty/AuraRec.git"
GITHUB_SPOKEN = "github dot com slash ram gopisetty slash AuraRec dot git"

GREEN  = (16, 185, 129)
BLUE   = (56, 189, 248)
PURPLE = (167, 139, 250)
TEAL   = (20, 184, 166)
AMBER  = (245, 158, 11)
DARK   = (11, 15, 23)
IVORY  = (248, 246, 242)

# Visual descriptors used inside each scene's `visuals` list:
#   {"weight": 0.5, "kind": "card_title", ...}
#   {"weight": 0.5, "kind": "card_concept", ...}
#   {"weight": 0.5, "kind": "card_methods", ...}
#   {"weight": 0.5, "kind": "card_pros_cons", ...}
#   {"weight": 0.5, "kind": "card_thankyou", ...}
#   {"weight": 0.5, "kind": "fit", "img": Path, "bg": DARK|IVORY, "caption": ..., "route": ...}
#   {"weight": 0.5, "kind": "scroll", "img": Path, "y0": 0, "y1": "bottom", "caption": ..., "route": ...}

NARRATED_TRACKS: list[dict] = [
    # =========================================================================
    # CATEGORY 1: AI SEARCH  (~540 words -> ~3m 30s)
    # =========================================================================
    {
        "slug": "01-ai-search",
        "num": 1,
        "category_label": "CATEGORY 1 · AI SEARCH",
        "title": "AuraRec AI · Multimodal Hybrid Search",
        "subtitle": "Search Outfits, Restaurants & Activities by Photo, Meaning, Exact Words & GPS — In One SQL Query",
        "out_filename": "AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4",
        "accent": GREEN,
        "accent2": BLUE,
        "hero_shot": SHOTS / "aarav_fy_01_review_item.png",
        "hero_ivory": True,
        "title_pills": ["alloydb_scann (768d)", "gemini-embedding-2", "Native BM25 + RRF", "PostGIS 3.6.4 GPS"],
        "scenes": [
            # --- PART 1: INTRO + LIVE APP + SIMPLE CONCEPT ---
            {
                "id": "01_intro",
                "part": "PART 1 · INTRO",
                "pause_after": 0.5,
                "narration": (
                    "Hello! I am Ramesh Gopisetty, Strategic Cloud Engineer in Google Cloud P S O. "
                    "Welcome to AuraRec A I for Category One of the AlloyDB Express Hackathon: A I Search. "
                    "In the next three and a half minutes, we will explore the live app and simple concept, "
                    "our architecture, every search method used, pros, cons, future scope, and our GitHub repo."
                ),
                "visuals": [{"weight": 1.0, "kind": "card_title"}],
            },
            {
                "id": "02_app_and_concept",
                "part": "PART 1 · CONCEPT",
                "pause_after": 0.45,
                "narration": (
                    "Meet Aarav on a cool 47-degree morning in San Francisco. "
                    "Instead of juggling four apps for outfits, dining, and activities, he opens AuraRec: "
                    "one calm page showing a Cognac Suede Jacket at 89 percent match — and one tap on 'On Me' "
                    "shows him wearing it! Today's Plan adds Saffron Cypress, 1.7 kilometers away, and Lands End trail. "
                    "His full 100-item Lookbook loads in just 29 milliseconds! "
                    "The simple concept: single-method search always has a blind spot. Keywords miss vibes, "
                    "vectors miss strict allergy words like nut-free, and neither knows distance. "
                    "AuraRec combines three judges plus a GPS tape measure — meaning, photo, exact words, and "
                    "kilometers — inside one database."
                ),
                "visuals": [
                    {"weight": 0.20, "kind": "fit", "img": SHOTS / "aarav_fy_01_review_item.png", "bg": IVORY,
                     "route": "/for-you", "caption": "Meet Aarav (SF 47°F · Warm Autumn · nut-free): 89% match with zero search jargon"},
                    {"weight": 0.18, "kind": "fit", "img": SHOTS / "aarav_fy_02_on_me.png", "bg": IVORY,
                     "route": "/for-you", "caption": "1-tap 'On Me' flip shows Aarav wearing the searched Cognac Suede Jacket in SF"},
                    {"weight": 0.18, "kind": "fit", "img": SHOTS / "aarav_fy_03_todays_plan.png", "bg": IVORY,
                     "route": "/for-you", "caption": "Today's Plan: 3-domain search — Wear ($310) + Eat (1.7 km) + Do (7.7 km)"},
                    {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_lb_01_hero.png", "bg": DARK,
                     "route": "/lookbook", "caption": "Full Lookbook: 100 pre-ranked hybrid search picks loaded in 29 ms DB!"},
                    {"weight": 0.27, "kind": "card_concept",
                     "eyebrow": "PART 1 · THE SIMPLE CONCEPT (EVERYDAY ANALOGY)",
                     "heading": "Why 4 Search Superpowers Beat Any Single Search Engine",
                     "analogy": "Like 3 Smart Judges + a GPS Tape Measure — All Sitting at One Table!",
                     "boxes": [
                         ("1. Meaning (ScaNN)", "Understands vibe — 'breezy evening jacket' finds suede or linen even without shared words.", GREEN),
                         ("2. Photo Match (Embed-2)", "Like showing a photo to a friend — searches text catalog using a raw uploaded picture.", BLUE),
                         ("3. Exact Words (BM25)", "Like a cookbook index — never misses strict terms like 'nut-free', 'Thai', or 'camel'.", AMBER),
                         ("4. Exact GPS (PostGIS)", "Built-in Earth-curved tape measure — ranks nearby dining in exact kilometers.", PURPLE),
                     ],
                     "footer_note": "No Pinecone · No Elasticsearch · No separate Geo server · 1 PostgreSQL 18 table replaces 3–4 tools!"},
                ],
            },
            # --- PART 2: ARCHITECTURE ---
            {
                "id": "03_architecture",
                "part": "PART 2 · ARCHITECTURE",
                "pause_after": 0.45,
                "narration": (
                    "Our architecture is 100 percent serverless in U S west one. "
                    "Cloud Run hosts three web apps and 24 APIs, connecting over a 1.2-millisecond mTLS pool "
                    "to AlloyDB Express PostgreSQL 18.4 — created in 6 seconds, auto-pausing to zero dollars idle. "
                    "One single table, catalog_items, holds all four indexes: ScaNN vectors, native B M 25, "
                    "PostGIS geography, and GIN tags. Vertex A I provides gemini-embedding-2 from SQL, "
                    "while Cloud Storage stores optional media and history — zero external sync pipelines!"
                ),
                "visuals": [
                    {"weight": 0.52, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                     "route": "us-west1 · Serverless", "caption": "4 Serverless Blocks: Cloud Run -> AlloyDB Express PG 18.4 (6s setup, $0 idle) + Vertex AI + GCS"},
                    {"weight": 0.48, "kind": "fit", "img": IMGS / "recommendation-pipeline.jpg", "bg": DARK,
                     "route": "Search Pipeline", "caption": "3-Way Multimodal Pipeline: Text ScaNN + Image ScaNN + Native BM25 + PostGIS -> RRF Fusion"},
                ],
            },
            # --- PART 3: DETAILED METHODS, FUNCTIONS & FEATURES ---
            {
                "id": "04_methods_overview",
                "part": "PART 3 · METHODS",
                "pause_after": 0.4,
                "narration": (
                    "Here are the six native search methods inside our SQL query. "
                    "First, A I dot text_embedding and A I dot image_embedding call gemini-embedding-2 into "
                    "one shared vector space, so raw photos search text directly! Our SQL helpers embed_text_768 "
                    "and embed_image_768 L2-normalize to 768 Matryoshka dimensions. "
                    "Second, alloydb_scann builds our cosine index with inline filtering enabled for high recall. "
                    "Third, native pg_textsearch builds a B M 25 index queried via to_bm25query for exact words. "
                    "Fourth, PostGIS S T D Within and S T Distance enforce radius and compute exact kilometers. "
                    "Finally, 3-Way Reciprocal Rank Fusion sums weighted one-over-sixty-plus-rank scores, "
                    "with optional A I dot rank reranking on top!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_methods",
                     "eyebrow": "PART 3 · EXACT METHODS, FUNCTIONS & OPERATORS USED",
                     "heading": "Six Native Search Primitives Inside One AlloyDB Express SQL Query",
                     "rows": [
                         ("alloydb_scann", "USING scann (embedding cosine) + scann.enable_inline_filtering=on", "Sub-ms meaning/vibe vector search; inline filter protects recall."),
                         ("ai.text_embedding()", "embed_text_768(query) via gemini-embedding-2 (207 ms warm)", "Converts text notes & queries to 768-dim MRL L2 vectors in SQL."),
                         ("ai.image_embedding()", "embed_image_768(photo_bytea) -> same 768d space as text!", "Raw uploaded photos directly match text items using <=> cosine."),
                         ("pg_textsearch BM25", "search_document <@> to_bm25query(q, 'idx_catalog_bm25')", "Native PG 18 exact keyword ranking ('nut-free', 'Thai', 'suede')."),
                         ("PostGIS 3.6.4", "ST_DWithin(location, pt, r) + ST_Distance() / 1000.0", "True Earth-curved WGS84 radius filter & exact km badges."),
                         ("3-Way RRF + ai.rank()", "1.0/(60+r_vec) + 0.85/(60+r_bm25) + 0.45/(60+r_img)", "Fairly combines 3 ranked lists; optional LLM rerank on top hits."),
                     ],
                     "sql": (
                         "WITH vec AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY embedding <=> embed_text_768(:q))  AS r_vec FROM catalog_items),\n"
                         "     img AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY embedding <=> embed_image_768(:p)) AS r_img FROM catalog_items),\n"
                         "     bm  AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY search_document <@> to_bm25query(:q,'idx_catalog_bm25')) AS r_bm FROM catalog_items)\n"
                         "SELECT c.title, ROUND((ST_Distance(c.location, ST_MakePoint(:lon,:lat)::geography)/1000)::numeric,2) AS km,\n"
                         "       COALESCE(1.0/(60+r_vec),0) + COALESCE(0.85/(60+r_bm),0) + COALESCE(0.45/(60+r_img),0) AS rrf_score\n"
                         "FROM catalog_items c LEFT JOIN vec USING(item_id) LEFT JOIN bm USING(item_id) LEFT JOIN img USING(item_id)\n"
                         "WHERE c.domain='dress' OR ST_DWithin(c.location, ST_MakePoint(:lon,:lat)::geography, :radius_m) ORDER BY rrf_score DESC;"
                     )},
                ],
            },
            {
                "id": "05_live_photo_and_bench",
                "part": "PART 3 · LIVE PROOF",
                "pause_after": 0.45,
                "narration": (
                    "Let us see this live! Uploading a raw flatlay runs A I dot image_embedding in SQL, "
                    "returning outfit hits with 59.9 percent ScaNN cosine and 16.84 B M 25 in 5.76 seconds. "
                    "Food cards show PostGIS distances — 1.51 kilometers East Austin, 4.96 kilometers Mueller — "
                    "with 75.5 percent ScaNN and A I dot rank 9.5 out of 10. "
                    "Now look at our live Hybrid Search Bench for 'spicy gluten-free peanut-free Thai Indian curry': "
                    "268.7 milliseconds! Siam Ember Rooftop hits 72.5 percent ScaNN and 20.861 B M 25, "
                    "with one checkbox for A I dot rank! "
                    "Our PostgreSQL EXPLAIN proves the exact 3-way R R F formula in SQL, and Aarav's Ranked "
                    "Top-100 shows all 100 picks with km and cosine scores in 45 milliseconds."
                ),
                "visuals": [
                    {"weight": 0.14, "kind": "fit", "img": SHOTS / "02_photo_uploaded.png", "bg": DARK,
                     "route": "/ · Photo Upload", "caption": "Upload raw JPEG -> ai.image_embedding('gemini-embedding-2') via embed_image_768() in SQL"},
                    {"weight": 0.15, "kind": "fit", "img": SHOTS / "04_recommend_cards_iceberg.png", "bg": DARK,
                     "route": "/ · Dress Matches", "caption": "Live multimodal hits: ScaNN cosine 54.3%–59.9% + BM25 9.64–16.84 + ai.rank() 7.5/10"},
                    {"weight": 0.16, "kind": "fit", "img": SHOTS / "05_recommend_food_postgis.png", "bg": DARK,
                     "route": "/ · PostGIS Geo", "caption": "ST_Distance() exact km: 1.51 km East Austin · 4.96 km Mueller · 75.5% ScaNN · ai.rank 9.5/10"},
                    {"weight": 0.25, "kind": "scroll", "img": FP_DIR / "fp_hybrid_food.png", "y0": 0, "y1": "bottom",
                     "route": "/ · Hybrid Bench", "caption": "LIVE 268.7 ms SQL! 72.5% ScaNN + 20.861 BM25 -> 0.03033 RRF + Rerank w/ ai.rank() box"},
                    {"weight": 0.16, "kind": "fit", "img": SHOTS / "06_live_sql_and_explain.png", "bg": DARK,
                     "route": "/ · EXPLAIN", "caption": "PostgreSQL EXPLAIN proof: 1/(60+v.r_vec) + 0.85/(60+bm25) + 0.45/(60+iv.r_img)"},
                    {"weight": 0.14, "kind": "fit", "img": SHOTS / "aarav_lb_03_ranked_100.png", "bg": DARK,
                     "route": "/lookbook · Top-100", "caption": "Aarav Ranked #1–#100 in 45 ms DB: PostGIS km + ScaNN % + direct purchase links"},
                ],
            },
            # --- PART 4: PROS, CONS & FUTURE SCOPE ---
            {
                "id": "06_pros_cons_future",
                "part": "PART 4 · ANALYSIS",
                "pause_after": 0.45,
                "narration": (
                    "Here is our honest review. Pros: four indexes on one ACID table eliminate Pinecone and "
                    "Elasticsearch sync lag; live hybrid SQL takes 268.7 milliseconds, stored Top-100 takes "
                    "29 milliseconds, and Express auto-pauses to zero dollars. "
                    "Cons, logged in our Friction Log: gemini-embedding-2 ignored out_dimensions 768 and "
                    "returned 3072 dims, timing out ScaNN on 1 vCPU until we wrote our MRL helper; "
                    "auto-pause wake-up takes ~20 seconds; and 120 demo items will need HA AlloyDB for million-SKU scale. "
                    "Future scope: learned R R F weights from clicks, multi-photo closet search, multilingual "
                    "voice queries, and live retailer stock webhooks."
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_pros_cons",
                     "eyebrow": "PART 4 · HONEST EVALUATION (VERIFIED ON LIVE CLOUD RUN + FRICTION LOG)",
                     "heading": "Pros, Cons & Future Scope — Category 1: AI Search",
                     "pros": [
                         "4-in-1 single table: ScaNN + BM25 + PostGIS + GIN — zero Pinecone/Elasticsearch sync lag.",
                         "True multimodal SQL: raw photos & text share one 768d gemini-embedding-2 space.",
                         "Fast verified latency: 29 ms stored Top-100 · 207 ms embed · 268.7 ms live SQL (492 ms HTTP).",
                         "Serverless efficiency: 6-second setup, 1.2 ms pooled mTLS, auto-pauses to $0 when idle.",
                         "Standard SQL governance: inline filtering, ACID updates & full EXPLAIN transparency.",
                     ],
                     "cons": [
                         "F4/F8 (High/Med): out_dimensions=>768 ignored (returned 3072d, timed out ScaNN on 1 vCPU) -> needed MRL SQL helper.",
                         "F7: ~20s auto-pause wake-up & cold first-embedding init -> unsuitable without warm pool or precompute.",
                         "F18: Sync pg8000 driver blocks FastAPI async loop unless wrapped in asyncio.to_thread.",
                         "Demo scale: 120 curated items; 1-vCPU Express (20 GB cap) is for prototyping, not 10M-SKU prod.",
                         "Static RRF weights (1.0 / 0.85 / 0.45) are hand-tuned today rather than per-user learned.",
                     ],
                     "future": [
                         "Scale catalog to 1M+ live SKUs on production HA AlloyDB with partitioned ScaNN indexes.",
                         "Online Learning-to-Rank: auto-tune RRF weights from live Click/Save/Purchase feedback.",
                         "Multi-photo & camera-live visual search (upload full closet + find matching accessories).",
                         "Multilingual & conversational voice queries powered by gemini-embedding-2 + filters.",
                         "Real-time retailer affiliate webhooks for live size/stock & price-drop search facets.",
                     ],
                     "bottom_strip": "Verified Benchmarks: 29 ms Top-100 · 45 ms Ranked 100 · 268.7 ms Hybrid SQL · 5.76 s Photo+RRF · Full details in FRICTION_LOG.md"},
                ],
            },
            # --- PART 5: THANK YOU & GITHUB ---
            {
                "id": "07_thank_you",
                "part": "PART 5 · THANK YOU",
                "pause_after": 0.8,
                "narration": (
                    "Thank you for watching! Explore all source code, SQL scripts, presentations, and our "
                    f"18-item Friction Log on GitHub at {GITHUB_SPOKEN} for your reference. "
                    "I am Ramesh Gopisetty, Strategic Cloud Engineer in P S O. Have a great day!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_thankyou",
                     "highlights": [
                         "db/02_schema.sql — ScaNN + BM25 + PostGIS + 768d MRL helpers",
                         "app/services/recommender.py — 3-Way RRF + ai.rank() pipeline",
                         "docs/category-submissions/01-ai-search/ — Deck, notes & clips",
                         "FRICTION_LOG.md — 18 verified findings (incl. F4, F7, F8, F18)",
                     ]},
                ],
            },
        ],
    },

    # =========================================================================
    # CATEGORY 2: AI FUNCTIONS (+ SMART BATCHING BONUS)  (~565 words -> ~3m 40s)
    # =========================================================================
    {
        "slug": "02-ai-functions",
        "num": 2,
        "category_label": "CATEGORY 2 · AI FUNCTIONS (+ SMART BATCHING BONUS)",
        "title": "AuraRec AI · In-SQL Gemini Brain",
        "subtitle": "All 7 Built-In SQL AI Functions + Smart Batching (25× Lower Cost) + Gemini 4 Neon + 3.71s Try-On",
        "out_filename": "AuraRec_Cat2_AI_Functions_Narrated_Presentation.mp4",
        "accent": PURPLE,
        "accent2": AMBER,
        "hero_shot": SHOTS / "aarav_lb_04_tryon_cognac.png",
        "hero_ivory": False,
        "title_pills": ["7/7 Native ai.* SQL", "25× Smart Batching", "gemini-4-neon ($3/$15)", "3.71s Virtual Try-On"],
        "scenes": [
            # --- PART 1: INTRO + LIVE APP + SIMPLE CONCEPT ---
            {
                "id": "01_intro",
                "part": "PART 1 · INTRO",
                "pause_after": 0.5,
                "narration": (
                    "Hello! I am Ramesh Gopisetty, Strategic Cloud Engineer in Google Cloud P S O. "
                    "Welcome to AuraRec A I for Category Two: A I Functions — including the Smart Batching bonus! "
                    "In under four minutes, I will show the live app and simple concept, our architecture, "
                    "all seven SQL A I functions plus 25-times Smart Batching proof, pros, cons, future scope, "
                    "and our GitHub repo."
                ),
                "visuals": [{"weight": 1.0, "kind": "card_title"}],
            },
            {
                "id": "02_app_and_concept",
                "part": "PART 1 · CONCEPT",
                "pause_after": 0.45,
                "narration": (
                    "Meet Aarav in San Francisco at 47 degrees. A I writes a clear stylist note for his Warm "
                    "Autumn palette. One tap on 'On Me' renders Aarav wearing the Cognac Suede jacket right on "
                    "a San Francisco street! In our Admin Lookbook, the Smart-Batch A I 100 button checks 100 "
                    "items inside SQL, and the Try-On modal shows Before and After with a 3-model picker — zero "
                    "legacy Gemini 2.5 left! "
                    "The simple concept: instead of looping 100 slow LLM calls in Python, we put A I straight "
                    "inside SQL and prep ahead like a restaurant kitchen — batching 100 items on one Express Bus "
                    "offline so Aarav gets 29-millisecond instant loads instead of waiting 23 seconds!"
                ),
                "visuals": [
                    {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_fy_01_review_item.png", "bg": IVORY,
                     "route": "/for-you", "caption": "Meet Aarav (SF 47°F): AI-written Warm Autumn stylist rationale in plain English"},
                    {"weight": 0.18, "kind": "fit", "img": SHOTS / "aarav_fy_02_on_me.png", "bg": IVORY,
                     "route": "/for-you", "caption": "1-tap 'On Me': gemini-3.1-flash-lite-image renders Aarav in San Francisco!"},
                    {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_lb_01_hero.png", "bg": DARK,
                     "route": "/lookbook", "caption": "Admin Lookbook: 1-click 'Smart-Batch AI (100)' button runs 100-row ai.if() in SQL"},
                    {"weight": 0.19, "kind": "fit", "img": SHOTS / "aarav_lb_04_tryon_cognac.png", "bg": DARK,
                     "route": "/lookbook · Try-On", "caption": "Before/After Try-On: 3.71s raw (3.1× faster than 2.5!) + 3-model live picker"},
                    {"weight": 0.29, "kind": "fit", "img": KIT_IMGS / "precompute_vs_realtime_diagram.png", "bg": DARK,
                     "route": "Kitchen Prep Concept", "caption": "Restaurant Kitchen Prep: offline 100-row Smart Batching -> 29–38.7 ms reads (~600× faster!)"},
                ],
            },
            # --- PART 2: ARCHITECTURE ---
            {
                "id": "03_architecture",
                "part": "PART 2 · ARCHITECTURE",
                "pause_after": 0.45,
                "narration": (
                    "Our serverless stack in U S west one eliminates LangChain glue. Cloud Run talks over "
                    "1.2-millisecond mTLS to AlloyDB Express PG 18.4 with google_ml_integration and Smart "
                    "Batching enabled. We tier Vertex A I models globally for cost and speed: "
                    "gemini-4-neon at 3 and 15 dollars per million tokens — 25 percent cheaper than deprecated "
                    "Argon — for vision and bulk SQL; gemini-3.5-flash-lite for 797-millisecond interactive "
                    "scalar SQL; and gemini-3.1-flash-lite-image for 3.71-second Try-On, cached in GCS for "
                    "255-millisecond reloads."
                ),
                "visuals": [
                    {"weight": 0.55, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                     "route": "us-west1 · Serverless", "caption": "Zero LangChain Glue: Cloud Run -> AlloyDB Express (google_ml_integration) -> Vertex AI Global"},
                    {"weight": 0.45, "kind": "card_concept",
                     "eyebrow": "PART 2 · SMART TIERED GEMINI 4 ARCHITECTURE (ZERO LEGACY 2.5)",
                     "heading": "Right-Sized Vertex AI Model for Every Latency & Cost Tier",
                     "analogy": "Smart Batching = 1 Express Bus for 100 Rows Instead of 100 Separate Taxis!",
                     "boxes": [
                         ("gemini-4-neon (ACTIVE)", "$3/$15 per 1M tokens — 25% cheaper than deprecated argon ($4/$20)! Works natively in SQL w/ zero create_model().", PURPLE),
                         ("gemini-3.5-flash-lite", "797 ms interactive scalar SQL ai.if() — 4.4× faster for small live Top-K queries (≤25 rows).", GREEN),
                         ("3.1-flash-lite-image", "3.71 s raw Virtual Try-On (3.1× faster than removed 2.5 at 11.4s); 255 ms warm LRU+GCS cache.", AMBER),
                         ("gemini-4-hydrogen (Alt)", "GA ultra-low-cost $1.50/$7.50 tier verified working directly inside AlloyDB SQL (4.02 s).", BLUE),
                     ],
                     "footer_note": "Adaptive Batching Rule: ≤25 rows -> fast scalar SQL · >25 rows -> Custom Scan (AIFunctionApply) · $0 idle Express!"},
                ],
            },
            # --- PART 3: DETAILED 7 SQL AI FUNCTIONS + SMART BATCHING BONUS ---
            {
                "id": "04_seven_functions_card",
                "part": "PART 3 · 7 AI FNS",
                "pause_after": 0.4,
                "narration": (
                    "Here are all seven native SQL A I functions we run. "
                    "One: A I dot extract pulls structured JSON like colors and allergens from messy text. "
                    "Two: A I dot classify tags Smart Casual or Spicy Bold. "
                    "Three: A I dot if is our true-false allergy and weather gate — accelerated by Smart Batching! "
                    "Four: A I dot rank scores candidates 1 to 10. "
                    "Five: A I dot generate writes Aarav's full Day Plan in SQL. "
                    "Six: A I dot analyze_sentiment scores every Like or Save right inside the OLTP write. "
                    "And seven: A I dot summarize writes sharp catalog taglines — running alongside classify "
                    "and extract in ONE SQL query!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_methods",
                     "eyebrow": "PART 3 · ALL 7 NATIVE GOOGLE_ML_INTEGRATION AI.* SQL FUNCTIONS",
                     "heading": "Every Built-In Gemini Function — Syntax, Role & Verified Proof",
                     "rows": [
                         ("ai.extract()", "Messy text -> JSON (colors, fabrics, allergens)", "Highlighter organizing a scribbled note · Persona & Enrich."),
                         ("ai.classify()", "Labels vibe & cuisine (Smart Casual, Resort)", "Sorting into neat bins · 4.38 s live w/ gemini-4-neon."),
                         ("ai.if() + Batch!", "TRUE/FALSE allergy & weather gate (100 rows!)", "797 ms scalar · 20.9s flat 50-row AIFunctionApply batch!"),
                         ("ai.rank()", "Scores top candidates 1–10 by nuance & fit", "Personal stylist ranking · 'ai.rank 9.5/10' pill in UI."),
                         ("ai.generate()", "Writes personalized Day Plan & styling prose", "Concierge itinerary · 5.03 s live in SQL (zero Python)."),
                         ("ai.analyze_sentiment()", "Tags Like/Save/Skip feedback positive/negative", "771 ms full OLTP user_feedback write + live toast tag."),
                         ("ai.summarize()", "Writes crisp editorial marketing taglines", "Runs w/ classify + extract in 1 SQL query (4.80 s live)."),
                     ],
                     "sql": (
                         "-- 1) SMART BATCHING 100-ROW AI.IF() (flat single-table WHERE unlocks AIFunctionApply! — see Friction Log F6):\n"
                         "SET LOCAL google_ml_integration.enable_ai_function_acceleration = on;\n"
                         "SELECT item_id FROM catalog_items WHERE item_id = ANY(:ids_100)\n"
                         "  AND ai.if('Suitable for Aarav (Warm Autumn, nut-free, 47F SF)? ' || title, model_id => 'gemini-4-neon');\n"
                         "-- 2) THREE AI FUNCTIONS IN ONE SQL QUERY (Catalog Enrichment):\n"
                         "SELECT title, ai.classify(description, ARRAY['Smart Casual','Resort','Minimalist']),\n"
                         "       ai.extract(description, ARRAY['primary_fabric','vibe_adjectives']), ai.summarize(description) FROM catalog_items;"
                     )},
                ],
            },
            {
                "id": "05_live_fns_and_smart_batch",
                "part": "PART 3 · LIVE PROOF",
                "pause_after": 0.45,
                "narration": (
                    "Watch them run live! In Studio, extract JSON pills, classify tags, and the generated "
                    "Day Plan appear on top. Outfit cards show green A I dot if passes versus red flags, "
                    "A I dot rank scores, and clicking Like fires analyze_sentiment equals positive! "
                    "Catalog Enrichment executes classify, extract, and summarize in one query. "
                    "Now the Smart Batching bonus! Toggling enable_ai_function_acceleration ON versus OFF "
                    "on 50 rows changes the plan from Index Scan at 6.25 million cost to Custom Scan "
                    "A I Function Apply at 500 thousand — 12.5 times lower at 50 rows, 25 times lower at 100! "
                    "Our measured curve proves flat constant-time scaling: 6, 12, 36, and 50 rows all took "
                    "20.9 seconds, crossing over scalar at 33 rows! And Aarav's four Try-Ons stay cached in GCS."
                ),
                "visuals": [
                    {"weight": 0.14, "kind": "fit", "img": SHOTS / "03_recommend_persona_and_dress.png", "bg": DARK,
                     "route": "/ · Studio", "caption": "Live: ai.extract() JSON pills + ai.classify() tags + ai.generate() Day Plan in SQL"},
                    {"weight": 0.15, "kind": "fit", "img": SHOTS / "04_recommend_cards_iceberg.png", "bg": DARK,
                     "route": "/ · Cards + Feedback", "caption": "ai.if() ✓ vs FLAGGED + ai.rank() 7.5/10 + live ai.analyze_sentiment() = 'positive' toast!"},
                    {"weight": 0.16, "kind": "fit", "img": SHOTS / "09_catalog_enrich_ai.png", "bg": DARK,
                     "route": "/ · AI Enrich", "caption": "1 SQL Query = ai.classify() + ai.extract() JSON + ai.summarize() tagline!"},
                    {"weight": 0.21, "kind": "scroll", "img": FP_DIR / "fp_smart_batching.png", "y0": 0, "y1": "bottom",
                     "route": "/ · Smart Batch Lab", "caption": "BONUS: Live 50-row ON vs OFF — Custom Scan (AIFunctionApply): 500K vs 6.25M (25× @ 100!)"},
                    {"weight": 0.20, "kind": "fit", "img": IMGS / "live-benchmarks-chart.png", "bg": DARK,
                     "route": "O(1) Scaling Proof", "caption": "Measured Flat O(1) Curve: 6/12/36/50 rows = ~20.9s · Crossover ~33 rows · 100-row 42.7s cold"},
                    {"weight": 0.14, "kind": "fit", "img": SHOTS / "aarav_lb_06_gallery.png", "bg": DARK,
                     "route": "/lookbook · Gallery", "caption": "Aarav's 4-Look Cached Gallery (gemini-3.1-flash-lite-image · 255 ms warm reload)"},
                ],
            },
            # --- PART 4: PROS, CONS & FUTURE SCOPE ---
            {
                "id": "06_pros_cons_future",
                "part": "PART 4 · ANALYSIS",
                "pause_after": 0.45,
                "narration": (
                    "Honest review. Pros: all seven A I functions run in SQL with full EXPLAIN auditability, "
                    "Smart Batching cuts 100-row planner cost 25 times, gemini-4-neon saves 25 percent with zero "
                    "create_model setup, and Try-On is 3.1 times faster than old Gemini 2.5. "
                    "Cons from our Friction Log: Smart Batching has a fixed 20-second setup cost, so we use "
                    "Adaptive Batching — scalar for 25 rows or fewer, batched above. Subqueries with LIMIT "
                    "silently disable A I Function Apply; use flat WHERE ANY arrays. Also, model_info_view hid "
                    "GA gemini-4-neon and still listed retired 2.5-flash. "
                    "Future scope: A I dot forecast demand trends, scheduled nightly Smart-Batch refreshes, "
                    "SQL prompt A/B versioning, and multi-garment 360 Try-On."
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_pros_cons",
                     "eyebrow": "PART 4 · HONEST EVALUATION (VERIFIED ON LIVE CLOUD RUN + FRICTION LOG)",
                     "heading": "Pros, Cons & Future Scope — Category 2: AI Functions",
                     "pros": [
                         "All 7 ai.* SQL functions built in — zero LangChain/Python LLM retry loops or glue.",
                         "Smart Batching bonus: flat O(1) scaling (~20.9s for 6–50 rows), 1.51× faster @ 50, 25× cost ↓ @ 100.",
                         "25% token savings: GA gemini-4-neon ($3/$15) works natively in SQL with zero create_model().",
                         "3.1× faster Virtual Try-On (3.71s via 3.1-flash-lite-image vs 11.4s old 2.5; 255 ms cached).",
                         "Full auditability: every batch job, model ID & EXPLAIN plan stored inside AlloyDB (20 ms read).",
                     ],
                     "cons": [
                         "F5 (High): ~20.0s fixed Smart Batching startup overhead -> hurts small queries (<=25 rows) w/o Adaptive Batching.",
                         "F6 (High): Subquery FROM (SELECT ... LIMIT n) silently disables AIFunctionApply (needs flat ANY(ARRAY)).",
                         "F16/F3 (High): model_info_view hides GA gemini-4-neon & lists retired 2.5-flash (404) + deprecated Argon.",
                         "F17 (Med): Gemini 4 rejects thinking_level=MINIMAL/NONE & returns empty text on small max_output_tokens.",
                         "Request-time LLM chains (23.1s) are too slow for interactive consumers without offline precompute.",
                     ],
                     "future": [
                         "Add ai.forecast() for seasonal category demand & dynamic inventory forecasting in SQL.",
                         "Scheduled nightly Cloud Scheduler / pg_cron Smart-Batch refresh for 100K+ user profiles.",
                         "Prompt registry & A/B evaluation table inside AlloyDB tracking CTR per model tier.",
                         "Multi-item full-outfit Virtual Try-On (jacket + pants + shoes) & video 360° preview.",
                         "Structured safety guardrails & deterministic allergen verification backed by supplier DB.",
                     ],
                     "bottom_strip": "Zero Legacy 2.5 Anywhere · 7/7 ai.* SQL Functions Live · 25× Cost ↓ (500K vs 12.5M) · Full repros in FRICTION_LOG.md"},
                ],
            },
            # --- PART 5: THANK YOU & GITHUB ---
            {
                "id": "07_thank_you",
                "part": "PART 5 · THANK YOU",
                "pause_after": 0.8,
                "narration": (
                    "Thank you for watching! All SQL queries, our Smart Batching benchmark code, decks, "
                    f"and 18-finding Friction Log are on GitHub at {GITHUB_SPOKEN} for your reference. "
                    "I am Ramesh Gopisetty, Strategic Cloud Engineer in P S O. Take care!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_thankyou",
                     "highlights": [
                         "app/services/recommender.py — All 7 ai.* fns + Adaptive Batching",
                         "app/services/lookbook.py — 100-row Smart Batch + 3.1 Try-On",
                         "docs/category-submissions/02-ai-functions/ — Deck, notes & clips",
                         "FRICTION_LOG.md — F3, F5, F6, F16, F17 + 13 more live findings",
                     ]},
                ],
            },
        ],
    },

    # =========================================================================
    # CATEGORY 3: DIRECT APACHE ICEBERG ACCESS  (~545 words -> ~3m 30s)
    # =========================================================================
    {
        "slug": "03-apache-iceberg",
        "num": 3,
        "category_label": "CATEGORY 3 · DIRECT APACHE ICEBERG ACCESS",
        "title": "AuraRec AI · Zero-ETL Iceberg HTAP",
        "subtitle": "Live 3-Way Joins Over 50,000 Cloud Storage Apache Iceberg v2 Rows Inside Operational PostgreSQL",
        "out_filename": "AuraRec_Cat3_Apache_Iceberg_Narrated_Presentation.mp4",
        "accent": BLUE,
        "accent2": TEAL,
        "hero_shot": SHOTS / "10_iceberg_htap_trends.png",
        "hero_ivory": False,
        "title_pills": ["USING iceberg (v2)", "51,560 GCS Rows", "400 MB Columnar", "583.7 ms 3-Way HTAP"],
        "scenes": [
            # --- PART 1: INTRO + LIVE APP + SIMPLE CONCEPT ---
            {
                "id": "01_intro",
                "part": "PART 1 · INTRO",
                "pause_after": 0.5,
                "narration": (
                    "Hello! I am Ramesh Gopisetty, Strategic Cloud Engineer in Google Cloud P S O. "
                    "Today I present AuraRec A I for Category Three: Direct Apache Iceberg Access. "
                    "In three and a half minutes, I will show how 50,000 Cloud Storage rows power live shopping "
                    "badges with zero ETL, review our architecture and Iceberg SQL, share pros, cons — "
                    "including critical finding F14 — future scope, and our GitHub repo."
                ),
                "visuals": [{"weight": 1.0, "kind": "card_title"}],
            },
            {
                "id": "02_app_and_concept",
                "part": "PART 1 · CONCEPT",
                "pause_after": 0.45,
                "narration": (
                    "Meet Aarav in San Francisco at 47 degrees. See that green badge, 'Trending in San Francisco'? "
                    "In the Admin Lookbook, you see 797 Iceberg cohort events, a one-click 'Iceberg Surging' filter, "
                    "and live badges on every card: plus 26 percent with 37 percent CTR, plus 50 percent with 64 percent CTR! "
                    "Zero bytes of those 50,000 rows were ever copied into Postgres! "
                    "Think of a Public Library: old ETL is photocopying 50,000 books onto your desk every night — "
                    "slow, duplicate, and stale. Direct Iceberg lets AlloyDB read open Parquet straight off the "
                    "Cloud Storage shelf and mix it live with clicks from two seconds ago!"
                ),
                "visuals": [
                    {"weight": 0.21, "kind": "fit", "img": SHOTS / "aarav_fy_01_review_item.png", "bg": IVORY,
                     "route": "/for-you", "caption": "See 'Trending in San Francisco'? Computed directly from Apache Iceberg v2 Parquet on GCS!"},
                    {"weight": 0.21, "kind": "fit", "img": SHOTS / "aarav_lb_01_hero.png", "bg": DARK,
                     "route": "/lookbook", "caption": "Lookbook banner: 'Iceberg HTAP (797 cohort events)' + 1-click 'Iceberg Surging' pill (29 ms)"},
                    {"weight": 0.23, "kind": "fit", "img": SHOTS / "aarav_lb_02_cards_links.png", "bg": DARK,
                     "route": "/lookbook · Cards", "caption": "Zero-ETL lift & CTR right on shoppable cards: +26% · 37% CTR and +50% · 64% CTR!"},
                    {"weight": 0.35, "kind": "card_concept",
                     "eyebrow": "PART 1 · THE SIMPLE CONCEPT (PUBLIC LIBRARY ANALOGY)",
                     "heading": "Why Zero-ETL Direct Iceberg Beats Nightly Data Copying",
                     "analogy": "Stop Photocopying 50,000 Library Books Every Night — Read Them Straight Off the Shelf!",
                     "boxes": [
                         ("Old Way: Nightly ETL", "Spark/Dataflow jobs copy Parquet into Postgres -> duplicate storage, pipeline breaks & 24h stale data.", AMBER),
                         ("New Way: USING iceberg", "Point a standard SQL table at a GCS URI — AlloyDB reads open v2 Parquet files live, zero copies!", BLUE),
                         ("AlloyDB OLTP (9 Tables)", "Fast everyday read/write: 120 catalog items, 4 profiles, 10 trips, 1,000 Top-100 & fresh clicks.", GREEN),
                         ("GCS Iceberg (2 Tables)", "50,000 interactions (1.0 MB) + 1,560 trends (39 KB) — openly shared w/ BigQuery & Spark!", TEAL),
                     ],
                     "footer_note": "Zero ETL · Zero Duplicate Storage · Zero Vendor Lock-In · True Real-Time HTAP in 1 SQL Query!"},
                ],
            },
            # --- PART 2: ARCHITECTURE ---
            {
                "id": "03_architecture",
                "part": "PART 2 · ARCHITECTURE",
                "pause_after": 0.45,
                "narration": (
                    "Everything is serverless and co-located in U S west one — zero cross-region egress. "
                    "Our private Cloud Storage bucket (with UBLA and Public Access Prevention) holds open "
                    "Apache Iceberg v2 Snappy Parquet files, Avro manifests, and zero delete files. "
                    "Read-only object viewer IAM is granted to AlloyDB's per-cluster service account. "
                    "AlloyDB Express PG 18.4 enables its 400-megabyte Columnar Engine and Iceberg flags, "
                    "joining cold lakehouse history directly with hot operational tables — while BigQuery and "
                    "Spark share the exact same bucket!"
                ),
                "visuals": [
                    {"weight": 0.60, "kind": "fit", "img": IMGS / "iceberg-htap-diagram.jpg", "bg": DARK,
                     "route": "Zero-ETL HTAP Flow", "caption": "GCS Iceberg v2 Snappy Parquet -> USING iceberg -> 400 MB Columnar Engine -> Live PG OLTP Join"},
                    {"weight": 0.40, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                     "route": "us-west1 · Serverless", "caption": "Co-located in us-west1: Cloud Run + AlloyDB Express (6s setup, $0 idle) + Private GCS Bucket"},
                ],
            },
            # --- PART 3: DETAILED METHODS, DDL, FLAGS & LIVE HTAP PROOF ---
            {
                "id": "04_methods_card",
                "part": "PART 3 · FEATURES & SQL",
                "pause_after": 0.4,
                "narration": (
                    "Here are the exact Iceberg features and SQL methods we used. "
                    "First, CREATE TABLE USING iceberg WITH a GCS URI mounts two live tables: "
                    "iceberg_user_interactions with 50,000 rows in 1 megabyte, and iceberg_regional_trends "
                    "with 1,560 rows — with NOT NULL strictly matching required Avro fields. "
                    "Second, three instance flags power native vectorized reads: columnar_engine enabled "
                    "(400 megabytes), enable_iceberg_reads, and enable_iceberg_predicate_pushdown — skipping "
                    "unrelated Parquet row groups by city and season. "
                    "Third, our 3-way H-tap SQL query uses COUNT FILTER for click-through rate, sums revenue, "
                    "and joins GCS Iceberg with live catalog_items and real-time user_feedback!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_methods",
                     "eyebrow": "PART 3 · EXACT ICEBERG DDL, INSTANCE FLAGS & HTAP SQL METHODS",
                     "heading": "Six Core Building Blocks of Direct Apache Iceberg Access",
                     "rows": [
                         ("USING iceberg (50K)", "iceberg_user_interactions -> 1.0 MB v2 Snappy Parquet", "50,000 views/likes/saves/purchases · 301.5 ms filtered agg."),
                         ("USING iceberg (1,560)", "iceberg_regional_trends -> 39 KB v2 Snappy Parquet", "City × season × style trend lifts & demand index badges."),
                         ("Columnar Engine", "google_columnar_engine.enabled = on (400 MB Express)", "Vectorized column-only scans; zero force-load needed!"),
                         ("Predicate Pushdown", "enable_iceberg_predicate_pushdown = on", "Pushes city & season filters down to skip Parquet row groups."),
                         ("3-Way HTAP Join", "JOIN catalog_items + LEFT JOIN user_feedback + COUNT FILTER", "583.7 ms live fusion of GCS history + clicks 2s ago!"),
                         ("Per-Cluster SA IAM", "roles/storage.objectViewer on cluster serviceAccountEmail", "Least-privilege private GCS access (UBLA + PAP enforced)."),
                     ],
                     "sql": (
                         "-- 1) ATTACH ZERO-ETL ICEBERG v2 TABLE (db/03_iceberg_tables.sql — zero bytes imported into PG disk!):\n"
                         "CREATE TABLE iceberg_user_interactions (event_id BIGINT NOT NULL, item_id TEXT NOT NULL, city TEXT NOT NULL,\n"
                         "  season TEXT NOT NULL, event_type TEXT NOT NULL, spend_usd DOUBLE PRECISION NOT NULL, event_ts TIMESTAMPTZ NOT NULL)\n"
                         "USING iceberg WITH (uri = 'gs://pso-query-benchmark-aurarec-usw1/iceberg/user_interaction_history');\n"
                         "-- 2) LIVE 3-WAY HTAP JOIN (583.7 ms! GCS 50K + Live catalog_items + Live user_feedback):\n"
                         "SELECT c.title, COUNT(i.event_id) AS events, ROUND(100.0*COUNT(*) FILTER(WHERE i.event_type<>'impression')/COUNT(*),1) AS ctr,\n"
                         "       ROUND(SUM(i.spend_usd)::numeric,0) AS hist_rev, COUNT(DISTINCT f.feedback_id) AS live_fb\n"
                         "FROM iceberg_user_interactions i JOIN catalog_items c USING(item_id) LEFT JOIN user_feedback f USING(item_id)\n"
                         "WHERE i.city=:city AND i.season=:season GROUP BY c.title ORDER BY ctr DESC LIMIT 10;"
                     )},
                ],
            },
            {
                "id": "05_live_htap_and_travel",
                "part": "PART 3 · LIVE PROOF",
                "pause_after": 0.45,
                "narration": (
                    "Let us see it running live! Our Iceberg H-tap tab reads 50,000 zero-ETL rows and finishes "
                    "the 3-way join in 583.7 milliseconds via the 400-megabyte Columnar Engine! "
                    "Regional trends surge up to plus 66.2 percent, and Row Number One on the right is Aarav's "
                    "own Espresso Tech-Wool Overshirt — 49 events, 81.6 percent CTR, 672 dollars historical revenue! "
                    "Watch travel cohort switching: clicking Aarav's Austin Summit trip (66 degrees) shifts "
                    "predicate pushdown from 797 San Francisco events to 890 Austin events! "
                    "Our 20-millisecond Audit Log proves sub-1.3-second zero-ETL recomputes — Chicago 0.94 seconds, "
                    "Austin 1.02, San Francisco 1.30 — and EXPLAIN confirms native Hash Left Joins over both "
                    "Iceberg tables plus active Columnar Engine flags."
                ),
                "visuals": [
                    {"weight": 0.22, "kind": "fit", "img": SHOTS / "10_iceberg_htap_trends.png", "bg": DARK,
                     "route": "/ · Iceberg HTAP", "caption": "LIVE! 50,000 GCS rows · 583.7 ms 3-way join · #1 Espresso Overshirt (81.6% CTR, $672 rev!)"},
                    {"weight": 0.18, "kind": "scroll", "img": FP_DIR / "fp_iceberg_system.png", "y0": 0, "y1": "bottom",
                     "route": "/ · Full Iceberg", "caption": "Both tables live: iceberg_user_interactions (50K) + iceberg_regional_trends (1,560) + flags"},
                    {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_lb_07_austin_trip.png", "bg": DARK,
                     "route": "/lookbook · Travel", "caption": "1-click switch to Austin Summit (66°F) -> 890 live Iceberg cohort events!"},
                    {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_lb_09_audit.png", "bg": DARK,
                     "route": "/lookbook · Audit", "caption": "20 ms Audit Log: zero-ETL recompute — CHI 0.94s · ATX 1.02s · SF 1.30s"},
                    {"weight": 0.14, "kind": "fit", "img": SHOTS / "06_live_sql_and_explain.png", "bg": DARK,
                     "route": "/ · EXPLAIN", "caption": "EXPLAIN proof: Hash Left Joins on ic.cohort_ctr + it.trend_lift_pct + live user_feedback"},
                    {"weight": 0.12, "kind": "fit", "img": SHOTS / "11_system_introspection.png", "bg": DARK,
                     "route": "/ · System Flags", "caption": "Verified: columnar_engine=on (400 MB) + iceberg_reads=on + predicate_pushdown=on"},
                ],
            },
            # --- PART 4: PROS, CONS & FUTURE SCOPE ---
            {
                "id": "06_pros_cons_future",
                "part": "PART 4 · ANALYSIS",
                "pause_after": 0.45,
                "narration": (
                    "Honest review. Pros: zero ETL and zero duplicate storage; open Parquet shared across "
                    "BigQuery, Spark, and AlloyDB; 301.5-millisecond filtered aggregates and 583.7-millisecond "
                    "3-way H-tap joins; instant travel cohorts; and zero-dollar idle Express. "
                    "Cons from our Friction Log: CRITICAL finding F14 — calling google_columnar_engine_add with "
                    "force_foreground true on 1-vCPU Express spawns two workers, wedges Postgres while status "
                    "shows READY, and blocks restarts! Skip it — normal SELECT already uses the Columnar Engine. "
                    "Also: IAM requires the per-cluster service account, NOT NULL fails only at SELECT time, "
                    "Columnar cache caps at 400 MB, and reads are read-only with zero delete files. "
                    "Future scope: Dataflow CDC streaming clicks back to Iceberg, BigLake REST catalog, "
                    "time-travel queries, and 100-million-row HA AlloyDB benchmarks."
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_pros_cons",
                     "eyebrow": "PART 4 · HONEST EVALUATION (INCLUDES CRITICAL FINDING F14!)",
                     "heading": "Pros, Cons & Future Scope — Category 3: Direct Apache Iceberg",
                     "pros": [
                         "True Zero-ETL: 51,560 rows stay in GCS (1.04 MB Parquet) — zero copying, zero stale sync lag.",
                         "Open multi-engine lakehouse: BigQuery, Spark & AlloyDB share the exact same v2 Parquet files.",
                         "Sub-second HTAP: 301.5 ms 50K filtered agg · 513 ms COUNT(*) · 583.7 ms 3-way live join.",
                         "Instant dynamic cohorts: SF (797) -> ATX (890) -> CHI (831) recomputed in 0.94s–1.30s.",
                         "Plain PostgreSQL SQL + private GCS IAM (UBLA/PAP) + $0 idle auto-pause on Express.",
                     ],
                     "cons": [
                         "F14 (CRITICAL!): columnar_engine_add(force_foreground=>true) wedges 1-vCPU Express & stalls restart -> skip it!",
                         "F12 (High): Authenticates as per-cluster SA (c-...@), NOT project agent service-<NUM>@ -> 403 surprise.",
                         "F13 (Med): NOT NULL schema mismatch only fails at SELECT time, not during CREATE TABLE.",
                         "Fixed 400 MB Columnar Engine cache on Express; ~55s flag restart (F15); read-only (no INSERT into Iceberg).",
                         "Requires clean v2 manifests without delete files; 50K rows is a prototype-scale lakehouse.",
                     ],
                     "future": [
                         "Closed-loop CDC/Dataflow pipeline exporting live user_feedback clicks back into GCS Iceberg.",
                         "BigLake Metastore / Iceberg REST Catalog federation (no static URI / manual version-hint).",
                         "Support Iceberg time-travel / snapshot-diff queries to compare trend shifts week-over-week.",
                         "Scale test to 100M+ partitioned Parquet rows on production multi-vCPU HA AlloyDB.",
                         "Pair Iceberg cohort history with ai.forecast() for proactive seasonal inventory alerts.",
                     ],
                     "bottom_strip": "Zero Bytes Copied Into PG · 301.5 ms Agg · 583.7 ms 3-Way Join · CRITICAL F14 C++ logs & Op IDs in FRICTION_LOG.md"},
                ],
            },
            # --- PART 5: THANK YOU & GITHUB ---
            {
                "id": "07_thank_you",
                "part": "PART 5 · THANK YOU",
                "pause_after": 0.8,
                "narration": (
                    "Thank you for watching! Our Iceberg v2 generator, USING iceberg SQL DDL, H-tap queries, "
                    f"and full Friction Log with critical finding F14 are on GitHub at {GITHUB_SPOKEN}. "
                    "I am Ramesh Gopisetty, Strategic Cloud Engineer in P S O. Thank you!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_thankyou",
                     "highlights": [
                         "db/03_iceberg_tables.sql — USING iceberg DDL + HTAP query",
                         "scripts/generate_iceberg.py — Reproducible v2 Parquet publisher",
                         "docs/category-submissions/03-apache-iceberg/ — Deck & clips",
                         "FRICTION_LOG.md — CRITICAL F14 + F12, F13, F15 w/ GCP Op IDs",
                     ]},
                ],
            },
        ],
    },

    # =========================================================================
    # CATEGORY 4: BEST COMBO — FLAGSHIP  (~585 words -> ~3m 48s)
    # =========================================================================
    {
        "slug": "04-best-combo",
        "num": 4,
        "category_label": "CATEGORY 4 · BEST COMBO (FLAGSHIP — ALL 3 PILLARS + CAT 5)",
        "title": "AuraRec AI · Full Best-Combo Platform",
        "subtitle": "AI Search + 7 SQL AI Functions (25× Smart Batching) + 50K Direct Apache Iceberg — In One Serverless DB",
        "out_filename": "AuraRec_Cat4_Best_Combo_Narrated_Presentation.mp4",
        "accent": GREEN,
        "accent2": PURPLE,
        "hero_shot": SHOTS / "aarav_fy_02_on_me.png",
        "hero_ivory": True,
        "title_pills": ["AI Search + PostGIS", "7 ai.* + 25× Batch", "50K Direct Iceberg", "100% $0-Idle Serverless"],
        "scenes": [
            # --- PART 1: INTRO + LIVE APP + SIMPLE CONCEPT ---
            {
                "id": "01_intro",
                "part": "PART 1 · INTRO",
                "pause_after": 0.5,
                "narration": (
                    "Hello! I am Ramesh Gopisetty, Strategic Cloud Engineer in Google Cloud P S O. "
                    "Welcome to our flagship Category Four entry — Best Combo — AuraRec A I! "
                    "In under four minutes, I will bring up the live app and simple concept, walk through "
                    "our serverless architecture, detail all three pillars — A I Search, A I Functions, and "
                    "Direct Iceberg — cover pros, cons, future scope, and share our GitHub link."
                ),
                "visuals": [{"weight": 1.0, "kind": "card_title"}],
            },
            {
                "id": "02_app_and_concept",
                "part": "PART 1 · CONCEPT",
                "pause_after": 0.45,
                "narration": (
                    "Planning a dinner or trip usually bounces between weather, fashion, maps, and allergy apps. "
                    "Meet Aarav in San Francisco at 47 degrees. On our calm 'For You' page, he sees a Cognac Suede "
                    "Jacket matched at 89 percent and trending locally. Tap 'On Me' — and Aarav sees himself wearing "
                    "it on a San Francisco street! Today's Plan pairs outfit, Saffron Cypress dinner (1.7 kilometers), "
                    "and Golden Gate trail. "
                    "Our concept rests on two simple ideas: first, consolidate FIVE separate backend systems into "
                    "ONE AlloyDB Express database serving three apps — Shopper, Admin Lookbook, and Dev SQL Studio. "
                    "Second, Restaurant Kitchen Prep: run heavy A I offline once instead of waiting 23 seconds live "
                    "— serving 100 picks in 29 milliseconds, 600 times faster!"
                ),
                "visuals": [
                    {"weight": 0.16, "kind": "fit", "img": SHOTS / "aarav_fy_01_review_item.png", "bg": IVORY,
                     "route": "/for-you", "caption": "Meet Aarav (SF 47°F · Warm Autumn · nut-free): 1 calm pick at a time, 89% for you"},
                    {"weight": 0.18, "kind": "fit", "img": SHOTS / "aarav_fy_02_on_me.png", "bg": IVORY,
                     "route": "/for-you", "caption": "1-tap 'On Me' flip: Aarav wearing the Cognac Suede Jacket on a SF cobblestone street!"},
                    {"weight": 0.16, "kind": "fit", "img": SHOTS / "aarav_fy_03_todays_plan.png", "bg": IVORY,
                     "route": "/for-you", "caption": "Today's Plan: Wear ($310) + Saffron Cypress (1.7 km) + Lands End Trail (7.7 km)"},
                    {"weight": 0.25, "kind": "fit", "img": IMGS / "before-after-consolidation.jpg", "bg": DARK,
                     "route": "5 -> 1 Consolidation", "caption": "Replace Vector DB + Search Engine + Geo + ETL Warehouse + AI Glue with ONE DB!"},
                    {"weight": 0.25, "kind": "fit", "img": KIT_IMGS / "precompute_vs_realtime_diagram.png", "bg": DARK,
                     "route": "Kitchen Prep Pattern", "caption": "Restaurant Kitchen Prep: 23.1s live AI -> 29–38.7 ms precomputed Top-100 (~600× faster!)"},
                ],
            },
            # --- PART 2: ARCHITECTURE ---
            {
                "id": "03_architecture",
                "part": "PART 2 · ARCHITECTURE",
                "pause_after": 0.45,
                "narration": (
                    "Our architecture has four serverless blocks in U S west one. "
                    "Cloud Run hosts 3 web pages and 24 APIs at zero idle. "
                    "AlloyDB Express PG 18.4 — provisioned in 6 seconds, 1.2-millisecond mTLS, zero-dollar "
                    "auto-pause — holds 9 live tables: 120 items, 4 profiles, 10 trips, 1,000 Top-100 rows, "
                    "cached Try-Ons, and audit logs. "
                    "Cloud Storage holds 51,560 open Iceberg v2 rows read with zero ETL. "
                    "Vertex A I supplies gemini-4-neon, 3.5-flash-lite, 3.1-flash-lite-image, and "
                    "gemini-embedding-2 — zero legacy 2.5! Pins 1 to 9 map every UI element directly to AlloyDB."
                ),
                "visuals": [
                    {"weight": 0.50, "kind": "fit", "img": IMGS / "architecture-diagram.jpg", "bg": DARK,
                     "route": "us-west1 · Serverless", "caption": "4 Serverless Blocks: Cloud Run + AlloyDB Express PG 18.4 (9 tables) + GCS Iceberg (2 tables) + Vertex AI"},
                    {"weight": 0.50, "kind": "fit", "img": KIT_IMGS / "alloydb_feature_map_visual.png", "bg": DARK,
                     "route": "Pins 1–9 Feature Map", "caption": "Exact Visual Map: Pins 1–9 link Aarav's /for-you, /lookbook & / Studio directly to AlloyDB features!"},
                ],
            },
            # --- PART 3: ALL 3 PILLARS — DETAILED METHODS & LIVE PROOF ---
            {
                "id": "04_pillar1_and_2",
                "part": "PART 3 · SEARCH + AI",
                "pause_after": 0.4,
                "narration": (
                    "Now the exact methods across Pillars One and Two. "
                    "Pillar One — A I Search: alloydb_scann cosine vectors, A I dot text and image_embedding "
                    "(768-dim MRL gemini-embedding-2), native pg_textsearch B M 25, and PostGIS S T D Within "
                    "and S T Distance — fused via 3-Way R R F! Live Hybrid Bench answers a spicy allergy query "
                    "in 268.7 milliseconds with 72.5 percent ScaNN and 20.861 B M 25. "
                    "Pillar Two — A I Functions: all seven SQL functions — extract, classify, if, rank, generate, "
                    "analyze_sentiment, and summarize (3 in 1 query!). Smart Batching unlocks Custom Scan "
                    "A I Function Apply: flat 20.9-second scaling from 6 to 50 rows and 25 times lower EXPLAIN cost "
                    "at 100 rows! Plus 3.71-second Virtual Try-On with four store links."
                ),
                "visuals": [
                    {"weight": 0.24, "kind": "card_methods",
                     "eyebrow": "PART 3 · ALL 16 ALLOYDB EXPRESS FEATURES ACROSS 3 PILLARS",
                     "heading": "One Database Combining AI Search + 7 AI Functions + Direct Iceberg",
                     "rows": [
                         ("Pillar 1 · ScaNN+Embed2", "alloydb_scann + ai.text/image_embedding (768d MRL)", "Shared text & photo vector space · 207 ms warm embed."),
                         ("Pillar 1 · BM25+PostGIS", "pg_textsearch (<@>) + 3-Way RRF + ST_DWithin/Distance", "268.7 ms live SQL · 1.51 km exact geo · 29 ms Top-100."),
                         ("Pillar 2 · 7 ai.* SQL", "extract·classify·if·rank·generate·sentiment·summarize", "Zero LangChain · 797 ms scalar · 3 fns in 1 SQL (4.80s)."),
                         ("Pillar 2 · Smart Batch", "AIFunctionApply + Adaptive <=25 + gemini-4-neon", "Flat O(1) ~20.9s (6–50 rows) · 25× lower cost @ 100!"),
                         ("Pillar 2 · Try-On AI", "gemini-3.1-flash-lite-image + 3-model modal picker", "3.71 s raw (3.1× faster than 2.5) · 255 ms warm cache."),
                         ("Pillar 3 · Iceberg HTAP", "USING iceberg (50K+1.56K) + 400 MB Columnar + Pushdown", "301.5 ms agg · 583.7 ms 3-way join · Zero ETL!"),
                     ],
                     "sql": (
                         "-- ONE UNIFIED ENGINE: ScaNN (<=>) + BM25 (<@>) + PostGIS (ST_DWithin) + Direct Iceberg (USING iceberg) + ai.if() Smart Batch\n"
                         "-- Stored Top-100: 29–38.7 ms DB | Ranked 100: 45 ms | Live Hybrid: 268.7 ms | 3-Way Iceberg Join: 583.7 ms | Audit: 20 ms"
                     )},
                    {"weight": 0.22, "kind": "scroll", "img": FP_DIR / "fp_hybrid_food.png", "y0": 0, "y1": "bottom",
                     "route": "Pillar 1 · AI Search", "caption": "268.7 ms Live Hybrid SQL: 72.5% ScaNN + 20.861 BM25 -> RRF + ai.rank() checkbox!"},
                    {"weight": 0.18, "kind": "fit", "img": SHOTS / "09_catalog_enrich_ai.png", "bg": DARK,
                     "route": "Pillar 2 · 7 ai.* Fns", "caption": "All 7 ai.* SQL functions live — here classify + extract JSON + summarize in 1 SQL query!"},
                    {"weight": 0.19, "kind": "fit", "img": SHOTS / "08_smart_batching_explain.png", "bg": DARK,
                     "route": "Pillar 2 · 25× Batch", "caption": "Smart Batching EXPLAIN: AIFunctionApply 500K vs 6.25M (12.5× @ 50, 25× @ 100 rows!)"},
                    {"weight": 0.17, "kind": "fit", "img": SHOTS / "aarav_lb_04_tryon_cognac.png", "bg": DARK,
                     "route": "Pillar 2 · Try-On", "caption": "Aarav Before/After Try-On: 3.1-flash-lite-image (3.71s) + 4 online store links"},
                ],
            },
            {
                "id": "05_pillar3_iceberg_and_audit",
                "part": "PART 3 · ICEBERG + PROOF",
                "pause_after": 0.45,
                "narration": (
                    "Pillar Three — Direct Apache Iceberg Access: two open GCS v2 Parquet tables attached via "
                    "USING iceberg with zero ETL. Our 400-megabyte Columnar Engine and predicate pushdown run "
                    "50K aggregates in 301.5 milliseconds and a live 3-way H-tap join — GCS plus catalog plus "
                    "live feedback — in 583.7 milliseconds, with Aarav's Espresso Overshirt number one at "
                    "81.6 percent CTR! "
                    "Together: switching to Aarav's Austin Summit trip (66 degrees) refreshes weather, PostGIS, "
                    "and 890 Iceberg events in one second. Every job, 300 rows, and 4 Try-Ons audit in "
                    "20 milliseconds — backed by 24 OpenAPI endpoints."
                ),
                "visuals": [
                    {"weight": 0.25, "kind": "fit", "img": SHOTS / "10_iceberg_htap_trends.png", "bg": DARK,
                     "route": "Pillar 3 · Iceberg", "caption": "50,000 GCS Rows · 583.7 ms 3-Way HTAP Join · #1 Espresso Overshirt (81.6% CTR!)"},
                    {"weight": 0.22, "kind": "fit", "img": SHOTS / "aarav_lb_07_austin_trip.png", "bg": DARK,
                     "route": "/lookbook · Travel", "caption": "All 3 Pillars Together: Austin 66°F -> Weather + PostGIS + 890 Iceberg cohort events!"},
                    {"weight": 0.20, "kind": "fit", "img": SHOTS / "aarav_lb_09_audit.png", "bg": DARK,
                     "route": "/lookbook · Audit", "caption": "20 ms Audit Log: 300 stored rows, 3 jobs (0.94s–1.30s), 4 cached Try-Ons, click log"},
                    {"weight": 0.19, "kind": "fit", "img": IMGS / "live-benchmarks-chart.png", "bg": DARK,
                     "route": "Live Benchmarks", "caption": "Full Verified Benchmark Suite: Flat O(1) Smart Batch curve + 29–38.7 ms online reads"},
                    {"weight": 0.14, "kind": "fit", "img": SHOTS / "12_openapi_swagger.png", "bg": DARK,
                     "route": "/docs · 24 APIs", "caption": "24 Documented OpenAPI 3.1 Endpoints — ready for web, mobile & partner storefronts"},
                ],
            },
            # --- PART 4: PROS, CONS & FUTURE SCOPE ---
            {
                "id": "06_pros_cons_future",
                "part": "PART 4 · ANALYSIS",
                "pause_after": 0.45,
                "narration": (
                    "Honest review. Pros: replaces five systems with one PG 18.4 DB — zero ETL, 29-millisecond "
                    "storefront loads, 25 times lower batch cost, 25 percent cheaper gemini-4-neon, 3.1-times "
                    "faster Try-On, and zero-dollar idle. "
                    "Cons — 18 verified findings in FRICTION_LOG dot md for Category Five: CRITICAL F14 "
                    "(force-loading Iceberg hung 1-vCPU Express), F16 (model_info_view hid neon), F5/F6 "
                    "(20-second batch startup and subquery LIMIT pitfall), F4/F8 (3072d MRL ignored), F12 "
                    "(per-cluster SA IAM), and ~20-second auto-pause wake-up. "
                    "Future scope: HA AlloyDB scaling, CDC feedback streaming to BigLake Iceberg, A I dot forecast, "
                    "live retailer webhooks, and a multilingual voice concierge."
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_pros_cons",
                     "eyebrow": "PART 4 · HONEST EVALUATION (18 VERIFIED FRICTION LOG FINDINGS · CAT. 5)",
                     "heading": "Pros, Cons & Future Scope — Category 4: Best Combo",
                     "pros": [
                         "5 -> 1 unification: Vector + BM25 + Geo + 7 AI Fns + Direct Iceberg in ONE PG 18.4 DB.",
                         "Production-grade speed: 29–38.7 ms Top-100 (~600× < 23.1s live) · 255 ms warm Try-On.",
                         "Smart cost engineering: 25× Smart Batch cost ↓ · 25% < Argon (gemini-4-neon) · $0 idle.",
                         "Zero-ETL open lakehouse: 51,560 GCS Iceberg rows joined live in 583.7 ms w/ zero copies.",
                         "Complete end-to-end UX: 3 audience apps (/for-you, /lookbook, /), 24 APIs, full audit log.",
                     ],
                     "cons": [
                         "F14 (CRITICAL): columnar_engine_add(force_foreground=>true) hung 1-vCPU Express -> skip it.",
                         "F16/F3 (High): model_info_view hides GA gemini-4-neon & still lists retired 2.5-flash (404).",
                         "F5/F6 (High): Smart Batch ~20s fixed startup + subquery LIMIT disables AIFunctionApply.",
                         "F4/F8/F12 (High): 768d MRL ignored (3072d), ScaNN timeout, per-cluster SA for Iceberg IAM.",
                         "Express limits: ~20s auto-pause wake-up, 1–2 vCPU / 400 MB Columnar; synthetic demo catalog.",
                     ],
                     "future": [
                         "Seamless HA AlloyDB upgrade -> 1M+ SKUs, 100M+ Iceberg rows & zero wake-up cold starts.",
                         "Closed-loop CDC/Dataflow feedback export back into BigLake Iceberg + learned RRF ranking.",
                         "ai.forecast() seasonal demand trends + automated nightly pg_cron Smart-Batch refreshes.",
                         "Real retailer APIs for live inventory, pricing, checkout webhooks & affiliate attribution.",
                         "Multilingual voice concierge, closet-memory graph & multi-garment 360° Virtual Try-On.",
                     ],
                     "bottom_strip": "5/5 pytest Passed · 0 Console Errors · 18 Verified Friction Log Findings (1 Crit · 6 High · 7 Med · 4 Low) in FRICTION_LOG.md"},
                ],
            },
            # --- PART 5: THANK YOU & GITHUB ---
            {
                "id": "07_thank_you",
                "part": "PART 5 · THANK YOU",
                "pause_after": 0.8,
                "narration": (
                    "Thank you for watching AuraRec A I! All source code, SQL scripts, per-category "
                    "presentation kits, and our 18-item Friction Log are available on GitHub at "
                    f"{GITHUB_SPOKEN} for your reference. "
                    "I am Ramesh Gopisetty, Strategic Cloud Engineer in P S O. Happy building!"
                ),
                "visuals": [
                    {"weight": 1.0, "kind": "card_thankyou",
                     "highlights": [
                         "app/ & db/ — Full FastAPI app (3 UIs, 24 APIs) + 5 PG 18 SQL scripts",
                         "scripts/ — AlloyDB Express setup, Iceberg v2 generator & Cloud Run deploy",
                         "docs/category-submissions/ — Standalone kits for Categories 1–4",
                         "FRICTION_LOG.md — 18 verified findings (Category 5 submission)",
                     ]},
                ],
            },
        ],
    },
]
