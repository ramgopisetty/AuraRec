# AuraRec AI · Zero-ETL Iceberg HTAP — Cut-Short Narrated Video Transcript

> **Video File:** [`AuraRec_Cat3_Apache_Iceberg_Narrated_Presentation.mp4`](AuraRec_Cat3_Apache_Iceberg_Narrated_Presentation.mp4) (**`01:59`** · `5.33 MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC)  
> **Presented By:** **Ramesh Gopisetty** (PSO – Strategic Cloud Engineer)  
> **Category:** CATEGORY 3 · DIRECT APACHE ICEBERG ACCESS  
> **GitHub Reference:** https://github.com/ramgopisetty/AuraRec.git  
> **Friction Log:** [`FRICTION_LOG.md`](FRICTION_LOG.md) ([GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md))  
> **Voice & Audio:** Local Apple Silicon voice-matched narration (`Qwen3-TTS-12Hz-1.7B-Base` ICL) generated from Ramesh Gopisetty's own `AI Search.mp4` voice sample. Studio-normalized to `-16 LUFS`.

| Timestamp | Section | Spoken Narration |
| :---: | :--- | :--- |
| `00:00–00:13` | **PART 1 · INTRO** | Hi everyone, this is Ramesh Gopisetty from Google Cloud PSO, Strategic Cloud Engineer. Today I'm presenting AuraRec AI for Category Three: Direct Apache Iceberg Access with zero ETL. |
| `00:13–00:48` | **PART 1 · LIVE DEMO** | See that green badge on Aarav's jacket — Trending in San Francisco? In our Lookbook, every card displays live trend surge percentages, click-through rates, and 797 local cohort events — all computed over 50,000 historical rows sitting in Cloud Storage, without copying a single byte into Postgres. Think of a public library. Traditional ETL photocopies 50,000 books onto your desk every night. Direct Iceberg lets AlloyDB read open Parquet straight off the shelf and mix it live with clicks from seconds ago. |
| `00:48–01:14` | **PART 2 · ARCHITECTURE** | Everything runs serverless in US west one, so there is zero cross-region egress. Our private Cloud Storage bucket holds open Apache Iceberg v2 Parquet files — shared easily with BigQuery and Spark. AlloyDB Express mounts those tables read-only using its per-cluster service account, and its 400-megabyte Columnar Engine joins cold lakehouse history straight with hot operational tables. |
| `01:14–01:56` | **PART 3 · LIVE HTAP PROOF** | Setup takes just one statement: CREATE TABLE USING iceberg pointing to our GCS metadata URI — mounting 50,000 user interaction rows and 1,560 regional trend rows. With the Columnar Engine and predicate pushdown flags enabled, AlloyDB skips unrelated cities automatically. Live in the app, a three-way HTAP join across GCS Iceberg, our product catalog, and real-time feedback finishes in 583 milliseconds — with Aarav's Espresso Overshirt ranked number one at 81.6 percent click-through rate. and switching to Aarav's Austin trip refreshes 890 Austin events in just one second! |
| `01:56–01:59` | **PART 4 · THANK YOU** | Thank you. |
