# AuraRec AI · Search — Standalone Submission Kit (Cat 1 · AI Search)

> **Search Outfits, Restaurants & Activities by Photo, Meaning, Exact Words & GPS — In One SQL Query**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

<!-- NARRATED_BLOCK_START -->
## 🔊 Full Recorded Presentation Video With Voice-Over (Ready to Submit!)

> **🎬 Watch / Submit:** **[`AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4`](AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4)** (`03:46` · `9.42 MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC `-16 LUFS` · `macos_say:Rishi@172`)  
> **👤 Presented By:** **Ramesh Gopisetty (PSO – Strategic Cloud Engineer)**  
> **🔗 GitHub Repository:** https://github.com/ramgopisetty/AuraRec.git  
> **📄 Full Spoken Transcript:** [`NARRATED_TRANSCRIPT.md`](NARRATED_TRANSCRIPT.md)  
> **📊 Editable Deck:** [`AuraRec_Cat1_AI_Search.pptx`](AuraRec_Cat1_AI_Search.pptx) (`10 slides`, `2.10 MB` — includes Pros/Cons/Future Scope & Thank-You/GitHub slides)  
> **📝 Friction Log (Cat 5 · 18 Findings):** **[`FRICTION_LOG.md`](FRICTION_LOG.md)** *(bundled standalone · key: F4 · F8 · F7 · F18 (+14 more))* · [Repo Root](../../../FRICTION_LOG.md) · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md)
| Timestamp | 5-Part Presentation Flow |
| :---: | :--- |
| `00:00–00:18` | **PART 1 · INTRO** |
| `00:18–00:54` | **PART 1 · CONCEPT** |
| `00:54–01:24` | **PART 2 · ARCHITECTURE** |
| `01:24–02:06` | **PART 3 · METHODS** |
| `02:06–02:51` | **PART 3 · LIVE PROOF** |
| `02:51–03:31` | **PART 4 · ANALYSIS** |
| `03:31–03:46` | **PART 5 · THANK YOU** |

---

<!-- NARRATED_BLOCK_END -->
## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat1_AI_Search.html`](AuraRec_Cat1_AI_Search.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **🔊 Narrated** & **▶ Silent 03:15** video modals & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat1_AI_Search.pptx`](AuraRec_Cat1_AI_Search.pptx)** | **10-slide editable PowerPoint / Google Slides deck (`2.10 MB`)** — plain-English speaker notes inside all 10 slides (incl. Pros/Cons/Future & Thank You) |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
| **[`FRICTION_LOG.md`](FRICTION_LOG.md)** | **Complete Category 5 Friction Log (18 verified findings: `1 Crit · 6 High · 7 Med · 4 Low`)** — bundled standalone w/ repro SQL, C++ logs & GCP op IDs · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md) |
| **[`videos/00_cat1_ai_search_full_silent.mp4`](videos/00_cat1_ai_search_full_silent.mp4)** | **Combined `03:15` silent master (`6.56 MB`, `-91.0 dB` AAC)** — right inside the official 3–5 min video rule, ready for your voice-over! |

## Silent Demo Videos (`1280×720 @ 24fps` · H.264 High · `-91.0 dB` Silence)

| Video | Length | Size | Slide | What It Shows |
| :--- | :---: | :---: | :---: | :--- |
| [01_aarav_search_in_action_silent.mp4](videos/01_aarav_search_in_action_silent.mp4) | `01:02` | `1.74 MB` | Slide 2 | Demo 1 — Aarav's Search Results in Action (/for-you & /lookbook) |
| [02_photo_multimodal_search_silent.mp4](videos/02_photo_multimodal_search_silent.mp4) | `01:03` | `2.16 MB` | Slide 5 | Demo 2 — Multimodal Photo + Text + PostGIS GPS Search (/) |
| [03_hybrid_scann_bm25_rrf_silent.mp4](videos/03_hybrid_scann_bm25_rrf_silent.mp4) | `01:10` | `2.66 MB` | Slide 6 | Demo 3 — Live Hybrid Search Bench (268.7 ms), Geo-Shift & APIs |
| **[`00_cat1_ai_search_full_silent.mp4`](videos/00_cat1_ai_search_full_silent.mp4)** | **`03:15`** | **`6.56 MB`** | **Full Master** | **All 3 clips stitched for one continuous voice-over (`3–5 min` target!)** |

## Core AlloyDB Express SQL Highlight

```sql
-- ACTUAL 3-WAY MULTIMODAL HYBRID SEARCH + POSTGIS INSIDE ALLOYDB EXPRESS (db/02_schema.sql & recommender.py):
WITH vec AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY embedding <=> embed_text_768(:q))  AS r_vec FROM catalog_items WHERE domain=:d),
     img AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY embedding <=> embed_image_768(:p)) AS r_img FROM catalog_items WHERE :p IS NOT NULL),
     bm  AS (SELECT item_id, ROW_NUMBER() OVER (ORDER BY search_document <@> to_bm25query(:q, 'idx_catalog_bm25')) AS r_bm FROM catalog_items)
SELECT c.title, ROUND((ST_Distance(c.location, ST_MakePoint(:lon,:lat)::geography)/1000.0)::numeric, 2) AS km,
       COALESCE(1.0/(60+vec.r_vec),0) + COALESCE(0.85/(60+bm.r_bm),0) + COALESCE(0.45/(60+img.r_img),0) AS rrf_score
FROM catalog_items c LEFT JOIN vec USING(item_id) LEFT JOIN bm USING(item_id) LEFT JOIN img USING(item_id)
WHERE c.domain='dress' OR ST_DWithin(c.location, ST_MakePoint(:lon,:lat)::geography, :radius_m) ORDER BY rrf_score DESC;
```

<!-- FRICTION_SECTION_START -->
## 📝 Friction Log Highlights (Category 5 — 18 Total Verified Findings)

Full document bundled in this folder: **[`FRICTION_LOG.md`](FRICTION_LOG.md)** · [Repo Root Copy](../../../FRICTION_LOG.md) · [View on GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md)

| ID | Severity | Track-Relevant Verified Finding *(click ID to jump to repro)* |
| :-: | :-: | :--- |
| **[F4](FRICTION_LOG.md#f4-outdimensions--768-ignored-by-aitextembedding-and-aiimageembedding)** | High | `ai.text_embedding` / `ai.image_embedding` ignore `out_dimensions=>768` (3072d) → MRL SQL helper |
| **[F8](FRICTION_LOG.md#f8-scann-vector3072-index-build-timed-out-on-50-rows--opclassam-naming-mismatch-in-community-examples)** | Medium | ScaNN index on `vector(3072)` timed out on 1-vCPU Express + opclass mismatch → 768d builds `<1s` |
| **[F7](FRICTION_LOG.md#f7-first-vertex-ai-call-on-a-fresh-connection-has-a-200s-cold-start)** | Medium | `~20s` cold session init on first embedding call → pooled warm conn + Top-100 precompute |
| **[F18](FRICTION_LOG.md#f18-sync-pg8000-alloydb-python-connector-stalls-fastapi-async-def-loop--production-precompute-pattern-for-ai)** | Medium | Sync `pg8000` stalled FastAPI async loop → `asyncio.to_thread` + `29 ms` Top-100 read table |

<!-- FRICTION_SECTION_END -->
## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/00_cat1_ai_search_full_silent.mp4` (`03:15`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat1_AI_Search.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_01-ai-search`.
- [x] **[`FRICTION_LOG.md`](FRICTION_LOG.md)** (18 verified findings) is already bundled in this folder for **Category 5: Best Friction Log**! *(Also at [repo root](../../../FRICTION_LOG.md) & [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md).)*
