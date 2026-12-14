# AuraRec AI · Iceberg HTAP — Standalone Submission Kit (Cat 3 · Apache Iceberg)

> **Zero-ETL Live Joins Over 50,000 Cloud Storage Iceberg Parquet Events — Inside Operational SQL**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat3_Apache_Iceberg.html`](AuraRec_Cat3_Apache_Iceberg.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **▶ Full 03:10** master modal & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat3_Apache_Iceberg.pptx`](AuraRec_Cat3_Apache_Iceberg.pptx)** | **8-slide editable PowerPoint / Google Slides deck (`2.49 MB`)** — plain-English speaker notes inside all 8 slides |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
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

## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/00_cat3_apache_iceberg_full_silent.mp4` (`03:10`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat3_Apache_Iceberg.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_03-apache-iceberg`.
- [ ] Also attach the repo root [`FRICTION_LOG.md`](../../../FRICTION_LOG.md) (18 verified findings) to qualify for **Category 5: Best Friction Log**!
