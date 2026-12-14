# AuraRec AI — Demo Video Script, Pitch Deck Outline & Live Walkthrough Guide

> **Ready-to-Submit Files (Updated for Rev `aurarec-api-00006-jb4` · `gemini-4-neon` · `gemini-3.1-flash-lite-image`):**  
> - **Narrated 3-Page Demo Video (MP4):** [AuraRec_Demo_Video.mp4](docs/AuraRec_Demo_Video.mp4) (`1280×720 @ 24fps`, H.264 High + AAC 48kHz, **`04:36`**, **`11.31 MB`** — inside 3–5 min window)  
> - **Editable Pitch Deck (`.pptx`):** [AuraRec_Pitch_Deck.pptx](docs/AuraRec_Pitch_Deck.pptx) (12 slides + speaker notes, `7.22 MB` — import directly into Google Slides)  
> - **Interactive HTML Deck:** [AuraRec_Pitch_Deck.html](docs/AuraRec_Pitch_Deck.html) (13 slides — embedded video player on Slide 12)  
> - **Presenter & Silent Voice-Over Kit (Aarav · 15 Slides + 6 Silent MP4s + Plain-English Notes):** [docs/presentation-kit/](docs/presentation-kit/README.md)  
> - **Category 5 Friction Log (18 Findings):** [FRICTION_LOG.md](FRICTION_LOG.md)  
> - **Regenerate All:** `.venv/bin/python scripts/build_benchmark_chart.py && .venv/bin/python scripts/build_demo_video_v2.py && .venv/bin/python scripts/build_pitch_deck.py`

![AuraRec Architecture Overview](docs/images/architecture-diagram.jpg)

---

## Live Demo Quick-Start Cheat Sheet

```bash
# Start the auto-refreshing IAM-authenticated local proxy to Cloud Run rev 00006-jb4 (zero 403s!)
.venv/bin/python scripts/local_proxy.py
```

Open 3 browser tabs side-by-side before presenting:
1. **`http://127.0.0.1:8080/for-you`** — Minimalist Consumer Persona Review (warm-ivory, zero SQL jargon)
2. **`http://127.0.0.1:8080/lookbook`** — Instant Top-100 Lookbook, Before/After Virtual Try-On, Future Travel & Audit
3. **`http://127.0.0.1:8080/`** — Real-Time 4-Tab Developer SQL & `EXPLAIN` Studio *(+ `/docs` Swagger with 24 paths)*

---

## Narrated 14-Chapter Demo Video Script (`04:36` · Exact `AuraRec_Demo_Video.mp4` Timestamps)

| Ch | Exact Window | Visual / Page | Key Talking Points |
| :-: | :--- | :--- | :--- |
| **1** | `00:00 – 00:17` | **Title Card** | AuraRec AI — 100% serverless multimodal lifestyle recommendation platform on **AlloyDB Express (PG 18.4)** targeting **Cat. 4 Best Combo** + **Cat. 5 Best Friction Log (18 findings)**. 3 cross-linked web apps, `gemini-4-neon` + `gemini-3.1-flash-lite-image`. |
| **2** | `00:17 – 00:37` | **Before / After Consolidation** | 5 fragmented services (vector DB + BM25 search + geo DB + lakehouse ETL + LLM middleware) → **1 auto-pausing PG 18 engine** provisioned in **6 seconds**, scaling to **\$0 idle**. |
| **3** | `00:37 – 00:56` | **Serverless Architecture** | Co-located in `us-west1`: Cloud Run `rev 00006-jb4` (`min=0`) → pooled AlloyDB Connector mTLS (**1.2 ms**) → AlloyDB Express (`aurarec-express-v2`, 8 extensions, 9 flags) → Direct GCS Iceberg v2 (**51,560 rows**) + Vertex AI `global` (`gemini-4-neon`, `3.1-flash-lite-image`, `gemini-embedding-2`). |
| **4** | `00:56 – 01:13` | **Pipeline & Precompute Pattern** | Request-time `ai.*` runs in `23.14 s` — awesome for SQL introspection, slow for shoppers. Our production pattern runs **100-row Smart Batching offline** (`25×` lower cost) into `user_precomputed_recommendations` (**1,000 rows**) → **`38.7 ms` DB reads (~600× faster!)**. |
| **5** | `01:13 – 01:35` | **LIVE 1/7 · `/for-you` Consumer Persona** | Warm-ivory, zero-jargon review experience. Show Aarav's `Item Photo` card (`89% for you`, `Cognac Suede Jacket $310`, `Shop Online ↗`, `← Skip / Save / → Love`), tap **`✨ On Me`** (live in-place cross-dissolve onto Aarav!), `Today's Plan` SF evening trio, `Browse All` photo wall, `Going somewhere?` 3-field trip sheet. |
| **6** | `01:35 – 01:53` | **LIVE 2/7 · `/lookbook` Top-100 Storefront** | 4 stored demographic profiles (led by **Aarav Sharma**, `29 ms DB`!), **120 embedded catalog items** (86 editorial photos), photo cards with Iceberg lift & 4 direct online purchase/booking links per item, plus **Ranked List `#1–#100` in `45 ms` DB**. |
| **7** | `01:53 – 02:20` | **LIVE 3/7 · `/lookbook` Virtual Try-On & Travel** | Click any photo → Before/After Virtual Try-On modal (`gemini-3.1-flash-lite-image` = **`3.71 s` raw, 3.1× faster than removed 2.5**, `255 ms` warm cache, live 3-model picker, 4 retailer cards, quick-switch dressing room), **Aarav's 4-Look Try-On Gallery**, **Olive Field Jacket** (`92%`), **Austin Summit (`66°F` · 890 cohort events)**, Future Travel Planner (`944 ms` warm HTAP), and **Recorded Activity & Batch Audit (`20 ms` DB)**. |
| **8** | `02:20 – 02:44` | **LIVE 4/7 · `/` Real-Time Studio** | Upload a fashion flatlay photo → full 16-feature request-time combo (**`23.14 s` warm**): `gemini-4-neon` 12-season color (`Warm Autumn`) + in-DB `ai.image_embedding('gemini-embedding-2')` + live Open-Meteo weather + `ai.extract()` + `ai.classify()` + `ai.generate()` Day Plan + PostGIS km + `ai.if()` allergen safety + Like → `ai.analyze_sentiment()` (**`771 ms`**). |
| **9** | `02:44 – 03:01` | **LIVE 5/7 · `/` Live SQL & EXPLAIN** | Collapsible inspector showing every executed SQL query, per-stage timings, all 16 feature badges, and real PostgreSQL `EXPLAIN` plan (ScaNN + BM25 RRF + Iceberg Hash Left Join) + warm Hybrid Search (`492 ms`). |
| **10** | `03:01 – 03:19` | **LIVE 6/7 · `/` Smart Batching Lab** | Side-by-side `enable_ai_function_acceleration = on` vs `off`: **`Custom Scan (AIFunctionApply)`** (`500K` cost vs `6.25M` at 50 rows = **12.5× lower**, **1.51× faster** wall-clock; **`500K` vs `12.5M` = 25× lower at 100 rows!**) + one-query `ai.classify`/`extract`/`summarize` enrichment (`4.80 s`). |
| **11** | `03:19 – 03:44` | **Updated Benchmarks & Model Cost** | Flat O(1) Smart Batching curve (`20.8–21.0 s` for 6–50 rows), `38.7 ms` precomputed baseline, `3.71 s` vs `11.4 s` Try-On upgrade, and **Gemini 4 pricing**: `gemini-4-neon` (**\$3/\$15**) is **25% cheaper** than deprecated `argon` (**\$4/\$20**); `hydrogen` (**\$1.50/\$7.50**) verified as a drop-in swap! |
| **12** | `03:44 – 03:59` | **Iceberg HTAP Architecture** | Zero-ETL `USING iceberg` over GCS v2 Snappy Parquet, native `Custom Scan (columnar scan)` inside the 400 MB Express Columnar Engine, authenticated by per-cluster SA (**F12**). |
| **13** | `03:59 – 04:16` | **LIVE 7/7 · `/` 50K Iceberg HTAP & Swagger** | 50,000 GCS events + 1,560 regional trends joined live with `catalog_items` & `user_feedback` in **`583.7 ms`** (`301.5 ms` filtered agg), 8 live PG 18 extensions, and 24-path OpenAPI `/docs`. |
| **14** | `04:16 – 04:36` | **Closing & Friction Log** | *One Database. Zero ETL. \$0 Idle.* Mention **18 verified findings** in `FRICTION_LOG.md` (incl. P0 F14 `force_foreground` hang + High F16 deprecated `argon` in `model_info_view` + F5 flat 20s overhead). Thank the judges! |

---

## 12-Slide Pitch Deck Outline (`AuraRec_Pitch_Deck.pptx` · 13 Slides in HTML w/ Video)

1. **Title:** AuraRec AI — 3-Page Serverless Multimodal Recommendation Platform (`rev 00006-jb4`, `gemini-4-neon`, `3.1-flash-lite-image`, 120 items, 1,000 stored rows, 18 findings)
2. **The Problem & Consolidation:** 5 fragmented services → 1 auto-pausing PG 18.4 engine (`6 sec`, `0 ETL`, `\$0 idle`)
3. **Serverless Cloud Architecture:** Co-located `us-west1` Cloud Run + pooled AlloyDB Connector (`1.2 ms`) + Express + GCS Iceberg + Vertex AI `global`
4. **Multimodal Pipeline & Offline Precompute Pattern:** 3-way RRF + Batch-to-Instant (`23.14 s → 38.7 ms`, **~600× faster**) + Responsible AI
5. **Minimalist Consumer Persona App (`/for-you`):** Warm-ivory zero-jargon UX, in-place `✨ On Me` toggle, `Today's Plan` trio, `Going somewhere?` trip sheet
6. **Instant Top-100 Lookbook, Virtual Try-On & Travel (`/lookbook`):** Before/After `3.1-flash-lite-image` (`255 ms` cache / `3.71 s` live) + 3-model picker + 4 shop links + `36 ms` Miami trip switch
7. **Real-Time Developer SQL & AI Studio (`/`):** 16-feature live combo (`23.14 s` warm), `ai.extract()`, PostGIS km, `ai.if()` allergen safety, Iceberg lift, `ai.analyze_sentiment()`
8. **AI Functions, 100-Row Smart Batching (25× Lower Cost) & Gemini 4 Stack:** Side-by-side `EXPLAIN` + live **Gemini 4 & Image Model Pricing/Latency Matrix** (`neon` \$3/\$15 vs deprecated `argon` \$4/\$20 vs `hydrogen` \$1.50/\$7.50)
9. **Direct Apache Iceberg Access (Zero-ETL HTAP):** 50,000 GCS Parquet rows (`301.5 ms` agg · `583.7 ms` 3-way join · per-cluster SA IAM)
10. **Verified Live Benchmarks:** Updated dual-panel chart (`6–100` row curve + 11 Cloud Run latency bars)
11. **Category 5 Bonus — Best Friction Log (18 Verified Findings, F1–F18):** Highlight table featuring F14 (Critical), F16 (High), F5, F6, F3, F4, F12, F17, F18
12. *(HTML Slide 12)* **Embedded Playable Demo Video (`AuraRec_Demo_Video.mp4`)** — *(PPTX Slide 12 / HTML Slide 13:)* **Enterprise Impact, Audit Log & Deliverables Checklist**
