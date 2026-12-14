# AuraRec AI — Per-Category Hackathon Submission Kits

> **Deadline:** **Monday, Dec 14, 2026 at 11:59 PM PT**  
> **All 4 demo tracks split into 100% self-contained, Google-Drive-ready folders** — every deck, diagram, silent video (`-91.0 dB`, **3–4 min** right inside the official **3–5 min** video window), and plain-English voice-over script features **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`).

---

## Can You Submit to 2, 3, or All 4 Categories? (Feasibility & Rules Check)

- **Official Requirements Check** ([`alloydb-express-hackathon-requirements.md`](../../alloydb-express-hackathon-requirements.md)): The Participant Guide does **not** prohibit entering multiple tracks, and **Category 5 (Best Friction Log)** is explicitly open to all alongside any demo category.
- **Recommended Quick Check:** Before uploading multiple folders, drop a 1-line note in the **AlloyDB Express Hackathon Chat space** (organizers: `@shambhuhegde`, `@vinks`, `@darshanasivak`) confirming whether one codebase can be judged across multiple demo tracks (1–4) or if each project selects one primary demo track.
- **Technical Readiness:** AuraRec AI genuinely implements deep, production-verified capabilities in **all 4 tracks** — nothing is padded or bolted on.

---

## All 4 Standalone Submission Kits (+ Category 5 Bonus)

| # | Category Folder | Strength | Presentation Decks | Silent Demo Video (3–5 min rule) | Layman Voice-Over |
| :-: | :--- | :---: | :--- | :--- | :---: |
| **1** | **[Cat 1 · AI Search](01-ai-search/README.md)** | 9.5/10 | [8 slides](01-ai-search/AuraRec_Cat1_AI_Search.pptx) (`1.94 MB`) · [HTML](01-ai-search/AuraRec_Cat1_AI_Search.html) | **[`03:15`](01-ai-search/videos/00_cat1_ai_search_full_silent.mp4)** (`6.56 MB`) + 3 clips | [Script](01-ai-search/SPEAKER_NOTES_VOICEOVER.md) |
| **2** | **[Cat 2 · AI Functions](02-ai-functions/README.md)** | 10/10 (Bonus!) | [8 slides](02-ai-functions/AuraRec_Cat2_AI_Functions.pptx) (`2.13 MB`) · [HTML](02-ai-functions/AuraRec_Cat2_AI_Functions.html) | **[`03:20`](02-ai-functions/videos/00_cat2_ai_functions_full_silent.mp4)** (`6.84 MB`) + 3 clips | [Script](02-ai-functions/SPEAKER_NOTES_VOICEOVER.md) |
| **3** | **[Cat 3 · Apache Iceberg](03-apache-iceberg/README.md)** | 9/10 | [8 slides](03-apache-iceberg/AuraRec_Cat3_Apache_Iceberg.pptx) (`2.49 MB`) · [HTML](03-apache-iceberg/AuraRec_Cat3_Apache_Iceberg.html) | **[`03:10`](03-apache-iceberg/videos/00_cat3_apache_iceberg_full_silent.mp4)** (`6.07 MB`) + 3 clips | [Script](03-apache-iceberg/SPEAKER_NOTES_VOICEOVER.md) |
| **4** | **[Cat 4 · Best Combo (Flagship)](04-best-combo/README.md)** | 10/10 | [15 slides](04-best-combo/AuraRec_Cat4_Best_Combo.pptx) (`9.00 MB`) · [HTML](04-best-combo/AuraRec_Cat4_Best_Combo.html) | **[`04:08`](04-best-combo/videos/00_cat4_best_combo_full_silent.mp4)** (`9.25 MB`) + 5 clips | [Script](04-best-combo/SPEAKER_NOTES_VOICEOVER.md) |
| **5** | **[Best Friction Log](../../FRICTION_LOG.md)** | **10/10** | *(No demo required — markdown report)* | **18 verified findings** (`1 Critical · 6 High · 7 Medium · 4 Low`) w/ repro SQL, C++ logs & GCP op IDs | Attach to every track! |

---

## Recommended Submission Combinations

| If Organizers Allow... | Best Choice(s) to Submit | Why This Maximizes Your Odds |
| :--- | :--- | :--- |
| **1 Demo Track + Cat 5** | **`04-best-combo/`** + `FRICTION_LOG.md` | Showcases all 16 AlloyDB features, 3 live pages, and zero-ETL HTAP in one cohesive `04:08` flagship demo. |
| **2 Demo Tracks + Cat 5** | **`02-ai-functions/`** + **`04-best-combo/`** *(or `03-apache-iceberg/` + `04-best-combo/`)* | Cat 2 nails **all 7 `ai.*` functions** + the explicit **Smart Batching bonus (25× cost, flat O(1) curve)** + **Gemini 4 Neon**! |
| **3 Demo Tracks + Cat 5** | **`01-ai-search/`** + **`02-ai-functions/`** + **`03-apache-iceberg/`** *(or swap `01` → `04-best-combo/`)* | Every single track gets its own laser-focused `03:10–03:20` demo video & 8-slide deck — zero wasted seconds for track judges! |
| **All 4 Demo Tracks + Cat 5** | **All 4 folders** + `FRICTION_LOG.md` | Every folder is already separated, self-contained, and tailored to that exact rubric. |

---

## What Makes Each Track Unique (Zero Copy-Paste Fluff!)

1. **[`01-ai-search/`](01-ai-search/README.md) (`03:15` · 8 slides):** Spotlights `alloydb_scann` (768d MRL + inline filtering), unified text + raw photo `gemini-embedding-2`, native PG 18 `pg_textsearch` BM25 (`<@>`), 3-Way RRF `EXPLAIN`, PostGIS `ST_DWithin` exact km, `ai.rank()` rerank, and the **`268.7 ms`** live SQL Hybrid Search bench (`72.5% ScaNN + 20.861 BM25`).
2. **[`02-ai-functions/`](02-ai-functions/README.md) (`03:20` · 8 slides):** Spotlights **all 7** `ai.*` SQL functions (`extract`, `classify`, `if`, `rank`, `generate`, `analyze_sentiment`, `summarize`), the **Smart Batching `AIFunctionApply` bonus** (flat O(1) 6–50 rows ~`20.9s`, **`12.5×` cost @ 50 / `25×` @ 100**, Adaptive Batching `≤25` scalar), **Gemini 4 Neon (`$3/$15`, 25% < Argon)**, and **`3.71s`** Virtual Try-On (zero legacy 2.5!).
3. **[`03-apache-iceberg/`](03-apache-iceberg/README.md) (`03:10` · 8 slides):** Spotlights 2 live zero-ETL `USING iceberg` v2 Snappy Parquet tables on GCS (**50,000 + 1,560 rows**), **400 MB Columnar Engine** (`301.5 ms` agg), **`583.7 ms` live 3-way HTAP join** (Aarav's Espresso Overshirt #1 at `81.6% CTR`!), dynamic travel cohort switches (**SF `797` → Austin `890` → CHI `831` events** in `0.94–1.30s`), and our **CRITICAL F14** discovery.
4. **[`04-best-combo/`](04-best-combo/README.md) (`04:08` · 15 slides):** The complete 5-Act flagship story uniting all 3 pillars across `/for-you`, `/lookbook`, `/`, and 24 OpenAPI endpoints — including 4 dedicated AlloyDB Feature-to-UI mapping slides (Pins 1–9).

---

## Fast Workflow: Voice-Over & Upload to Google Drive

1. Pick the folder(s) you're submitting (e.g., `02-ai-functions/` and `04-best-combo/`).
2. Drop `videos/00_cat*_full_silent.mp4` into **QuickTime / iMovie / Loom** and record your voice-over reading **§4** of that folder's `SPEAKER_NOTES_VOICEOVER.md` (or present the `.html` deck with **Press `N`** teleprompter!).
3. Drag each chosen folder into the **Hackathon Submissions Drive folder** (each folder has its own local `images/` and `videos/` — zero broken links!), plus copy in repo root [`FRICTION_LOG.md`](../../FRICTION_LOG.md) for **Category 5**.
4. *(Optional)* Upload `AuraRec_Cat*.pptx` → **Open with Google Slides** for live Demo Slam presenting.

## Rebuild All 4 Kits
```bash
.venv/bin/python scripts/build_category_videos.py
.venv/bin/python scripts/build_category_decks_and_docs.py
```

*(Original master 15-slide kit remains untouched at [`docs/presentation-kit/`](../presentation-kit/README.md).)*
