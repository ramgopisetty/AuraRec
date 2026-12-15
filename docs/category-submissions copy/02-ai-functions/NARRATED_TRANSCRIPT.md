# AuraRec AI · In-SQL Gemini Brain — Cut-Short Narrated Video Transcript

> **Video File:** [`AuraRec_Cat2_AI_Functions_Narrated_Presentation.mp4`](AuraRec_Cat2_AI_Functions_Narrated_Presentation.mp4) (**`02:03`** · `5.77 MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC)  
> **Presented By:** **Ramesh Gopisetty** (PSO – Strategic Cloud Engineer)  
> **Category:** CATEGORY 2 · AI FUNCTIONS (+ SMART BATCHING BONUS)  
> **GitHub Reference:** https://github.com/ramgopisetty/AuraRec.git  
> **Friction Log:** [`FRICTION_LOG.md`](FRICTION_LOG.md) ([GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md))  
> **Voice & Audio:** Local Apple Silicon voice-matched narration (`Qwen3-TTS-12Hz-1.7B-Base` ICL) generated from Ramesh Gopisetty's own `AI Search.mp4` voice sample. Studio-normalized to `-16 LUFS`.

| Timestamp | Section | Spoken Narration |
| :---: | :--- | :--- |
| `00:00–00:13` | **PART 1 · INTRO** | Hi everyone, this is Ramesh Gopisetty from Google Cloud PSO, Strategic Cloud Engineer. Today I'm presenting AuraRec AI for Category Two: AlloyDB AI Functions and Smart Batching. |
| `00:13–00:53` | **PART 1 · LIVE DEMO** | Let's see the user experience first. When Aarav opens AuraRec in San Francisco, AI explains why this jacket fits his Warm Autumn tone, and one tap on On Me previews him wearing it in under four seconds, with four shopping links ready. In our Admin Lookbook, one button evaluates 100 items straight inside SQL using Smart Batching. The simple idea is like restaurant kitchen prep: instead of calling Gemini one slow row at a time from Python, we run AI directly in SQL and prep top picks ahead of time — so users browse in 29 milliseconds instead of waiting 23 seconds. |
| `00:53–01:23` | **PART 2 · ARCHITECTURE** | Our architecture is 100 percent serverless with zero LangChain glue code. Cloud Run talks directly to AlloyDB Express, which calls Vertex AI right from SQL. We pick the best, lowest-cost model for each job: Gemini 4 Neon for vision and bulk SQL, which is 25 percent cheaper than Argon, Gemini 3.5 Flash Lite for fast queries, and Gemini 3.1 Flash Lite Image for Virtual Try-On cached in Cloud Storage. |
| `01:23–01:00` | **PART 3 · 7 AI FUNCTIONS** | We use all seven native SQL AI functions right inside Postgres. Extract pulls structured colors and allergies, classify assigns style tags, and AI if checks allergy and weather rules. Rank scores options one to ten, generate writes Aarav's day plan, analyze sentiment tracks every Like and Save, and summarize creates product taglines. Best of all is Smart Batching. Turning on acceleration gives 25 times lower EXPLAIN cost at 100 rows, with flat 20.9-second timing whether scoring 6 rows or 50 rows! |
| `01:00–02:03` | **PART 4 · THANK YOU** | Thank you. |
