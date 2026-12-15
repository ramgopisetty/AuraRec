# AuraRec AI · Multimodal Hybrid Search — Cut-Short Narrated Video Transcript

> **Video File:** [`AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4`](AuraRec_Cat1_AI_Search_Narrated_Presentation.mp4) (**`02:14`** · `5.59 MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC)  
> **Presented By:** **Ramesh Gopisetty** (PSO – Strategic Cloud Engineer)  
> **Category:** CATEGORY 1 · AI SEARCH  
> **GitHub Reference:** https://github.com/ramgopisetty/AuraRec.git  
> **Friction Log:** [`FRICTION_LOG.md`](FRICTION_LOG.md) ([GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md))  
> **Voice & Audio:** Verbatim opening from `AI Search.mp4` + local Apple Silicon voice-matched narration (`Qwen3-TTS-12Hz-1.7B-Base` ICL) from Ramesh Gopisetty's own reference sample; embeds real cropped live `/for-you` demo footage. A pure verbatim live-demo cut is also included as [`AuraRec_Cat1_AI_Search_Ramesh_LiveDemo_Cut.mp4`](AuraRec_Cat1_AI_Search_Ramesh_LiveDemo_Cut.mp4). Studio-normalized to `-16 LUFS`.

| Timestamp | Section | Spoken Narration |
| :---: | :--- | :--- |
| `00:00–00:11` | **PART 1 · INTRO** | Hi everyone, this is Ramesh Gopisetty. I'm from Google Cloud PSO, Strategic Cloud Engineer. Today I'm going to present you on AuraRec AI Search. |
| `00:11–00:51` | **PART 1 · LIVE DEMO** | AuraRec helps users pick the right outfits, restaurants, and local places using their profile and trips. Let's jump right into the live app. Meet Aarav, currently in cool 47-degree San Francisco, with a Warm Autumn palette and a nut-free diet. Now suppose Aarav switches to his upcoming Austin trip at 66 degrees. Instantly, his recommendations update to an Espresso Overshirt matched at 88 percent for Austin weather. He taps On Me to preview the outfit on himself, saves it with one click, and checks Today's Plan for nearby food and activities, all loading from AlloyDB in 29 milliseconds. |
| `00:51–01:29` | **PART 2 · ARCHITECTURE** | The concept is simple. Single-method search misses things: keywords miss style vibes, and vectors miss strict allergy words like nut-free. Our serverless stack on Cloud Run and AlloyDB Express solves this in one database. A single table, catalog_items, holds all four indexes: ScaNN vectors for meaning, Gemini Embedding 2 for photo matching, native BM25 for exact words, and PostGIS for real GPS distance. Zero separate vector or search engines, and it auto-pauses to zero dollars when idle. |
| `01:29–02:11` | **PART 3 · LIVE SQL PROOF** | Everything runs in one SQL query. We generate 768-dimension text and image embeddings directly inside SQL, combine ScaNN cosine similarity, native BM25 keyword search, and PostGIS distance, and blend them fairly using Reciprocal Rank Fusion. We also run this in two smart modes: pre-calculated top-100 picks give instant 29-millisecond browsing, while live queries like uploading a photo or searching spicy gluten-free peanut-free Thai curry run in real time in just 268 milliseconds — with exact distance in kilometers and optional AI rank on top. |
| `02:11–02:14` | **PART 4 · THANK YOU** | Thank you. |
