# AuraRec AI · SQL Brain — Plain-English Speaker Notes & Voice-Over Script

> **Hackathon Track:** **Cat 2 · AI Functions** *(+ Category 5: Best Friction Log)*  
> **Example Persona:** **Aarav Sharma** (Cloud Architect · San Francisco, CA `47°F` · Warm Autumn · `nut-free` · Austin `66°F` Summit & Chicago `27°F` Client trips)  
> **Full Silent Demo Master:** `videos/00_cat2_ai_functions_full_silent.mp4` (**`03:20`** · `6.84 MB` · `-91.0 dB` pure silence — right inside the official **3–5 minute** video window!)  
> **Tip:** Open `AuraRec_Cat2_AI_Functions.html` and press **`N`** at any time for the built-in live teleprompter.

---

## 1. Quick Plain-English Glossary & Pronunciation Guide

| Term | How to Say It | Plain-English Meaning |
| :--- | :--- | :--- |
| `google_ml_integration` | AlloyDB AI SQL extension | Adds `ai.if()`, `ai.rank()`, `ai.extract()`, `ai.classify()`, `ai.generate()`, `ai.summarize()`, `ai.analyze_sentiment()` straight into SQL. |
| Smart Batching (`AIFunctionApply`) | "A-I Function Apply" | Like an express bus: sends 100 rows to Gemini in one parallel batch instead of 100 separate calls. |
| Adaptive Batching | AuraRec design pattern | Uses fast direct SQL (797 ms) for ≤25 rows, and Smart Batching for >25 bulk rows (crossover ~33 rows). |
| O(1) Scaling | "Big-O of one" (flat time) | 6, 12, 36, and 50 rows ALL took ~20.9 seconds — practically zero extra time per added row! |
| `gemini-4-neon` | GA Gemini 4 tier ($3/$15) | 25% cheaper than deprecated `gemini-4-argon` ($4/$20); works directly in SQL with no `create_model()`. |
| `gemini-3.1-flash-lite-image` | Fast Virtual Try-On model | Generates realistic Try-On renders in 3.71s raw — 3.1× faster than removed Gemini 2.5 (11.4s). |

---

## 2. Pacing Guide

- **Fast 3–4 Min Recorded Video (Recommended for Drive Submission):** Drop `videos/00_cat2_ai_functions_full_silent.mp4` (`03:20`) into QuickTime / iMovie / Loom and read **Section 4** word-for-word from top to bottom! Every scene has a visible bottom progress bar so you know exactly when the next screen appears.
- **5–6 Min Live Demo Slam Pitch:** Walk through Slides 1–8 in `AuraRec_Cat2_AI_Functions.html` (press **`N`** for notes) — spend ~30s on each concept/SQL slide and play the 3 short clips (or switch live via Section 5).

---

## 3. Slide-by-Slide Speaking Script (Slides 1–8)

*(Also embedded inside the Presenter Notes of every slide in `AuraRec_Cat2_AI_Functions.pptx` and the Press-`N` drawer in `AuraRec_Cat2_AI_Functions.html`.)*

### Slide 1 — Title: AuraRec AI · SQL Brain
> Hello! I'm submitting AuraRec's SQL AI Brain for Category 2: AI Functions — including the Smart Batching bonus! Most apps pull data out of PostgreSQL, loop through slow Python LLM calls, and try to write results back. We did the exact opposite: we run ALL SEVEN native Gemini AI functions directly inside AlloyDB Express PostgreSQL 18.4 SQL, accelerate 100-row batches with Smart Batching (25× lower planner cost!), and upgraded cleanly to GA Gemini 4 Neon (25% cheaper than deprecated Argon, zero legacy 2.5!). Let's start by seeing what it feels like for Aarav.

### Slide 2 — Meet Aarav: Plain-English AI Styling + 1-Tap Virtual Try-On *(Plays Clip 1 · 01:08)*
> [PLAY VIDEO 1 — 01:08] Meet Aarav in San Francisco (47°F). On '/for-you', AI wrote a clean one-sentence stylist note tailored to his Warm Autumn palette. He taps 'On Me' — and Gemini 3.1 Flash-Lite Image renders Aarav wearing the Cognac Suede jacket right on a San Francisco street! On '/lookbook', notice the 'Smart-Batch AI (100)' button — one click validates 100 catalog rows with ai.if() in SQL. Open the Try-On modal: 3.1-flash-lite-image generates fresh looks in 3.71 seconds (3.1× faster than old 2.5!), with a 3-model live picker right inside the dialog. All 4 of Aarav's looks stay cached in AlloyDB + Cloud Storage for 255 ms warm reloads.

### Slide 3 — Move AI Into SQL — Batch 100 Items Offline, Serve in 29 ms Online
> Here are the two big design ideas that make in-SQL AI genuinely practical for real apps. First, Smart Batching — think of the 'Express Bus' analogy. Checking 100 items row-by-row sends 100 tiny taxis to the AI endpoint (~12.5 million planner cost). Turning on one AlloyDB flag puts all 100 items on ONE express bus: Custom Scan (AIFunctionApply) — dropping planner cost 25× and running 6, 12, 36, or 50 rows in a flat ~21 seconds! Second, we combine that with the 'Restaurant Kitchen Prep' pattern (above) and Adaptive Batching: direct scalar SQL (797 ms) for ≤25 interactive rows, Smart Batching for bulk 100-row Top-100 prep offline, so Aarav's clicks take just 29 ms!

### Slide 4 — Exact SQL AI Function Map — What Each Does & WHERE It Appears
> Here is every single one of our 7 SQL AI functions and exactly WHERE it powers the UI: (1) ai.extract() pulls structured JSON (colors, fabrics, allergens) from messy user notes; (2) ai.classify() tags Smart Casual / Spicy-Bold; (3) ai.if() is our allergy & weather safety gate (and runs in 100-row Smart Batching!); (4) ai.rank() scores picks 1–10; (5) ai.generate() writes the full personalized Day Plan; (6) ai.analyze_sentiment() tags every Like/Save/Skip right inside the OLTP feedback write; and (7) ai.summarize() writes editorial taglines! Look at the bottom SQL — zero LangChain, zero JSON parsing boilerplate, pure PostgreSQL 18.

### Slide 5 — Watch All 7 Native ai.* SQL Functions Run Live — Zero AI Glue *(Plays Clip 2 · 01:06)*
> [PLAY VIDEO 2 — 01:06] Let's watch all 7 SQL AI functions execute live on Google Cloud. First, we upload a photo and a messy note: 'love spicy Thai, strictly avoid peanuts!'. Right away you see ai.extract() JSON pills, ai.classify() Style & Cuisine tags, and ai.generate() writing a cohesive personalized Day Plan. Scroll down to outfits: ai.if() passes matching items in green and FLAGS an unsuitable outfit in red, ai.rank() scores 7.5/10, and clicking Like fires ai.analyze_sentiment() = 'positive' live! Scroll to food: strict allergen gating + ai.rank() 9.5/10. Finally, open AI Enrichment: ai.classify() + ai.extract() JSON + ai.summarize() tagline — three Gemini functions in ONE single SQL SELECT!

### Slide 6 — Side-by-Side Smart Batching Lab: Flat O(1) Scaling & 25× Lower Cost *(Plays Clip 3 · 01:06)*
> [PLAY VIDEO 3 — 01:06] Now for the Smart Batching bonus! On our Smart Batching Lab, we evaluate 50 catalog rows with enable_ai_function_acceleration ON versus OFF — exact same SQL! Look at the side-by-side EXPLAIN: ON uses Custom Scan (AIFunctionApply) at cost 500,029; OFF uses row-by-row Index Scan at 6,250,111 — 12.5× lower at 50 rows, and 25× lower at 100 rows! Combined with Kitchen Prep, offline batching gives Aarav 29 ms storefront reads, and every batch job + EXPLAIN plan is audited inside AlloyDB (20 ms query). Look at our measured scaling curve: 6, 12, 36, and 50 rows are completely flat at ~20.9 seconds, crossing over scalar around 33 rows!

### Slide 7 — O(1) Scaling Curve, Global Pricing Matrix & 5 High-Value Findings
> Here's the full empirical matrix we verified live on Dec 14, 2026 — including every Gemini 4 tier (`neon` at $3/$15 is 25% cheaper than deprecated `argon` at $4/$20, and `hydrogen` is $1.50/$7.50!). Notice our 5 biggest AI-function Friction Log discoveries on the right: F16 (model_info_view only listed deprecated Argon, hiding cheaper GA Neon — yet Neon worked directly in SQL with zero create_model()!), F5 (~20s fixed batch startup overhead -> Adaptive Batching), F6 (subquery LIMIT silently kills AIFunctionApply!), F3 (retired 2.5-flash still listed -> 404), and F17 (Gemini 4 thinking_level=LOW + 1536 token floor). That's real engineering telemetry for the AlloyDB AI team.

### Slide 8 — Write SQL, Not AI Glue — 25× Lower Planner Cost, 25% Lower Token Spend
> Bottom line: AlloyDB Express turns every SQL engineer into an AI engineer — no glue pipelines, full governance, 25× lower batch planner cost, 25% cheaper Gemini 4 Neon tokens, and $0 idle auto-pause. Inside this folder you have the 3-minute-20-second silent video, 3 short focused clips, this deck, plain-English voice-over script, and our Friction Log. Thank you — happy to toggle Smart Batching live!

---

## 4. Exact Second-by-Second Voice-Over Script (Synced to Silent Videos!)

Use the **Clip Time** column when narrating clips individually, or the **Master Time** column when recording one continuous `03:20` take over `videos/00_cat2_ai_functions_full_silent.mp4`:

### Clip 1: `01_aarav_ai_styled_and_tryon_silent.mp4` (01:08 · 1.90 MB — Master `00:00–01:08`)
*Demo 1 — Aarav's AI-Styled Picks & Virtual Try-On (/for-you, /lookbook)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `00:00–00:04` | **INTRO** (Bumper) | Welcome to AuraRec's SQL AI Brain — showing all 7 AlloyDB AI functions, the Smart Batching bonus, and Virtual Try-On! |
| `00:04–00:12` | `00:04–00:12` | **STEP 1 / 6** (/for-you) | First, the shopper experience: Aarav opens '/for-you' on a cool 47-degree morning in San Francisco. Notice the natural plain-English styling explanation tailored to his Warm Autumn colors. |
| `00:12–00:24` | `00:12–00:24` | **STEP 2 / 6** (/for-you) | He taps 'On Me' — right inside the card, Gemini 3.1 Flash-Lite Image renders Aarav wearing the exact Cognac Suede jacket on a cobblestone San Francisco street! |
| `00:24–00:33` | `00:24–00:33` | **STEP 3 / 6** (/lookbook) | In our Admin Lookbook, look at the purple button on the right: 'Smart-Batch AI (100)'. One click runs a 100-row ai.if() validation directly inside AlloyDB Express! |
| `00:33–00:46` | `00:33–00:46` | **STEP 4 / 6** (/lookbook) | Open the Before/After Try-On modal: fresh renders run in 3.71 seconds (3.1× faster than old Gemini 2.5), and you can switch across 3 image models right from the dropdown. |
| `00:46–00:57` | `00:46–00:57` | **STEP 5 / 6** (/lookbook) | Aarav's 4-Look Gallery caches every Try-On render in AlloyDB + Cloud Storage so repeat opens load in 255 ms warm! |
| `00:57–01:08` | `00:57–01:08` | **STEP 6 / 6** (/lookbook) | One tap switches to the Olive Waxed Field Jacket (92% match) — with zero legacy Gemini 2.5 anywhere in our stack. |
### Clip 2: `02_seven_sql_ai_functions_silent.mp4` (01:06 · 1.84 MB — Master `01:08–02:14`)
*Demo 2 — All 7 Live SQL AI Functions in Action (/)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `01:08–01:12` | **INTRO** (Bumper) | Now let's watch ALL SEVEN built-in Gemini AI functions execute natively inside PostgreSQL 18 SQL. |
| `00:04–00:12` | `01:12–01:20` | **STEP 1 / 5** (/) | We upload a flatlay photo and type a messy natural-language note: 'love spicy Thai, strictly avoid peanuts!' |
| `00:12–00:26` | `01:20–01:34` | **STEP 2 / 5** (/) | Watch the top of the result: (1) ai.extract() pulls clean structured JSON (jewel-tone, breathable, avoid peanuts), (2) ai.classify() tags Smart Casual and Spicy/Bold, and (3) ai.generate() writes a complete personalized Day Plan — all in SQL! |
| `00:26–00:38` | `01:34–01:46` | **STEP 3 / 5** (/) | On the dress cards: (4) ai.if() marks suitable outfits with a green check and flags an unsuitable one in red! (5) ai.rank() scores 7.5/10! And look at the bottom-right toast: clicking Like triggered (6) ai.analyze_sentiment() = 'positive'! |
| `00:38–00:50` | `01:46–01:58` | **STEP 4 / 5** (/) | On food cards, ai.if() acts as a strict allergen safety gate while ai.rank() elevates exact matches to 9.5/10. |
| `00:50–01:06` | `01:58–02:14` | **STEP 5 / 5** (/ · AI Enrich) | Now switch to Catalog Enrichment for function #7: ai.summarize() writes crisp marketing taglines right beside ai.classify() and ai.extract() JSON — three Gemini calls inside ONE single SQL query! |
### Clip 3: `03_smart_batching_25x_bonus_silent.mp4` (01:06 · 3.10 MB — Master `02:14–03:20`)
*Demo 3 — Smart Batching Bonus: AIFunctionApply (25x Lower Cost & O(1) Curve)*

| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |
| :---: | :---: | :--- | :--- |
| `00:00–00:04` | `02:14–02:18` | **INTRO** (Bumper) | Finally, our Smart Batching bonus proof — turning 100 slow row-by-row AI calls into one parallel express bus. |
| `00:04–00:20` | `02:18–02:34` | **STEP 1 / 5** (/ · Smart Batch) | In our live Smart Batching Lab, we check 50 catalog rows with one flag toggled: enable_ai_function_acceleration ON versus OFF — zero SQL changes! Notice 19 matching items returned in one shot. |
| `00:20–00:32` | `02:34–02:46` | **STEP 2 / 5** (/ · EXPLAIN) | Zoom in on the PostgreSQL EXPLAIN plan: ON plans Custom Scan (AIFunctionApply) at cost 500,029. OFF plans row-by-row Index Scan at 6,250,111 — 12.5× lower at 50 rows, and 25× lower at 100 rows! |
| `00:32–00:42` | `02:46–02:56` | **STEP 3 / 5** (Design Pattern) | Combined with our Restaurant Kitchen Prep pattern, we run Smart Batching offline so Aarav's storefront opens in 29 to 38.7 ms — roughly 600× faster than live request-time AI. |
| `00:42–00:53` | `02:56–03:07` | **STEP 4 / 5** (/lookbook · Audit) | Every batch run, its exact SQL EXPLAIN, and every Try-On model is recorded in AlloyDB's Audit Dashboard, readable in 20 milliseconds. |
| `00:53–01:06` | `03:07–03:20` | **STEP 5 / 5** (O(1) Curve) | And here's our favorite benchmark: 6, 12, 36, and 50 rows all run in a flat ~20.9 seconds! Because setup is ~20s, our Adaptive Batching uses fast scalar SQL (797 ms) below 25 rows and Smart Batching above — cutting 100-row planner cost 25×. Thank you! |

---

## 5. Optional Live Online Demo Runbook (Zero 403s)

Start the authenticated local proxy in one terminal:
```bash
.venv/bin/python scripts/local_proxy.py
# Live URLs: http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs
```

Then click through:
1. Open `http://127.0.0.1:8080/for-you` → click **✨ On Me** on Aarav's Cognac Suede card.
2. Open `http://127.0.0.1:8080/lookbook` → click **Aarav** → open a Try-On modal (point at `gemini-3.1-flash-lite-image` & 3-model picker) → point at **`⚡ Smart-Batch AI (100)`** button.
3. Open `http://127.0.0.1:8080/` → click **Smart Batching & AI Enrichment** tab → click **Run Smart Batching Bench** → compare **ON (`AIFunctionApply`, 500K)** vs **OFF (6.25M)** EXPLAIN plans!
4. Scroll down → click **Enrich Catalog (Dry Run)** → show `ai.classify()` + `ai.extract()` JSON + `ai.summarize()` in 1 SQL query.
5. Click **Recommend Studio** → click Like on any card → point at the live `ai.analyze_sentiment() = "positive"` toast!

*(Note: Live Cloud Run `rev 00006-jb4` also includes all 4 profiles — click **Aarav Sharma** at the top if not already selected, or redeploy local `app/static/` for Aarav as the default.)*

---

## 6. Anticipated Judge Q&A

**Q1. Why didn't 6 rows run faster with Smart Batching ON?**  
Our benchmark (F5) revealed a ~20.0s fixed channel-setup cost per `AIFunctionApply` op — 6 rows = 20.9s, 50 rows = 20.97s (<1s actual parallel inference!). So scalar wins below ~33 rows and Smart Batching dominates above (1.51× faster warm at 50 rows, ~3× est. at 100).

**Q2. How did you ensure PostgreSQL actually picks `AIFunctionApply`?**  
Crucial catch (F6): wrapping rows in `FROM (SELECT ... LIMIT n)` silently disables Smart Batching! Using a flat single-table `WHERE item_id = ANY(ARRAY[...])` guarantees `Custom Scan (AIFunctionApply)` every time.

**Q3. Did you have to run `google_ml.create_model()` for `gemini-4-neon`?**  
No! Even though `model_info_view` only listed deprecated `gemini-4-argon` ($4/$20) — which we reported as F16 — passing `model_id => 'gemini-4-neon'` directly in SQL worked out of the box and saves 25% ($3/$15)!

**Q4. Why keep `gemini-3.5-flash-lite` for interactive scalar SQL instead of `gemini-4-neon` everywhere?**  
Speed! `gemini-3.5-flash-lite` runs scalar `ai.if()` in `797 ms` vs `3.52 s` for `gemini-4-neon` (4.4× faster for interactive clicks), while `gemini-4-neon` handles high-quality vision color analysis and bulk offline SQL.

**Q5. Did you completely remove Gemini 2.5?**  
Yes — zero `gemini-2.5` anywhere in code, `.env`, or DB. Old `gemini-2.5-flash` actually returned 404 (F3), and switching Try-On to `3.1-flash-lite-image` dropped latency from `11.4s` to `3.71s` (3.1× faster!).

**Q6. Do you also support `ai.forecast()`?**  
We used all 7 semantic/generative AI functions (`extract`, `classify`, `if`, `rank`, `generate`, `analyze_sentiment`, `summarize`) because they fit lifestyle styling & allergen safety; `ai.forecast()` is a natural next step over our 50K Iceberg time-series!
