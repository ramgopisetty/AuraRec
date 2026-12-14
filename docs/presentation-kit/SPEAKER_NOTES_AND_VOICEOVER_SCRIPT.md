# AuraRec AI — Meeting Notes & Voice-Over Speaking Script (Plain-English Edition)

> **Written for easy, natural speaking — anyone (technical OR non-technical) can follow every word!**  
> **Slides:** [AuraRec_Hackathon_Presentation.html](AuraRec_Hackathon_Presentation.html) *(press **`N`** on any slide to view notes inside the deck!)* · [AuraRec_Hackathon_Presentation.pptx](AuraRec_Hackathon_Presentation.pptx)  
> **Silent Videos (no AI voice):** [videos/](videos/) (`5` short clips + `1` combined `04:08` master)  
> **Tip on Pacing:** Read at a relaxed, friendly pace (~135–145 words per minute). Pause 1 second whenever you see **`[PAUSE]`**. Smile — it comes through clearly in voice-overs!

---

## 1. Quick Plain-English Glossary & Pronunciation Guide

Keep this handy if someone in the room isn't a database engineer:

| Term | How to Say It | 1-Sentence Plain-English Explanation | Everyday Analogy |
| :--- | :--- | :--- | :--- |
| **PostgreSQL** | *"post-gress"* | A trusted, open-source database used by companies worldwide to store app data. | A super-organized digital spreadsheet vault. |
| **AlloyDB Express** | *"alloy-D-B express"* | Google Cloud's serverless PostgreSQL database — spins up in 6 seconds and pauses to \$0 when idle. | A smart light switch that turns itself off when nobody is in the room. |
| **ScaNN** | *"scan"* | Google's AI search index that matches by **meaning and vibe**, not just exact words. | A boutique stylist who understands *"breezy rooftop dinner"* without exact keywords. |
| **Embeddings** | *"em-bed-dings"* | Turning text or a photo into a list of numbers (`768` numbers) so the database can measure similarity. | GPS coordinates on a giant "style & taste map." |
| **BM25** | *"B-M twenty-five"* | Classic exact-word search so critical words like `linen` or `peanut-free` are never missed. | The alphabetical index at the back of a cookbook. |
| **RRF** | *"R-R-F"* | Combining multiple search rankings into one fair final order. | Averaging three Olympic judges' rankings. |
| **PostGIS** | *"post-jiss"* | A geography add-on that calculates exact real-world map distances in kilometers. | A built-in Google Maps tape measure inside the database. |
| **Smart Batching** | — | Grouping 100 AI checks into one single batch call (`AIFunctionApply`). | Putting 100 passengers on **1 bus** instead of calling **100 taxis**. |
| **Apache Iceberg** | *"uh-patch-ee ice-berg"* | An open table format for huge historical files kept in cheap Cloud Storage. | A giant library shelf holding 50,000 past customer records. |
| **Parquet** | *"par-kay"* | Compressed, column-oriented file format stored inside Iceberg. | Vacuum-packed folders grouped by column. |
| **ETL** | *"E-T-L"* | Old-school nightly copy jobs that move data from storage into a database. | Photocopying a 50,000-page book before reading it. *(We skip this!)* |
| **HTAP** | *"H-tap"* | Joining live day-to-day clicks with big historical data in one single query. | Mixing what you liked 2 seconds ago with 5 years of store history instantly. |

---

## 2. Two Ready-to-Use Timing Plans

### Option A — 5-Minute Hackathon Video / Demo Slam (Voice-Over Target: `~4:45`)
- **0:00–0:20** · Slide 1 (Quick Hook)
- **0:20–1:05** · Slide 2 → **Play Video 1** (`01_user_persona_demo_silent.mp4`, `0:48` — user magic!)
- **1:05–1:45** · Slides 3–4 (5→1 problem + Restaurant Kitchen Prep analogy)
- **1:45–2:15** · Slides 5–6 (4 simple architecture blocks + AlloyDB vs Iceberg)
- **2:15–3:05** · Slides 7–10 (Visual Pin Map + quick highlight of Search, 7 AI fns/Smart Batching, Iceberg)
- **3:05–4:20** · Slides 11–13 (Quick walkthrough of Admin `/lookbook` Try-On + Miami `36 ms` + Smart Batching & Iceberg proof)
- **4:20–4:45** · Slides 14–15 (Big numbers + 18-finding Friction Log + Thank You!)

*(OR record ONE single voice-over over `videos/00_full_combined_silent_for_voiceover.mp4` (`04:08`) — complete script in Section 5 below!)*

### Option B — 10-Minute Live Team / Judge Meeting + Q&A
- **Min 0–1:** Slide 1 (Welcome & agenda) + Slide 2 (Live demo or Video 1 on `/for-you`)
- **Min 1–3:** Slides 3–4 (Concept & Kitchen Prep insight) + Slides 5–6 (Architecture & Storage)
- **Min 3–5.5:** Slides 7–10 (Full AlloyDB feature map — all 4 slides, plain-English analogies!)
- **Min 5.5–8.5:** Slides 11–13 (Full Admin demo on `/lookbook` + Live Online Studio `/` + `/docs`)
- **Min 8.5–10:** Slides 14–15 (Live Benchmarks, Friction Log & Business Value) → **Open Q&A!**

---

## 3. Pre-Meeting & Voice-Over Recording Checklist

### Before a Live Demo (2 minutes before!)
1. Start the auto-refreshing authenticated local tunnel (eliminates all 403 login errors):
   ```bash
   cd /Users/ramgopisetty/Documents/2027/AlloyDB-Hackathon
   .venv/bin/python scripts/local_proxy.py
   ```
2. Pre-open these **4 browser tabs** (hitting `/for-you` once also wakes AlloyDB Express if it auto-paused!):
   - Tab 1: `http://127.0.0.1:8080/for-you` *(Act 1 — User Persona Demo)*
   - Tab 2: `http://127.0.0.1:8080/lookbook` *(Act 5A/B — Admin Top-100, Try-On, Travel & Audit)*
   - Tab 3: `http://127.0.0.1:8080/` *(Act 5C/D — Live Real-Time Developer Studio)*
   - Tab 4: `http://127.0.0.1:8080/docs` *(24 OpenAPI Swagger endpoints)*
3. Open [AuraRec_Hackathon_Presentation.html](AuraRec_Hackathon_Presentation.html) in Chrome — click **⛶ Fullscreen** (or press **`N`** for the teleprompter bar on a second screen).
4. **Zero-Stress Wi-Fi Backup:** If live Wi-Fi ever slows down, simply press **Play** on the embedded silent video right inside Slides 2, 11, 12, or 13 and speak right over it!

### Recording Your Voice-Over on Mac (Easiest Ways)
- **QuickTime Player (built-in, free):** `File → New Screen Recording` → click `Options` → pick your microphone → open the silent video (or HTML deck) in fullscreen → hit Record and read naturally!
- **iMovie / CapCut (for clean audio retake):** Drag `videos/00_full_combined_silent_for_voiceover.mp4` (or each short clip) onto the timeline → click the **Microphone (Voiceover)** icon → record clip-by-clip so you can redo any single section easily!
- **Google Meet / Loom:** Present the HTML deck tab → hit Record → talk through slides + play each silent video right inside the slide!
- **Google Slides:** Upload `AuraRec_Hackathon_Presentation.pptx` to Google Drive → open with Google Slides (all 15 slides + speaker notes import automatically!) → optionally use `Insert → Video` on Slides 2, 11, 12, and 13 to drop in the short MP4s from `videos/`.

---

## 4. Slide-by-Slide Meeting Script (Slides 1–15)

### Slide 1 — Title & 5-Part Agenda *(~25 sec)*
> **Say:**  
> "Hi everyone! Today I'm excited to show you **AuraRec AI** — your personal AI stylist, food guide, and travel planner, all built on **Google Cloud's AlloyDB Express**.  
> `[PAUSE]`  
> Most tech demos start with heavy architecture diagrams — I'm going to flip that around. First, I'll show you a **quick demo from an everyday shopper's point of view**, with zero technical jargon. Then I'll share **the design concept**, walk through **our architecture in 4 simple pieces**, show you a clear map of **every AlloyDB feature and exactly where it works on screen**, and finish with our **full Admin demo and the live online system**."
>
> *Transition → "So let's meet our shopper, Aarav!"*

---

### Slide 2 — ACT 1: Everyday User Persona Demo (`/for-you`) *(~50 sec)*
> **Action:** Click **Play** on `Video 1` (`01_user_persona_demo_silent.mp4`, `00:48`) **OR** switch to live Tab 1 (`/for-you`).  
> *(Use the exact second-by-second voice-over script in Section 5.1 below!)*
>
> **Short Summary Version (if summarizing without playing full clip):**  
> "Meet Aarav. He's a Cloud Architect in San Francisco, and it's a cool 47-degree morning. He opens our **For You** page — warm, calm, zero database talk. He sees one outfit at a time — a Cognac Suede Chelsea Jacket (\$310) with a simple *'89% for you'* tag, a *'Trending in San Francisco'* badge, and one sentence on why camel and rust flatter his Warm Autumn palette. He taps **'On Me'** — `[POINT TO AARAV]` — and right inside the card, he sees *himself* wearing that exact jacket on a San Francisco street! He can also open **Today's Plan** for a full evening — what to wear, Saffron Cypress restaurant 1.7 km away, and Lands End Golden Gate photography — check his Saved Bag with a running budget of \$310, or tap **'Going somewhere?'** to update everything for an upcoming trip."
>
> *Transition → "That felt effortless and instant — now let's peek behind the curtain at how we designed it."*

---

### Slide 3 — ACT 2: The Problem & Design Concept *(~40 sec)*
> **Say:**  
> "Think about planning a nice dinner or a weekend trip today. You check a weather app, scroll a fashion site, guess if the outfit actually looks good on you, open a maps app for restaurants, check allergy reviews — five different places!  
> `[POINT TO LEFT DIAGRAM]`  
> And for engineering teams, building ONE app that handles photos, smart search, exact GPS maps, customer history, and AI usually means buying and gluing together **five separate backend systems** — constantly copying data between them.  
> Our concept was simple: **replace all five with ONE serverless database — AlloyDB Express** — and build **three experiences** on top of the exact same backend:  
> `[POINT TO RIGHT CARDS]`  
> 1. **For You** for everyday shoppers (what you just saw),  
> 2. **Lookbook** for power users and admins (full Top 100, Virtual Try-On, shopping links, travel & audit log), and  
> 3. **Dev Studio** for engineers to watch live SQL in real time.  
> And privacy comes first: we never score looks or store creepy biometrics — optional skin tone simply maps to classic fashion color seasons (like *Warm Autumn*), and height and weight just give helpful fit guidance."
>
> *Transition → "While building this, we discovered one huge design lesson that made the app 600 times faster..."*

---

### Slide 4 — ACT 2: The "Restaurant Kitchen" Design Insight *(~40 sec)*
> **Say:**  
> "I like to explain our biggest design win using a **restaurant kitchen**.  
> `[POINT TO TOP RED ROW]`  
> When we first built AuraRec, it ran all the AI checks **live from scratch on every single click** — just like a chef waiting until you sit down to start chopping every onion and boiling every sauce. It took **23 seconds**! Great for a developer demo lab, but no real shopper waits 23 seconds just to see a dress.  
> `[POINT TO MIDDLE GREEN ROW]`  
> So we redesigned it the way a great restaurant works: **prep ahead of time!**  
> AlloyDB already has Aarav's saved profile and preferences. So in the background, it runs our heavy AI across **100 items in ONE smart batch** and saves Aarav's ready-to-serve **Top 100 list** right inside a table.  
> Now when Aarav opens the app, his Top 100 loads in **29 to 38.7 milliseconds** — that's **about 600 times faster**, literally faster than blinking your eye!  
> `[POINT TO BOTTOM 3 BOXES]`  
> And it never goes stale: when he travels somewhere new (like Austin or Chicago), it preps a fresh Top 100 in **around a second** (`0.94s–1.30s`); when he tries on an outfit, it caches the image for instant repeat views; and every single click is recorded."
>
> *Transition → "Let's see how the cloud architecture puts this together in four simple pieces."*

---

### Slide 5 — ACT 3: Architecture Design — 4 Simple Building Blocks *(~40 sec)*
> **Say:**  
> "Even though this is a complete cloud platform, the architecture boils down to just **four simple building blocks** — all sitting inside the same Google Cloud region (`us-west1`) so nothing travels across the country:  
> 1. **`[POINT TO CLOUD RUN]` The Front Door — Cloud Run:** Serves our 3 web pages and 24 APIs. If nobody is visiting at 3 AM, it scales down to zero — **\$0 idle**.  
> 2. **`[POINT TO ALLOYDB]` The Brain & Memory — AlloyDB Express (PostgreSQL 18.4):** Our single database — literally took **6 seconds** to create! It stores profiles, catalog items, precomputed Top-100 picks, try-ons, AND runs smart search, GPS maps, and AI right inside SQL. Cloud Run connects to it through an encrypted tunnel in **1.2 milliseconds**, with passwords locked in Secret Manager.  
> 3. **`[POINT TO GCS]` The History Shelf — Cloud Storage (Apache Iceberg):** Stores **50,000 past visitor records** in compressed files. AlloyDB reads them straight from storage — no copying!  
> 4. **`[POINT TO VERTEX AI]` The Eyes & Fitting Room — Vertex AI:** **Gemini 4 Neon** reads colors from uploaded photos, **Gemini 3.1 Flash-Lite Image** puts outfits onto your photo for Virtual Try-On, and Open-Meteo gives us live weather."
>
> *Transition → "Next, two quick questions people always ask: what steps happen in a recommendation, and what lives in AlloyDB versus Iceberg?"*

---

### Slide 6 — ACT 3: Data Flow & What Lives Where *(~35 sec)*
> **Say:**  
> "`[POINT TO TOP PIPELINE]` When AuraRec builds recommendations, it runs five clean steps:  
> 1. Read the user's messy notes in plain English,  
> 2. Convert both text and uploaded photos into matching numbers,  
> 3. Check exact GPS distance and live weather,  
> 4. Blend in 50,000 historical visitor trends, and  
> 5. Double-check allergy & weather safety and explain *why* each item was picked.  
> `[POINT TO BOTTOM LEFT — GREEN]`  
> **Inside AlloyDB (9 live tables):** Everything fast and day-to-day — our 120 catalog items (with 86 real photos and 4 online store links each), 4 user profiles, 10 home and travel plans, 1,000 stored Top-100 picks, saved Try-On photos, batch job logs, and every click or like.  
> `[POINT TO BOTTOM RIGHT — BLUE]`  
> **Inside Cloud Storage / Apache Iceberg:** Massive historical data — **50,000 past shopping/dining events** and **1,560 regional seasonal trends**. It stays cheap and shared across analytics teams, while AlloyDB reads it live with **zero copy jobs**."
>
> *Transition → "Now let's get super concrete: which AlloyDB features did we use, and WHERE does each one show up on screen?"*

---

### Slide 7 — ACT 4 (1 of 4): Visual AlloyDB Feature Map — Pins 1 to 9 *(~45 sec)*
> **Say:**  
> "This slide maps **what the user sees** straight to **the AlloyDB feature powering it** — follow pins 1 through 9:  
> - **Screen 1 (`/for-you`):**  
>   - **Pin 1** is photo and vibe search (**ScaNN + Gemini Embedding 2**).  
>   - **Pin 2** is exact-word search blended into that clean **'89% for you'** score (**BM25 + RRF**).  
>   - **Pin 3** is Skip, Save, and Love writing live into AlloyDB with automatic mood scoring (**`ai.analyze_sentiment`**).  
> - **Screen 2 (`/lookbook`):**  
>   - **Pin 4** is our **29-millisecond** Top-100 load on serverless **AlloyDB Express**.  
>   - **Pin 5** is the **Smart-Batch AI (100)** button — 100 items evaluated in one batch at **25× lower cost**.  
>   - **Pin 6** is stored user profiles and instant travel switching (San Francisco, Chicago, Austin).  
> - **Screen 3 (Live Developer Studio `/`):**  
>   - **Pin 7** is exact GPS distance in kilometers (**PostGIS**).  
>   - **Pin 8** is the live AI safety check & 1–10 score (**`ai.if()` + `ai.rank()`**).  
>   - **Pin 9** is the **'+56.5% surging'** trend badge read straight from **50,000 Iceberg rows** on Cloud Storage!  
> Let's quickly zoom into each of those three groups."

---

### Slide 8 — ACT 4 (2 of 4): Smart Search & GPS Location *(~45 sec)*
> **Say:**  
> "First group: **Smart Search and Location** — how AlloyDB finds the right needles in the haystack, all in **one single SQL query**:  
> - **ScaNN Vector Search** searches by *meaning and vibe* — like a great stylist who knows *'breezy rooftop outfit'* matches an *emerald silk-linen wrap dress*.  
> - **`ai.text_embedding` & `ai.image_embedding` (using `gemini-embedding-2`)** put BOTH text AND raw uploaded photos on the exact same *'style map'* — so you can literally show the database a picture to find matching clothes!  
> - **Native BM25 (`pg_textsearch`)** is like the index at the back of a cookbook — it catches **exact critical words** like *linen*, *Thai*, or *gluten-free* so nothing slips through.  
> - **3-Way RRF** fairly blends all three rankings together — like combining three Olympic judges' scorecards — powering our *'89% for you'* match score in **492 milliseconds warm**.  
> - **PostGIS** is our built-in GPS tape measure — giving exact kilometers like *'1.51 km · East Austin'* and powering the *Local Only* filter."
>
> *Transition → "Once AlloyDB finds the best candidates, it doesn't just stop — it THINKS about them right inside SQL!"*

---

### Slide 9 — ACT 4 (3 of 4): 7 Built-In AI Functions, Smart Batching & Gemini 4 *(~55 sec)*
> **Say:**  
> "Second group: **Built-In AI Functions** — AlloyDB lets us call **7 different AI abilities directly inside SQL**, with zero complex setup:  
> - **`ai.extract()`** reads a messy sentence like *'love spicy Thai but NO peanuts!'* and pulls out clean allergy tags.  
> - **`ai.classify()`** assigns tidy style labels like *Smart Casual*.  
> - **`ai.if()`** is our strict YES/NO safety and weather guard — blocking any dish with peanuts!  
> - **`ai.rank()`** gives a 1-to-10 score balancing color, fit, weather, and hobbies.  
> - **`ai.generate()`** writes the friendly 3-sentence Day Plan.  
> - **`ai.analyze_sentiment()`** reads user feedback right when you click Like (771 ms) and tags it positive or negative.  
> - **`ai.summarize()`** writes crisp 12-word catalog descriptions.  
> `[POINT TO PURPLE BOX — BUS ANALOGY]`  
> And here's the coolest database feature: **Smart Batching (`AIFunctionApply`)**. Checking 100 outfits one-by-one is like putting 100 passengers into **100 separate taxis**. Turning ON ONE database flag tells AlloyDB to put all 100 on **ONE single bus** — **zero SQL changes**, and database planner cost drops **25×** (`12.5 million` down to `500,000`)!  
> `[POINT TO GREEN BOX]`  
> Finally, we removed **every single old Gemini 2.5 model**. We chose **Gemini 4 Neon** (\$3/\$15 per million tokens) — **25% cheaper** than deprecated Argon (\$4/\$20), while keeping **Gemini 3.5 Flash-Lite** (797 ms) for fast small lookups, and upgrading Virtual Try-On to **Gemini 3.1 Flash-Lite Image** (**3.71 seconds** — more than **3× faster** than before!)."
>
> *Transition → "And our third pillar: how does AlloyDB know what's trending without copying massive datasets?"*

---

### Slide 10 — ACT 4 (4 of 4): Direct Apache Iceberg & Serverless Express *(~45 sec)*
> **Say:**  
> "Third group: **Zero-Copy Historical Trends** using **Direct Apache Iceberg Access**.  
> Imagine a **50,000-page library book** sitting on a shelf in Google Cloud Storage — every past click, view, like, and purchase across 6 cities.  
> Traditionally, teams run slow nightly copy jobs called ETL — basically photocopying the entire 50,000-page book into their app database just to read a few pages.  
> With AlloyDB Express **`USING iceberg`**, we skip the photocopying completely! AlloyDB reads the book **straight off the Cloud Storage shelf**, accelerated by its built-in **400 MB Columnar Engine** — which only scans the exact columns needed.  
> `[POINT TO BOTTOM 4-STEP BAR]`  
> So when Aarav opens his Austin Summit trip, **one single query** joins: (1) 50,000 historical Iceberg events (`890` Austin cohort matches!), (2) our 120 live catalog items, and (3) a Like Aarav clicked 2 seconds ago — returning live *'+26% to +56.5% Surging'* trend badges in just **583.7 milliseconds**!  
> And because it's **AlloyDB Express**, the whole database spun up in **6 seconds** and auto-pauses to **\$0 idle**, connected securely at **1.2 ms**."
>
> *Transition → "Enough slides — now let's see the FULL Admin experience and our live online system in action!"*

---

### Slide 11 — ACT 5A: Full Admin Demo — Top-100 Lookbook & Virtual Try-On *(~60 sec)*
> **Action:** Play **Video 2** (`02_admin_lookbook_tryon_silent.mp4`, `00:58`) **OR** demo live on `/lookbook`.  
> *(Use exact second-by-second cues in Section 5.2 below!)*

---

### Slide 12 — ACT 5B: Full Admin Demo — Future Travel & Audit Log *(~40 sec)*
> **Action:** Play **Video 3** (`03_admin_travel_and_audit_silent.mp4`, `00:38`) **OR** demo live on `/lookbook`.  
> *(Use exact second-by-second cues in Section 5.3 below!)*

---

### Slide 13 — ACT 5C & 5D: Online Live Demo — Real-Time Studio, Smart Batching & 50K Iceberg *(~1:45 or live!)*
> **Action:** Play **Video 4** (`00:54`) and toggle to **Video 5** (`00:50`) — **OR** jump to live Tab 3 (`http://127.0.0.1:8080/`) and Tab 4 (`/docs`) using the click-by-click runbook in Section 6!  
> *(Use exact second-by-second cues in Sections 5.4 & 5.5 below!)*
>
> *Honest note if asked about Studio `/` screenshot header:* "Our saved Studio screenshots were captured on the initial live Cloud Run run when we had 90 items; the live running revision `00006-jb4` serves all 120 items and `gemini-4-neon`!"

---

### Slide 14 — Verified Benchmarks & 18-Finding Friction Log *(~45 sec)*
> **Say:**  
> "Every single number we shared today was measured live on Google Cloud — zero guesses.  
> `[POINT TO LEFT CHART]`  
> On the left, our controlled Smart Batching test discovered a super interesting **flat line**: AlloyDB takes about **21 seconds** whether checking 6 rows or 50 rows — because there's a fixed ~20-second setup step, while actual AI work takes under 1 second! That's why our adaptive rule uses direct calls below 25 rows, Smart Batching for bulk, and saves the precomputed Top 100 down on that **blue line at 38.7 milliseconds**.  
> `[POINT TO RIGHT CHART]`  
> On the right: 1.2 ms secure connection, 22 ms audit dashboard, 36 ms Miami trip switch, 255 ms cached Try-On, 301 ms 50K Iceberg summary, and 3.71s live Try-On (down from 11.4s!).  
> `[POINT TO BOTTOM TABLE]`  
> Finally, for **Hackathon Category 5 (Best Friction Log)**, we submitted **18 real, verified findings** to help the AlloyDB product team — including a critical 1-vCPU hang when force-loading Iceberg (F14), an outdated model catalog listing deprecated Argon while hiding cheaper Gemini 4 Neon & Hydrogen (F16), the flat 20s startup overhead (F5), and how offloading synchronous database calls made cached Try-On **11× faster** (F18)!"

---

### Slide 15 — Business Value & Q&A *(~30 sec)*
> **Say:**  
> "Let's zoom out to the real-world value:  
> - **Retail & fashion brands** get instant, shoppable Virtual Try-On with tracked store links.  
> - **Travel & hospitality apps** adapt outfits, restaurants, and activities automatically whenever a customer books a trip.  
> - **Loyalty & super-apps** combine massive customer history in Cloud Storage with live taps — with **zero ETL pipelines**.  
> And the best part? You can prototype this whole stack in **6 seconds** on AlloyDB Express at **\$0 idle**, and upgrade directly to full enterprise high-availability AlloyDB whenever you're ready to scale.  
> `[PAUSE]`  
> **One database. Zero ETL. Zero dollars idle.** Thank you so much — I'd love to take your questions or test any live city or outfit you'd like to see!"

---

## 5. Exact Second-by-Second Voice-Over Scripts (For All 5 Silent Short Videos!)

> Every timestamp below matches the **exact** rendered frames in [videos/video_timings.json](videos/video_timings.json). Watch the thin progress bar at the bottom of each clip — it moves smoothly across as you speak!

### 5.1 · Video 1: `01_user_persona_demo_silent.mp4` (`00:48` · Act 1: User Persona `/for-you` — Aarav)
| Time | What's On Screen | Exact Words to Read Aloud (~105 words · relaxed pace!) |
| :--- | :--- | :--- |
| `0:00–0:04` | Intro Bumper | "Let's start by looking at AuraRec through the eyes of an everyday shopper — **Aarav**." |
| `0:04–0:11` | **Step 1:** Flatlay Pick (`aarav_fy_01`) | "It's a cool 47-degree morning in San Francisco. Notice zero tech jargon — just one outfit, a Cognac Suede Chelsea Jacket at \$310, an '89% for you' match, a 'Trending in San Francisco' badge, and Skip, Save, Love, or Shop Online." |
| `0:11–0:20` | **Step 2:** `✨ On Me` Morph (`aarav_fy_02`) | "Now watch Aarav tap **'On Me'**... `[PAUSE 1s FOR MORPH]` ...right inside the same card, the flatlay flips onto Aarav's own photo on a San Francisco street so he immediately sees how it looks on him!" |
| `0:20–0:28` | **Step 3:** Today's Plan (`aarav_fy_03`) | "One tap over, **Today's Plan** puts together his whole evening — the Cognac Suede Jacket on him, Saffron Cypress restaurant 1.7 km away, and a Golden Gate photography walk at Lands End." |
| `0:28–0:34` | **Step 4:** Browse All (`aarav_fy_04`) | "If he wants to skim quickly, **Browse All** opens a clean menswear photo wall showing saved hearts and which outfits already have try-ons ready." |
| `0:34–0:40` | **Step 5:** Saved Bag (`aarav_fy_05`) | "Everything he likes lands in his **Saved Bag**, with an automatic estimated wardrobe total — \$310 here." |
| `0:40–0:48` | **Step 6:** Trip Sheet (`aarav_fy_06`) | "And if he's planning a trip? He taps **'Going somewhere?'**, picks a city and dates, and AuraRec refreshes all his picks for that destination's weather!" |

---

### 5.2 · Video 2: `02_admin_lookbook_tryon_silent.mp4` (`00:58` · Act 5A: Admin Lookbook `/lookbook` — Aarav)
| Time | What's On Screen | Exact Words to Read Aloud (~130 words) |
| :--- | :--- | :--- |
| `0:00–0:04` | Intro Bumper | "Now let's open the full **Admin & Power-User Lookbook** at slash lookbook, featuring **Aarav Sharma**." |
| `0:04–0:13` | **Step 1:** Hero & Profiles (`aarav_lb_01`) | "At the top are four stored user profiles, with Aarav active — Cloud Architect, Warm Autumn, nut-free, San Francisco home — loading all 100 stored picks in just **29 milliseconds DB**! Plus his travel pills and the purple **Smart-Batch AI (100)** button." |
| `0:13–0:21` | **Step 2:** Cards & Links (`aarav_lb_02`) | "Scrolling into his menswear cards — 120 items with 86 editorial photos. Each card shows *See Try-On (Instant)*, Iceberg trend lift (+26% to +50%), and **4 direct online shopping links**." |
| `0:21–0:29` | **Step 3:** Ranked `#1–#100` (`aarav_lb_03`) | "Admins can switch to **Ranked List** to inspect all **100 stored San Francisco recommendations** in one table — loaded from AlloyDB in **45 milliseconds**, with ScaNN, BM25, Iceberg lift, and OpenTable/Nordstrom links." |
| `0:29–0:41` | **Step 4:** Cognac Suede Try-On (`aarav_lb_04`) | "Clicking the Cognac Suede Jacket opens our **Before-and-After Virtual Try-On** powered by **Gemini 3.1 Flash-Lite Image** — fresh renders take **3.71 seconds** (over 3× faster than the old 2.5 model; down to **255 ms** warm cache!). You get a live **3-model picker**, backdrop switcher, dressing-room strip, and **4 online stores** on the right." |
| `0:41–0:49` | **Step 5:** 4-Look Gallery (`aarav_lb_06`) | "Every generated outfit is automatically saved in **Aarav's 4-Look Try-On Gallery** — Commuter Trench, Espresso Overshirt, Olive Field Jacket, and Cognac Suede — backed by AlloyDB and Cloud Storage!" |
| `0:49–0:58` | **Step 6:** Olive Field Jacket (`aarav_lb_05`) | "Quick-switch to another look — **Olive Waxed Field Jacket** (92% match, \$175, +26.4% Iceberg lift), complete with four menswear store links!" |

---

### 5.3 · Video 3: `03_admin_travel_and_audit_silent.mp4` (`00:38` · Act 5B: Travel & Audit `/lookbook` — Aarav)
| Time | What's On Screen | Exact Words to Read Aloud (~85 words) |
| :--- | :--- | :--- |
| `0:00–0:04` | Intro Bumper | "Next, let's see how AuraRec adapts to **Aarav's future travel** and **records every single action**." |
| `0:04–0:11` | **Step 1:** SF Home (`aarav_lb_01`) | "Aarav starts at home in **San Francisco** — 47 degrees and cool, so his Top 100 favors warm waxed jackets, suede layers, and wool coats (loaded in **29 ms**!)." |
| `0:11–0:20` | **Step 2:** Austin Summit Trip (`aarav_lb_07`) | "Click his upcoming **Austin, TX Summit trip** (66 degrees, mild spring) — powered by **890 Iceberg cohort events**, his Top 100 immediately flips to Austin dining and lighter conference layers! *(Warm trip switches run as fast as 36 ms.)*" |
| `0:20–0:29` | **Step 3:** Plan Travel Modal (`aarav_lb_08`) | "Click **Plan Future Travel** to add any new city — like **Tokyo** — or tap **My GPS**. Choose **Fast HTAP** (~944 ms) or full **100-row Smart-Batch AI**, and AlloyDB builds a fresh Top 100 automatically." |
| `0:29–0:38` | **Step 4:** Audit Dashboard (`aarav_lb_09`) | "Finally, **Aarav's Audit Dashboard** loads in just **20 milliseconds** — showing 300 stored rows across 3 trips, batch times of `0.94s` (Chicago), `1.02s` (Austin), and `1.30s` (SF), and all 4 cached Try-Ons!" |

---

### 5.4 · Video 4: `04_live_realtime_studio_silent.mp4` (`00:54` · Act 5C: Live Real-Time Studio `/`)
| Time | What's On Screen | Exact Words to Read Aloud (~120 words) |
| :--- | :--- | :--- |
| `0:00–0:04` | Intro Bumper | "Now let's go live under the hood in our **Real-Time Developer SQL Studio**." |
| `0:04–0:10` | **Step 1:** Landing (`01`) | "That green status pill confirms we're live on Cloud Run connected to **AlloyDB Express PostgreSQL 18.4** with **Direct Iceberg LIVE**." |
| `0:10–0:16` | **Step 2:** Photo Upload (`02`) | "Let's upload a fashion flatlay photo, pass Austin GPS coordinates, and type a messy note: *'love spicy Thai but strictly avoid peanuts!'*" |
| `0:16–0:26` | **Step 3:** Live Result (`03`) | "Running all 16 features live returns in **23 seconds** — live Open-Meteo weather, extracted color palette, **`ai.extract()`** pulling out `avoid_allergens: peanuts`, **`ai.classify()`** style tags, and an in-SQL **`ai.generate()`** Day Plan!" |
| `0:26–0:35` | **Step 4:** Food Cards (`05`) | "On the food cards you see exact **PostGIS kilometers**, **`ai.if()`** allergy checkmarks, **Iceberg +56.5% surging trend badges**, and when we click **Like**, AlloyDB scores sentiment as *positive* in real time!" |
| `0:35–0:44` | **Step 5:** SQL & EXPLAIN (`06`) | "Open the **Live SQL Inspector** to verify every single query, timing, and PostgreSQL **`EXPLAIN`** plan." |
| `0:44–0:54` | **Step 6:** Hybrid Search Scroll | "And on **Hybrid AI Search**, typing *'emerald linen outfit for rooftop dinner'* blends **ScaNN meaning + BM25 exact words** via RRF in **492 milliseconds**!" |

---

### 5.5 · Video 5: `05_live_smart_batch_and_iceberg_silent.mp4` (`00:50` · Act 5D: Smart Batching, Iceberg & API)
| Time | What's On Screen | Exact Words to Read Aloud (~110 words) |
| :--- | :--- | :--- |
| `0:00–0:04` | Intro Bumper | "Finally, let's prove **Smart Batching**, **50,000-row Iceberg**, and our **24 APIs**." |
| `0:04–0:15` | **Step 1:** Smart Batching (`08`) | "Side-by-side `EXPLAIN` plans with one database flag toggled: ON turns row-by-row filtering into **`Custom Scan (AIFunctionApply)`** — cutting cost **12.5×** at 50 rows and **25×** at 100 rows, with zero SQL changes!" |
| `0:15–0:23` | **Step 2:** AI Enrichment (`09`) | "Below that, **`ai.classify`**, **`ai.extract`**, and **`ai.summarize`** enrich catalog rows together in a single SQL query in **4.8 seconds**." |
| `0:23–0:34` | **Step 3:** 50K Iceberg (`10`) | "Here's **Direct Apache Iceberg** reading **50,000 rows** straight from Cloud Storage — zero ETL! A filtered summary takes **301 ms**, and this live **3-way join** with our catalog and user likes finishes in **583.7 milliseconds**." |
| `0:34–0:42` | **Step 4:** System Info (`11`) | "**System Introspection** confirms all **8 PostgreSQL 18 extensions** and active AI/Iceberg flags are running cleanly." |
| `0:42–0:50` | **Step 5:** OpenAPI `/docs` (`12`) | "And **Swagger `/docs`** exposes **24 documented REST API endpoints** — ready for any web, mobile, or partner app. Thanks for watching!" |

---

### 5.6 · Combined Master Clip Map (`00_full_combined_silent_for_voiceover.mp4` · `04:08` Total)
If you want to record **ONE continuous voice-over** in a single take, just read Sections 5.1 → 5.5 back-to-back using these master timestamps:
- `00:00 – 00:48` → **Video 1:** User Persona Demo (`/for-you`) — read **§5.1**
- `00:48 – 01:46` → **Video 2:** Admin Lookbook & Virtual Try-On (`/lookbook`) — read **§5.2**
- `01:46 – 02:24` → **Video 3:** Future Travel & Audit Log (`/lookbook`) — read **§5.3**
- `02:24 – 03:18` → **Video 4:** Online Live Real-Time Studio (`/`) — read **§5.4**
- `03:18 – 04:08` → **Video 5:** Smart Batching, 50K Iceberg & 24 APIs (`/`, `/docs`) — read **§5.5**

---

## 6. Live Online Admin Demo — Click-by-Click Runbook

*(Use when showing the actual running website at `http://127.0.0.1:8080` via `scripts/local_proxy.py`!)*

1. **Tab 1 — `/for-you` (30 sec):**
   - Select **Aarav** (if not yet default) → show his warm-ivory card (**Cognac Suede Chelsea Jacket · 89% for you**) → click **`✨ On Me`** pill (instant cached swap!) → click **`Save`** → click **`Today's Plan`** tab (*Wear + Saffron Cypress + Golden Gate*) → click **`San Francisco · 47°F`** chip at top to peek at the 3-field `Going somewhere?` sheet → click **`Full Lookbook`** in top nav.
2. **Tab 2 — `/lookbook` (60 sec):**
   - Select **Aarav Sharma** → point out the green **`Instant: 100 stored recs in ~29 ms DB`** badge + 4 stored profiles + **`⚡ Smart-Batch AI (100)`**.
   - Click **Aarav's Cognac Suede Chelsea Jacket** → Before/After modal opens → show **`3.1 Flash-Lite Image` 3-model dropdown** + **4 online store links** (click one to prove it tracks!) → quick-switch to **Olive Waxed Field Jacket** in the dressing room strip → close modal.
   - Click **`My Try-On Gallery (4)`** → show all 4 cached Aarav SF looks!
   - Click **`Austin, TX TRIP (66°F)`** (and **`Chicago, IL TRIP (27°F)`**) → watch 100 destination-specific picks load!
   - Click **`≡ Ranked List (#1–100)`** → prove all 100 ranked items are stored (`~45 ms DB`).
   - Click **`Recorded Activity & Batch Jobs (3)`** → show Aarav's 300 stored rows, 3 batch runs (`0.94s–1.30s`), 4 Try-Ons & your store click logged (`~20 ms DB`)!
3. **Tab 3 — `/` Developer Studio (45 sec):**
   - **Tab 2 (`Hybrid AI Search`):** Search `"emerald linen outfit"` → click **Run** (~492 ms, super fast live!).
   - **Tab 4 (`Iceberg HTAP & System`):** Show **50,000 rows** + **`~584 ms` 3-way join** + scroll to 8 extensions.
   - **Tab 3 (`Smart Batching`):** Show ON vs OFF `EXPLAIN` (only click live run if you have ~22s to talk over it!).
   - **Tab 1 (`Recommend Studio`):** Mention it runs full 16-feature live combo in ~23s (great to show while answering a question, or play Video 4!).
4. **Tab 4 — `/docs` (10 sec):**
   - Briefly scroll Swagger UI to prove **24 documented OpenAPI endpoints** (`Lookbook`, `Recommendations`, `Catalog`, `Analytics`, `Feedback`, `System`).

---

## 7. Plain-English Q&A Cheat Sheet (10 Likely Questions)

1. **"Is this really running live on Google Cloud, or is it mocked?"**  
   *Answer:* 100% live! Cloud Run (`aurarec-api-00006-jb4`), AlloyDB Express PG 18.4 (`aurarec-express-v2`), and GCS Iceberg (`gs://pso-query-benchmark-aurarec-usw1`) are all live in `us-west1`. Note that the 50,000 Iceberg historical events are synthetic benchmark data formatted as real Apache Iceberg v2 Snappy Parquet files, while every query, embedding, Try-On render, and latency is 100% real.
2. **"Why did you build 3 different pages instead of 1?"**  
   *Answer:* Different users need different detail. An everyday shopper wants a calm card with *'On Me'* and *'Shop Online'* (`/for-you`), not SQL metrics. An admin or power shopper wants all 100 picks, travel plans, model selection, and audit logs (`/lookbook`). Engineers and judges want live SQL and `EXPLAIN` plans (`/`). All three share the exact same FastAPI + AlloyDB backend.
3. **"Why is `/for-you` 38.7 ms while `/` takes 23 seconds?"**  
   *Answer:* Our Restaurant Kitchen pattern! `/` executes live AI functions on every click (for real-time exploration & photo upload). `/for-you` and `/lookbook` precompute each user's Top 100 ahead of time into AlloyDB (`user_precomputed_recommendations`) using Smart Batching — turning 23 seconds into **38.7 ms (~600× faster)**.
4. **"What happens when a user's location changes or they book a trip?"**  
   *Answer:* Switching between saved trips takes **36 ms**. Adding a brand-new city (or tapping GPS) fetches live/14-day/seasonal weather from Open-Meteo, reruns 120-item ScaNN + BM25 + PostGIS + 50K Iceberg scoring, and atomically stores a fresh Top 100 in **913 ms – 1.38 seconds** warm (or with full 100-row Smart-Batch `ai.if()` on request).
5. **"Why did you choose `gemini-4-neon` over `argon` and `hydrogen`?"**  
   *Answer:* We benchmarked all three live! `gemini-4-argon` (\$4/\$20 per 1M tokens) is deprecated and routes to Carbon. **`gemini-4-neon`** (\$3/\$15) is GA, **25% cheaper**, works natively in AlloyDB SQL with zero `create_model()`, and gave accurate `Deep Autumn` color palettes (unlike 3.5-flash-lite). And if a customer wants to cut LLM cost by another 50%, **`gemini-4-hydrogen`** (\$1.50/\$7.50, free tier) is already verified as a 1-env-var swap! We also keep `gemini-3.5-flash-lite` (797 ms) for fast small scalar SQL calls.
6. **"Do you use any old Gemini 2.5 models?"**  
   *Answer:* Zero! We removed all `gemini-2.5` everywhere — and upgraded Virtual Try-On from `gemini-2.5-flash-image` (`11.4s`) to **`gemini-3.1-flash-lite-image`** (`3.71s` raw — **3.1× faster**, `255 ms` from cache), with a live picker for `3.1-flash-image` and `gemini-nano-banana-3`.
7. **"How do you protect user privacy and avoid biased body/skin-tone AI?"**  
   *Answer:* All demographic fields are optional. Complexion maps strictly to classic 12-season wardrobe color harmony; height/weight map strictly to constructive garment silhouette tips. Studio `/` uploads are ephemeral (processed in memory, never saved; optional GCS prefix auto-deletes after 1 day). Saved Try-On portraits on `/for-you` and `/lookbook` are explicit user opt-in.
8. **"What's in Apache Iceberg vs. AlloyDB?"**  
   *Answer:* Live, frequently updated app data (120 items, profiles, travel plans, 1,000 Top-100 picks, try-ons, clicks & feedback) lives in AlloyDB (9 tables). Big historical analytics (50,000 interaction events + 1,560 regional trends) stay in Cloud Storage as Apache Iceberg v2 Parquet — read directly by AlloyDB with zero ETL.
9. **"What was the biggest surprise or bug you found in AlloyDB Express?"**  
   *Answer:* Three big ones (all in our 18-finding `FRICTION_LOG.md`!): (1) **F14 (Critical):** calling `google_columnar_engine_add(..., force_foreground => true)` on an Iceberg table hung our 1-vCPU Express instance and stalled restart — normal `SELECT` already runs columnar scans cleanly! (2) **F16 (High):** `model_info_view` only listed deprecated `gemini-4-argon` and hid GA `neon` & `hydrogen`. (3) **F5 (High):** `AIFunctionApply` has a flat ~20s fixed channel setup overhead regardless of row count — fixing that would make 50-row AI batching run in ~1 second (30× speedup!).
10. **"Can this scale from a hackathon prototype to production?"**  
    *Answer:* Yes! AlloyDB Express is 100% PostgreSQL 18 compatible — prototype in 6 seconds at \$0 idle, then upgrade directly to full production AlloyDB with multi-zone High Availability, read pools, and larger vCPU/Columnar Engine memory without rewriting a single SQL query or API route.
