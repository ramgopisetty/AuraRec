# AuraRec AI · Iceberg HTAP — Standalone Submission Kit (Cat 3 · Apache Iceberg)

> **Zero-ETL Live Joins Over 50,000 Cloud Storage Iceberg Parquet Events — Inside Operational SQL**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

<!-- NARRATED_BLOCK_START -->
## 🔊 Full Recorded Presentation Video With Voice-Over (Ready to Submit!)

> **🎬 Watch / Submit:** **[`AuraRec_Cat3_Apache_Iceberg_Narrated_Presentation.mp4`](AuraRec_Cat3_Apache_Iceberg_Narrated_Presentation.mp4)** (`03:50` · `10.87 MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC `-16 LUFS` · `macos_say:Rishi@172`)  
> **👤 Presented By:** **Ramesh Gopisetty (PSO – Strategic Cloud Engineer)**  
> **🔗 GitHub Repository:** https://github.com/ramgopisetty/AuraRec.git  
> **📄 Full Spoken Transcript:** [`NARRATED_TRANSCRIPT.md`](NARRATED_TRANSCRIPT.md)  
> **📊 Editable Deck:** [`AuraRec_Cat3_Apache_Iceberg.pptx`](AuraRec_Cat3_Apache_Iceberg.pptx) (`10 slides`, `2.66 MB` — includes Pros/Cons/Future Scope & Thank-You/GitHub slides)  
> **📝 Friction Log (Cat 5 · 18 Findings):** **[`FRICTION_LOG.md`](FRICTION_LOG.md)** *(bundled standalone · key: F14 CRITICAL · F12 · F13 · F15 (+14 more))* · [Repo Root](../../../FRICTION_LOG.md) · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md)
| Timestamp | 5-Part Presentation Flow |
| :---: | :--- |
| `00:00–00:21` | **PART 1 · INTRO** |
| `00:21–00:55` | **PART 1 · CONCEPT** |
| `00:55–01:24` | **PART 2 · ARCHITECTURE** |
| `01:24–02:01` | **PART 3 · FEATURES & SQL** |
| `02:01–02:47` | **PART 3 · LIVE PROOF** |
| `02:47–03:34` | **PART 4 · ANALYSIS** |
| `03:34–03:50` | **PART 5 · THANK YOU** |

---

<!-- NARRATED_BLOCK_END -->
## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat3_Apache_Iceberg.html`](AuraRec_Cat3_Apache_Iceberg.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **🔊 Narrated** & **▶ Silent 03:10** video modals & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat3_Apache_Iceberg.pptx`](AuraRec_Cat3_Apache_Iceberg.pptx)** | **10-slide editable PowerPoint / Google Slides deck (`2.66 MB`)** — plain-English speaker notes inside all 10 slides (incl. Pros/Cons/Future & Thank You) |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
| **[`FRICTION_LOG.md`](FRICTION_LOG.md)** | **Complete Category 5 Friction Log (18 verified findings: `1 Crit · 6 High · 7 Med · 4 Low`)** — bundled standalone w/ repro SQL, C++ logs & GCP op IDs · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md) |
| **[`videos/00_cat3_apache_iceberg_full_silent.mp4`](videos/00_cat3_apache_iceberg_full_silent.mp4)** | **Combined `03:10` silent master (`6.07 MB`, `-91.0 dB` AAC)** — right inside the official 3–5 min video rule, ready for your voice-over! |

## Silent Demo Videos (`1280×720 @ 24fps` · H.264 High · `-91.0 dB` Silence)

| Video | Length | Size | Slide | What It Shows |
| :--- | :---: | :---: | :---: | :--- |
| [01_aarav_trending_and_lift_silent.mp4](videos/01_aarav_trending_and_lift_silent.mp4) | `01:00` | `1.77 MB` | Slide 2 | Demo 1 — How 50K Iceberg Trends Power Aarav's Live UI (/for-you, /lookbook) |
| [02_travel_cohort_switch_audit_silent.mp4](videos/02_travel_cohort_switch_audit_silent.mp4) | `01:02` | `1.59 MB` | Slide 5 | Demo 2 — Zero-ETL Cohort Refresh Across Travel Cities & Audit (/lookbook) |
| [03_live_50k_iceberg_htap_join_silent.mp4](videos/03_live_50k_iceberg_htap_join_silent.mp4) | `01:08` | `2.71 MB` | Slide 6 | Demo 3 — Live 3-Way HTAP Join (583.7 ms) & 400 MB Columnar Engine (/) |
| **[`00_cat3_apache_iceberg_full_silent.mp4`](videos/00_cat3_apache_iceberg_full_silent.mp4)** | **`03:10`** | **`6.07 MB`** | **Full Master** | **All 3 clips stitched for one continuous voice-over (`3–5 min` target!)** |

## Core AlloyDB Express SQL Highlight

```sql
-- 1) ATTACH ZERO-ETL APACHE ICEBERG v2 TABLE ON GCS (db/03_iceberg_tables.sql — zero data copied!):
CREATE TABLE iceberg_user_interactions (event_id BIGINT NOT NULL, item_id TEXT NOT NULL, domain TEXT NOT NULL, city TEXT NOT NULL,
  season TEXT NOT NULL, age_band TEXT NOT NULL, event_type TEXT NOT NULL, spend_usd DOUBLE PRECISION NOT NULL, event_ts TIMESTAMPTZ NOT NULL)
USING iceberg WITH (uri = 'gs://pso-query-benchmark-aurarec-usw1/iceberg/user_interaction_history');
-- 2) LIVE 3-WAY HTAP JOIN (583.7 ms! GCS Iceberg 50K + Operational catalog_items + Real-Time user_feedback):
SELECT c.title, COUNT(i.event_id) AS iceberg_events,
       ROUND(100.0 * COUNT(*) FILTER (WHERE i.event_type <> 'impression') / COUNT(*), 1) AS ctr_pct,
       ROUND(SUM(i.spend_usd)::numeric, 0) AS hist_rev, COUNT(DISTINCT f.feedback_id) AS live_oltp_fb
FROM iceberg_user_interactions i JOIN catalog_items c USING(item_id) LEFT JOIN user_feedback f USING(item_id)
WHERE i.city = 'Austin, TX' AND i.season = 'winter' GROUP BY c.title ORDER BY ctr_pct DESC LIMIT 10;
```

<!-- FRICTION_SECTION_START -->
## 📝 Friction Log Highlights (Category 5 — 18 Total Verified Findings)

Full document bundled in this folder: **[`FRICTION_LOG.md`](FRICTION_LOG.md)** · [Repo Root Copy](../../../FRICTION_LOG.md) · [View on GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md)

| ID | Severity | Track-Relevant Verified Finding *(click ID to jump to repro)* |
| :-: | :-: | :--- |
| **[F14](FRICTION_LOG.md#f14-googlecolumnarengineaddiceberg-forceforeground--true-hangs-1-vcpu-alloydb-express--stalls-instances-restart)** | **Critical** | `google_columnar_engine_add(iceberg, force_foreground=>true)` wedges 1-vCPU Express & stalls restart → skip it! |
| **[F12](FRICTION_LOG.md#f12-direct-iceberg-access-authenticates-with-a-per-cluster-service-account-not-the-project-level-alloydb-service-agent)** | High | Direct Iceberg authenticates as per-cluster SA (`c-...@`), NOT project agent `service-<NUM>@` → 403 |
| **[F13](FRICTION_LOG.md#f13-create-table--using-iceberg-defers-strict-not-null-validation-until-first-select)** | Medium | `CREATE TABLE USING iceberg` defers `NOT NULL` schema validation until first `SELECT` |
| **[F15](FRICTION_LOG.md#f15-warm-pool-6s-express-provisioning-reports-ready-before-databaseflags-are-applied-then-restarts-55s-later)** | Medium | Warm-pool `6s` Express returns `READY` w/ default flags, then silently restarts `~55s` later |

<!-- FRICTION_SECTION_END -->
## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/00_cat3_apache_iceberg_full_silent.mp4` (`03:10`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat3_Apache_Iceberg.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_03-apache-iceberg`.
- [x] **[`FRICTION_LOG.md`](FRICTION_LOG.md)** (18 verified findings) is already bundled in this folder for **Category 5: Best Friction Log**! *(Also at [repo root](../../../FRICTION_LOG.md) & [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md).)*
