# AuraRec AI — Presentation & Short Voice-Over Videos Kit

Everything you need to present **AuraRec AI** cleanly to both **non-technical** and **technical** audiences, with **silent short demo videos ready for your own voice-over** and **plain-English speaking notes**.

> 🗂️ **Looking for separate per-category kits?** See **[`docs/category-submissions/`](../category-submissions/README.md)** for 4 standalone Drive-ready folders: **01-ai-search (`03:15`)**, **02-ai-functions (`03:20`)**, **03-apache-iceberg (`03:10`)**, and **04-best-combo (`04:08`)**!

## Folder Contents

| File | Description |
| :--- | :--- |
| **[AuraRec_Hackathon_Presentation.html](AuraRec_Hackathon_Presentation.html)** | **15-slide interactive 5-act presentation** — embeds all 5 silent videos directly on the slides with clickable timestamp jump cues, top Act navigation, Fullscreen, Print/PDF, and a built-in **Press-`N` Speaker Notes teleprompter**! |
| **[AuraRec_Hackathon_Presentation.pptx](AuraRec_Hackathon_Presentation.pptx)** | **15-slide editable PowerPoint / Google Slides deck (`9.00 MB`)** — full plain-English voice-over script embedded inside the presenter notes of every slide. Upload directly to Google Drive → Open with Google Slides. |
| **[SPEAKER_NOTES_AND_VOICEOVER_SCRIPT.md](SPEAKER_NOTES_AND_VOICEOVER_SCRIPT.md)** | **Complete layman meeting notes & voice-over guide** — pronunciation/analogy glossary, 5-min & 10-min pacing plans, slide-by-slide word-for-word scripts (Slides 1–15), second-by-second voice-over tables for every video, live click-by-click runbook & 10 Q&A answers. |
| **[images/precompute_vs_realtime_diagram.png](images/precompute_vs_realtime_diagram.png)** | Custom plain-English *"Restaurant Kitchen Prep"* infographic (`23.1s` live AI → `38.7 ms` Top-100, `~600×` faster). |
| **[images/alloydb_feature_map_visual.png](images/alloydb_feature_map_visual.png)** | Custom visual map pinning AlloyDB features **1–9** directly onto screenshots of `/for-you`, `/lookbook`, and `/`. |

## Silent Short Demo Videos (`videos/` — No AI Voice-Over!)

All videos are **`1280×720 @ 24fps`**, H.264 High (`yuv420p`) + silent 48kHz stereo AAC (`+faststart`), with **zero covered UI pixels** (clean bottom step cue + smooth progress bar so you know when the next screen arrives while speaking):

| Video File | Length | Size | Presentation Act | What It Shows |
| :--- | :---: | :---: | :--- | :--- |
| [01_user_persona_demo_silent.mp4](videos/01_user_persona_demo_silent.mp4) | `00:48` | `1.23 MB` | **Act 1** (Slide 2) | Aarav on `/for-you` (SF `47°F`): Cognac Suede flatlay → `✨ On Me` morph → `Today's Plan` → `Browse All` → `Saved` (\$310) → `Going somewhere?` |
| [02_admin_lookbook_tryon_silent.mp4](videos/02_admin_lookbook_tryon_silent.mp4) | `00:58` | `2.21 MB` | **Act 5A** (Slide 11) | Admin `/lookbook`: Aarav SF (`29 ms DB`) + 4 profiles → shoppable cards + store links → Ranked `#1–#100` (`45 ms`) → Cognac Suede & Olive Field Jacket Try-On (`3.1-flash-lite-image` + 3-model picker) → 4-look Gallery |
| [03_admin_travel_and_audit_silent.mp4](videos/03_admin_travel_and_audit_silent.mp4) | `00:38` | `1.16 MB` | **Act 5B** (Slide 12) | Aarav SF (`47°F`) → Austin Summit (`66°F`, 890 Iceberg events) → Plan Future Travel (Tokyo / GPS) → Recorded Audit (`20 ms DB`, 300 rows, 3 jobs, 4 Try-Ons) |
| [04_live_realtime_studio_silent.mp4](videos/04_live_realtime_studio_silent.mp4) | `00:54` | `2.50 MB` | **Act 5C** (Slide 13) | Online Live Studio `/`: photo upload → `23.14s` full 16-feature result → Food PostGIS + `ai.if()` + Iceberg + sentiment → SQL & `EXPLAIN` → smooth Hybrid Search scroll (`492 ms`) |
| [05_live_smart_batch_and_iceberg_silent.mp4](videos/05_live_smart_batch_and_iceberg_silent.mp4) | `00:50` | `2.15 MB` | **Act 5D** (Slide 13) | Smart Batching ON vs OFF (`AIFunctionApply` 12.5× / 25×) → AI Enrichment → 50K Direct Iceberg HTAP (`583.7 ms`) → 8 Extensions → 24 OpenAPI endpoints (`/docs`) |
| **[00_full_combined_silent_for_voiceover.mp4](videos/00_full_combined_silent_for_voiceover.mp4)** | **`04:08`** | **`9.25 MB`** | **All-in-One** | All 5 silent clips stitched back-to-back for recording one continuous voice-over track! |

*(Exact step-by-step timestamps in [videos/video_timings.json](videos/video_timings.json).)*

## 5-Act Presentation Structure (15 Slides)

1. **Slide 1:** Title & 5-Act Agenda
2. **Slide 2 · Act 1:** Small Demo — Everyday User Persona (`/for-you`, embeds Video 1)
3. **Slides 3–4 · Act 2:** Concept & Design Story (`5→1` consolidation + *"Restaurant Kitchen Prep"* analogy)
4. **Slides 5–6 · Act 3:** Serverless Architecture Design (`4` simple blocks + what lives in AlloyDB vs. Iceberg)
5. **Slides 7–10 · Act 4:** **AlloyDB Features & WHERE Each Is Used (4 detailed slides!)** — Visual 1–9 Pin Map · AI Search & GPS · 7 SQL AI Functions + Smart Batching + Tiered Gemini 4 · Direct Iceberg, Columnar Engine & Express
6. **Slides 11–13 · Act 5:** Full Admin & Online Live Demos (`/lookbook` Try-On, Travel & Audit, Live Studio `/` & `/docs` — embeds Videos 2–5!)
7. **Slides 14–15:** Verified Live Benchmarks + Plain-English Friction Log (`18` findings) + Business Impact & Q&A

## Regenerate This Entire Kit
```bash
.venv/bin/python scripts/build_presentation_kit_diagrams.py
.venv/bin/python scripts/build_short_silent_videos.py
.venv/bin/python scripts/build_presentation_kit_deck.py
```

## Live Online Demo Command
```bash
.venv/bin/python scripts/local_proxy.py
# Open: http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs
```
