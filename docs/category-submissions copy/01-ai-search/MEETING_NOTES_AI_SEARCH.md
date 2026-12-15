# AuraRec AI · Category 1: AI Search — Presentation Meeting Notes

> **Presenter:** **Ramesh Gopisetty** *(PSO – Strategic Cloud Engineer, Google Cloud)*  
> **Presentation Deck:** [`AuraRec_Cat1_AI_Search.pptx`](AuraRec_Cat1_AI_Search.pptx) *(10 slides)* · [`AuraRec_Cat1_AI_Search.html`](AuraRec_Cat1_AI_Search.html)  
> **Target Time:** **~4–5 minutes** *(relaxed, conversational pace)*  
> **Narrated Reference Video:** [`AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4`](AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4) (`03:46`) · **Silent Master:** [`videos/00_cat1_ai_search_full_silent.mp4`](videos/00_cat1_ai_search_full_silent.mp4) (`03:15`)  
> **Friction Log (Cat 5 · 18 Findings):** [`FRICTION_LOG.md`](FRICTION_LOG.md) · **GitHub:** https://github.com/ramgopisetty/AuraRec.git  
> **Example Persona:** **Aarav Sharma** — Cloud Architect · San Francisco (`47°F` cool winter) · **Warm Autumn** · `nut-free` · Trips: **Austin Summit (`66°F`)** & **Chicago Client (`27°F`)**

---

## 1. Quick Feature Cheat Sheet (Keep Open on Screen!)

| AlloyDB Feature | How to Say It | Exact SQL / Index (`db/02_schema.sql`) | Simple Everyday Meaning | Where Used on Screen |
| :--- | :--- | :--- | :--- | :--- |
| **`alloydb_scann`** | *"scan"* | `idx_catalog_scann` (`USING scann (embedding cosine)` + `scann.enable_inline_filtering=on`) | Searches by **meaning & vibe** — like a boutique stylist who gets *"cozy evening jacket"* even without exact words. | `"89% for you"` on `/for-you`, `/lookbook`, `SCANN COS %` |
| **`ai.text_embedding()`** | *"A-I dot text embedding"* | `aurarec_embed_text()` via `gemini-embedding-2` (768d MRL, `207 ms` warm) | Turns words (notes, trip weather, search bar) into **768 numbers** representing meaning. | Search box, profile & trip refresh |
| **`ai.image_embedding()`** | *"A-I dot image embedding"* | `aurarec_embed_image()` via `gemini-embedding-2` (same 768d space!) | Turns a **raw photo** into the **exact same 768-number space** — like showing a picture to a friend to find matching clothes. | Photo upload on `/` (`POST /recommend/upload`) |
| **`pg_textsearch` (BM25)** | *"B-M twenty-five"* | `idx_catalog_bm25` (`search_document <@> to_bm25query(...)`) | Native Postgres 18 **exact-word index** — like a cookbook index so strict words like `nut-free`, `Thai`, or `suede` are never missed. | `BM25` score column (`20.861`) on Hybrid Search tab |
| **3-Way RRF + `ai.rank()`** | *"R-R-F"* & *"A-I dot rank"* | `1.0/(60+r_vec) + 0.85/(60+r_bm25) + 0.45/(60+r_img)` + optional `ai.rank()` | Combines **3 judges' scorecards** (text + exact words + photo) fairly into one score; `ai.rank()` acts as an optional final head judge. | Ranked `#1–#100` list + `Rerank w/ ai.rank()` checkbox |
| **PostGIS 3.6.4** | *"Post-Jiss"* | `idx_catalog_location_gist` (`ST_DWithin`, `ST_Distance`) | Built-in **GPS tape measure** — filters strictly inside your radius and gives exact kilometers. | `1.7 km` SF, `1.51 km East Austin`, `Local Only` filter |
| **GIN Tag Indexes** | *"gin"* | `idx_catalog_colors_gin`, `idx_catalog_dietary_gin`, `idx_catalog_climate_gin`, `idx_catalog_tags_gin` | Fast exact filtering for palette colors, allergies, and climate bands. | `Warm Autumn`, `nut-free`, `cool`, facet pills |

---

## 2. Time-Pacing Overview

| Slides | Section | Time | Running Total |
| :---: | :--- | :---: | :---: |
| **1** | Intro + Aarav's Trip Recommendations via AI Search | `0:25` | `0:25` |
| **2** | Live Demo 1: Aarav's Everyday Trip UX (`/for-you` & `/lookbook`) | `0:50` | `1:15` |
| **3** | Concept & Architecture: 4 Search Superpowers in 1 Table | `0:30` | `1:45` |
| **4** | Exact AlloyDB AI Search Features & SQL Mapping | `0:35` | `2:20` |
| **5** | Live Demo 2: Raw Photo Upload + PostGIS GPS + `EXPLAIN` | `0:45` | `3:05` |
| **6** | Live Demo 3: `268.7 ms` Live Hybrid Search Bench & Austin Trip | `0:45` | `3:50` |
| **7** | Verified Live Benchmarks + Friction Log (`F4`, `F8`, `F18`, `F7`) | `0:30` | `4:20` |
| **8** | Customer Value & Submission Summary | `0:15` | `4:35` |
| **9** | Pros, Cons & Future Scope | `0:20` | `4:55` |
| **10** | Thank You & GitHub Reference | `0:10` | `5:05` |

*(To stay closer to **3:30–4:00**, trim Demo 1–3 talking points by ~15 seconds each or summarize Slide 8 in one sentence!)*

---

## 3. Slide-by-Slide Speaking Script (Slides 1–10)

### Slide 1 — Title: `AuraRec AI · Search` *(~25 sec)*
**Focus:** Aarav's trip recommendations delivered through AI Search.  
**Point at:** Top-right screenshot (`Good morning, Aarav · San Francisco 47°F · Cognac Suede Jacket · 89% for you`), then bottom-right screenshot (`268.7 ms` live dining search for Austin & Chicago), then the left tagline.

> "Hi everyone! I'm **Ramesh Gopisetty**, Strategic Cloud Engineer in Google Cloud PSO, presenting **AuraRec AI** for **Category 1: AI Search**.  
> Look right here on the right — this is what our app does for a real traveler named **Aarav**. Whenever Aarav is planning a day or taking a **trip** — whether it's a cool **47-degree day in San Francisco**, his **66-degree conference trip to Austin**, or a **27-degree trip to Chicago** — **AI Search automatically recommends the right outfits, nearby allergy-safe restaurants, and local activities for that exact trip**.  
> - On **top**, for **San Francisco (`47°F`)**, AI Search matches his Warm Autumn colors, style, and weather to recommend this **Cognac Suede Jacket ($310)** with a simple **'89% for you'** score.  
> - Right **below**, for his dining preferences (*spicy, nut-free, Indian & Thai*), the same AI Search finds matching restaurants like **Siam Ember Rooftop** and **Deccan Spice Room** in **Austin** and **Saffron Mahal** in **Chicago** — all in **268.7 milliseconds**.  
> Under the hood, instead of gluing 3 or 4 separate search tools together, **one single SQL query in AlloyDB Express** combines **meaning search (`ScaNN`)**, **photo + text embeddings (`gemini-embedding-2`)**, **exact keywords (`BM25`)**, and **GPS distance (`PostGIS`)** — merged fairly with **3-Way RRF**.  
> Let's jump into Slide 2 to see Aarav's full trip experience live."

---

### Slide 2 — Live Demo 1: `Meet Aarav: Instant Hybrid Search` *(~45–60 sec)*
**Media:** Play `videos/01_aarav_search_in_action_silent.mp4` (`01:02`) **or** show live `/for-you` → `/lookbook`.  
**Point at:** The `89% for you` badge, Today's Plan km distances, `29 ms DB` badge, Ranked List `#1–#100`, and `Going somewhere?`.

> "Continuing with Aarav's trip — here's what an everyday traveler sees, with **zero technical jargon**:  
> - **`0:04` — Morning Pick (`/for-you`):** Cool **47°F in San Francisco**. One calm card at a time — the **Cognac Suede Jacket ($310)**, scored **'89% for you'**, with one sentence explaining why camel and rust fit his Warm Autumn palette and weather.  
> - **`0:14` — Today's Plan:** The exact same search table builds his complete evening across three domains: **what to wear**, **Saffron Cypress restaurant `1.7 km` away**, and **Lands End trail `7.7 km` away**.  
> - **`0:24` — Browse All:** Clean photo wall filtering across Wear, Eat, and Go — powered by **ScaNN inline filtering**.  
> - **`0:33` — Full Lookbook (`/lookbook`):** All **100 pre-ranked hybrid search picks load in just `29 ms` DB time**, with instant facet pills for Local Only, Palette, and Weather.  
> - **`0:43` — Ranked List (`#1–#100`):** In **`45 ms` DB**, you can inspect exact **PostGIS distances** (`0.5 km`, `1.7 km`) and **ScaNN cosine scores** for every single row.  
> - **`0:53` — Going Somewhere?:** Planning a new trip? Aarav enters a city and dates, and AlloyDB re-runs `ScaNN` + `BM25` + `PostGIS` + weather for that new destination automatically."

---

### Slide 3 — Concept & Architecture: `One SQL Engine Replaces Vector DB + Search Engine + Geo Server` *(~30 sec)*
**Point at:** Pipeline diagram (left), 4 colored cards (right), 4 bottom KPI boxes (`29 ms`, `268.7 ms`, `768-dim`, `1 Table`).

> "So why combine four search methods? Because **any single method alone has a blind spot**:  
> - **Keyword-only search** misses the vibe — searching *'cozy rooftop jacket'* won't find *'suede trucker'*.  
> - **Vector-only search** understands vibe, but can miss critical exact words like *'nut-free'* or *'Thai'*.  
> - And **neither** knows if a restaurant is `1.5 km` away or across the country!  
> Think of AuraRec like **three smart judges plus a GPS tape measure**, all sitting at one table: **ScaNN** judges meaning, **Image Embedding** lets you search with a photo, **BM25** is the exact-word cookbook index, and **PostGIS** measures real kilometers. **RRF** combines their scorecards fairly.  
> Everything lives on **one single PostgreSQL 18 table (`catalog_items`)** inside serverless **AlloyDB Express** — no Pinecone, no Elasticsearch, no external sync lag. And we precompute each saved trip's Top-100 ahead of time — like a **restaurant kitchen prepping before guests arrive** — so Aarav's screens open in **`29 ms`**, while live ad-hoc search runs in **`268.7 ms`**!"

---

### Slide 4 — Features & SQL: `Every AI Search Feature & Exactly WHERE It Runs` *(~35 sec)*
**Point at:** Each row in the table top-to-bottom, then gesture to the SQL query box along the bottom.

> "Here is the exact checklist of all **six AlloyDB Express AI Search features** running in PostgreSQL 18.4:  
> 1. **`alloydb_scann`** — fast cosine vector search with inline filtering turned on so filtering by category or budget never loses quality.  
> 2. **`ai.text_embedding()`** with **`gemini-embedding-2`** — turns search queries and trip preferences into 768 numbers right inside SQL in **`207 ms` warm**.  
> 3. **`ai.image_embedding()`** with the same model — projects **raw uploaded photos** into that **exact same 768-number space** so a picture searches our text catalog directly!  
> 4. **`pg_textsearch` (native BM25)** — exact keyword ranking built into PostgreSQL 18 via the `<@>` operator — zero Elasticsearch.  
> 5. **3-Way RRF + `ai.rank()`** — merges text vector, exact keyword, and photo rankings cleanly (`1 / (60 + rank)`), with optional LLM `ai.rank()` reranking as a final head judge.  
> 6. **PostGIS 3.6.4** (`ST_DWithin` and `ST_Distance`) — true Earth-curved GPS radius filtering and exact kilometer labels.  
> Look at the bottom — **all six execute together inside one clean SQL query**."

*(Optional quick detail: in our schema, `aurarec_embed_text()` and `aurarec_embed_image()` wrap `gemini-embedding-2` to slice and L2-normalize to 768 Matryoshka dimensions.)*

---

### Slide 5 — Live Demo 2: `Search Dresses With a Raw Photo & Restaurants by Exact GPS km` *(~45 sec)*
**Media:** Play `videos/02_photo_multimodal_search_silent.mp4` (`01:03`) **or** show live `/` Recommend Studio.  
**Point at:** Uploaded photo, ScaNN/BM25/ai.rank badges on dress & food cards, PostGIS km tags, and `EXPLAIN` sort key.

> "Now let's watch **100% live multimodal photo + GPS search** in our Developer Studio:  
> - **`0:04`–`0:12` — Photo Upload:** We upload a raw fashion flatlay photo. SQL calls **`ai.image_embedding('gemini-embedding-2')`** directly on the image bytes and embeds it into 768 dimensions.  
> - **`0:22` — Outfit Matches:** Each card exposes its live **ScaNN vector cosine (`54–60%`)**, **BM25 keyword score (`9.6–16.8`)**, and **`ai.rank()` (`7.5/10`)**.  
> - **`0:33` — Food + PostGIS:** Scroll to restaurants — PostGIS enforces the GPS radius and tags exact distances: **`1.51 km · East Austin`**, **`4.96 km · Mueller`** — alongside **`75.5%` ScaNN**, **`16.55` BM25**, and **`ai.rank()` `9.5/10`**!  
> - **`0:44` — Real SQL `EXPLAIN`:** Open PostgreSQL `EXPLAIN` and you can literally read our exact **3-Way RRF formula** running inside the database (`v.r_vec` + `bm25` + `iv.r_img`) — no hidden Python magic."

---

### Slide 6 — Live Demo 3: `268.7 ms Live Hybrid SQL: ScaNN Cosine + BM25 Tokens + RRF` *(~45 sec)*
**Media:** Play `videos/03_hybrid_scann_bm25_rrf_silent.mp4` (`01:10`) **or** run live on `/` → Hybrid AI Search tab.  
**Point at:** `268.7 ms` green latency pill, `SCANN COS` + `BM25` + `RRF SCORE` columns, `Rerank w/ ai.rank()` checkbox, and Austin trip pill.

> "Here is our dedicated **Hybrid Search Bench** running live SQL directly against `catalog_items`:  
> - **`0:04` — Query 1 (All Domains):** Searching *'breathable emerald linen outfit for rooftop dinner'* — ScaNN and BM25 combine cleanly into ranked RRF scores.  
> - **`0:17` — Query 2 (`268.7 ms`!):** Now filter Food and search **'spicy gluten-free peanut-free rooftop Thai Indian curry'**. Watch that green latency pill: **`268.7 milliseconds`**!  
>   - **#1 Siam Ember Rooftop (Austin):** **`72.5%` ScaNN** *and* **`20.861` BM25** → `0.03033` RRF.  
>   - **#2 Deccan Spice Room (Austin):** **`68.1%` ScaNN** *and* **`17.636` BM25**.  
>   - Both meaning *and* exact allergy tokens light up together — and **one checkbox** turns on **`ai.rank()`** reranking!  
> - **`0:33` — Austin Trip Geo-Shift:** Switching Aarav to his **Austin Summit trip (`66°F`)** promotes local Austin dining automatically.  
> - **`0:44`–`1:03` — Extensions & APIs:** All four PG 18 extensions (`alloydb_scann`, `pg_textsearch`, `vector`, `postgis`) are verified live and exposed via **24 OpenAPI endpoints** like `POST /api/v1/search/hybrid`."

---

### Slide 7 — Verified Benchmarks & Friction Log (`F4`, `F8`, `F18`, `F7`) *(~30 sec)*
**Point at:** Left latency table (`29 ms`, `207 ms`, `268.7 ms`, `5.76 s`), then right Friction Log table (`F4`, `F8`, `F18`, `F7`).

> "Every number on this slide was measured live on our **1-vCPU AlloyDB Express** instance in `us-west1`:  
> - **`1.2 ms`** encrypted mTLS connection · **`29 ms`** Aarav Top-100 read · **`45 ms`** Ranked 100 · **`207 ms`** warm embedding · **`268.7 ms`** live hybrid SQL (`492 ms` HTTP e2e) · **`0.94–1.30 s`** full new-trip recompute · **`5.76 s`** raw photo upload + multimodal RRF.  
> On the right are real findings we submitted to the **Category 5 Friction Log** *(bundled in this folder)*:  
> - **F4 & F8 (biggest discovery):** `gemini-embedding-2` ignored `out_dimensions => 768` and always returned **3,072 dims**, which timed out ScaNN index builds on 1 vCPU. Writing our 3-line Matryoshka L2-normalization SQL helper fixed both and dropped ScaNN build time to **under 1 second**!  
> - **F18 & F7:** Wrapped sync `pg8000` calls in `asyncio.to_thread` to unblock FastAPI concurrency, and noted the ~20-second cold wake-up after auto-pause."

---

### Slide 8 — Customer Value & Submission Summary *(~15–20 sec)*
**Point at:** Enterprise Use Cases (left), Ranked 100 + Swagger (center).

> "Why do customers care? Whether it's **retail visual fashion search** (*snap a photo, filter by budget & fabric*), **dining and travel** (*craving + allergies + walking radius*), or **any catalog already running on Postgres** — teams add multimodal AI search straight onto existing ACID tables in **6 seconds**, with **zero sync pipelines** and **`$0` idle cost**."

---

### Slide 9 — Pros, Cons & Future Scope *(~20–25 sec)*
**Point at:** Three columns left-to-right — **Pros** (green) → **Cons** (amber) → **Future Scope** (blue).

> "Honest engineering summary:  
> - **Pros:** Four search indexes on one ACID table (zero Pinecone/Elasticsearch), true photo + text SQL search, `29 ms` stored / `268.7 ms` live speed, and `$0` idle auto-pause.  
> - **Cons:** The `out_dimensions` bug (`F4/F8`) requiring our MRL helper, `~20s` auto-pause cold wake-up, our 120-item demo catalog *(1M+ SKUs should use multi-vCPU HA AlloyDB)*, and static hand-tuned RRF weights today.  
> - **Future Scope:** Scale to 1M+ SKUs on HA AlloyDB, auto-learn RRF weights from live clicks, multi-photo closet search, multilingual voice queries, and real-time retailer stock webhooks."

---

### Slide 10 — Thank You & GitHub Reference *(~10–15 sec)*
**Point at:** Prominent GitHub URL box.

> "Thank you so much for watching! All source code, SQL scripts, decks, and our full **18-item Friction Log** are available on GitHub at **`github.com/ramgopisetty/AuraRec.git`** for reference.  
> I'm **Ramesh Gopisetty**, Strategic Cloud Engineer in PSO — happy to answer any questions!"

---

## 4. Deep-Dive Reference: Where Does AI Search Match & Is It Real-Time?

*(Super likely judge question — keep this handy!)*

### Where Does Matching Happen?
- **100% inside AlloyDB Express (PostgreSQL 18.4)** — no external vector DB, no Elasticsearch, and **no live web scraping** at query time.
- Matches against **one table: `catalog_items`** *(120 pre-seeded, pre-embedded outfits, restaurants & activities)* with **4 indexes**:
  1. `embedding` (`vector(768)`) → **`idx_catalog_scann`** (`USING scann`, cosine)
  2. `search_document` (text) → **`idx_catalog_bm25`** (`USING bm25`, `pg_textsearch`)
  3. `location` (`GEOGRAPHY`) → **`idx_catalog_location_gist`** (`USING gist`, PostGIS)
  4. `colors`, `dietary_tags`, `climate_bands`, `tags` → **GIN indexes** (`idx_catalog_*_gin`)
- Joins in the same query with:
  - **Profile & Trip:** `user_profiles`, `user_travel_plans` + live weather from Open-Meteo API
  - **Historical Trends:** Direct GCS Apache Iceberg (`iceberg_user_interactions` 50K + `iceberg_regional_trends` 1,560 — zero copy!)
  - **Live Feedback:** `user_feedback` (likes, saves, skips)

### Is It Real-Time or Precomputed? — **BOTH! (Two-Speed Design)**

| User Action | Mode | What Runs in AlloyDB | Measured Latency |
| :--- | :---: | :--- | :---: |
| **Type a search** in `/` → **Hybrid Search tab** | **100% Real-Time** | Live `aurarec_embed_text()` + `ScaNN` + `BM25` + `RRF` (+ optional `ai.rank()`) on `catalog_items` | **`268.7 ms` SQL** (`492 ms` HTTP) |
| **Upload a photo** in `/` → **Recommend Studio** | **100% Real-Time** | Live `aurarec_embed_image()` + 3-Way `ScaNN (text+photo)` + `BM25` + `PostGIS` + Iceberg | **`5.76 s`** (`23.14 s` w/ all 7 AI fns) |
| **Add a NEW trip** (e.g. Tokyo) or click **Refresh Top 100** | **Real-Time on Demand** → then saved | Live/seasonal weather + full `ScaNN` + `BM25` + `PostGIS` + 50K Iceberg over 120 items → saves ranked Top-100 to `user_precomputed_recommendations` | **`0.94 – 1.30 s`** *(42.7s w/ 100-row Smart Batch)* |
| **Open `/for-you`, `/lookbook`, or tap a saved trip** (SF, Austin, Chicago) | **Precomputed Read** | Fast B-tree read (`idx_precomp_user_ctx_rank`) of Aarav's already-matched Top-100 from `user_precomputed_recommendations` | **`29 ms DB`** (`45 ms` Ranked `#1–#100`) |

### Ready-to-Say 2-Sentence Answer for Judges
> *"All AI Search matching happens **inside AlloyDB Express** against our **`catalog_items`** table — 120 curated items pre-embedded into 768-dim vectors with `gemini-embedding-2`, indexed by **ScaNN, BM25, PostGIS, and GIN** on that single table — no external search engine.*  
> *And it works in **both modes**: **100% real-time** when you type a search (`268.7 ms`), upload a photo (`5.76 s`), or plan a new trip (`~1 s`), AND **precomputed** into `user_precomputed_recommendations` so browsing Aarav's saved trips on `/for-you` or `/lookbook` loads in just **`29 milliseconds`**!"*

---

## 5. Optional Live Demo Click-by-Click Runbook

```bash
.venv/bin/python scripts/local_proxy.py
# Open these 3 tabs before presenting (zero 403s!):
#   Tab 1: http://127.0.0.1:8080/for-you
#   Tab 2: http://127.0.0.1:8080/lookbook
#   Tab 3: http://127.0.0.1:8080/
```

1. **Tab 1 (`/for-you`):** Select **Aarav** (if not default) → show `San Francisco · 47°F`, `89% for you` → tap **`✨ On Me`** → click **Today's Plan** (`1.7 km`, `7.7 km`) → briefly open **Going somewhere?**.
2. **Tab 2 (`/lookbook`):** Select **Aarav Sharma** → point at **`29 ms DB`** → click **Ranked List (`#1–#100`)** (`45 ms DB`, PostGIS km + ScaNN%) → click **Austin, TX TRIP** (`66°F`) to show instant trip shift.
3. **Tab 3 (`/`):** Click **Hybrid AI Search (ScaNN + BM25)** → type `spicy gluten-free peanut-free rooftop Thai Indian curry` → Domain: `Food / Restaurants` → click **Run Hybrid Search** *(optionally check `Rerank w/ ai.rank()` on a second run!)*.

---

## 6. Top Judge Q&A (Simple Answers)

- **Q: Is it searching the live internet?**  
  **A:** No — items live in our curated `catalog_items` table (120 pre-embedded rows) inside AlloyDB, and weather is fetched live from Open-Meteo. Each item includes direct outbound retailer links (Google Shopping, Nordstrom, Banana Republic, Amazon). In production, retailer product feeds sync straight into `catalog_items`.
- **Q: Why use BOTH ScaNN and BM25 instead of only vector search?**  
  **A:** Vectors understand meaning (*"breezy rooftop"*), while BM25 guarantees exact hits on strict words (*"nut-free"*, *"Thai"*, *"suede"*). RRF merges their rankings fairly without normalizing incompatible score scales.
- **Q: How can a photo search text descriptions?**  
  **A:** Both `ai.text_embedding()` and `ai.image_embedding()` use `gemini-embedding-2`, which places text and photos in one shared vector space. So `<=>` cosine compares a raw JPEG straight against text rows inside SQL.
- **Q: Why 768 dimensions instead of 3,072?**  
  **A:** Friction Log **F4 & F8**: `out_dimensions => 768` was ignored and returned 3,072 dims, timing out ScaNN builds on 1-vCPU Express. Matryoshka truncation + L2 normalization to 768 dims cut memory 4× and built ScaNN in under 1 second.
- **Q: Why did Query 1 take `2.18 s` while Query 2 took `268.7 ms`?**  
  **A:** Query 1 hit a cold embedding session; Query 2 was warm (`492 ms` end-to-end HTTP on Cloud Run, `268.7 ms` warm SQL). Precomputed Top-100 reads serve end users in `29 ms`.
- **Q: How does this compare to Pinecone + Elasticsearch + Postgres?**  
  **A:** One database, one ACID table, four indexes — zero sync pipelines, one IAM/backup boundary, 6-second setup, and `$0` idle auto-pause, with a seamless upgrade path to production HA AlloyDB.
