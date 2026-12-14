# AuraRec AI · Iceberg HTAP — Plain-English Speaker Notes & Voice-Over Script

> **Hackathon Track:** **Cat 3 · Apache Iceberg** *(+ Category 5: Best Friction Log)*  
> **Example Persona:** **Aarav Sharma** (Cloud Architect · San Francisco, CA `47°F` · Warm Autumn · `nut-free` · Austin `66°F` Summit & Chicago `27°F` Client trips)  
> **Full Silent Demo Master:** `videos/00_cat3_apache_iceberg_full_silent.mp4` (**`03:10`** · `6.07 MB` · `-91.0 dB` pure silence — right inside the official **3–5 minute** video window!)  
> **Tip:** Open `AuraRec_Cat3_Apache_Iceberg.html` and press **`N`** at any time for the built-in live teleprompter.

---

## 1. Quick Plain-English Glossary & Pronunciation Guide

| Term | How to Say It | Plain-English Meaning |
| :--- | :--- | :--- |
| Apache Iceberg (`USING iceberg`) | "Ice-berg" open table format | An open way to store huge analytics tables as Parquet files in Cloud Storage — readable by BigQuery, Spark AND AlloyDB. |
| Parquet (v2 Snappy) | "Par-kay" | Compressed column-oriented file format — stores 50,000 rows in just 1.0 MB! |
| Zero-ETL | "Zero E-T-L" (Extract-Transform-Load) | No nightly copying jobs! AlloyDB reads the GCS files straight off the shelf like a library book. |
| HTAP (3-Way Join) | "H-tap" (Hybrid Transactional + Analytical) | Mixing huge historical analytics (50K Iceberg) with live operational rows (catalog + clicks from 2 seconds ago) in ONE SQL query. |
| Columnar Engine (400 MB) | Fixed cache on Express | Reads only the columns a query actually needs (instead of entire rows) for fast analytics. |
| Predicate Pushdown | Smart chapter-skipping | Sends filters like `city='Austin'` straight into the Parquet reader to skip unrelated data immediately. |

---

## 2. Pacing Guide

- **Fast 3–4 Min Recorded Video (Recommended for Drive Submission):** Drop `videos/00_cat3_apache_iceberg_full_silent.mp4` (`03:10`) into QuickTime / iMovie / Loom and read **Section 4** word-for-word from top to bottom! Every scene has a visible bottom progress bar so you know exactly when the next screen appears.
- **5–6 Min Live Demo Slam Pitch:** Walk through Slides 1–8 in `AuraRec_Cat3_Apache_Iceberg.html` (press **`N`** for notes) — spend ~30s on each concept/SQL slide and play the 3 short clips (or switch live via Section 5).

---

## 3. Slide-by-Slide Speaking Script (Slides 1–8)

*(Also embedded inside the Presenter Notes of every slide in `AuraRec_Cat3_Apache_Iceberg.pptx` and the Press-`N` drawer in `AuraRec_Cat3_Apache_Iceberg.html`.)*

### Slide 1 — Title: AuraRec AI · Iceberg HTAP
> Hello! I'm submitting AuraRec Lakehouse HTAP for Category 3: Direct Apache Iceberg Access. Every real recommendation engine hits the same wall: live data (users, products, clicks from 2 seconds ago) lives in PostgreSQL, while massive historical clickstreams live in a Cloud Storage data lake. Usually merging them requires fragile nightly ETL pipelines and duplicate storage. With AlloyDB Express's Direct Apache Iceberg Access, we read 50,000+ Iceberg v2 Parquet rows straight off Cloud Storage — zero ETL, zero copies — and join them live with operational PostgreSQL tables in 583.7 milliseconds! Let's see how that shows up for Aarav first.

### Slide 2 — Meet Aarav: How 50,000 GCS Parquet Rows Power Real UI Badges *(Plays Clip 1 · 01:00)*
> [PLAY VIDEO 1 — 01:00] Meet Aarav in San Francisco (47°F). On his calm '/for-you' page, see that emerald pill in the corner — 'Trending in San Francisco'? That wasn't hardcoded or ETL'd; it comes directly from Apache Iceberg v2 Parquet files sitting in Google Cloud Storage! Every item in his 'Today's Plan' trio is boosted by real cohort demand. Now open the Admin Lookbook: right in the header it shows 'Iceberg HTAP (797 cohort events)' plus a one-click 'Iceberg Surging' filter pill. Look at the shoppable cards — real lakehouse lift and CTR badges right next to Buy links (+26% / 37% CTR, +50% / 64% CTR), and in Ranked List (#1–#100), every row shows its Iceberg lift in 45 ms DB!

### Slide 3 — Read 50,000 Parquet Rows Straight Off GCS — No ETL, No Copies, No Lag
> Here's the simplest way to explain Direct Apache Iceberg Access — think of a Public Library. The old ETL way is like photocopying 50,000 books onto your desk every single night: slow, expensive, and already out of date by morning! With AlloyDB Express, we simply point a PostgreSQL table at our Cloud Storage bucket using `USING iceberg`. AlloyDB acts like a smart reader: it opens the book straight off the shelf, jumps directly to the right city and season chapter using predicate pushdown, scans only the columns it needs inside the 400 MB Columnar Engine, and merges it with live clicks from 2 seconds ago. Plus those open Parquet files stay 100% shareable with BigQuery and Spark!

### Slide 4 — Every Iceberg & Columnar Feature — And WHERE Aarav Sees It
> Here is our exact Iceberg configuration and WHERE each feature shows up: We host two live Iceberg v2 Snappy Parquet tables (with Avro manifests and zero delete files) in a private us-west1 GCS bucket: `iceberg_user_interactions` (50,000 rows, 1.0 MB) and `iceberg_regional_trends` (1,560 rows, 39 KB). We enable three flags: the 400 MB Columnar Engine, `enable_iceberg_reads`, and `enable_iceberg_predicate_pushdown`, secured via read-only IAM on the cluster's own service account. Look at the real SQL at the bottom — standard `CREATE TABLE ... USING iceberg`, then a completely ordinary 3-way JOIN across GCS Iceberg, `catalog_items`, and live `user_feedback`!

### Slide 5 — Switch Cities -> Predicate Pushdown Slices a New Iceberg Cohort Live *(Plays Clip 2 · 01:02)*
> [PLAY VIDEO 2 — 01:02] One of the coolest things about zero-ETL Iceberg is watching the cohort slice shift when a user travels. At home in San Francisco (47°F winter), Aarav's picks are backed by 797 winter-SF Iceberg cohort events. Click once onto his Austin, TX Summit trip (66°F mild spring): instantly the active cohort shifts to 890 Austin Iceberg events and surfaces local Austin conference & dining favorites! Tap 'Plan Future Travel' — enter Tokyo or any city, and AlloyDB queries GCS Iceberg live and writes a brand-new Top-100 in around one second. Check the Audit Log (20 ms DB): Chicago took 0.94s, Austin 1.02s, SF 1.30s — zero ETL batch pipelines! And even the Virtual Try-On modal displays '+26.4% Iceberg Lift' right above the 4 store links.

### Slide 6 — 583.7 ms Live 3-Way Join: GCS Parquet + Catalog + Live Feedback *(Plays Clip 3 · 01:08)*
> [PLAY VIDEO 3 — 01:08] Now let's look directly under the hood at the live 50K Iceberg HTAP tab! First, the architecture diagram: GCS Parquet -> USING iceberg -> 400 MB Columnar Engine -> live PG OLTP join. Now the real live screen: 50,000 zero-ETL rows · 583.7 ms 3-way HTAP join · 400 MB Columnar Engine! Look at Row #1 in the Live HTAP Join table on the right: 'Espresso Tech-Wool Overshirt & Terracotta Tee' — 49 Iceberg events, 81.6% CTR, $672 historical revenue — that's literally one of Aarav's own Try-On outfits! Scroll down to inspect all seasonal trends (+66.2% surging) and live database flags. Then see the '+56.5% · 72% engagement' boost fused with fresh OLTP sentiment, and verify the real PostgreSQL EXPLAIN showing Hash Left Joins on both Iceberg tables!

### Slide 7 — Verified Zero-ETL Iceberg Latencies + Our #1 Critical Bug Report (F14)
> Here are our verified live GCS measurements — remember, ZERO of those 51,560 rows live inside PostgreSQL storage: 301.5 ms for a 50K filtered aggregate, 513 ms full `COUNT(*)`, 583.7 ms for our live 3-way HTAP join, and 0.94s–1.30s for complete city-travel recomputation! Also don't miss our Category 5 Friction Log on the right — we hit a CRITICAL production-grade bug (F14) while stress-testing Iceberg on 1-vCPU Express: calling `google_columnar_engine_add(..., force_foreground=>true)` spawns 2 workers, wedges Postgres while status still reads READY, and blocks restarts! Our workaround — simply skip force-load because normal SELECT already uses the Columnar Engine at 301.5 ms — plus F12 (per-cluster SA IAM) and F13 (deferred NOT NULL parity) are fully documented with C++ logs and GCP op IDs!

### Slide 8 — Operational Speed Meets Open Lakehouse Scale — Zero ETL Forever
> To summarize: Direct Apache Iceberg Access on AlloyDB Express eliminates an entire layer of ETL infrastructure. Store shared open Parquet history once in Cloud Storage, join it live with operational PostgreSQL transactions in half a second, spin it up in 6 seconds, and pay $0 when idle. This folder includes our full 3-minute-10-second silent video, 3 short clips, this deck, plain-English voice-over script, and we've attached our Friction Log with CRITICAL finding F14. Thank you — happy to run a live Iceberg query for any city and season!

---

## 4. Exact Second-by-Second Voice-Over Script (Synced to Silent Videos!)

Use the **Clip Time** column when narrating clips individually, or the **Master Time** column when recording one continuous `03:10` take over `videos/00_cat3_apache_iceberg_full_silent.mp4`:

### Clip 1: `01_aarav_trending_and_lift_silent.mp4` (01:00 · 1.77 MB — Master `00:00–01:00`)
*Demo 1 — How 50K Iceberg Trends Power Aarav's Live UI (/for-you, /lookbook)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `00:00–00:04` | **INTRO** (Bumper) | Welcome to AuraRec Lakehouse HTAP — showing zero-ETL Direct Apache Iceberg Access on AlloyDB Express! |
| `00:04–00:14` | `00:04–00:14` | **STEP 1 / 5** (/for-you) | Let's start with what Aarav sees on '/for-you' in San Francisco. That simple 'Trending in San Francisco' badge comes straight from 50,000 Apache Iceberg Parquet rows living in Cloud Storage — never copied into Postgres! |
| `00:14–00:23` | `00:14–00:23` | **STEP 2 / 5** (/for-you) | Every piece of his 'Today's Plan' — outfit, Saffron Cypress dinner, and Golden Gate trail — is boosted by real seasonal cohort trends. |
| `00:23–00:34` | `00:23–00:34` | **STEP 3 / 5** (/lookbook) | Switch to our Admin Lookbook: right in the banner, AlloyDB reports 'Iceberg HTAP (797 cohort events)' plus a one-click 'Iceberg Surging' filter pill — loaded in 29 ms! |
| `00:34–00:47` | `00:34–00:47` | **STEP 4 / 5** (/lookbook) | Look at the shoppable outfit cards: real cohort lift and click-through rate straight from GCS Parquet — '+26% · 37% CTR' and '+50% · 64% CTR' right beside online purchase links. |
| `00:47–01:00` | `00:47–01:00` | **STEP 5 / 5** (/lookbook) | Open the Ranked List (#1–#100) — in 45 ms DB time, every single row displays its dedicated Iceberg Lift score (+48%, +26%) computed over our open lakehouse. |
### Clip 2: `02_travel_cohort_switch_audit_silent.mp4` (01:02 · 1.59 MB — Master `01:00–02:02`)
*Demo 2 — Zero-ETL Cohort Refresh Across Travel Cities & Audit (/lookbook)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `01:00–01:04` | **INTRO** (Bumper) | Now watch how effortlessly Iceberg cohort slices update whenever Aarav changes city or plans a future trip. |
| `00:04–00:14` | `01:04–01:14` | **STEP 1 / 5** (/lookbook) | At home in San Francisco (47°F cool winter), Aarav's recommendations join 797 winter-SF cohort events from GCS. |
| `00:14–00:26` | `01:14–01:26` | **STEP 2 / 5** (/lookbook) | One click switches to his Austin, TX Summit trip (66°F mild spring): instantly the banner shows 890 Austin Iceberg cohort events, and local Austin dining and conference layers rise to the top! |
| `00:26–00:38` | `01:26–01:38` | **STEP 3 / 5** (/lookbook) | Click 'Plan Future Travel' — pick Tokyo or any GPS location, and AlloyDB queries the matching Iceberg slice live with predicate pushdown and saves a fresh Top-100 in ~1 second! |
| `00:38–00:51` | `01:38–01:51` | **STEP 4 / 5** (/lookbook · Audit) | Open Aarav's Audit Dashboard (20 ms DB): look at those real zero-ETL recompute times — Chicago 0.94s (831 events), Austin 1.02s (890 events), San Francisco 1.30s (797 events). Zero ETL pipelines! |
| `00:51–01:02` | `01:51–02:02` | **STEP 5 / 5** (/lookbook · Try-On) | Even inside the Virtual Try-On modal, '+26.4% Iceberg Lift' sits right alongside the 4 online retailer links — connecting lakehouse history straight to shopper revenue. |
### Clip 3: `03_live_50k_iceberg_htap_join_silent.mp4` (01:08 · 2.71 MB — Master `02:02–03:10`)
*Demo 3 — Live 3-Way HTAP Join (583.7 ms) & 400 MB Columnar Engine (/)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `02:02–02:06` | **INTRO** (Bumper) | Now let's prove it under the hood with our live 50,000-row Direct Iceberg HTAP join and PostgreSQL EXPLAIN plan! |
| `00:04–00:13` | `02:06–02:15` | **STEP 1 / 6** (Architecture) | Here's the zero-ETL architecture: open Iceberg v2 Snappy Parquet on GCS -> `USING iceberg` table -> 400 MB Columnar Engine -> joined live with operational PostgreSQL tables. |
| `00:13–00:28` | `02:15–02:30` | **STEP 2 / 6** (/ · Iceberg HTAP) | Here is the live tab running on Cloud Run: 50,000 GCS rows · 583.7 ms 3-way HTAP join · 400 MB Columnar Engine! Look at Row #1 on the right: Espresso Tech-Wool Overshirt — 49 Iceberg events, 81.6% CTR, $672 historical revenue — literally Aarav's own Try-On jacket! |
| `00:28–00:42` | `02:30–02:44` | **STEP 3 / 6** (/ · Iceberg HTAP) | Scrolling down shows BOTH live Iceberg tables — regional trends surging up to +66.2% plus the 50K interaction join — alongside our verified database configuration. |
| `00:42–00:52` | `02:44–02:54` | **STEP 4 / 6** (/) | Back on our live recommend cards, you see '+56.5% · 72% engagement across 25 Iceberg events' fused directly with a brand-new OLTP Like click saved 2 seconds earlier (bottom right)! |
| `00:52–01:01` | `02:54–03:03` | **STEP 5 / 6** (/ · EXPLAIN) | And here's the PostgreSQL EXPLAIN proof: native Hash Left Joins connecting `iceberg_regional_trends`, `iceberg_user_interactions`, and live `user_feedback` in a single query! |
| `01:01–01:08` | `03:03–03:10` | **STEP 6 / 6** (/ · System) | Finally, System Introspection confirms our Columnar Engine (400 MB), `enable_iceberg_reads=on`, and predicate pushdown — all running on $0-idle AlloyDB Express. Thank you! |

---

## 5. Optional Live Online Demo Runbook (Zero 403s)

Start the authenticated local proxy in one terminal:
```bash
.venv/bin/python scripts/local_proxy.py
# Live URLs: http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs
```

Then click through:
1. Open `http://127.0.0.1:8080/for-you` → point at `Trending in San Francisco` badge.
2. Open `http://127.0.0.1:8080/lookbook` → select **Aarav** → point at `Iceberg HTAP (797 cohort events)` → click **Iceberg Surging** filter pill → switch to **Austin, TX TRIP** (`890 cohort events`) → open **Recorded Activity & Batch Jobs** (`0.94s–1.30s`!).
3. Open `http://127.0.0.1:8080/` → click **Direct Iceberg HTAP & System** tab → pick **Austin, TX / Winter** (or **San Francisco, CA / Winter**) → click **Query Iceberg** → show **`50,000` rows · `583.7 ms` 3-way join · `400 MB` Columnar Engine · #1 Espresso Overshirt (`81.6%` CTR)**!
4. Like any item in **Recommend Studio** → re-query Iceberg tab → watch `LIVE FB` column increment in real time (true HTAP!).
5. Scroll down to **System Introspection** → confirm `google_columnar_engine.enabled=on`, `enable_iceberg_reads=on`, and `enable_iceberg_predicate_pushdown=on`.

*(Note: Live Cloud Run `rev 00006-jb4` also includes all 4 profiles — click **Aarav Sharma** at the top if not already selected, or redeploy local `app/static/` for Aarav as the default.)*

---

## 6. Anticipated Judge Q&A

**Q1. Is ANY of the 50,000 Iceberg data imported into PostgreSQL disk?**  
Zero! Both tables use `CREATE TABLE ... USING iceberg WITH (uri = 'gs://pso-query-benchmark-aurarec-usw1/iceberg/...')`. The 1.0 MB + 39 KB Snappy Parquet files stay in Cloud Storage and are read live.

**Q2. What Iceberg format and catalog did you use?**  
Standard Apache Iceberg v2 with Snappy Parquet data files, Avro manifest lists, JSON metadata, `version-hint.text`, and zero delete files — generated reproducibly via `scripts/generate_iceberg.py` and attached via `db/03_iceberg_tables.sql`.

**Q3. What was the CRITICAL F14 bug you discovered?**  
Calling `google_columnar_engine_add('iceberg_user_interactions', force_foreground => true)` on 1-vCPU Express spawned 2 parallel workers, wedged Postgres while Cloud Console still showed `READY`, and caused `instances restart` to fail! Skipping force-load fixes it — direct `SELECT` already executes in `301.5 ms` via the Columnar Engine.

**Q4. Did you hit any IAM issues connecting AlloyDB Express to GCS?**  
Yes (F12)! The docs often mention the project service agent `service-<NUM>@gcp-sa-alloydb`, but Express authenticates Direct Iceberg as the **per-cluster SA** (`c-...@gcp-sa-alloydb`). Granting `roles/storage.objectViewer` to that exact SA fixed 403 immediately.

**Q5. How is this true HTAP and not just cold analytics?**  
Our 3-way query (`583.7 ms`) joins 50,000 historical GCS Parquet rows with live operational `catalog_items` AND real-time `user_feedback` rows written seconds earlier — powering live ranking and UI badges.

**Q6. Can BigQuery or Spark read the exact same GCS files?**  
Yes — because it's standard open Apache Iceberg v2 on GCS, BigQuery BigLake, Dataproc Spark, and AlloyDB Express all share one single source of truth with zero ETL copies.
