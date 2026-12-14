# AuraRec AI · Search — Standalone Submission Kit (Cat 1 · AI Search)

> **Search Outfits, Restaurants & Activities by Photo, Meaning, Exact Words & GPS — In One SQL Query**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat1_AI_Search.html`](AuraRec_Cat1_AI_Search.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **▶ Full 03:15** master modal & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat1_AI_Search.pptx`](AuraRec_Cat1_AI_Search.pptx)** | **8-slide editable PowerPoint / Google Slides deck (`1.94 MB`)** — plain-English speaker notes inside all 8 slides |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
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

## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/00_cat1_ai_search_full_silent.mp4` (`03:15`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat1_AI_Search.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_01-ai-search`.
- [ ] Also attach the repo root [`FRICTION_LOG.md`](../../../FRICTION_LOG.md) (18 verified findings) to qualify for **Category 5: Best Friction Log**!
