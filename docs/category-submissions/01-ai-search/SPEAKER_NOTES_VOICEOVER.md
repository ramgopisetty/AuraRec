# AuraRec AI · Search — Plain-English Speaker Notes & Voice-Over Script

> **Hackathon Track:** **Cat 1 · AI Search** *(+ Category 5: Best Friction Log)*  
> **Example Persona:** **Aarav Sharma** (Cloud Architect · San Francisco, CA `47°F` · Warm Autumn · `nut-free` · Austin `66°F` Summit & Chicago `27°F` Client trips)  
> **Full Silent Demo Master:** `videos/00_cat1_ai_search_full_silent.mp4` (**`03:15`** · `6.56 MB` · `-91.0 dB` pure silence — right inside the official **3–5 minute** video window!)  
> **Tip:** Open `AuraRec_Cat1_AI_Search.html` and press **`N`** at any time for the built-in live teleprompter.

---

## 1. Quick Plain-English Glossary & Pronunciation Guide

| Term | How to Say It | Plain-English Meaning |
| :--- | :--- | :--- |
| ScaNN (`alloydb_scann`) | Pronounced "scan" | Searches by meaning & vibe, like a stylist who gets what you mean even with different words. |
| Multimodal Embedding (`gemini-embedding-2`) | 768-dim MRL | Turns BOTH text and raw photos into the same 768-number map so a picture can search text! |
| BM25 (`pg_textsearch`) | "B-M twenty-five" | Native PG 18 exact-keyword index, like the alphabetical index in a cookbook. |
| 3-Way RRF | "R-R-F" (Reciprocal Rank Fusion) | Combines 3 judges' ranked lists (text + photo + exact words) fairly into one score. |
| PostGIS (`ST_DWithin`) | "Post-Jiss" | Built-in GPS tape measure calculating true Earth-curved distances in kilometers. |
| `ai.rank()` | "A-I dot rank" | Optional LLM head-judge that double-checks and re-orders the top search hits. |

---

## 2. Pacing Guide

- **Fast 3–4 Min Recorded Video (Recommended for Drive Submission):** Drop `videos/00_cat1_ai_search_full_silent.mp4` (`03:15`) into QuickTime / iMovie / Loom and read **Section 4** word-for-word from top to bottom! Every scene has a visible bottom progress bar so you know exactly when the next screen appears.
- **5–6 Min Live Demo Slam Pitch:** Walk through Slides 1–8 in `AuraRec_Cat1_AI_Search.html` (press **`N`** for notes) — spend ~30s on each concept/SQL slide and play the 3 short clips (or switch live via Section 5).

---

## 3. Slide-by-Slide Speaking Script (Slides 1–8)

*(Also embedded inside the Presenter Notes of every slide in `AuraRec_Cat1_AI_Search.pptx` and the Press-`N` drawer in `AuraRec_Cat1_AI_Search.html`.)*

### Slide 1 — Title: AuraRec AI · Search
> Hello! I'm submitting AuraRec Search for Category 1: AI Search. The big idea is simple: when people look for an outfit, a restaurant, or something to do, they don't just type keywords — they think in vibes, photos, strict dietary terms like 'nut-free', and exact GPS distance. Normally building that needs three or four separate search engines. We built ALL four search superpowers inside ONE single AlloyDB Express PostgreSQL 18.4 database. Let's start with a quick 1-minute demo through the eyes of Aarav in San Francisco.

### Slide 2 — Meet Aarav: Instant Hybrid Search Without a Drop of Jargon *(Plays Clip 1 · 01:02)*
> [PLAY VIDEO 1 — 01:02] Meet Aarav, a Cloud Architect waking up to a cool 47-degree morning in San Francisco. On our '/for-you' page, notice zero search jargon — just a Cognac Suede Chelsea Jacket scored '89% for you'. On 'Today's Plan', the exact same search table gives him a complete evening: what to wear, Saffron Cypress restaurant 1.7 km away, and Lands End trail 7.7 km away. Switching to '/lookbook', all 100 pre-ranked hybrid search hits load in just 29 milliseconds! Click Ranked List (#1–#100) and in 45 ms you see exact PostGIS distances (0.5 km, 1.7 km) and ScaNN vector scores side-by-side. Even tapping 'Going somewhere?' re-runs the whole hybrid geo-search for any city on Earth.

### Slide 3 — One SQL Engine Replaces Vector DB + Search Engine + Geo Server
> Why did we combine four search methods? Because any single one has a blind spot. Keyword-only search fails when you ask for a 'breezy rooftop vibe' and the jacket says 'cognac suede'. Vector-only search gets the vibe right, but can miss critical exact words like 'peanut-free' or 'Thai'. And neither knows if a restaurant is 1.5 km away or across the country! Think of our solution like three judges plus a GPS tape measure: ScaNN judges meaning, Image Embedding lets you show a photo, BM25 acts like a cookbook index for exact words, and PostGIS measures real kilometers. Reciprocal Rank Fusion combines their scorecards fairly — all on ONE table, with zero Pinecone or Elasticsearch to keep in sync.

### Slide 4 — Every AI Search Feature & Exactly WHERE It Runs in AuraRec
> Here is the exact checklist of every AlloyDB AI Search feature and WHERE it runs on screen: (1) alloydb_scann with cosine similarity and inline filtering powers every vibe match. (2) ai.text_embedding with gemini-embedding-2 runs in 207 ms warm. (3) ai.image_embedding projects raw uploaded photos into the EXACT same 768-dimension space as text — true multimodal search in SQL! (4) Native PostgreSQL 18 pg_textsearch BM25 catches exact keywords using the <@> operator. (5) 3-Way RRF blends all three rankings, with optional ai.rank() reranking. (6) PostGIS 3.6.4 enforces exact GPS radius. Look at the bottom — that entire 4-in-1 hybrid search is one clean SQL query!

### Slide 5 — Search Dresses With a Raw Photo & Restaurants by Exact GPS km *(Plays Clip 2 · 01:03)*
> [PLAY VIDEO 2 — 01:03] Now let's watch live multimodal photo + GPS search in our Developer Studio. We upload a raw flatlay JPEG. AlloyDB converts the photo directly in SQL using ai.image_embedding('gemini-embedding-2') into 768 numbers and matches it against our 120 catalog items. On the dress cards, you can see ScaNN cosine (59.9%), BM25 score (16.84), and ai.rank() (7.5/10). Scroll to food and PostGIS tags exact walking/driving distances — 1.51 km East Austin, 4.96 km Mueller — alongside 75.5% ScaNN and 16.55 BM25. Finally, we open the live PostgreSQL EXPLAIN plan and verify the exact 3-way RRF sort formula: text vector + BM25 + image vector!

### Slide 6 — 268.7 ms Live Hybrid SQL: ScaNN Cosine + BM25 Tokens + RRF *(Plays Clip 3 · 01:10)*
> [PLAY VIDEO 3 — 01:10] Here is our dedicated Hybrid AI Search Bench running live SQL. Query 1 searches across all domains for 'breathable emerald linen outfit for rooftop dinner' and surfaces ranked ScaNN + BM25 + RRF scores cleanly. Query 2 filters Food for 'spicy gluten-free peanut-free rooftop Thai Indian curry' — watch that latency pill: 268.7 milliseconds! #1 Siam Ember Rooftop hits 72.5% ScaNN AND 20.861 BM25, followed by Deccan Spice Room (68.1% / 17.636) — and notice the 'Rerank w/ ai.rank()' toggle right next to it! Next we see Aarav's Austin Summit trip (66°F), where shifting GPS automatically re-ranks Austin spots to #1, verify our live PG 18 extensions, and finish on the 24 documented OpenAPI endpoints.

### Slide 7 — Verified Live Search Latencies + Actionable Engineering Findings
> Every number on this slide was measured live on our 1-vCPU AlloyDB Express instance in us-west1: 1.2 ms pooled mTLS connector, 29 ms Aarav Top-100 DB read, 207 ms warm embedding, 268.7 ms live SQL hybrid query (492 ms warm HTTP end-to-end), and 5.76 seconds for full raw photo upload + multimodal RRF. On the bottom right are the real search-related rough edges we logged for Category 5 (Best Friction Log) — most notably F4, where gemini-embedding-2 ignored out_dimensions=>768 and returned 3072 dims, which caused F8 (ScaNN build timeout on 1 vCPU). Writing a 3-line Matryoshka L2-normalization SQL helper fixed both and dropped index build under a second!

### Slide 8 — Better Relevance. Zero Sync Pipelines. $0 When Idle.
> To wrap up: for any retail, travel, or marketplace customer already running PostgreSQL, AlloyDB Express turns a fragile 4-service search architecture into one clean SQL query — with zero sync lag, 6-second setup, and $0 idle auto-pause. Inside this folder you'll find the full 3-minute-15-second silent video, 3 modular short clips, this deck, and our full Friction Log. Thank you — happy to run any live search query you'd like!

---

## 4. Exact Second-by-Second Voice-Over Script (Synced to Silent Videos!)

Use the **Clip Time** column when narrating clips individually, or the **Master Time** column when recording one continuous `03:15` take over `videos/00_cat1_ai_search_full_silent.mp4`:

### Clip 1: `01_aarav_search_in_action_silent.mp4` (01:02 · 1.74 MB — Master `00:00–01:02`)
*Demo 1 — Aarav's Search Results in Action (/for-you & /lookbook)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `00:00–00:04` | **INTRO** (Bumper) | Welcome to AuraRec Search! Let's start with what an everyday shopper experiences — zero tech jargon. |
| `00:04–00:14` | `00:04–00:14` | **STEP 1 / 6** (/for-you) | Meet Aarav. It's a cool 47-degree morning in San Francisco. Our hybrid search surfaces a Cognac Suede Chelsea Jacket scored '89% for you' — matching his Warm Autumn colors and cool weather. |
| `00:14–00:24` | `00:14–00:24` | **STEP 2 / 6** (/for-you) | Tap 'Today's Plan': the exact same AlloyDB search table returns three domains at once — what to wear, Saffron Cypress restaurant 1.7 km away, and Lands End trail 7.7 km away. |
| `00:24–00:33` | `00:24–00:33` | **STEP 3 / 6** (/for-you) | Tap 'Browse All' to scan clean visual cards using ScaNN inline filtering across Wear, Eat, and Go. |
| `00:33–00:43` | `00:33–00:43` | **STEP 4 / 6** (/lookbook) | Now let's open the Full Lookbook: all 100 pre-ranked hybrid search results load from AlloyDB in just 29 milliseconds, with instant facet pills for Local Only, Palette, and Weather. |
| `00:43–00:53` | `00:43–00:53` | **STEP 5 / 6** (/lookbook) | Switch to Ranked List (#1–#100) — in 45 milliseconds DB time, you see exact PostGIS distances like 0.5 km and 1.7 km alongside ScaNN vector match percentages for all 100 rows. |
| `00:53–01:02` | `00:53–01:02` | **STEP 6 / 6** (/for-you) | Going on a trip? Aarav types a new city into 'Going somewhere?' and AlloyDB re-runs ScaNN + BM25 + PostGIS for his destination automatically. |
### Clip 2: `02_photo_multimodal_search_silent.mp4` (01:03 · 2.16 MB — Master `01:02–02:05`)
*Demo 2 — Multimodal Photo + Text + PostGIS GPS Search (/)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `01:02–01:06` | **INTRO** (Bumper) | Now let's go under the hood and watch live multimodal photo, text, and GPS search run inside one SQL query. |
| `00:04–00:12` | `01:06–01:14` | **STEP 1 / 6** (/) | Here's our live Developer Studio — the green pill confirms we're talking to AlloyDB Express PostgreSQL 18.4 in us-west1. |
| `00:12–00:22` | `01:14–01:24` | **STEP 2 / 6** (/) | Watch what happens when we upload a raw fashion flatlay photo. SQL calls ai.image_embedding('gemini-embedding-2') directly on the image bytes to place it in the same 768-dimension space as our text catalog. |
| `00:22–00:32` | `01:24–01:34` | **STEP 3 / 6** (/) | Here are the matched outfits: notice each card exposes its exact ScaNN vector cosine (54%–60%), native BM25 keyword score (9.6–16.8), and ai.rank() rerank score (7.5/10). |
| `00:32–00:44` | `01:34–01:46` | **STEP 4 / 6** (/) | Now scroll down to food: PostGIS filters strictly inside our GPS radius and tags exact kilometers — 4.96 km Mueller, 1.51 km East Austin — with 75.5% ScaNN, 16.55 BM25, and 9.5/10 ai.rank()! |
| `00:44–00:56` | `01:46–01:58` | **STEP 5 / 6** (/ · EXPLAIN) | Open the live PostgreSQL EXPLAIN plan and there's no magic hidden in Python — you can literally read our 3-way RRF sort formula: text vector + BM25 + image vector in one query! |
| `00:56–01:03` | `01:58–02:05` | **STEP 6 / 6** (Architecture) | That single PostgreSQL table replaces a separate vector DB, a keyword search cluster, and a geospatial microservice. |
### Clip 3: `03_hybrid_scann_bm25_rrf_silent.mp4` (01:10 · 2.66 MB — Master `02:05–03:15`)
*Demo 3 — Live Hybrid Search Bench (268.7 ms), Geo-Shift & APIs*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `02:05–02:08` | **INTRO** (Bumper) | Finally, let's test our dedicated Hybrid AI Search Bench side-by-side — plus live geo-shifting and our APIs. |
| `00:04–00:16` | `02:08–02:22` | **STEP 1 / 6** (/ · Hybrid Search) | Query 1 searches all domains for 'breathable emerald linen outfit for rooftop dinner'. Even across mixed domains, ScaNN cosine and BM25 combine cleanly into a ranked RRF score (note #2 Saffron Cypress!). |
| `00:16–00:33` | `02:22–02:38` | **STEP 2 / 6** (/ · Hybrid Search) | Now look at Query 2 — 'spicy gluten-free peanut-free rooftop Thai Indian curry' in Food. 268.7 milliseconds! #1 Siam Ember Rooftop hits 72.5% ScaNN AND 20.861 BM25, #2 Deccan Spice Room hits 68.1% and 17.636. And one checkbox turns on ai.rank() reranking! |
| `00:33–00:44` | `02:38–02:49` | **STEP 3 / 6** (/lookbook) | Back on Aarav's Lookbook, one click switches his location from San Francisco to his Austin Summit trip (66°F) — PostGIS and climate weights instantly promote local Austin dining to the top. |
| `00:44–00:54` | `02:49–02:59` | **STEP 4 / 6** (/ · System) | In System Introspection, you can verify all four search extensions running live: alloydb_scann, pg_textsearch (BM25), vector, and PostGIS 3.6.4. |
| `00:54–01:03` | `02:59–03:08` | **STEP 5 / 6** (/docs · OpenAPI) | Every capability is exposed via clean OpenAPI 3.1 endpoints — /api/v1/search/hybrid, /recommend/upload, and /catalog — ready for any web or mobile app. |
| `01:03–01:10` | `03:08–03:15` | **STEP 6 / 6** (Benchmarks) | Summary of verified live metrics: 29 ms stored Top-100, 207 ms warm embedding, 268.7 ms SQL hybrid search, and $0 idle auto-pause. Thanks for watching! |

---

## 5. Optional Live Online Demo Runbook (Zero 403s)

Start the authenticated local proxy in one terminal:
```bash
.venv/bin/python scripts/local_proxy.py
# Live URLs: http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs
```

Then click through:
1. Open `http://127.0.0.1:8080/for-you` → point at `89% for you`, then click **Today's Plan** (`1.7 km`, `7.7 km`).
2. Open `http://127.0.0.1:8080/lookbook` → select **Aarav Sharma** → point at `29 ms DB` → click **Ranked List (#1–#100)** (`45 ms DB`, PostGIS km + ScaNN%).
3. Click **Austin, TX TRIP** pill → show instant geo-shifted ranking for `66°F`.
4. Open `http://127.0.0.1:8080/` → click **Hybrid AI Search (ScaNN + BM25)** tab → type `spicy gluten-free peanut-free rooftop Thai Indian curry` → Domain: `Food` → click **Run Hybrid Search** (check `Rerank w/ ai.rank()` on a second run!).
5. Optionally show **Recommend Studio** → upload `docs/images/sample-demo-look.jpg` → expand **Live SQL & EXPLAIN** to show 3-way RRF.

*(Note: Live Cloud Run `rev 00006-jb4` also includes all 4 profiles — click **Aarav Sharma** at the top if not already selected, or redeploy local `app/static/` for Aarav as the default.)*

---

## 6. Anticipated Judge Q&A

**Q1. Why use BOTH ScaNN and BM25 instead of just vector search?**  
Vector search understands meaning/vibes ('breezy evening'), while BM25 guarantees exact matches on critical words like 'nut-free', 'suede', or 'Thai'. RRF gives you the best of both without hand-tuning incompatible score scales.

**Q2. How do you search text catalog items with a raw uploaded photo?**  
We use `gemini-embedding-2` for both `ai.text_embedding()` and `ai.image_embedding()`. Both project into one shared vector space, so the ScaNN cosine operator `<=>` compares a photo directly against text descriptions inside SQL.

**Q3. Why 768 dimensions instead of 3072?**  
We caught a real bug (Friction Log F4/F8): `out_dimensions=>768` was ignored and returned 3072 dims, causing ScaNN build timeouts on 1-vCPU Express. Using Matryoshka truncation + L2 normalization to 768 dims cut memory 4× and made ScaNN build in <1s.

**Q4. Why is Query 1 `2181 ms` while Query 2 is `268.7 ms`?**  
Query 1 was the cold embedding/session hit; Query 2 was warm (and we also measured `492 ms` HTTP / `397.8 ms` DB end-to-end on Cloud Run). Even better, precomputed Top-100 reads serve shoppers in `29–38.7 ms`!

**Q5. Do you need to configure ScaNN inline filtering?**  
Yes — we set `scann.enable_inline_filtering=on` so filtering by `domain` or `budget_tier` doesn't suffer from post-filter recall drop.

**Q6. How does this compare to Pinecone + Elasticsearch + Postgres?**  
All 4 indexes (ScaNN, BM25, PostGIS GiST, GIN tags) live on ONE ACID PostgreSQL 18 table — zero ETL sync lag, one security boundary, one backup, and auto-pauses to `$0` when idle.
