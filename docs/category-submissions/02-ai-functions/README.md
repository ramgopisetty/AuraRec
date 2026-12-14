# AuraRec AI · SQL Brain — Standalone Submission Kit (Cat 2 · AI Functions)

> **All 7 Built-In Gemini AI SQL Functions + Smart Batching (25× Lower Cost) + Instant Virtual Try-On**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat2_AI_Functions.html`](AuraRec_Cat2_AI_Functions.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **▶ Full 03:20** master modal & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat2_AI_Functions.pptx`](AuraRec_Cat2_AI_Functions.pptx)** | **8-slide editable PowerPoint / Google Slides deck (`2.13 MB`)** — plain-English speaker notes inside all 8 slides |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
| **[`videos/00_cat2_ai_functions_full_silent.mp4`](videos/00_cat2_ai_functions_full_silent.mp4)** | **Combined `03:20` silent master (`6.84 MB`, `-91.0 dB` AAC)** — right inside the official 3–5 min video rule, ready for your voice-over! |

## Silent Demo Videos (`1280×720 @ 24fps` · H.264 High · `-91.0 dB` Silence)

| Video | Length | Size | Slide | What It Shows |
| :--- | :---: | :---: | :---: | :--- |
| [01_aarav_ai_styled_and_tryon_silent.mp4](videos/01_aarav_ai_styled_and_tryon_silent.mp4) | `01:08` | `1.90 MB` | Slide 2 | Demo 1 — Aarav's AI-Styled Picks & Virtual Try-On (/for-you, /lookbook) |
| [02_seven_sql_ai_functions_silent.mp4](videos/02_seven_sql_ai_functions_silent.mp4) | `01:06` | `1.84 MB` | Slide 5 | Demo 2 — All 7 Live SQL AI Functions in Action (/) |
| [03_smart_batching_25x_bonus_silent.mp4](videos/03_smart_batching_25x_bonus_silent.mp4) | `01:06` | `3.10 MB` | Slide 6 | Demo 3 — Smart Batching Bonus: AIFunctionApply (25x Lower Cost & O(1) Curve) |
| **[`00_cat2_ai_functions_full_silent.mp4`](videos/00_cat2_ai_functions_full_silent.mp4)** | **`03:20`** | **`6.84 MB`** | **Full Master** | **All 3 clips stitched for one continuous voice-over (`3–5 min` target!)** |

## Core AlloyDB Express SQL Highlight

```sql
-- 1) SMART BATCHING 100-ROW PRECOMPUTE (flat single-table WHERE unlocks Custom Scan AIFunctionApply! — see F6):
SET LOCAL google_ml_integration.enable_ai_function_acceleration = on;
SELECT item_id FROM catalog_items WHERE item_id = ANY(:ids_100)
  AND ai.if('Suitable for Aarav (Warm Autumn, nut-free, 47F SF smart-casual)? ' || title || ' - ' || subtitle, model_id => 'gemini-4-neon');
-- 2) 3 AI FUNCTIONS IN ONE SQL QUERY (Catalog Enrichment, 4.80s live):
SELECT title, ai.classify(description, ARRAY['Smart Casual','Formal Classic','Minimalist','Resort']) AS style,
       ai.extract(description, ARRAY['primary_fabric','vibe_adjectives','best_time_of_day']) AS attrs, ai.summarize(description) AS tagline
FROM catalog_items WHERE item_id = ANY(:ids);
```

## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/00_cat2_ai_functions_full_silent.mp4` (`03:20`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat2_AI_Functions.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_02-ai-functions`.
- [ ] Also attach the repo root [`FRICTION_LOG.md`](../../../FRICTION_LOG.md) (18 verified findings) to qualify for **Category 5: Best Friction Log**!
