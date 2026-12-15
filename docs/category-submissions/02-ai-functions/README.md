# AuraRec AI · SQL Brain — Standalone Submission Kit (Cat 2 · AI Functions)

> **All 7 Built-In Gemini AI SQL Functions + Smart Batching (25× Lower Cost) + Instant Virtual Try-On**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

<!-- NARRATED_BLOCK_START -->
## 🔊 Full Recorded Presentation Video With Voice-Over (Ready to Submit!)

> **🎬 Watch / Submit:** **[`AuraRec_Cat2_AI_Functions_Narrated_Presentation.mp4`](AuraRec_Cat2_AI_Functions_Narrated_Presentation.mp4)** (`03:46` · `9.83 MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC `-16 LUFS` · `macos_say:Rishi@172`)  
> **👤 Presented By:** **Ramesh Gopisetty (PSO – Strategic Cloud Engineer)**  
> **🔗 GitHub Repository:** https://github.com/ramgopisetty/AuraRec.git  
> **📄 Full Spoken Transcript:** [`NARRATED_TRANSCRIPT.md`](NARRATED_TRANSCRIPT.md)  
> **📊 Editable Deck:** [`AuraRec_Cat2_AI_Functions.pptx`](AuraRec_Cat2_AI_Functions.pptx) (`10 slides`, `2.30 MB` — includes Pros/Cons/Future Scope & Thank-You/GitHub slides)  
> **📝 Friction Log (Cat 5 · 18 Findings):** **[`FRICTION_LOG.md`](FRICTION_LOG.md)** *(bundled standalone · key: F16 · F5 · F6 · F3 · F17 (+13 more))* · [Repo Root](../../../FRICTION_LOG.md) · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md)
| Timestamp | 5-Part Presentation Flow |
| :---: | :--- |
| `00:00–00:21` | **PART 1 · INTRO** |
| `00:21–00:56` | **PART 1 · CONCEPT** |
| `00:56–01:30` | **PART 2 · ARCHITECTURE** |
| `01:30–02:03` | **PART 3 · 7 AI FNS** |
| `02:03–02:48` | **PART 3 · LIVE PROOF** |
| `02:48–03:31` | **PART 4 · ANALYSIS** |
| `03:31–03:46` | **PART 5 · THANK YOU** |

---

<!-- NARRATED_BLOCK_END -->
## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat2_AI_Functions.html`](AuraRec_Cat2_AI_Functions.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **🔊 Narrated** & **▶ Silent 03:20** video modals & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat2_AI_Functions.pptx`](AuraRec_Cat2_AI_Functions.pptx)** | **10-slide editable PowerPoint / Google Slides deck (`2.30 MB`)** — plain-English speaker notes inside all 10 slides (incl. Pros/Cons/Future & Thank You) |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
| **[`FRICTION_LOG.md`](FRICTION_LOG.md)** | **Complete Category 5 Friction Log (18 verified findings: `1 Crit · 6 High · 7 Med · 4 Low`)** — bundled standalone w/ repro SQL, C++ logs & GCP op IDs · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md) |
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

<!-- FRICTION_SECTION_START -->
## 📝 Friction Log Highlights (Category 5 — 18 Total Verified Findings)

Full document bundled in this folder: **[`FRICTION_LOG.md`](FRICTION_LOG.md)** · [Repo Root Copy](../../../FRICTION_LOG.md) · [View on GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md)

| ID | Severity | Track-Relevant Verified Finding *(click ID to jump to repro)* |
| :-: | :-: | :--- |
| **[F16](FRICTION_LOG.md#f16-googlemlmodelinfoview-only-lists-deprecated-gemini-4-argon-420-and-omits-cheaper-ga-gemini-4-neon--gemini-4-hydrogen)** | High | `model_info_view` listed deprecated `gemini-4-argon` ($4/$20), hid GA `gemini-4-neon` ($3/$15) & `hydrogen` |
| **[F5](FRICTION_LOG.md#f5-aifunctionapply--array-batch-overloads-llmexprtvf-have-a-flat-200s-fixed-overhead-per-operator-invocation)** | High | `AIFunctionApply` `~20.0s` fixed setup overhead (6–50 rows flat `~20.9s`) → Adaptive Batching `≤25` scalar |
| **[F6](FRICTION_LOG.md#f6-wrapping-a-table-in-from-select--limit-n-silently-prevents-aifunctionapply)** | High | `FROM (SELECT ... LIMIT n)` silently disables `AIFunctionApply` → flat `WHERE item_id = ANY(ARRAY[...])` |
| **[F3](FRICTION_LOG.md#f3-retired-gemini-25--models-still-advertised-as-googleavailable-in-googlemlmodelinfoview)** | High | Retired `gemini-2.5-flash` still listed `GOOGLE_AVAILABLE` → HTTP 404 (removed all 2.5) |
| **[F17](FRICTION_LOG.md#f17-gemini-4-thinkinglevel--silent-token-exhaustion--opaque-image-error--gemini-nano-banana-3-temperature-rejection)** | Medium | Gemini 4 rejects `thinking_level=MINIMAL/NONE` & empty text on small token limit; NB3 rejects temp |

<!-- FRICTION_SECTION_END -->
## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/00_cat2_ai_functions_full_silent.mp4` (`03:20`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat2_AI_Functions.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_02-ai-functions`.
- [x] **[`FRICTION_LOG.md`](FRICTION_LOG.md)** (18 verified findings) is already bundled in this folder for **Category 5: Best Friction Log**! *(Also at [repo root](../../../FRICTION_LOG.md) & [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md).)*
