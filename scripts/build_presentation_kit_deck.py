"""Build the 15-slide, 5-Act Hackathon Presentation Kit inside docs/presentation-kit/:
  - AuraRec_Hackathon_Presentation.pptx  (15 editable slides + full plain-English voice-over notes)
  - AuraRec_Hackathon_Presentation.html  (15 interactive slides + ALL 5 silent short videos embedded
                                          + collapsible Press-'N' Speaker Notes teleprompter!)

Story Flow (exact presenter order):
  Slide  1: Title & 5-Act Agenda
  Slide  2: ACT 1 — Small Demo: User Persona Level (/for-you) [Embeds Video 1 · 00:48]
  Slide  3: ACT 2 — Concept & Design Story (The Problem, 5->1 Consolidation & 3-Page Design)
  Slide  4: ACT 2 — Key Design Insight: The "Restaurant Kitchen Prep" Pattern (23.1s -> 38.7 ms)
  Slide  5: ACT 3 — Architecture Design (Simple 4-Building-Block Serverless Walkthrough)
  Slide  6: ACT 3 — Data Flow & Storage Map (What Lives in AlloyDB vs Apache Iceberg on GCS)
  Slide  7: ACT 4 — AlloyDB Features Master Map (Visual 1-9 Pins on All 3 Live Screens!)
  Slide  8: ACT 4 — Feature Deep-Dive 1/3: Smart Search & GPS Location (ScaNN, Embed-2, BM25, RRF, PostGIS)
  Slide  9: ACT 4 — Feature Deep-Dive 2/3: Built-In AI Brain & Smart Batching (7x ai.*, 25x Cost, Gemini 4)
  Slide 10: ACT 4 — Feature Deep-Dive 3/3: Direct Apache Iceberg, Columnar Engine & Express Serverless
  Slide 11: ACT 5 — Full Admin Demo A: Top-100 Storefront & Virtual Try-On (/lookbook) [Embeds Video 2 · 00:58]
  Slide 12: ACT 5 — Full Admin Demo B: Future Travel Switch & Full Audit (/lookbook) [Embeds Video 3 · 00:38]
  Slide 13: ACT 5 — Online Live Demo: Real-Time Studio, Smart Batch, Iceberg & API [Embeds Videos 4 & 5]
  Slide 14: Proof — Verified Live Benchmarks + 18-Item Friction Log (Plain English)
  Slide 15: Business Value, Live Launch Guide & Q&A
"""
from __future__ import annotations

import html
from io import BytesIO
from pathlib import Path
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
KIT = DOCS / "presentation-kit"
KIT_IMG = KIT / "images"
IMG = DOCS / "images"
SHOTS = DOCS / "screenshots"

# Colors
C_BG      = RGBColor(11, 15, 23)
C_CARD    = RGBColor(18, 24, 38)
C_CARD2   = RGBColor(24, 33, 51)
C_BORDER  = RGBColor(38, 50, 73)
C_TEXT    = RGBColor(238, 242, 248)
C_MUTED   = RGBColor(147, 162, 189)
C_GREEN   = RGBColor(16, 185, 129)
C_GREEN_L = RGBColor(110, 231, 183)
C_BLUE    = RGBColor(56, 189, 248)
C_BLUE_L  = RGBColor(125, 211, 252)
C_PURPLE  = RGBColor(167, 139, 250)
C_PURP_L  = RGBColor(221, 214, 254)
C_AMBER   = RGBColor(245, 158, 11)
C_AMBER_L = RGBColor(252, 211, 77)
C_RED     = RGBColor(244, 63, 94)
C_WHITE   = RGBColor(255, 255, 255)
C_IVORY   = RGBColor(248, 246, 242)
C_CODE    = RGBColor(8, 12, 20)

# Shared plain-English layman speaker notes for BOTH PPTX notes pane AND HTML teleprompter (Press N)!
SPEAKER_NOTES: list[str] = [
    # 1
    "Hello everyone! Today I want to show you AuraRec AI — a personal AI stylist, food guide, and travel planner built on Google Cloud's AlloyDB Express. "
    "Normally I'd start with architecture slides, but I want to flip it around: first, I'll show you a quick 45-second demo through the eyes of a regular shopper — zero tech talk! "
    "Then I'll share the concept behind our design, walk through the architecture in simple terms, show you a clear map of every AlloyDB Express feature and exactly WHERE it powers the screen, "
    "and finally wrap up with the full Admin demo and our live online system running on Google Cloud.",
    # 2
    "[PLAY VIDEO 1: 01_user_persona_demo_silent.mp4 — 48s, OR click live tab /for-you] "
    "Meet Aarav. He's a Cloud Architect in San Francisco, and it's a cool 47-degree morning. He opens AuraRec's 'For You' page — notice there is zero technical jargon anywhere. "
    "Step 1: It shows him one outfit at a time — a Cognac Suede Chelsea Jacket ($310) with a simple score ('89% for you'), a 'Trending in San Francisco' badge, and one sentence explaining why camel and rust flatter his Warm Autumn palette. "
    "Step 2 (the fun part!): Aarav taps 'On Me' — and right inside the same card, the flat outfit photo flips to Aarav actually wearing it on a San Francisco street! "
    "Step 3: 'Today's Plan' gives him one complete evening — what to wear, Saffron Cypress restaurant 1.7 km away, and Lands End Golden Gate photography. "
    "Step 4–5: He can scan a clean photo wall or check his Saved Bag, which totals his wardrobe budget ($310). "
    "Step 6: Planning a trip? He taps 'Going somewhere?', enters a city and dates, and his entire feed updates automatically for that trip's weather.",
    # 3
    "So why did we design AuraRec this way? Think about what happens when you plan a dinner or a trip today — you open a weather app, a fashion app, a restaurant map, reviews, and still guess whether an outfit looks good on you. "
    "Behind the scenes, building one app that combines photos, personal taste, GPS distance, historical trends, and AI used to require FIVE separate software systems — all being copied and synced together. "
    "Our concept: replace all five systems with ONE database — AlloyDB Express — and build three clean screens on top of it for three different people: "
    "(1) 'For You' for everyday shoppers, (2) 'Lookbook' for power users & admins with Top-100 lists, Virtual Try-On & shopping links, and (3) 'Dev Studio' for engineers to watch live SQL. "
    "Also, it's privacy-first: we never score looks or store creepy biometrics — we just translate optional skin tone into fashion color palettes (like Warm Autumn) and height/weight into helpful fit tips.",
    # 4
    "Here is the single biggest design insight of the whole project — I call it the 'Restaurant Kitchen' pattern. "
    "When we first ran all our AI checks live every time a user clicked a button (the red row on top), it took 23 seconds! That's awesome for a developer testing lab, but no real shopper waits 23 seconds just to see a dress. "
    "Think of a great restaurant: chefs don't chop every onion after you sit down — they prep ahead of time! "
    "So in the green row below, AlloyDB runs the heavy AI thinking ONCE in the background — checking 100 items in a single smart batch — and stores each person's ready-to-serve Top 100 recommendations right inside a table. "
    "Now when Aarav opens the app, it loads in 29 to 38.7 milliseconds — that's about 600 times faster, faster than blinking your eye! And if he travels somewhere new, it automatically preps a fresh Top 100 in around a second.",
    # 5
    "Now let's look at the architecture in just FOUR simple building blocks — all sitting in the same Google Cloud region (us-west1) so data doesn't travel far: "
    "1. Front Door — Cloud Run: hosts our 3 web pages and 24 APIs. It scales down to zero when nobody visits, so we pay $0 idle. "
    "2. Brain & Memory — AlloyDB Express (PostgreSQL 18.4): our single database that took only 6 seconds to create! It stores profiles, catalog items, precomputed Top-100 picks, try-on history, and runs AI search & SQL AI functions. "
    "3. Historical Filing Cabinet — Cloud Storage (Apache Iceberg): holds 50,000 past customer visits as compressed Parquet files. AlloyDB reads them straight off the shelf — zero copying! "
    "4. Creative Eyes & Virtual Fitting Room — Vertex AI: Gemini 4 Neon understands uploaded photos, and Gemini 3.1 Flash-Lite Image generates the Virtual Try-On pictures. "
    "Every connection uses an encrypted automatic tunnel (1.2 ms) with passwords kept safely in Secret Manager.",
    # 6
    "Before listing individual AlloyDB features, people always ask me two simple questions: 'What steps happen when picking recommendations?' and 'What goes in AlloyDB versus Iceberg?' "
    "Top diagram: 5 steps — (1) Understand messy user notes, (2) Turn photo and text into matching numbers, (3) Check exact GPS distance & live weather, (4) Blend in 50,000 past visitor trends, and (5) Double-check allergies and explain why in plain English. "
    "Bottom split: Live day-to-day operational data lives inside AlloyDB (9 tables: 120 catalog items, 4 profiles, 10 travel plans, 1,000 ready-made Top-100 picks, cached try-ons, and every click/like). "
    "Massive historical analytics live outside in Cloud Storage as Apache Iceberg (50,000 interaction events + 1,560 seasonal trends) — and AlloyDB joins both together in a single query!",
    # 7
    "This is one of my favorite slides — it answers 'WHERE is each AlloyDB feature actually used?' visually! "
    "Follow the numbered pins 1 to 9 across our three real screens: "
    "On Screen 1 (/for-you): Pin 1 is photo & meaning search (ScaNN + Gemini Embedding 2); Pin 2 is exact keyword + combined ranking ('89% for you'); Pin 3 is every Like/Save/Skip going right into AlloyDB with automatic mood scoring. "
    "On Screen 2 (/lookbook): Pin 4 is our 29 ms precomputed read on serverless AlloyDB Express; Pin 5 is the Smart-Batch AI (100) button (100 items checked at once); Pin 6 is stored profiles & travel plans (San Francisco, Chicago, Austin). "
    "On Screen 3 (Live Studio): Pin 7 is PostGIS exact GPS distance ('4.96 km'); Pin 8 is the AI allergy & ranking check right inside SQL; Pin 9 is the '+56.5% surging' badge pulled straight from 50,000 Iceberg rows! "
    "On the next 3 slides, let's zoom into each group in clear, simple detail.",
    # 8
    "Deep-Dive 1 of 3: How AlloyDB finds the right items out of the catalog — we combine FOUR search superpowers into ONE SQL query! "
    "1. ScaNN Vector Search (pronounced 'scan') searches by MEANING & VIBE — so searching 'breezy rooftop outfit' still finds 'emerald silk-linen wrap dress' even without exact word overlap. "
    "2. Multimodal Embeddings (gemini-embedding-2) put BOTH text descriptions AND raw uploaded photos into the same shared catalog — so you can literally search dresses using a picture! "
    "3. Native BM25 (pg_textsearch) searches by EXACT WORDS — think of a book index so critical terms like 'linen', 'Thai', or 'peanut-free' are never missed. "
    "4. Reciprocal Rank Fusion (RRF) acts like combining judges' scorecards fairly, and PostGIS acts like a built-in GPS tape measure giving exact distances in kilometers (like '1.51 km · East Austin').",
    # 9
    "Deep-Dive 2 of 3: Thinking directly inside the database — instead of writing lots of glue code, AlloyDB lets us call 7 AI functions right inside plain SQL! "
    "Look at the table: ai.extract reads messy text like 'avoid peanuts!' into clean tags; ai.classify sorts styles ('Smart Casual'); ai.if acts as a strict yes/no safety & weather gate; ai.rank scores items 1–10; ai.generate writes the 3-sentence Day Plan; ai.analyze_sentiment detects happy/unhappy feedback in 771 ms; and ai.summarize writes crisp 12-word catalog taglines. "
    "The hero feature here is Smart Batching (AIFunctionApply): imagine sending 100 passengers in ONE bus instead of 100 separate taxis! Flipping one database flag drops planner cost by 25× for 100 rows — zero SQL changes! "
    "And we removed ALL old Gemini 2.5 models: we picked Gemini 4 Neon ($3/$15 per million tokens — 25% cheaper than deprecated Argon at $4/$20!) for smart reasoning, kept Gemini 3.5 Flash-Lite (797 ms) for ultra-fast interactive checks, and upgraded Try-On to Gemini 3.1 Flash-Lite Image (3.71s — over 3× faster!).",
    # 10
    "Deep-Dive 3 of 3: Direct Apache Iceberg Access & Serverless Express! "
    "Think of Apache Iceberg like a giant library shelf in Cloud Storage holding 50,000 past shopping and dining events (plus 1,560 seasonal trends). "
    "Traditionally, teams build slow nightly ETL copy jobs to duplicate all that data into their app database — like photocopying a 50,000-page book before reading it. "
    "With AlloyDB Express 'USING iceberg', we simply point to the Cloud Storage folder and read it straight off the shelf — ZERO copies, ZERO ETL! "
    "Express's built-in 400 MB Columnar Engine speeds it up like scanning just the columns you need in a spreadsheet: 301 milliseconds for a filtered summary, and 584 milliseconds to join 50,000 Iceberg rows live with our catalog and fresh user likes! "
    "Where does the user see it? Every '+26% to +56.5% Surging' trend badge, cohort engagement rate, future-travel popularity boost (890 cohort events for Aarav's Austin trip!), and the live Iceberg HTAP dashboard.",
    # 11
    "[PLAY VIDEO 2: 02_admin_lookbook_tryon_silent.mp4 — 58s, OR demo live on /lookbook] "
    "Now let's switch to our FULL Admin & Power-User demo on /lookbook starring Aarav Sharma! "
    "Here an admin or power shopper sees everything behind the scenes: Aarav's saved profile (Warm Autumn, nut-free, San Francisco, 29 ms DB read!) alongside 3 other stored profiles (plus buttons to create/edit profiles or upload a photo), 120 embedded items with 86 photorealistic photos, and the Smart-Batch AI (100) button. "
    "Every card shows Iceberg trend lift (+26% to +50%), Try-On Saved badges, and 4 clickable online store or restaurant booking links. "
    "You can also switch to Ranked List (#1–#100) to audit all 100 stored San Francisco picks in 45 milliseconds! "
    "Click any outfit photo to open the Before/After Virtual Try-On modal: here's Aarav in his Cognac Suede Chelsea Jacket ($310) powered by Gemini 3.1 Flash-Lite Image (3.71s fresh, down to 255 ms warm cache!) — with a live 3-model quality picker, backdrop selector, dressing room strip, and 4 online stores. Check out his 4-Look Saved Try-On Gallery and quick-switch to his Olive Waxed Field Jacket ($175, 92% match)!",
    # 12
    "[PLAY VIDEO 3: 03_admin_travel_and_audit_silent.mp4 — 38s, OR demo live on /lookbook] "
    "Next: what happens when Aarav travels or an admin wants to audit every action? "
    "Aarav starts at home in San Francisco, California (47°F cool, 29 ms DB) — tailored jackets, overcoats, and local SF dining. "
    "Watch him click his upcoming Austin, TX Summit trip (66°F mild spring, 890 Iceberg cohort events) — his Top 100 flips straight to Austin Indian, Mediterranean, Tex-Mex, and transitional conference layers! (Warm trip switches load in as little as 36 ms!) "
    "Click '+ Plan Future Travel' to add ANY city (like Tokyo, with trip dates or live GPS) — choose Fast HTAP (~944 ms) or full 100-row Smart-Batch AI — it fetches the forecast and builds a brand-new stored Top 100. "
    "Finally, open 'Recorded Activity & Batch Jobs' (loads in 20 ms!): admins can audit Aarav's 300 stored rows, all 3 batch jobs (Chicago 0.94s, Austin 1.02s, SF 1.30s), 4 cached Virtual Try-Ons, and every outbound store link click — nothing is lost!",
    # 13
    "[PLAY VIDEO 4 (00:54) & VIDEO 5 (00:50), OR switch to live browser at http://127.0.0.1:8080/ and /docs] "
    "Now for the online live system — our Developer SQL Studio (/) and Swagger API (/docs)! "
    "In Demo 4 (Real-Time Studio): we upload a fashion photo live, enter 'avoid peanuts!' in plain English, and watch all 16 features execute together (23.14s warm) — Open-Meteo live weather, color palette, ai.extract(), Day Plan, PostGIS km, ai.if() allergy gate, Iceberg trend lift, clicking Like for live sentiment scoring, the full SQL & EXPLAIN inspector, and 492 ms Hybrid Search! "
    "In Demo 5 (Under-the-Hood Proof): Smart Batching ON vs OFF literally shows Custom Scan (AIFunctionApply) cutting cost 12.5× at 50 rows and 25× at 100 rows; one-query catalog enrichment; our live 50,000-row Direct Iceberg HTAP join (583.7 ms); all 8 active PostgreSQL 18 extensions; and 24 ready-to-use OpenAPI endpoints! "
    "[Tip: run `.venv/bin/python scripts/local_proxy.py` to click through live with zero 403 errors!]",
    # 14
    "Here is our verified live proof — every single number was measured on Google Cloud Run and AlloyDB Express in us-west1. "
    "On the left chart: Smart Batching stays flat around 21 seconds whether checking 6 or 50 rows (we found a fixed ~20s setup cost!), beating row-by-row past 33 rows — and our blue precomputed line sits all the way down at 38.7 ms! "
    "On the right: 1.2 ms secure connector, 22 ms audit, 36 ms Miami trip switch, 255 ms cached Try-On, 301 ms 50K Iceberg summary, and 3.71s live Try-On (3.1× faster than the old 2.5 model). "
    "Also, for Hackathon Category 5 (Best Friction Log), we documented 18 real issues to help the AlloyDB engineering team — in plain English: a critical hang when force-loading Iceberg on 1 vCPU (F14), an outdated model list showing deprecated Argon while hiding cheaper Gemini 4 Neon & Hydrogen (F16), the flat 20-second batch startup delay (F5), and 15 more — each with logs, exact commands, and working fixes!",
    # 15
    "To wrap up — why does this matter for real businesses? "
    "Retail & fashion brands get instant 1-tap Virtual Try-On with tracked shopping links; travel & hospitality apps adapt automatically to weather and upcoming trips; loyalty & super-apps blend 50,000+ historical records with live clicks — without building a single ETL pipeline! "
    "You can prototype in 6 seconds on AlloyDB Express at $0 idle cost, and upgrade smoothly to full enterprise high-availability AlloyDB without rewriting your app. "
    "Thank you so much for listening! All 3 live pages, 24 APIs, 5 short demo videos, and our 18-item Friction Log are ready — I'd love to answer any questions or try a live city or outfit right now!",
]


# ============================================================ PPTX HELPERS
def set_bg(slide, color=C_BG):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color


def add_rect(slide, l, t, w, h, fill=C_CARD, border=C_BORDER, pt=1.0, radius=0.06):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if border:
        sh.line.color.rgb = border; sh.line.width = Pt(pt)
    else:
        sh.line.fill.background()
    return sh


def add_txt(slide, l, t, w, h, text, size=11, color=C_TEXT, bold=False, align=PP_ALIGN.LEFT,
            font="Arial", valign=MSO_ANCHOR.TOP, space_after=2.0):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    for i, ln in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space_after)
        r = p.add_run(); r.text = ln; r.font.name = font; r.font.size = Pt(size)
        r.font.bold = bold; r.font.color.rgb = color
    return tb


def add_img(slide, path: Path, l, t, mw, mh, border=C_BORDER, bg=C_CODE, pt=1.25, crop=None):
    if not path.exists():
        add_rect(slide, l, t, mw, mh, fill=C_CARD2, border=C_AMBER)
        add_txt(slide, l + 0.1, t + mh / 2 - 0.15, mw - 0.2, 0.3, f"[Missing: {path.name}]", color=C_AMBER, align=PP_ALIGN.CENTER)
        return
    src = path
    with Image.open(path) as im:
        if crop:
            iw, ih = im.size
            im = im.crop((int(iw * crop[0]), int(ih * crop[1]), int(iw * crop[2]), int(ih * crop[3])))
            buf = BytesIO(); im.save(buf, format="PNG"); buf.seek(0)
            src = buf; iw, ih = im.size
        else:
            iw, ih = im.size
    ratio = min(mw / iw, mh / ih)
    w, h = iw * ratio, ih * ratio
    x, y = l + (mw - w) / 2, t + (mh - h) / 2
    if border:
        fr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x - 0.02), Inches(y - 0.02), Inches(w + 0.04), Inches(h + 0.04))
        fr.fill.solid(); fr.fill.fore_color.rgb = bg; fr.line.color.rgb = border; fr.line.width = Pt(pt)
    slide.shapes.add_picture(str(src) if isinstance(src, Path) else src, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_chrome(slide, num: int, total: int, act_pill: str, pill_col, title: str, subtitle: str, note_idx: int):
    set_bg(slide)
    for col, x, w in [(C_GREEN, 0.0, 4.45), (C_BLUE, 4.45, 4.45), (C_PURPLE, 8.90, 4.433)]:
        b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0), Inches(w), Inches(0.06))
        b.fill.solid(); b.fill.fore_color.rgb = col; b.line.fill.background()
    add_txt(slide, 0.48, 0.17, 11.0, 0.24, act_pill.upper(), size=9.2, color=pill_col, bold=True, space_after=0)
    add_txt(slide, 0.48, 0.40, 12.37, 0.44, title, size=21.5, color=C_WHITE, bold=True, space_after=0)
    add_txt(slide, 0.48, 0.84, 12.37, 0.28, subtitle, size=10.6, color=C_MUTED, space_after=0)
    fl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.48), Inches(7.09), Inches(12.37), Inches(0.014))
    fl.fill.solid(); fl.fill.fore_color.rgb = C_BORDER; fl.line.fill.background()
    add_txt(slide, 0.48, 7.14, 10.6, 0.24, "AuraRec AI  ·  AlloyDB Express Hackathon  ·  Plain-English Presentation & Voice-Over Kit", size=8.4, color=C_MUTED)
    add_txt(slide, 11.5, 7.14, 1.35, 0.24, f"{num} / {total}", size=9.0, color=C_BLUE_L, bold=True, align=PP_ALIGN.RIGHT)
    slide.notes_slide.notes_text_frame.text = SPEAKER_NOTES[note_idx]


def add_table(slide, rows: list[list[str]], col_widths: list[float], l, t, h,
              font_sz=7.6, hdr_sz=8.2, mono_cols=(0,), accent_col_map=None, center_cols=()):
    ts = slide.shapes.add_table(len(rows), len(col_widths), Inches(l), Inches(t), Inches(sum(col_widths)), Inches(h))
    tb = ts.table
    for ci, cw in enumerate(col_widths):
        tb.columns[ci].width = Inches(cw)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Pt(4.5)
            cell.margin_top = cell.margin_bottom = Pt(2.5)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_CARD2 if ri == 0 else (C_CARD if ri % 2 == 1 else RGBColor(14, 19, 31))
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if ci in center_cols else PP_ALIGN.LEFT
            p.font.name = "Courier New" if (ri > 0 and ci in mono_cols) else "Arial"
            p.font.size = Pt(hdr_sz if ri == 0 else font_sz)
            p.font.bold = (ri == 0 or ci == 0)
            if ri == 0:
                p.font.color.rgb = C_BLUE_L
            elif accent_col_map and ci in accent_col_map:
                col_fn = accent_col_map[ci]
                p.font.color.rgb = col_fn(val) if callable(col_fn) else col_fn
            else:
                p.font.color.rgb = C_TEXT
    return tb


def add_kpi(slide, l, t, w, h, val, lbl, sub="", col=C_GREEN):
    add_rect(slide, l, t, w, h, fill=C_CARD, border=col, pt=1.3, radius=0.10)
    add_txt(slide, l + 0.06, t + 0.07, w - 0.12, 0.34, val, size=18.5, color=col, bold=True, align=PP_ALIGN.CENTER, space_after=0)
    add_txt(slide, l + 0.06, t + 0.41, w - 0.12, 0.21, lbl, size=9.0, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0)
    if sub:
        add_txt(slide, l + 0.06, t + 0.61, w - 0.12, 0.19, sub, size=7.6, color=C_MUTED, align=PP_ALIGN.CENTER, space_after=0)


# ============================================================ BUILD 15-SLIDE PPTX
def build_pptx(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    T = 15

    # 1. TITLE & 5-ACT AGENDA
    s = prs.slides.add_slide(blank); set_bg(s)
    for col, x, w in [(C_GREEN, 0.0, 4.45), (C_BLUE, 4.45, 4.45), (C_PURPLE, 8.90, 4.433)]:
        b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0), Inches(w), Inches(0.08))
        b.fill.solid(); b.fill.fore_color.rgb = col; b.line.fill.background()

    add_rect(s, 0.55, 0.72, 6.45, 0.36, fill=RGBColor(12, 42, 35), border=C_GREEN, pt=1.2, radius=0.5)
    add_txt(s, 0.65, 0.79, 6.25, 0.22, "ALLOYDB EXPRESS HACKATHON  ·  BEST COMBO + FRICTION LOG", size=9.4, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)
    add_txt(s, 0.55, 1.32, 7.2, 0.88, "AuraRec AI", size=54, color=C_WHITE, bold=True)
    add_txt(s, 0.55, 2.24, 7.2, 0.88, "Your Personal AI Stylist, Food Guide\n& Travel Planner — Powered by One Database", size=20, color=C_BLUE_L)
    add_txt(s, 0.55, 3.22, 7.0, 0.78,
            "Instant outfits you can virtually try on, nearby restaurants safe for your allergies,\n"
            "local experiences, online shopping links & automatic trip updates —\n"
            "all built 100% serverless on AlloyDB Express (PostgreSQL 18.4) + Cloud Run.",
            size=11.5, color=C_MUTED)

    add_txt(s, 0.55, 4.22, 7.0, 0.24, "TODAY'S 5-PART WALKTHROUGH", size=9.2, color=C_GREEN_L, bold=True)
    acts = [
        ("1", "User Demo", "Quick look as a\nregular shopper", C_GREEN),
        ("2", "Concept", "Why we built it &\nKitchen Prep idea", C_BLUE),
        ("3", "Architecture", "4 simple serverless\nbuilding blocks", C_BLUE),
        ("4", "AlloyDB Map", "Every feature &\nWHERE it's used", C_PURPLE),
        ("5", "Admin & Live", "Full Top-100, Try-On\n& live SQL lab", C_AMBER),
    ]
    for i, (n, h, sub, col) in enumerate(acts):
        ax = 0.55 + i * 1.44
        add_rect(s, ax, 4.52, 1.35, 1.24, fill=C_CARD, border=col, pt=1.2, radius=0.10)
        add_txt(s, ax + 0.08, 4.62, 1.19, 0.28, f"ACT {n}", size=8.5, color=col, bold=True, align=PP_ALIGN.CENTER, space_after=0)
        add_txt(s, ax + 0.08, 4.88, 1.19, 0.26, h, size=10.2, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0)
        add_txt(s, ax + 0.06, 5.18, 1.23, 0.48, sub, size=7.8, color=C_MUTED, align=PP_ALIGN.CENTER, space_after=1)

    add_rect(s, 0.55, 5.98, 7.11, 0.80, fill=C_CARD2, border=C_BORDER, pt=1.0, radius=0.10)
    add_txt(s, 0.72, 6.08, 6.77, 0.60,
            "LIVE ON GOOGLE CLOUD (us-west1)  ·  Project: pso-query-benchmark  ·  Rev: aurarec-api-00006-jb4\n"
            "6s DB Setup  ·  38.7 ms Instant Reads  ·  gemini-4-neon + 3.1-flash-lite-image  ·  50K Iceberg Rows  ·  $0 Idle",
            size=9.0, color=C_TEXT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_img(s, SHOTS / "aarav_fy_02_on_me.png", 8.02, 0.84, 4.78, 3.60, border=C_GREEN, bg=C_IVORY, pt=1.6, crop=(0.11, 0.04, 0.89, 0.99))
    add_txt(s, 8.02, 4.46, 4.78, 0.22, "Live Consumer View (/for-you): Aarav 1-Tap \"On Me\" Try-On", size=8.0, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)
    add_img(s, SHOTS / "aarav_lb_04_tryon_cognac.png", 8.02, 4.72, 4.78, 2.06, border=C_PURPLE, pt=1.3)
    add_txt(s, 8.02, 6.80, 4.78, 0.20, "Live Admin Lookbook (/lookbook): Before/After + 4 Online Stores", size=7.8, color=C_PURP_L, bold=True, align=PP_ALIGN.CENTER)

    add_txt(s, 0.55, 7.14, 10.6, 0.24, "https://aurarec-api-815285974600.us-west1.run.app  ·  Includes 5 Silent Short Videos for Your Voice-Over", size=8.4, color=C_MUTED)
    add_txt(s, 11.5, 7.14, 1.35, 0.24, f"1 / {T}", size=9.0, color=C_BLUE_L, bold=True, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = SPEAKER_NOTES[0]

    # 2. ACT 1 — USER PERSONA DEMO (/for-you)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 2, T, "Act 1 · Small Demo: Everyday User Persona (/for-you)", C_GREEN_L,
               "Meet Aarav: Simple, Calm Recommendations — Zero Tech Talk",
               "Play short silent video: videos/01_user_persona_demo_silent.mp4 (00:48) — or open live http://127.0.0.1:8080/for-you", 1)
    for i, (fn, cap, col) in enumerate([
        ("aarav_fy_01_review_item.png", "Step 1: One Pick at a Time (89% for you · $310)", C_GREEN),
        ("aarav_fy_02_on_me.png",       "Step 2: Tap \"On Me\" — Aarav Wearing It Live!", C_PURPLE),
        ("aarav_fy_03_todays_plan.png", "Step 3: Today's Plan (SF Wear + Eat + Golden Gate)", C_BLUE),
    ]):
        x = 0.48 + i * 4.18
        add_img(s, SHOTS / fn, x, 1.24, 4.02, 3.74, border=col, bg=C_IVORY, pt=1.5, crop=(0.11, 0.05, 0.89, 0.99))
        add_txt(s, x, 5.01, 4.02, 0.24, cap, size=8.5, color=col, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.48, 5.34, 12.37, 0.50, fill=RGBColor(12, 42, 35), border=C_GREEN, pt=1.2, radius=0.15)
    add_txt(s, 0.68, 5.44, 11.97, 0.30,
            "▶  SHORT VIDEO 1 (SILENT, 00:48):   docs/presentation-kit/videos/01_user_persona_demo_silent.mp4   ·   "
            "In HTML Deck: click Play right on this slide!   (In Google Slides: Insert → Video)",
            size=9.1, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    for i, (h, b, col) in enumerate([
        ("Clean Decisions", "Skip, Save, Love, or Shop Online — no confusing charts or scores.", C_GREEN),
        ("Instant \"On Me\"", "Flip any outfit onto your own photo right inside the card (255 ms).", C_PURPLE),
        ("Browse & Saved Bag", "Clean photo wall + packing bag that totals wardrobe cost ($310).", C_BLUE),
        ("Going Somewhere?", "3-field trip sheet (city + dates) updates all picks for trip weather.", C_AMBER),
    ]):
        x = 0.48 + i * 3.12
        add_rect(s, x, 5.96, 2.99, 0.98, fill=C_CARD, border=col, pt=1.1, radius=0.09)
        add_txt(s, x + 0.12, 6.04, 2.75, 0.22, h, size=9.6, color=col, bold=True)
        add_txt(s, x + 0.12, 6.28, 2.75, 0.60, b, size=8.2, color=C_TEXT)

    # 3. ACT 2 — CONCEPT & DESIGN STORY
    s = prs.slides.add_slide(blank)
    add_chrome(s, 3, T, "Act 2 · Concept Based on Design", C_BLUE_L,
               "The Problem & Our Design: 5 Disconnected Systems → 1 Smart Engine",
               "One friendly assistant for What to Wear + Where to Eat + What to Do — with three views built for three audiences.", 2)
    add_img(s, IMG / "before-after-consolidation.jpg", 0.48, 1.24, 7.75, 4.46, border=C_BORDER, pt=1.3)
    add_txt(s, 0.48, 5.73, 7.75, 0.22, "▲ Normally needs 5 separate tools (Vector DB + Search + Maps + Warehouse ETL + AI Glue) → Now 1 AlloyDB Express DB!", size=8.0, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)

    # Right stack: 3-audience design + privacy
    add_txt(s, 8.42, 1.22, 4.43, 0.24, "ONE BACKEND · THREE AUDIENCE EXPERIENCES", size=9.0, color=C_GREEN_L, bold=True)
    for i, (tag, title, desc, col) in enumerate([
        ("/for-you", "1. Everyday Shopper", "Warm, calm, zero jargon. Review 1 pick at a time, tap 'On Me', plan tonight's outfit + dinner + event.", C_GREEN),
        ("/lookbook", "2. Admin & Power User", "4 saved profiles, full Top-100 list, Before/After Try-On, 3 AI model picker, 4 store links, travel & audit log.", C_PURPLE),
        ("/", "3. Live Engineer Studio", "Real-time AI sandbox showing exact SQL queries, EXPLAIN plans, Smart Batching & 50K Iceberg history.", C_BLUE),
        ("PRIVACY", "Responsible AI by Design", "No creepy biometric scoring! Tone → seasonal color palette (Warm Autumn); height/weight → fit tips. Studio photos are not stored.", C_AMBER),
    ]):
        yy = 1.52 + i * 1.10
        add_rect(s, 8.42, yy, 4.43, 0.99, fill=C_CARD, border=col, pt=1.2, radius=0.09)
        add_txt(s, 8.58, yy + 0.09, 1.15, 0.22, tag, size=8.4, color=col, bold=True, font="Courier New")
        add_txt(s, 9.72, yy + 0.08, 3.02, 0.24, title, size=10.2, color=C_WHITE, bold=True)
        add_txt(s, 8.58, yy + 0.35, 4.12, 0.58, desc, size=8.1, color=C_MUTED, space_after=1.5)

    for i, (v, l, sub, col) in enumerate([
        ("5 → 1", "Unified Database", "Zero syncing headaches", C_GREEN),
        ("6 sec", "Setup Time", "3s cluster + 3s primary", C_BLUE),
        ("120", "Curated Items", "Dress, food & activities", C_PURPLE),
        ("$0 idle", "Auto-Pause Cost", "Only pay when active", C_AMBER),
    ]):
        add_kpi(s, 0.48 + i * 3.12, 6.06, 2.98, 0.86, v, l, sub, col=col)

    # 4. ACT 2 — KEY DESIGN INSIGHT (KITCHEN PREP ANALOGY)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 4, T, "Act 2 · Core Design Insight (Plain English)", C_BLUE_L,
               "The \"Restaurant Kitchen\" Pattern: Making AI 600× Faster for Shoppers",
               "Instead of making users wait 23 seconds for live AI on every visit, prep their Top 100 in the background!", 3)
    add_img(s, KIT_IMG / "precompute_vs_realtime_diagram.png", 0.45, 1.20, 12.43, 5.76, border=C_GREEN, pt=1.3)

    # 5. ACT 3 — ARCHITECTURE DESIGN (4 SIMPLE BUILDING BLOCKS)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 5, T, "Act 3 · Architecture Design (100% Serverless in us-west1)", C_BLUE_L,
               "Four Simple Building Blocks — Zero Servers to Manage, $0 When Idle",
               "Everything lives in the same Google Cloud region (us-west1) for fast speed, strong security, and zero cross-region fees.", 4)
    add_img(s, IMG / "architecture-diagram.jpg", 0.48, 1.22, 12.37, 4.18, border=C_BLUE, pt=1.3)
    blocks = [
        ("1 · FRONT DOOR", "Google Cloud Run", "Hosts all 3 web pages + 24 APIs.\nScales up automatically & sleeps\nto 0 instances when nobody visits.\n(rev aurarec-api-00006-jb4)", C_GREEN),
        ("2 · BRAIN & MEMORY", "AlloyDB Express (PG 18.4)", "Provisioned in 6 sec · auto-pauses.\nHolds live data, vector search,\nGPS maps & runs AI inside SQL.\n1.2 ms encrypted mTLS tunnel.", C_BLUE),
        ("3 · HISTORY SHELF", "Cloud Storage (Iceberg)", "50,000 past visitor events stored\nas compressed Parquet files.\nRead directly — ZERO ETL copy!\nLocked with per-cluster IAM.", C_PURPLE),
        ("4 · EYES & FITTING ROOM", "Vertex AI (Global)", "gemini-4-neon reads photo colors.\n3.1-flash-lite-image does Try-On.\ngemini-embedding-2 matches vibes.\nLive weather via Open-Meteo.", C_AMBER),
    ]
    for i, (tag, h, b, col) in enumerate(blocks):
        x = 0.48 + i * 3.12
        add_rect(s, x, 5.52, 2.98, 1.42, fill=C_CARD, border=col, pt=1.2, radius=0.09)
        add_txt(s, x + 0.12, 5.60, 2.74, 0.20, tag, size=8.0, color=col, bold=True, space_after=0)
        add_txt(s, x + 0.12, 5.80, 2.74, 0.24, h, size=10.2, color=C_WHITE, bold=True, space_after=1)
        add_txt(s, x + 0.12, 6.06, 2.74, 0.80, b, size=8.0, color=C_MUTED, space_after=1.8)

    # 6. ACT 3 — END-TO-END DATA FLOW + WHAT LIVES WHERE
    s = prs.slides.add_slide(blank)
    add_chrome(s, 6, T, "Act 3 · End-to-End Data Flow & Storage Design", C_BLUE_L,
               "How a Recommendation Is Built — And What Lives in AlloyDB vs. Iceberg",
               "Clear separation: fast everyday data inside AlloyDB, big historical archives outside in Cloud Storage — joined live!", 5)
    add_img(s, IMG / "recommendation-pipeline.jpg", 0.48, 1.22, 12.37, 3.60, border=C_BORDER, pt=1.2)

    # Two side-by-side "What Lives Where" cards
    add_rect(s, 0.48, 4.96, 6.60, 1.98, fill=C_CARD, border=C_GREEN, pt=1.3, radius=0.09)
    add_txt(s, 0.66, 5.06, 6.24, 0.24, "INSIDE ALLOYDB EXPRESS (9 Live Everyday Tables — Fast Read/Write)", size=9.6, color=C_GREEN_L, bold=True)
    add_txt(s, 0.66, 5.34, 3.05, 1.50,
            "• catalog_items (120 items)\n  50 outfits, 46 foods, 24 activities,\n  86 photos + 4 store links each\n"
            "• user_profiles (4 saved users)\n  Demographics, colors & portraits\n"
            "• user_travel_plans (10 trips)\n  Home + upcoming cities & weather",
            size=8.2, color=C_TEXT, space_after=2.0)
    add_txt(s, 3.76, 5.34, 3.16, 1.50,
            "• user_precomputed_recommendations\n  1,000 ranked rows (10 × Top 100!)\n"
            "• virtual_tryon_history (6 cached)\n  Saved Try-On renders (also in GCS)\n"
            "• recommendation_batch_jobs + events\n  Every batch EXPLAIN, click, store link\n  & live user_feedback (+ sentiment!)",
            size=8.2, color=C_TEXT, space_after=2.0)

    add_rect(s, 7.26, 4.96, 5.59, 1.98, fill=C_CARD, border=C_BLUE, pt=1.3, radius=0.09)
    add_txt(s, 7.44, 5.06, 5.23, 0.24, "IN CLOUD STORAGE / APACHE ICEBERG (Zero-Copy History)", size=9.6, color=C_BLUE_L, bold=True)
    add_txt(s, 7.44, 5.34, 5.23, 1.50,
            "• iceberg_user_interactions — 50,000 rows (1.0 MB Parquet)\n  Past clicks, views, likes & purchases by city, age group & season.\n\n"
            "• iceberg_regional_trends — 1,560 rows (39 KB Parquet)\n  What styles & cuisines are surging (e.g., +56.5% Austin winter!).\n\n"
            "• WHY KEEP IT IN ICEBERG?  Cheap object storage, shared across\n  analytics teams — AlloyDB reads it live with ZERO copy pipelines!",
            size=8.2, color=C_TEXT, space_after=1.8)

    # 7. ACT 4 — ALLOYDB FEATURES VISUAL MASTER MAP (1..9 PINS!)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 7, T, "Act 4 · AlloyDB Express Features — Visual Overview (1 of 4)", C_PURP_L,
               "Where Every AlloyDB Feature Shows Up on the Actual Screens",
               "Follow pins 1–9 from what the user touches straight down to the exact PostgreSQL 18 / AlloyDB feature powering it.", 6)
    add_img(s, KIT_IMG / "alloydb_feature_map_visual.png", 0.45, 1.19, 12.43, 5.79, border=C_PURPLE, pt=1.3)

    # 8. ACT 4 — FEATURE DEEP-DIVE 1/3: AI SEARCH & LOCATION
    s = prs.slides.add_slide(blank)
    add_chrome(s, 8, T, "Act 4 · AlloyDB Feature Deep-Dive (2 of 4) — Smart Search & Location", C_GREEN_L,
               "AI Search + GPS: Finding the Right Outfit, Meal & Activity Every Time",
               "Track 1: Four search capabilities combined inside a single SQL query — zero external search engine needed!", 7)
    rows8 = [
        ["AlloyDB Feature", "What It Does (Plain English)", "Everyday Analogy", "EXACT Place Used in AuraRec", "Live Proof / Speed"],
        ["alloydb_scann\n(USING scann cosine\n+ inline filtering)", "Searches catalog by MEANING & VIBE — finds 'emerald silk-linen wrap' even if you type 'breezy rooftop outfit'.", "A sharp boutique stylist who gets your vibe, not just exact words.", "• /for-you & /lookbook Top-100 rank\n• / Hybrid Search tab ('ScaNN cos %')\n• Table: catalog_items.embedding", "768-dim MRL vectors\nSub-ms index scan\n120 / 120 embedded"],
        ["ai.text_embedding()\n(gemini-embedding-2)", "Turns a user's profile, notes, or search query into 768 numbers capturing meaning — right inside SQL.", "Translating English taste notes into GPS coordinates on a 'style map'.", "• Runs automatically on Search, Live Recommend & Future Travel build\n• SQL helper: embed_text_768()", "207 ms warm\nin-SQL call\n(0 external pipeline)"],
        ["ai.image_embedding()\n(gemini-embedding-2)", "Turns an uploaded RAW PHOTO into the EXACT SAME 768-number space as catalog text — picture-to-text match!", "Showing a photo on your phone to a friend who spots matching clothes.", "• / Recommend Studio photo dropzone\n• POST /api/v1/recommend/upload\n• Matches colors, texture & silhouette", "5.76s full photo\n+ Vision + RRF +\nIceberg + PostGIS"],
        ["pg_textsearch\nNative BM25\n(<@> operator)", "Precision keyword search so exact words like 'linen', 'Thai', 'velvet', or 'gluten-free' are NEVER overlooked.", "The alphabetical index in the back of a cookbook.", "• / Hybrid Search ('BM25' badge)\n• /lookbook Top-100 scoring\n• Index: idx_catalog_bm25", "Built into PG 18!\nReplaces separate\nElasticsearch cluster"],
        ["3-Way RRF Fusion\n(Reciprocal Rank\nFusion in SQL)", "Blends Text Meaning + Photo Meaning + Exact Keywords into ONE fair final rank without weird scaling bugs.", "Combining 3 Olympic judges' rankings into one fair gold-medal score.", "• Powers '89% for you' on /for-you\n• Powers #1–#100 on /lookbook\n• Shown in / Live SQL EXPLAIN", "492 ms HTTP\n(397.8 ms DB warm)\n1 single SQL query!"],
        ["PostGIS 3.6.4\n(GEOGRAPHY + GiST\nST_DWithin/Distance)", "Exact Earth-curved GPS radius search and distance calculation in kilometers from user's latitude & longitude.", "A built-in Google Maps tape measure right inside the database.", "• '1.51 km · East Austin' card badges\n• 'Local Only' filter pill on /lookbook\n• 6 US hubs + 13 global trip presets", "Exact WGS84 km\nInstant GiST spatial\nindex filtering"],
    ]
    add_table(s, rows8, [2.05, 3.00, 2.22, 3.20, 1.90], 0.48, 1.24, 4.78, font_sz=8.0, hdr_sz=8.6,
              mono_cols=(0,), accent_col_map={0: C_GREEN_L, 2: C_AMBER_L, 4: C_BLUE_L})

    add_rect(s, 0.48, 6.14, 12.37, 0.78, fill=C_CODE, border=C_GREEN, pt=1.1, radius=0.08)
    add_txt(s, 0.68, 6.22, 11.97, 0.62,
            "PLAIN-ENGLISH SQL EXAMPLE  —  Everything Above Happens in ONE Query (No App Glue Needed!):\n"
            "  • Meaning score:  embedding <=> ai.text_embedding('gemini-embedding-2', query)    "
            "• Photo score:  embedding <=> ai.image_embedding('gemini-embedding-2', photo)\n"
            "  • Keyword score:  search_document <@> to_bm25query(query, 'idx_catalog_bm25')     "
            "• GPS distance: ST_Distance(location, ST_MakePoint(lon, lat)::geography) / 1000.0",
            size=8.3, color=C_GREEN_L, font="Courier New", space_after=1.8)

    # 9. ACT 4 — FEATURE DEEP-DIVE 2/3: AI FUNCTIONS + SMART BATCHING + GEMINI 4
    s = prs.slides.add_slide(blank)
    add_chrome(s, 9, T, "Act 4 · AlloyDB Feature Deep-Dive (3 of 4) — Built-In AI Brain & Smart Batching", C_PURP_L,
               "7 AI Functions Inside SQL + Smart Batching (25× Lower Cost!)",
               "Track 2: The database itself reads notes, blocks allergens, ranks matches & explains why — using the right model for each job.", 8)
    rows9 = [
        ["SQL AI Function", "Plain-English Job", "EXACT Screen & Button Where Used", "Model & Speed"],
        ["ai.extract()", "Reads messy text ('love spicy Thai, NO peanuts!') → clean JSON tags.", "/ Studio Persona pill strip (avoid_allergens, colors)", "In-SQL · preview"],
        ["ai.classify()", "Sorts free text into fixed labels ('Smart Casual', 'Spicy/Bold').", "/ Studio style badges & Catalog Enrichment tab", "gemini-4-neon: 4.38s"],
        ["ai.if()  ★", "Strict YES/NO check: 'Safe for nut allergy? Good for 47°F?'", "✓ AI Verified badge · /lookbook Top-100 & Smart Batch Lab", "797 ms scalar · 25× batch"],
        ["ai.rank()", "Holistic 1–10 score weighing color season, fit, weather & hobbies.", "/ Studio 'ai.rank 9.5/10' · Hybrid Search toggle", "610 ms (3.5) / 5.2s (4)"],
        ["ai.generate()", "Writes a friendly 3-sentence evening itinerary & why-it-fits notes.", "/ Studio 'Personalized Day Plan' green banner", "gemini-4-neon: 5.03s"],
        ["ai.analyze_sentiment()", "Reads feedback text → 'positive', 'neutral', or 'negative'.", "Click 👍 Like on any card → instant toast + saved DB", "771 ms end-to-end"],
        ["ai.summarize()", "Writes crisp 12-word marketing taglines for catalog items.", "/ Smart Batching tab → 'Run In-DB AI Enrichment'", "4.80s (3 fns × 2 rows)"],
    ]
    add_table(s, rows9, [1.80, 2.85, 2.72, 1.50], 0.48, 1.24, 4.18, font_sz=7.7, hdr_sz=8.2,
              mono_cols=(0,), accent_col_map={0: C_PURP_L, 3: C_BLUE_L})

    # Right panel: Bus vs Taxi Smart Batching + Tiered Gemini 4 box
    add_rect(s, 9.54, 1.24, 3.31, 2.38, fill=RGBColor(27, 21, 50), border=C_PURPLE, pt=1.4, radius=0.09)
    add_txt(s, 9.70, 1.34, 2.99, 0.24, "🚌 SMART BATCHING ANALOGY", size=9.4, color=C_PURP_L, bold=True)
    add_txt(s, 9.70, 1.60, 2.99, 1.90,
            "Without Smart Batching:\n"
            "  100 items = 100 separate taxis!\n"
            "  (Planner cost: ~12,500,000)\n\n"
            "With 1 Flag ON (enable_ai_function_acceleration):\n"
            "  100 items = 1 single bus!\n"
            "  Custom Scan (AIFunctionApply)\n"
            "  (Planner cost: 500,045 → 25× LOWER!)\n\n"
            "Zero SQL changes! Used to precompute\n"
            "offline Top-100 lists (and proven 1.51×\n"
            "faster wall-clock at 50 rows!).",
            size=8.0, color=C_TEXT, space_after=1.2)

    add_rect(s, 9.54, 3.74, 3.31, 1.68, fill=RGBColor(12, 36, 31), border=C_GREEN, pt=1.3, radius=0.09)
    add_txt(s, 9.70, 3.84, 2.99, 0.22, "SMART COST-TIERED MODELS", size=9.0, color=C_GREEN_L, bold=True)
    add_txt(s, 9.70, 4.10, 2.99, 1.24,
            "ZERO old Gemini 2.5 anywhere!\n"
            "• gemini-4-neon: $3/$15 (ACTIVE)\n"
            "  25% cheaper than deprecated\n"
            "  gemini-4-argon ($4/$20)!\n"
            "• gemini-4-hydrogen: $1.50/$7.50\n"
            "  (verified drop-in cheaper option)\n"
            "• 3.5-flash-lite: 797 ms fast SQL\n"
            "• 3.1-flash-lite-image: 3.71s Try-On",
            size=7.9, color=C_TEXT, space_after=1.2)

    # Bottom visual strip: Try-On model comparison + Adaptive Batching rule
    add_rect(s, 0.48, 5.56, 12.37, 1.36, fill=C_CARD, border=C_AMBER, pt=1.1, radius=0.09)
    add_txt(s, 0.68, 5.66, 11.97, 0.22, "HOW WE KEPT BOTH SPEED & ACCURACY HIGH (2 REAL ENGINEERING CHOICES)", size=9.1, color=C_AMBER_L, bold=True)
    add_txt(s, 0.68, 5.93, 5.85, 0.90,
            "1. Adaptive Smart Batching (Speed Trick):\n"
            "   • Small live lookups (≤ 25 items): run direct warm scalar calls (~0.8s each).\n"
            "   • Bulk offline scans (> 25 items, e.g. Top-100 prep): turn ON AIFunctionApply.\n"
            "   • Result: Live combo dropped 153s → 23.1s; 100-row batch cost dropped 25×!",
            size=8.2, color=C_TEXT, space_after=2.0)
    add_txt(s, 6.75, 5.93, 5.90, 0.90,
            "2. Virtual Try-On Model Upgrade (3.1× Faster!):\n"
            "   • Old gemini-2.5-flash-image (removed): 11.4s avg wait.\n"
            "   • New default gemini-3.1-flash-lite-image: 3.71s raw (255 ms from cache!).\n"
            "   • Live 3-model picker in /lookbook: Lite (3.7s) · HD (8.1s) · Nano Banana 3 (15.3s).",
            size=8.2, color=C_TEXT, space_after=2.0)

    # 10. ACT 4 — FEATURE DEEP-DIVE 3/3: DIRECT APACHE ICEBERG & EXPRESS SERVERLESS
    s = prs.slides.add_slide(blank)
    add_chrome(s, 10, T, "Act 4 · AlloyDB Feature Deep-Dive (4 of 4) — Zero-Copy History & Serverless", C_BLUE_L,
               "Direct Apache Iceberg, Columnar Engine & Auto-Pausing Express",
               "Track 3: Read 50,000 historical visits straight from Cloud Storage — like reading a library book instead of photocopying it!", 9)
    add_img(s, IMG / "iceberg-htap-diagram.jpg", 0.48, 1.24, 6.18, 3.72, border=C_BLUE, pt=1.3)
    add_txt(s, 0.48, 4.99, 6.18, 0.22, "▲ Zero-ETL: Cloud Storage Parquet → 400 MB Columnar Engine → Live OLTP Tables", size=8.0, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)

    rows10 = [
        ["AlloyDB Feature", "Plain-English Analogy", "WHERE Used in AuraRec", "Live Result"],
        ["Direct Iceberg\n(USING iceberg)", "Read a 50,000-page library book on the shelf — ZERO photocopying / ETL!", "• '+56.5% Surging' trend badges\n• '72% cohort CTR' on cards\n• Future-travel popularity boost\n• / Iceberg HTAP tab", "50,000 events\n+ 1,560 trends\n513 ms COUNT(*)"],
        ["Columnar Engine\n(400 MB cache)", "Scan ONLY the 2 spreadsheet columns you need instead of every page.", "• Runs automatically on Iceberg reads\n• Live 3-way join: Iceberg + catalog_items + user_feedback", "301.5 ms agg\n583.7 ms live\n3-way join!"],
        ["Express Auto-Pause\n& 6s Provisioning", "Like a smart light switch — turns on fast, shuts off to $0 when room is empty.", "• Entire database backing all 3 live web apps & 24 APIs\n• Smooth upgrade path to HA AlloyDB", "3s cluster +\n3s primary\n$0 idle"],
        ["AlloyDB Connector\n(mTLS Pool)", "Encrypted private security badge — no public IP firewall holes needed.", "• Every single Cloud Run → DB query\n• Password in Secret Manager\n• Async offload fixed stall (F18)", "1.2 ms warm\nconnect time\n0 static IPs"],
    ]
    add_table(s, rows10, [1.52, 1.72, 1.74, 1.07], 6.80, 1.24, 3.96, font_sz=7.4, hdr_sz=7.9,
              mono_cols=(0,), accent_col_map={0: C_BLUE_L, 1: C_AMBER_L, 3: C_GREEN_L})

    # Bottom takeaway comparison bar
    add_rect(s, 0.48, 5.36, 12.37, 1.56, fill=C_CARD, border=C_BLUE, pt=1.2, radius=0.09)
    add_txt(s, 0.68, 5.47, 11.97, 0.24, "REAL EXAMPLE: WHAT HAPPENS WHEN AARAV OPENS HIS AUSTIN SUMMIT TRIP (1 SINGLE LIVE QUERY!)", size=9.4, color=C_BLUE_L, bold=True)
    steps_10 = [
        ("1. Iceberg (GCS)", "Checks 50,000 past visits\nfor 'Austin + spring + age 25–34'\n(890 cohort events, 0 ETL!)", C_BLUE),
        ("2. Live Catalog", "Joins with 120 items,\nphotos, prices & 4 online\nstore links in AlloyDB", C_GREEN),
        ("3. Live Feedback", "Joins with Aarav's likes &\nsaves made 2 seconds ago\n(+ ai.analyze_sentiment)", C_AMBER),
        ("4. Result on Screen", "Shows '+26% to +56.5%'\ntrend lift & boosts local hits\nin 583.7 ms!", C_PURPLE),
    ]
    for i, (h, b, col) in enumerate(steps_10):
        bx = 0.68 + i * 3.04
        add_rect(s, bx, 5.79, 2.78, 0.98, fill=C_CARD2, border=col, pt=1.1, radius=0.09)
        add_txt(s, bx + 0.10, 5.87, 2.58, 0.22, h, size=9.0, color=col, bold=True, align=PP_ALIGN.CENTER)
        add_txt(s, bx + 0.10, 6.11, 2.58, 0.60, b, size=7.8, color=C_TEXT, align=PP_ALIGN.CENTER, space_after=1.4)
        if i < 3:
            add_txt(s, bx + 2.77, 6.08, 0.28, 0.34, "→", size=16, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)

    # 11. ACT 5A — FULL ADMIN DEMO: TOP-100 LOOKBOOK & VIRTUAL TRY-ON
    s = prs.slides.add_slide(blank)
    add_chrome(s, 11, T, "Act 5 · Full Admin Demo (Part A) — Storefront & Virtual Try-On (/lookbook)", C_PURP_L,
               "Precomputed Top-100, Before/After Virtual Try-On & Shopping Links",
               "Play short silent video: videos/02_admin_lookbook_tryon_silent.mp4 (00:58) — or demo live on /lookbook", 10)
    add_img(s, SHOTS / "aarav_lb_04_tryon_cognac.png", 0.48, 1.24, 6.60, 4.10, border=C_PURPLE, pt=1.5)
    add_txt(s, 0.48, 5.36, 6.60, 0.21, "▲ Aarav Cognac Suede Try-On: gemini-3.1-flash-lite-image + 3-model picker + +26.4% Iceberg + 4 online stores", size=7.8, color=C_PURP_L, bold=True, align=PP_ALIGN.CENTER)

    add_img(s, SHOTS / "aarav_lb_06_gallery.png", 7.24, 1.24, 5.61, 1.94, border=C_GREEN, pt=1.2)
    add_txt(s, 7.24, 3.19, 5.61, 0.19, "▲ Aarav's 4-Look Saved Try-On Gallery (AlloyDB + GCS · 29 ms DB)", size=7.5, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)
    add_img(s, SHOTS / "aarav_lb_05_tryon_olive.png", 7.24, 3.40, 2.74, 1.94, border=C_BLUE, pt=1.2)
    add_txt(s, 7.24, 5.36, 2.74, 0.21, "▲ Olive Field Jacket (92%)", size=7.4, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)
    add_img(s, SHOTS / "aarav_lb_03_ranked_100.png", 10.11, 3.40, 2.74, 1.94, border=C_AMBER, pt=1.2)
    add_txt(s, 10.11, 5.36, 2.74, 0.21, "▲ Ranked #1–#100 (45 ms)", size=7.4, color=C_AMBER_L, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.48, 5.65, 12.37, 0.44, fill=RGBColor(28, 22, 52), border=C_PURPLE, pt=1.2, radius=0.15)
    add_txt(s, 0.65, 5.73, 12.03, 0.28,
            "▶  SHORT VIDEO 2 (SILENT, 00:58):   videos/02_admin_lookbook_tryon_silent.mp4   ·   "
            "0:04 Aarav SF (29 ms)  |  0:13 Cards+Links  |  0:21 Ranked 100  |  0:29 Cognac Try-On  |  0:41 4-Look Gallery  |  0:49 Olive Jacket",
            size=8.4, color=C_PURP_L, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    for i, (v, l, col) in enumerate([
        ("29 ms DB", "Aarav SF Home Top-100 read", C_GREEN),
        ("1,000 Rows", "4 profiles × 10 travel contexts", C_BLUE),
        ("4 Try-Ons", "All gemini-3.1-flash-lite-image", C_PURPLE),
        ("4 Store Links", "Google Shop · Nordstrom · BR · Amazon", C_AMBER),
    ]):
        add_kpi(s, 0.48 + i * 3.12, 6.20, 2.98, 0.74, v, l, "", col=col)

    # 12. ACT 5B — FULL ADMIN DEMO: TRAVEL SWITCH & AUDIT LOG
    s = prs.slides.add_slide(blank)
    add_chrome(s, 12, T, "Act 5 · Full Admin Demo (Part B) — Future Travel & Audit Log (/lookbook)", C_BLUE_L,
               "Location Switching, Future Travel Recompute & Full Recorded Audit",
               "Play short silent video: videos/03_admin_travel_and_audit_silent.mp4 (00:38) — every click, trip & batch job is recorded!", 11)
    for i, (fn, cap, col) in enumerate([
        ("aarav_lb_07_austin_trip.png",  "1. Austin Summit Trip (66°F · 890 Iceberg Events)", C_GREEN),
        ("aarav_lb_08_travel_modal.png", "2. Plan Future Travel (Tokyo / GPS · ~944 ms warm)", C_BLUE),
        ("aarav_lb_09_audit.png",        "3. Aarav's Audit Log (300 rows · 3 jobs · 20 ms DB!)", C_AMBER),
    ]):
        x = 0.48 + i * 4.18
        add_img(s, SHOTS / fn, x, 1.26, 4.02, 3.64, border=col, pt=1.4)
        add_txt(s, x, 4.94, 4.02, 0.24, cap, size=8.4, color=col, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.48, 5.29, 12.37, 0.46, fill=RGBColor(11, 31, 48), border=C_BLUE, pt=1.2, radius=0.15)
    add_txt(s, 0.65, 5.38, 12.03, 0.28,
            "▶  SHORT VIDEO 3 (SILENT, 00:38):   videos/03_admin_travel_and_audit_silent.mp4   ·   "
            "0:04 SF Home (47°F · 29 ms)  |  0:11 Austin Summit (66°F)  |  0:20 Plan Tokyo/GPS  |  0:29 Audit Log (20 ms)",
            size=8.5, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    for i, (h, b, col) in enumerate([
        ("Automatic Weather", "Live weather for today, 14-day forecast for upcoming trips & seasonal climate for far-out dates.", C_GREEN),
        ("2 Refresh Speeds", "Fast HTAP (913 ms–1.38s) or full 100-row Smart-Batch AI (AIFunctionApply, 25× lower cost).", C_PURPLE),
        ("100% Audited in DB", "Every batch job + EXPLAIN, Try-On render, photo click & outbound retailer click saved in AlloyDB.", C_AMBER),
    ]):
        x = 0.48 + i * 4.18
        add_rect(s, x, 5.88, 4.02, 1.04, fill=C_CARD, border=col, pt=1.1, radius=0.09)
        add_txt(s, x + 0.14, 5.97, 3.74, 0.23, h, size=9.8, color=col, bold=True)
        add_txt(s, x + 0.14, 6.23, 3.74, 0.62, b, size=8.3, color=C_TEXT)

    # 13. ACT 5C & 5D — ONLINE LIVE STUDIO, SMART BATCHING, ICEBERG & API
    s = prs.slides.add_slide(blank)
    add_chrome(s, 13, T, "Act 5 · Online Live Demo — Real-Time Studio, Smart Batching & 50K Iceberg (/, /docs)", C_AMBER_L,
               "Full Under-the-Hood Live System: SQL Trace, EXPLAIN & 24 APIs",
               "Play Videos 4 & 5 (or click live at http://127.0.0.1:8080/ via scripts/local_proxy.py — zero 403 errors!)", 12)
    quad = [
        ("03_recommend_persona_and_dress.png", "Live Real-Time Combo (23.14s · Photo + AI + Weather)", C_GREEN),
        ("08_smart_batching_explain.png",      "Smart Batching ON vs OFF (AIFunctionApply 12.5× / 25×)", C_PURPLE),
        ("10_iceberg_htap_trends.png",         "Direct Iceberg: 50K GCS Rows · 583.7 ms 3-Way Join", C_BLUE),
        ("12_openapi_swagger.png",             "24 Documented OpenAPI 3.1 REST Endpoints (/docs)", C_AMBER),
    ]
    for i, (fn, cap, col) in enumerate(quad):
        r, c = divmod(i, 2)
        x = 0.48 + c * 6.27
        y = 1.24 + r * 2.18
        add_img(s, SHOTS / fn, x, y, 6.10, 1.88, border=col, pt=1.2)
        add_txt(s, x, y + 1.90, 6.10, 0.21, f"▲ {cap}", size=7.8, color=col, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.48, 5.66, 6.10, 0.56, fill=RGBColor(12, 42, 35), border=C_GREEN, pt=1.2, radius=0.12)
    add_txt(s, 0.62, 5.74, 5.82, 0.40,
            "▶ VIDEO 4 (00:54): videos/04_live_realtime_studio_silent.mp4\nPhoto Upload · Live AI · Food PostGIS · SQL Trace · Hybrid Search",
            size=8.1, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 6.75, 5.66, 6.10, 0.56, fill=RGBColor(42, 30, 13), border=C_AMBER, pt=1.2, radius=0.12)
    add_txt(s, 6.89, 5.74, 5.82, 0.40,
            "▶ VIDEO 5 (00:50): videos/05_live_smart_batch_and_iceberg_silent.mp4\nSmart Batching · AI Enrich · 50K Iceberg · 8 Extensions · 24 APIs",
            size=8.1, color=C_AMBER_L, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.48, 6.32, 12.37, 0.60, fill=C_CODE, border=C_BLUE, pt=1.1, radius=0.10)
    add_txt(s, 0.68, 6.41, 11.97, 0.42,
            "SWITCH TO LIVE DEMO:   .venv/bin/python scripts/local_proxy.py   →   "
            "http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs\n"
            "Cloud Run (us-west1): https://aurarec-api-815285974600.us-west1.run.app   ·   "
            "Note: Studio / screenshots show initial live capture (90 items); live rev 00006 serves 120 items + gemini-4-neon.",
            size=7.9, color=C_BLUE_L, font="Courier New", align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # 14. VERIFIED BENCHMARKS + PLAIN-ENGLISH FRICTION LOG (18 FINDINGS)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 14, T, "Hackathon Proof · Verified Benchmarks & Category 5 Friction Log (18 Findings)", C_GREEN_L,
               "Real Cloud Measurements + 18 Verified Findings Shared With Engineering",
               "Zero guessed numbers — every latency measured live on AlloyDB Express PG 18.4 & Cloud Run rev 00006-jb4.", 13)
    add_img(s, IMG / "live-benchmarks-chart.png", 0.48, 1.22, 12.37, 3.38, border=C_BORDER, pt=1.2)

    add_txt(s, 0.48, 4.68, 12.37, 0.22, "TOP 5 HIGHLIGHTS FROM FRICTION_LOG.md  (18 TOTAL: 1 CRITICAL · 6 HIGH · 7 MEDIUM · 4 LOW — IN PLAIN ENGLISH!)", size=8.6, color=C_AMBER_L, bold=True)
    rows14 = [
        ["ID", "Level", "What We Hit (Plain English)", "How We Worked Around It"],
        ["F14", "CRITICAL", "Force-loading Iceberg into memory hung the 1-vCPU database & stalled restart (state stayed 'READY').", "Skip force-load — normal SELECT already uses Columnar Engine (301 ms)!"],
        ["F16", "HIGH", "AlloyDB's model list only showed deprecated gemini-4-argon ($4/$20), hiding cheaper GA neon ($3/$15) & hydrogen ($1.50/$7.50).", "Called gemini-4-neon directly (works with zero setup!) → saved 25%."],
        ["F5", "HIGH", "Smart Batching has a fixed ~20s startup delay whether checking 6 or 50 rows (<1s actual AI work!).", "Adaptive rule: direct calls ≤25 rows; Smart Batching for bulk / Top-100."],
        ["F4/F12", "HIGH", "Embeddings ignored 768-size limit (returned 3072); Iceberg needed the per-cluster SA, not the project SA.", "768-dim Matryoshka SQL helper; auto-discovered cluster SA in script."],
        ["F17/F18", "MEDIUM", "Gemini 4 empty text on tiny token limit; sync DB calls stalled async web server (2.99s cached Try-On).", "Added thinking_level=LOW + asyncio.to_thread + LRU → 255 ms (11× faster!)."],
    ]
    add_table(s, rows14, [0.85, 0.96, 6.20, 4.36], 0.48, 4.93, 1.98, font_sz=7.6, hdr_sz=8.0,
              mono_cols=(0,), center_cols=(0, 1),
              accent_col_map={1: lambda v: C_RED if v == "CRITICAL" else (C_AMBER_L if v == "HIGH" else C_BLUE_L), 3: C_GREEN_L})

    # 15. WRAP-UP, BUSINESS VALUE & Q&A
    s = prs.slides.add_slide(blank)
    add_chrome(s, 15, T, "Summary · Real-World Business Impact & Live Q&A", C_GREEN_L,
               "One Database. Zero ETL. $0 Idle. — Ready for Real Customers!",
               "Prototype in 6 seconds on AlloyDB Express, then upgrade smoothly to enterprise HA AlloyDB with zero code rewrites.", 14)

    for i, (v, l, sub, col) in enumerate([
        ("6 sec", "DB Creation", "Instant Express spin-up", C_BLUE),
        ("38.7 ms", "Top-100 Read", "~600× faster than live AI", C_GREEN),
        ("25×", "Lower Batch Cost", "100-row AIFunctionApply", C_PURPLE),
        ("584 ms", "50K Iceberg Join", "Zero ETL copy jobs", C_BLUE),
        ("$0 idle", "Serverless Bill", "Auto-pause + Cloud Run 0", C_AMBER),
    ]):
        add_kpi(s, 0.48 + i * 2.50, 1.32, 2.35, 0.96, v, l, sub, col=col)

    val_cards = [
        ("🛍  Retail & Fashion Brands", "Shoppers see outfits ON THEMSELVES in seconds (3.71s new / 255 ms cached) and jump straight to buy online — every click tracked for attribution.", C_GREEN),
        ("✈️  Travel & Hospitality", "Airlines, hotels & concierges auto-update wardrobe, restaurant & activity tips the moment a customer books a trip to a new city.", C_BLUE),
        ("💳  Loyalty & Super-Apps", "Blend years of historical purchase data (Iceberg on GCS) with a tap made 2 seconds ago — without building slow nightly data pipelines.", C_PURPLE),
    ]
    for i, (h, b, col) in enumerate(val_cards):
        x = 0.48 + i * 4.18
        add_rect(s, x, 2.56, 4.02, 1.72, fill=C_CARD, border=col, pt=1.3, radius=0.10)
        add_txt(s, x + 0.18, 2.74, 3.66, 0.32, h, size=12.0, color=col, bold=True)
        add_txt(s, x + 0.18, 3.14, 3.66, 1.00, b, size=9.4, color=C_TEXT, space_after=2.5)

    add_rect(s, 0.48, 4.56, 12.37, 1.24, fill=C_CARD2, border=C_BORDER, pt=1.1, radius=0.10)
    add_txt(s, 0.72, 4.68, 11.89, 0.26, "WHAT'S READY IN THIS HACKATHON SUBMISSION KIT", size=9.6, color=C_BLUE_L, bold=True)
    add_txt(s, 0.72, 4.98, 5.85, 0.72,
            "✅  3 Live Web Apps (/for-you · /lookbook · /) — 0 console errors\n"
            "✅  24 OpenAPI REST Endpoints (/docs) + local_proxy.py\n"
            "✅  120 Embedded Items · 1,000 Stored Picks · 51,560 Iceberg Rows",
            size=9.2, color=C_TEXT, space_after=3.0)
    add_txt(s, 6.72, 4.98, 5.85, 0.72,
            "✅  5 Silent Short Videos + 1 Combined Master (04:08) for Voice-Over\n"
            "✅  15-Slide Presentation (PPTX + HTML) + Layman Speaking Script\n"
            "✅  Category 5 Friction Log: 18 Verified Findings (FRICTION_LOG.md)",
            size=9.2, color=C_TEXT, space_after=3.0)

    add_rect(s, 0.48, 6.06, 12.37, 0.84, fill=RGBColor(12, 44, 36), border=C_GREEN, pt=1.5, radius=0.14)
    add_txt(s, 0.68, 6.17, 11.97, 0.36, "Thank You!   —   Questions & Live Demo Requests?", size=18, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0)
    add_txt(s, 0.68, 6.53, 11.97, 0.26, "Live Local Tunnel:  .venv/bin/python scripts/local_proxy.py   →   http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs",
            size=8.8, color=C_GREEN_L, font="Courier New", align=PP_ALIGN.CENTER)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"[PPTX OK] {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB, {len(prs.slides)} slides, all w/ layman speaker notes)")


# ============================================================ BUILD 15-SLIDE INTERACTIVE HTML
def build_html(out_path: Path) -> None:
    import json
    T = 15
    notes_js = json.dumps(SPEAKER_NOTES)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AuraRec AI — 5-Act Hackathon Presentation &amp; Short Demo Videos</title>
<style>
  :root {{
    --bg: #0b0f17; --card: #121826; --card2: #182133; --border: #263249;
    --text: #eef2f8; --muted: #93a2bd; --green: #10b981; --green-l: #6ee7b7;
    --blue: #38bdf8; --blue-l: #7dd3fc; --purple: #a78bfa; --purp-l: #ddd6fe;
    --amber: #f59e0b; --amber-l: #fcd34d; --red: #f43f5e; --ivory: #f8f6f2;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: var(--sans); background: #05080f; color: var(--text);
    height: 100vh; display: flex; flex-direction: column; overflow: hidden;
  }}
  .topbar {{
    height: 40px; background: #0a0f1c; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; padding: 0 12px;
    font-size: 11.5px; flex-shrink: 0; gap: 8px;
  }}
  .topbar .left {{ display: flex; align-items: center; gap: 8px; font-weight: 800; color: #fff; white-space: nowrap; }}
  .topbar .acts {{ display: flex; align-items: center; gap: 4px; overflow: hidden; }}
  .topbar .controls {{ display: flex; align-items: center; gap: 5px; white-space: nowrap; }}
  .tbtn {{
    background: var(--card2); border: 1px solid var(--border); color: var(--text);
    padding: 3px 8px; border-radius: 6px; cursor: pointer; font-size: 11px; font-weight: 600;
  }}
  .tbtn:hover, .tbtn.on {{ border-color: var(--green); color: var(--green-l); background: rgba(16,185,129,0.12); }}
  .abtn {{
    background: transparent; border: 1px solid transparent; color: var(--muted);
    padding: 3px 7px; border-radius: 5px; cursor: pointer; font-size: 10.5px; font-weight: 700;
  }}
  .abtn:hover {{ color: #fff; border-color: var(--border); }}
  .abtn.cur {{ color: var(--green-l); border-color: var(--green); background: rgba(16,185,129,0.12); }}

  .progress {{ height: 3px; background: #111827; flex-shrink: 0; }}
  .progress-bar {{ height: 100%; background: linear-gradient(90deg, var(--green), var(--blue), var(--purple)); transition: width 0.22s ease; }}

  .stage {{ flex: 1; display: grid; place-items: center; padding: 8px; overflow: hidden; min-height: 0; }}
  .slide {{
    display: none;
    width: min(97vw, calc((100vh - 60px) * 16 / 9));
    aspect-ratio: 16 / 9;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 12px;
    box-shadow: 0 20px 56px rgba(0,0,0,0.68);
    position: relative;
    overflow: hidden;
    padding: 1.7% 3.0% 3.3%;
    flex-direction: column;
  }}
  body.notes-open .slide {{
    width: min(96vw, calc((100vh - 182px) * 16 / 9));
  }}
  .slide::before {{
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px;
    background: linear-gradient(90deg, var(--green), var(--blue), var(--purple));
  }}
  .slide.active {{ display: flex; animation: fadeIn 0.18s ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0.35; }} to {{ opacity: 1; }} }}

  .notes-drawer {{
    display: none; height: 122px; background: #0c1322; border-top: 2px solid var(--green);
    padding: 9px 18px; overflow-y: auto; flex-shrink: 0; font-size: 13px; line-height: 1.5; color: #e2e8f0;
  }}
  body.notes-open .notes-drawer {{ display: block; }}
  .notes-drawer .nh {{ font-size: 10.5px; font-weight: 800; color: var(--green-l); text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 3px; }}

  .eyebrow {{ font-size: clamp(7.8px, 0.74vw, 10.5px); font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; color: var(--green-l); flex-shrink: 0; }}
  .eyebrow.b {{ color: var(--blue-l); }} .eyebrow.p {{ color: var(--purp-l); }} .eyebrow.a {{ color: var(--amber-l); }}
  h1.stitle {{ font-size: clamp(15px, 1.9vw, 27px); font-weight: 800; margin-top: 1px; color: #fff; letter-spacing: -0.02em; line-height: 1.14; flex-shrink: 0; }}
  .ssub {{ font-size: clamp(8.6px, 0.85vw, 12.2px); color: var(--muted); margin-top: 2px; margin-bottom: 7px; flex-shrink: 0; }}
  .body {{ flex: 1; display: flex; flex-direction: column; gap: 7px; min-height: 0; overflow: hidden; }}

  .img-fit {{
    flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center;
    background: #080c14; border: 1px solid var(--border); border-radius: 9px; overflow: hidden;
  }}
  .img-fit.ivory {{ background: var(--ivory); }}
  .img-fit img, .img-fit video {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
  .fy-zoom img {{ width: 100%; height: 100%; object-fit: contain; transform: scale(1.22); transform-origin: center 54%; }}

  .two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 11px; flex: 1; min-height: 0; }}
  .three {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; min-height: 0; }}
  .four {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; flex-shrink: 0; }}
  .five {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 7px; flex-shrink: 0; }}
  .col {{ display: flex; flex-direction: column; min-height: 0; gap: 4px; }}

  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 9px; padding: 7px 10px;
    font-size: clamp(7.6px, 0.74vw, 10.4px); line-height: 1.36;
  }}
  .card h4 {{ font-size: clamp(8.2px, 0.82vw, 11.4px); color: var(--green-l); margin-bottom: 2px; font-weight: 800; }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 9px; padding: 6px 7px; text-align: center;
  }}
  .kpi.g {{ border-color: var(--green); }} .kpi.b {{ border-color: var(--blue); }}
  .kpi.p {{ border-color: var(--purple); }} .kpi.a {{ border-color: var(--amber); }}
  .kpi b {{ display: block; font-size: clamp(13px, 1.5vw, 22px); color: var(--green); line-height: 1.1; }}
  .kpi.b b {{ color: var(--blue); }} .kpi.p b {{ color: var(--purple); }} .kpi.a b {{ color: var(--amber); }}
  .kpi span {{ display: block; font-size: clamp(7.8px, 0.72vw, 10.4px); color: #fff; font-weight: 700; margin-top: 1px; }}
  .kpi small {{ display: block; font-size: clamp(6.8px, 0.62vw, 8.8px); color: var(--muted); }}

  .code {{
    background: #080c14; border: 1px solid var(--border); border-radius: 7px; padding: 6px 9px;
    font-family: var(--mono); font-size: clamp(7.0px, 0.66vw, 9.4px); color: #dbeafe;
    white-space: pre-wrap; line-height: 1.35; flex-shrink: 0;
  }}
  .cap {{ font-size: clamp(7.0px, 0.65vw, 9.2px); color: var(--blue-l); text-align: center; font-weight: 700; flex-shrink: 0; }}
  code {{ font-family: var(--mono); font-size: 0.93em; }}

  .step-cue {{
    background: var(--card2); border-left: 3px solid var(--green); border-radius: 6px;
    padding: 4px 8px; font-size: clamp(7.3px, 0.70vw, 9.8px); line-height: 1.3;
    cursor: pointer; transition: background 0.15s;
  }}
  .step-cue:hover {{ background: rgba(16,185,129,0.14); }}
  .step-cue b {{ font-family: var(--mono); color: var(--green-l); margin-right: 4px; font-size: 0.92em; }}
  .step-cue.p {{ border-left-color: var(--purple); }} .step-cue.p b {{ color: var(--purp-l); }}
  .step-cue.b {{ border-left-color: var(--blue); }} .step-cue.b b {{ color: var(--blue-l); }}
  .step-cue.a {{ border-left-color: var(--amber); }} .step-cue.a b {{ color: var(--amber-l); }}

  .vtab {{
    background: var(--card2); border: 1px solid var(--border); color: var(--muted);
    padding: 4px 10px; border-radius: 7px; cursor: pointer; font-size: clamp(7.5px, 0.72vw, 10px); font-weight: 700;
  }}
  .vtab.active {{ background: rgba(16,185,129,0.16); border-color: var(--green); color: var(--green-l); }}

  table.ft {{ width: 100%; border-collapse: collapse; font-size: clamp(7.1px, 0.68vw, 9.7px); line-height: 1.28; }}
  table.ft th {{ text-align: left; padding: 5px 6px; background: var(--card2); color: var(--blue-l); border-bottom: 1px solid var(--border); font-weight: 800; }}
  table.ft td {{ padding: 5px 6px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
  table.ft tr:nth-child(even) td {{ background: rgba(255,255,255,0.018); }}
  .sev {{ display: inline-block; padding: 1px 6px; border-radius: 999px; font-weight: 800; font-size: 0.8em; border: 1px solid; }}
  .sev.crit {{ color: var(--red); border-color: var(--red); background: rgba(244,63,94,0.14); }}
  .sev.high {{ color: var(--amber-l); border-color: var(--amber); background: rgba(245,158,11,0.14); }}
  .sev.med  {{ color: var(--blue-l); border-color: var(--blue); background: rgba(56,189,248,0.14); }}

  .sfoot {{
    position: absolute; bottom: 0; left: 3.0%; right: 3.0%; height: 22px;
    border-top: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between;
    font-size: clamp(7px, 0.62vw, 9px); color: var(--muted); background: var(--bg);
  }}
  @media print {{
    body {{ height: auto; overflow: visible; background: #0b0f17; }}
    .topbar, .progress, .notes-drawer {{ display: none !important; }}
    .stage {{ display: block; padding: 0; }}
    .slide {{ display: flex !important; width: 100% !important; border: none; border-radius: 0; page-break-after: always; box-shadow: none; }}
  }}
</style>
</head>
<body>
  <div class="topbar">
    <div class="left">
      <span style="display:inline-grid;place-items:center;width:21px;height:21px;border-radius:5px;background:linear-gradient(135deg,#10b981,#0ea5e9);color:#04131a;font-weight:900;">A</span>
      <span>AuraRec AI · Presentation Kit</span>
    </div>
    <div class="acts">
      <button class="abtn" data-range="0,0" onclick="show(0)">Intro</button>
      <button class="abtn" data-range="1,1" onclick="show(1)">1·Persona Demo</button>
      <button class="abtn" data-range="2,3" onclick="show(2)">2·Concept</button>
      <button class="abtn" data-range="4,5" onclick="show(4)">3·Architecture</button>
      <button class="abtn" data-range="6,9" onclick="show(6)">4·AlloyDB Features</button>
      <button class="abtn" data-range="10,12" onclick="show(10)">5·Admin &amp; Live</button>
      <button class="abtn" data-range="13,14" onclick="show(13)">Proof &amp; Q&amp;A</button>
    </div>
    <div class="controls">
      <button class="tbtn" onclick="go(-1)">←</button>
      <span id="counter" style="font-family:var(--mono);color:var(--blue-l);min-width:48px;text-align:center;">1 / {T}</span>
      <button class="tbtn" onclick="go(1)">→</button>
      <button class="tbtn" id="notesBtn" onclick="toggleNotes()" title="Press N to toggle voice-over script">🗣 Notes (N)</button>
      <button class="tbtn" onclick="document.documentElement.requestFullscreen?.()">⛶</button>
      <button class="tbtn" onclick="window.print()">🖨 PDF</button>
    </div>
  </div>
  <div class="progress"><div class="progress-bar" id="pbar"></div></div>

  <div class="stage">
    <!-- SLIDE 1: TITLE & 5-ACT AGENDA -->
    <section class="slide active">
      <div class="two" style="grid-template-columns:1.38fr 1fr;gap:18px;align-items:center;">
        <div style="display:flex;flex-direction:column;gap:9px;">
          <div><span style="background:rgba(16,185,129,0.14);border:1px solid var(--green);color:var(--green-l);padding:3px 12px;border-radius:999px;font-size:clamp(7.5px,0.72vw,10px);font-weight:800;letter-spacing:0.06em;">ALLOYDB EXPRESS HACKATHON · BEST COMBO + FRICTION LOG</span></div>
          <div style="font-size:clamp(32px,4.2vw,60px);font-weight:900;letter-spacing:-0.03em;line-height:1.0;background:linear-gradient(135deg,#fff 40%,#6ee7b7 80%,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">AuraRec AI</div>
          <div style="font-size:clamp(13px,1.48vw,21px);color:var(--blue-l);line-height:1.25;">Your Personal AI Stylist, Food Guide &amp; Travel Planner — Powered by One Database</div>
          <div style="font-size:clamp(8.5px,0.84vw,12px);color:var(--muted);line-height:1.45;">Instant outfits you can virtually try on, nearby restaurants safe for your allergies, local experiences, online shopping links &amp; automatic trip updates — <b style="color:#fff;">100% serverless on AlloyDB Express (PG 18.4)</b>.</div>
          <div style="font-size:clamp(7.2px,0.68vw,9.5px);font-weight:800;color:var(--green-l);letter-spacing:0.07em;margin-top:2px;">TODAY&rsquo;S 5-PART WALKTHROUGH</div>
          <div class="five">
            <div class="card" style="border-color:var(--green);text-align:center;cursor:pointer;" onclick="show(1)"><div style="color:var(--green-l);font-weight:800;font-size:0.82em;">ACT 1</div><b style="color:#fff;">User Demo</b><div style="color:var(--muted);font-size:0.82em;">Regular shopper view</div></div>
            <div class="card" style="border-color:var(--blue);text-align:center;cursor:pointer;" onclick="show(2)"><div style="color:var(--blue-l);font-weight:800;font-size:0.82em;">ACT 2</div><b style="color:#fff;">Concept</b><div style="color:var(--muted);font-size:0.82em;">Kitchen Prep idea</div></div>
            <div class="card" style="border-color:var(--blue);text-align:center;cursor:pointer;" onclick="show(4)"><div style="color:var(--blue-l);font-weight:800;font-size:0.82em;">ACT 3</div><b style="color:#fff;">Architecture</b><div style="color:var(--muted);font-size:0.82em;">4 simple blocks</div></div>
            <div class="card" style="border-color:var(--purple);text-align:center;cursor:pointer;" onclick="show(6)"><div style="color:var(--purp-l);font-weight:800;font-size:0.82em;">ACT 4</div><b style="color:#fff;">AlloyDB Map</b><div style="color:var(--muted);font-size:0.82em;">WHERE used</div></div>
            <div class="card" style="border-color:var(--amber);text-align:center;cursor:pointer;" onclick="show(10)"><div style="color:var(--amber-l);font-weight:800;font-size:0.82em;">ACT 5</div><b style="color:#fff;">Admin &amp; Live</b><div style="color:var(--muted);font-size:0.82em;">Full system demo</div></div>
          </div>
          <div class="card" style="background:var(--card2);text-align:center;font-size:clamp(7.2px,0.68vw,9.5px);">
            <b>LIVE (us-west1 · rev 00006-jb4):</b> 6s DB Setup · <b>38.7 ms</b> Instant Reads · <code>gemini-4-neon</code> + <code>3.1-flash-lite-image</code> · 50K Iceberg · <b>$0 Idle</b>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:6px;height:95%;min-height:0;">
          <div class="col" style="flex:1.45;">
            <div class="img-fit ivory fy-zoom" style="border-color:var(--green);border-width:2px;"><img src="../screenshots/aarav_fy_02_on_me.png" alt="Aarav For You On Me Try-On" /></div>
            <div class="cap" style="color:var(--green-l);">Everyday Shopper (/for-you): Aarav 1-Tap &ldquo;On Me&rdquo; Try-On</div>
          </div>
          <div class="col" style="flex:1;">
            <div class="img-fit" style="border-color:var(--purple);"><img src="../screenshots/aarav_lb_04_tryon_cognac.png" alt="Aarav Admin Lookbook Try-On" /></div>
            <div class="cap" style="color:var(--purp-l);">Admin Lookbook (/lookbook): Before/After + 4 Online Stores</div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Tip: Press <b>N</b> anytime to open your plain-English voice-over script · All 5 demo videos are silent for your narration!</span><span>1 / {T}</span></div>
    </section>

    <!-- SLIDE 2: ACT 1 — USER PERSONA DEMO (VIDEO 1 EMBEDDED) -->
    <section class="slide">
      <div class="eyebrow">Act 1 · Small Demo: Everyday User Persona (/for-you · Zero Tech Talk)</div>
      <h1 class="stitle">Meet Aarav: Simple, Calm Recommendations in 48 Seconds</h1>
      <div class="ssub">Watch as a regular shopper first — silent clip ready for your live voice-over (click any timestamp on the right to jump!).</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.85fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit ivory" style="border-color:var(--green);border-width:2px;">
              <video id="vid1" controls preload="metadata" poster="../screenshots/aarav_fy_02_on_me.png">
                <source src="videos/01_user_persona_demo_silent.mp4" type="video/mp4" />
              </video>
            </div>
            <div class="cap" style="color:var(--green-l);">▶ Silent Video 1: <code>videos/01_user_persona_demo_silent.mp4</code> (00:48 · 1.2 MB · No AI Voice)</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.5px,0.72vw,10px);font-weight:800;color:var(--green-l);letter-spacing:0.05em;">VOICE-OVER STEP CUES (CLICK TO SEEK)</div>
            <div class="step-cue" onclick="seekVid('vid1',4)"><b>0:04</b> <b>Morning Pick</b> — 47°F San Francisco, &ldquo;89% for you&rdquo;, Cognac Suede ($310)</div>
            <div class="step-cue" onclick="seekVid('vid1',11.5)"><b>0:11</b> <b>Tap &ldquo;On Me&rdquo; ✨</b> — Outfit flips onto Aarav right inside the card!</div>
            <div class="step-cue" onclick="seekVid('vid1',20.5)"><b>0:20</b> <b>Today&rsquo;s Plan</b> — SF evening: Wear + Saffron Cypress + Golden Gate</div>
            <div class="step-cue" onclick="seekVid('vid1',28.5)"><b>0:28</b> <b>Browse All</b> — Clean visual photo wall with saved hearts</div>
            <div class="step-cue" onclick="seekVid('vid1',34.5)"><b>0:34</b> <b>Saved Bag</b> — Favorite picks + estimated budget ($310)</div>
            <div class="step-cue" onclick="seekVid('vid1',40.5)"><b>0:40</b> <b>Going Somewhere?</b> — 3-field trip sheet updates for new weather</div>
            <div class="card" style="border-color:var(--green);background:rgba(16,185,129,0.08);">
              <b>Why Judges Love This:</b> Zero SQL or database jargon — Aarav just taps Skip, Save, Love, or &ldquo;On Me&rdquo; — yet <i>every tap</i> runs on AlloyDB Express in 29 ms!
            </div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Act 1 · Live route: http://127.0.0.1:8080/for-you (alias /persona) · Press N for speaking script</span><span>2 / {T}</span></div>
    </section>

    <!-- SLIDE 3: ACT 2 — CONCEPT & DESIGN STORY -->
    <section class="slide">
      <div class="eyebrow b">Act 2 · Concept Based on Design</div>
      <h1 class="stitle">The Problem &amp; Our Design: 5 Disconnected Systems → 1 Smart Engine</h1>
      <div class="ssub">Planning an outfit, meal &amp; evening usually juggles 5 apps — and building it used to require 5 separate backend systems.</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.58fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit"><img src="../images/before-after-consolidation.jpg" alt="5 services to 1 AlloyDB Express" /></div>
            <div class="cap">▲ Replace Vector DB + Search + Maps + ETL Warehouse + AI Glue with ONE PostgreSQL 18 DB</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.5px,0.72vw,10px);font-weight:800;color:var(--green-l);letter-spacing:0.05em;">ONE BACKEND · 3 AUDIENCE VIEWS</div>
            <div class="card" style="border-color:var(--green);"><h4><code>/for-you</code> · Everyday Shopper</h4>Warm, calm, zero jargon. Review 1 pick at a time, tap &ldquo;On Me&rdquo;, plan tonight&rsquo;s outfit + dinner + activity.</div>
            <div class="card" style="border-color:var(--purple);"><h4 style="color:var(--purp-l);"><code>/lookbook</code> · Admin &amp; Power User</h4>4 saved profiles, full Top-100 list, Before/After Try-On, 3 AI model picker, 4 store links, travel &amp; audit log.</div>
            <div class="card" style="border-color:var(--blue);"><h4 style="color:var(--blue-l);"><code>/</code> · Live Engineer Studio</h4>Real-time AI sandbox showing exact SQL queries, EXPLAIN plans, Smart Batching &amp; 50K Iceberg history.</div>
            <div class="card" style="border-color:var(--amber);"><h4 style="color:var(--amber-l);">Privacy-First Responsible AI</h4>No creepy biometric scoring! Tone → seasonal color palette (<i>Warm Autumn</i>); height/weight → helpful fit tips.</div>
          </div>
        </div>
        <div class="four">
          <div class="kpi g"><b>5 → 1</b><span>Unified Database</span><small>Zero sync headaches</small></div>
          <div class="kpi b"><b>6 sec</b><span>Setup Time</span><small>3s cluster + 3s primary</small></div>
          <div class="kpi p"><b>120</b><span>Curated Items</span><small>Dress, food &amp; activities</small></div>
          <div class="kpi a"><b>$0 idle</b><span>Auto-Pause Cost</span><small>Pay only when active</small></div>
        </div>
      </div>
      <div class="sfoot"><span>Act 2 · Design Concept &amp; Consolidation · Press N for plain-English speaking notes</span><span>3 / {T}</span></div>
    </section>

    <!-- SLIDE 4: ACT 2 — RESTAURANT KITCHEN PREP ANALOGY -->
    <section class="slide">
      <div class="eyebrow b">Act 2 · Core Design Insight (Plain English)</div>
      <h1 class="stitle">The &ldquo;Restaurant Kitchen&rdquo; Pattern: Making AI ~600× Faster for Shoppers</h1>
      <div class="ssub">Instead of making shoppers wait 23 seconds for live AI on every click, prep their Top 100 in the background ahead of time!</div>
      <div class="body">
        <div class="img-fit" style="border-color:var(--green);border-width:2px;"><img src="images/precompute_vs_realtime_diagram.png" alt="Restaurant Kitchen Prep: Real-time vs Precomputed Top-100" /></div>
      </div>
      <div class="sfoot"><span>Act 2 · Faster than a human blink (38.7 ms vs 300 ms blink) · Auto-refreshes when you travel</span><span>4 / {T}</span></div>
    </section>

    <!-- SLIDE 5: ACT 3 — ARCHITECTURE DESIGN -->
    <section class="slide">
      <div class="eyebrow b">Act 3 · Architecture Design (100% Serverless · us-west1)</div>
      <h1 class="stitle">Four Simple Building Blocks — Zero Servers to Manage, $0 When Idle</h1>
      <div class="ssub">Everything sits in one Google Cloud region (<code>us-west1</code>) for low latency, encrypted mTLS security, and zero cross-region fees.</div>
      <div class="body">
        <div class="img-fit" style="border-color:var(--blue);"><img src="../images/architecture-diagram.jpg" alt="Serverless Architecture Diagram" /></div>
        <div class="four">
          <div class="card" style="border-color:var(--green);"><h4>1 · Front Door: Cloud Run</h4>Hosts 3 web pages + 24 APIs. Scales automatically &amp; sleeps to 0 when idle (<code>rev 00006-jb4</code>).</div>
          <div class="card" style="border-color:var(--blue);"><h4 style="color:var(--blue-l);">2 · Brain: AlloyDB Express</h4>PG 18.4, created in 6s. Holds live data, search, GPS &amp; runs AI in SQL. <b>1.2 ms</b> encrypted tunnel.</div>
          <div class="card" style="border-color:var(--purple);"><h4 style="color:var(--purp-l);">3 · History: GCS Iceberg</h4>50,000 past visits as Parquet files. Read directly — <b>zero ETL copy!</b> Per-cluster IAM.</div>
          <div class="card" style="border-color:var(--amber);"><h4 style="color:var(--amber-l);">4 · Eyes: Vertex AI (Global)</h4><code>gemini-4-neon</code> reads photo colors · <code>3.1-flash-lite-image</code> does Try-On · Open-Meteo weather.</div>
        </div>
      </div>
      <div class="sfoot"><span>Act 3 · Passwords stored in Secret Manager · No static DB IPs exposed</span><span>5 / {T}</span></div>
    </section>

    <!-- SLIDE 6: ACT 3 — DATA FLOW & WHAT LIVES WHERE -->
    <section class="slide">
      <div class="eyebrow b">Act 3 · End-to-End Data Flow &amp; Storage Design</div>
      <h1 class="stitle">How a Recommendation Is Built — And What Lives in AlloyDB vs. Iceberg</h1>
      <div class="ssub">Fast everyday data lives in AlloyDB; huge historical archives stay in Cloud Storage — joined live in one SQL query!</div>
      <div class="body">
        <div class="img-fit"><img src="../images/recommendation-pipeline.jpg" alt="Recommendation Pipeline 5 Steps" /></div>
        <div class="two" style="flex:0 0 auto;grid-template-columns:1.22fr 1fr;">
          <div class="card" style="border-color:var(--green);">
            <h4>INSIDE ALLOYDB EXPRESS (9 Live Everyday Tables — Fast Read/Write)</h4>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:3px;">
              <div>
                • <code>catalog_items</code> — <b>120 items</b> (86 photos + 4 store links each)<br/>
                • <code>user_profiles</code> — 4 saved users, colors &amp; portraits<br/>
                • <code>user_travel_plans</code> — 10 home &amp; upcoming trips
              </div>
              <div>
                • <code>user_precomputed_recommendations</code> — <b>1,000 rows</b> (10×100)<br/>
                • <code>virtual_tryon_history</code> — 6 cached Try-On renders<br/>
                • <code>batch_jobs</code>, <code>activity_events</code>, <code>user_feedback</code>
              </div>
            </div>
          </div>
          <div class="card" style="border-color:var(--blue);">
            <h4 style="color:var(--blue-l);">IN CLOUD STORAGE / APACHE ICEBERG (Zero-Copy History)</h4>
            • <code>iceberg_user_interactions</code> — <b>50,000 rows</b> (1.0 MB Parquet): past clicks, views, likes &amp; purchases by city, age &amp; season.<br/>
            • <code>iceberg_regional_trends</code> — <b>1,560 rows</b> (39 KB): surging styles &amp; cuisines.<br/>
            • <b>Why?</b> Cheap shared storage — AlloyDB reads it live with <b>ZERO ETL copy jobs!</b>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Act 3 · Schema files: db/02_schema.sql, db/03_iceberg_tables.sql, db/05_precomputed_lookbook.sql</span><span>6 / {T}</span></div>
    </section>

    <!-- SLIDE 7: ACT 4 — VISUAL FEATURE MAP (PINS 1..9) -->
    <section class="slide">
      <div class="eyebrow p">Act 4 · AlloyDB Express Features — Visual Overview (1 of 4)</div>
      <h1 class="stitle">Where Every AlloyDB Feature Shows Up on the Actual Screens</h1>
      <div class="ssub">Follow numbered pins <b>1–9</b> from what a shopper sees straight down to the exact AlloyDB feature powering it!</div>
      <div class="body">
        <div class="img-fit" style="border-color:var(--purple);border-width:2px;"><img src="images/alloydb_feature_map_visual.png" alt="Visual map of AlloyDB features 1 to 9 on live screens" /></div>
      </div>
      <div class="sfoot"><span>Act 4 · Next 3 slides explain each group in plain English + exact screen &amp; speed</span><span>7 / {T}</span></div>
    </section>

    <!-- SLIDE 8: ACT 4 — DEEP-DIVE 1/3: AI SEARCH & GPS -->
    <section class="slide">
      <div class="eyebrow">Act 4 · AlloyDB Feature Deep-Dive (2 of 4) — Smart Search &amp; Location</div>
      <h1 class="stitle">AI Search + GPS: Finding the Right Outfit, Meal &amp; Activity Every Time</h1>
      <div class="ssub"><b>Hackathon Track 1:</b> Four search superpowers combined inside ONE SQL query — replaces separate vector, text &amp; map engines!</div>
      <div class="body" style="justify-content:space-between;">
        <table class="ft">
          <thead><tr><th style="width:17%;">AlloyDB Feature</th><th style="width:25%;">What It Does (Plain English)</th><th style="width:18%;">Everyday Analogy</th><th style="width:25%;">EXACT Place Used in AuraRec</th><th style="width:15%;">Live Proof</th></tr></thead>
          <tbody>
            <tr><td style="color:var(--green-l);"><code><b>alloydb_scann</b></code><br/><small>USING scann cosine</small></td><td>Searches by <b>MEANING &amp; VIBE</b> — finds &ldquo;emerald silk-linen wrap&rdquo; when you search &ldquo;breezy rooftop outfit&rdquo;.</td><td style="color:var(--amber-l);">A smart boutique stylist who understands your vibe.</td><td>• <code>/for-you</code> &amp; <code>/lookbook</code> Top-100<br/>• <code>/</code> Hybrid Search (<code>ScaNN cos %</code>)<br/>• <code>catalog_items.embedding</code></td><td style="color:var(--blue-l);">768-dim MRL<br/>120 / 120 items<br/>Sub-ms scan</td></tr>
            <tr><td style="color:var(--green-l);"><code><b>ai.text_embedding</b></code><br/><small>gemini-embedding-2</small></td><td>Converts profile, notes, or search words into 768 meaning numbers — directly inside SQL.</td><td style="color:var(--amber-l);">Turning taste notes into coordinates on a &ldquo;style map&rdquo;.</td><td>• Search bar, Live Recommend &amp; Future Travel recompute<br/>• Helper: <code>embed_text_768()</code></td><td style="color:var(--blue-l);"><b>207 ms</b> warm<br/>0 external code</td></tr>
            <tr><td style="color:var(--green-l);"><code><b>ai.image_embedding</b></code><br/><small>gemini-embedding-2</small></td><td>Turns a <b>RAW PHOTO</b> into the exact same 768-number space as catalog text — search clothes with a picture!</td><td style="color:var(--amber-l);">Showing a photo on your phone to a friend to match outfits.</td><td>• <code>/</code> Studio photo dropzone<br/>• <code>POST /recommend/upload</code><br/>• Matches color &amp; silhouette</td><td style="color:var(--blue-l);"><b>5.76 s</b> full photo<br/>+ RRF + Iceberg</td></tr>
            <tr><td style="color:var(--green-l);"><code><b>pg_textsearch</b></code><br/><small>Native BM25 &lt;@&gt;</small></td><td>Exact keyword search so critical words like <i>linen</i>, <i>Thai</i>, or <i>gluten-free</i> are never missed.</td><td style="color:var(--amber-l);">Alphabetical index at the back of a cookbook.</td><td>• <code>/</code> Hybrid Search (<code>BM25</code> score)<br/>• <code>/lookbook</code> Top-100 scoring<br/>• Index: <code>idx_catalog_bm25</code></td><td style="color:var(--blue-l);">Built into PG 18<br/>No Elasticsearch!</td></tr>
            <tr><td style="color:var(--green-l);"><code><b>3-Way RRF Fusion</b></code><br/><small>SQL CTE ranking</small></td><td>Blends Text Meaning + Photo Meaning + Exact Words into one fair final score.</td><td style="color:var(--amber-l);">Combining 3 judges&rsquo; scorecards into one fair winner.</td><td>• <b>&ldquo;89% for you&rdquo;</b> on <code>/for-you</code><br/>• <b>#1–#100</b> on <code>/lookbook</code><br/>• Live SQL EXPLAIN panel</td><td style="color:var(--blue-l);"><b>492 ms</b> HTTP<br/>(397.8 ms DB)</td></tr>
            <tr><td style="color:var(--green-l);"><code><b>PostGIS 3.6.4</b></code><br/><small>GiST ST_DWithin</small></td><td>Exact Earth-curved GPS radius search and km distance from user&rsquo;s latitude &amp; longitude.</td><td style="color:var(--amber-l);">Built-in GPS tape measure inside the database.</td><td>• <code>1.51 km · East Austin</code> badges<br/>• <code>Local Only</code> filter on <code>/lookbook</code><br/>• 6 US hubs + 13 travel presets</td><td style="color:var(--blue-l);">Exact WGS84 km<br/>Spatial GiST index</td></tr>
          </tbody>
        </table>
        <div class="code" style="border-color:var(--green);color:var(--green-l);">-- ALL FOUR RUN TOGETHER IN ONE SQL QUERY (NO EXTERNAL SEARCH ENGINE!):
• Meaning:  embedding &lt;=&gt; ai.text_embedding('gemini-embedding-2', query)    • Photo:    embedding &lt;=&gt; ai.image_embedding('gemini-embedding-2', photo)
• Keywords: search_document &lt;@&gt; to_bm25query(query, 'idx_catalog_bm25')     • Distance: ST_Distance(location, ST_MakePoint(lon, lat)::geography)/1000.0</div>
      </div>
      <div class="sfoot"><span>Act 4 (Deep-Dive 1/3) · Pronounce ScaNN as &ldquo;scan&rdquo; · BM25 = exact keyword score · Press N for notes</span><span>8 / {T}</span></div>
    </section>

    <!-- SLIDE 9: ACT 4 — DEEP-DIVE 2/3: AI FUNCTIONS + SMART BATCHING -->
    <section class="slide">
      <div class="eyebrow p">Act 4 · AlloyDB Feature Deep-Dive (3 of 4) — Built-In AI Brain &amp; Smart Batching</div>
      <h1 class="stitle">7 AI Functions Inside SQL + Smart Batching (25× Lower Cost!)</h1>
      <div class="ssub"><b>Hackathon Track 2:</b> AlloyDB itself understands messy notes, blocks allergens, ranks results &amp; explains why — right in SQL.</div>
      <div class="body">
        <div class="two" style="grid-template-columns:2.45fr 1fr;gap:11px;">
          <div style="display:flex;flex-direction:column;justify-content:center;">
            <table class="ft">
              <thead><tr><th style="width:21%;">SQL AI Function</th><th style="width:32%;">Plain-English Job</th><th style="width:30%;">EXACT Screen Where Used</th><th style="width:17%;">Model / Speed</th></tr></thead>
              <tbody>
                <tr><td style="color:var(--purp-l);"><code><b>ai.extract()</b></code></td><td>Reads messy notes (<i>&ldquo;NO peanuts!&rdquo;</i>) → clean structured tags.</td><td><code>/</code> Studio Persona pill tags</td><td style="color:var(--blue-l);">PG 18 preview</td></tr>
                <tr><td style="color:var(--purp-l);"><code><b>ai.classify()</b></code></td><td>Sorts into fixed categories (<i>Smart Casual</i>, <i>Spicy/Bold</i>).</td><td><code>/</code> Style badges &amp; Enrich tab</td><td style="color:var(--blue-l);">4-neon: 4.38s</td></tr>
                <tr><td style="color:var(--purp-l);"><code><b>ai.if() ★</b></code></td><td>Strict YES/NO safety &amp; weather gate (blocks peanut dishes!).</td><td><code>✓ AI Verified</code> · Top-100 batch</td><td style="color:var(--green-l);"><b>797 ms · 25× batch</b></td></tr>
                <tr><td style="color:var(--purp-l);"><code><b>ai.rank()</b></code></td><td>1–10 holistic score for color, fit, weather &amp; hobbies.</td><td><code>ai.rank 9.5/10</code> · Hybrid Search</td><td style="color:var(--blue-l);">610 ms / 5.2s</td></tr>
                <tr><td style="color:var(--purp-l);"><code><b>ai.generate()</b></code></td><td>Writes friendly 3-sentence Day Plan &amp; why-it-fits notes.</td><td><code>/</code> Personalized Day Plan box</td><td style="color:var(--blue-l);">4-neon: 5.03s</td></tr>
                <tr><td style="color:var(--purp-l);"><code><b>ai.analyze_sentiment</b></code></td><td>Auto-labels comment as positive / neutral / negative.</td><td>Click <b>👍 Like</b> → live toast</td><td style="color:var(--blue-l);"><b>771 ms</b> e2e</td></tr>
                <tr><td style="color:var(--purp-l);"><code><b>ai.summarize()</b></code></td><td>Writes crisp 12-word taglines for catalog items.</td><td><code>/</code> AI Enrichment button</td><td style="color:var(--blue-l);">4.80s (3×2)</td></tr>
              </tbody>
            </table>
          </div>
          <div style="display:flex;flex-direction:column;gap:8px;justify-content:center;">
            <div class="card" style="border-color:var(--purple);background:rgba(167,139,250,0.09);">
              <h4 style="color:var(--purp-l);">🚌 Smart Batching Analogy</h4>
              <b>OFF:</b> 100 items = <b>100 separate taxis</b><br/><small style="color:var(--muted);">(DB cost: ~12,500,000)</small><br/>
              <b>ON (1 flag!):</b> 100 items = <b>1 single bus!</b><br/>
              <code>Custom Scan (AIFunctionApply)</code><br/>
              <b style="color:var(--green-l);">Cost: 500,045 → 25× LOWER!</b><br/>
              <small style="color:var(--muted);">Zero SQL changes · 1.51× faster at 50 rows</small>
            </div>
            <div class="card" style="border-color:var(--green);background:rgba(16,185,129,0.09);">
              <h4>Smart Tiered Models (0 Old 2.5!)</h4>
              • <code>gemini-4-neon</code>: <b>$3/$15</b> (25% cheaper than deprecated Argon $4/$20!)<br/>
              • <code>gemini-4-hydrogen</code>: $1.50/$7.50 alt<br/>
              • <code>3.5-flash-lite</code>: <b>797 ms</b> fast SQL<br/>
              • <code>3.1-flash-lite-image</code>: <b>3.71 s</b> Try-On
            </div>
          </div>
        </div>
        <div class="two" style="flex:0 0 auto;">
          <div class="card" style="border-color:var(--amber);"><h4 style="color:var(--amber-l);">1. Adaptive Smart Batching Rule</h4>Small live queries (≤25 items) use direct scalar calls (~0.8s); bulk Top-100 prep uses <code>AIFunctionApply</code> → dropped live combo from <b>153s → 23.1s</b> &amp; cut 100-row batch cost <b>25×</b>!</div>
          <div class="card" style="border-color:var(--purple);"><h4 style="color:var(--purp-l);">2. Try-On Speed Upgrade (3.1× Faster!)</h4>Removed old <code>2.5-flash-image</code> (11.4s). New default <code>3.1-flash-lite-image</code> renders in <b>3.71s</b> (<b>255 ms</b> cached!), plus live 3-model picker (Lite / HD / Nano Banana 3).</div>
        </div>
      </div>
      <div class="sfoot"><span>Act 4 (Deep-Dive 2/3) · All 7 AlloyDB PG 18 AI Functions work with ZERO create_model() boilerplate!</span><span>9 / {T}</span></div>
    </section>

    <!-- SLIDE 10: ACT 4 — DEEP-DIVE 3/3: DIRECT ICEBERG & EXPRESS SERVERLESS -->
    <section class="slide">
      <div class="eyebrow b">Act 4 · AlloyDB Feature Deep-Dive (4 of 4) — Zero-Copy History &amp; Serverless</div>
      <h1 class="stitle">Direct Apache Iceberg, Columnar Engine &amp; Auto-Pausing Express</h1>
      <div class="ssub"><b>Hackathon Track 3:</b> Read 50,000 historical visits straight off Cloud Storage — like reading a library book instead of photocopying it!</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.05fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--blue);"><img src="../images/iceberg-htap-diagram.jpg" alt="Direct Iceberg Zero-ETL HTAP" /></div>
            <div class="cap">▲ Zero-ETL: GCS Parquet → 400 MB Columnar Engine → Live OLTP Tables</div>
          </div>
          <div style="display:flex;flex-direction:column;justify-content:center;">
            <table class="ft">
              <thead><tr><th>AlloyDB Feature</th><th>Everyday Analogy</th><th>WHERE Used</th><th>Live Speed</th></tr></thead>
              <tbody>
                <tr><td style="color:var(--blue-l);"><code><b>USING iceberg</b></code><br/><small>Direct GCS v2</small></td><td style="color:var(--amber-l);">Read a 50K-page book on the shelf — 0 photocopying!</td><td><code>+56.5% Surging</code> badges, cohort CTR, travel boost, <code>/</code> Iceberg tab</td><td style="color:var(--green-l);"><b>50,000 rows</b><br/>+ 1,560 trends<br/>513 ms COUNT</td></tr>
                <tr><td style="color:var(--blue-l);"><code><b>Columnar Engine</b></code><br/><small>400 MB cache</small></td><td style="color:var(--amber-l);">Scan ONLY the 2 columns you need in a spreadsheet.</td><td>Automatic on Iceberg reads + live 3-way join w/ catalog &amp; likes</td><td style="color:var(--green-l);"><b>301.5 ms</b> agg<br/><b>583.7 ms</b> join</td></tr>
                <tr><td style="color:var(--blue-l);"><code><b>Express Mode</b></code><br/><small>Auto-pause PG18</small></td><td style="color:var(--amber-l);">Smart light switch — $0 when nobody is in the room.</td><td>Backs all 3 live web apps &amp; 24 APIs; upgrades to HA AlloyDB</td><td style="color:var(--green-l);"><b>6 sec</b> setup<br/><b>$0 idle</b></td></tr>
                <tr><td style="color:var(--blue-l);"><code><b>AlloyDB Connector</b></code><br/><small>Pooled mTLS</small></td><td style="color:var(--amber-l);">Encrypted security badge — no open IP firewall holes.</td><td>Every Cloud Run → DB call; Secret Manager password</td><td style="color:var(--green-l);"><b>1.2 ms</b> warm<br/>0 static IPs</td></tr>
              </tbody>
            </table>
          </div>
        </div>
        <div class="card" style="border-color:var(--blue);flex-shrink:0;">
          <h4 style="color:var(--blue-l);">REAL EXAMPLE: WHAT HAPPENS IN 1 SINGLE QUERY FOR AARAV&rsquo;S AUSTIN SUMMIT TRIP</h4>
          <div class="four" style="margin-top:4px;">
            <div class="card" style="background:var(--card2);border-color:var(--blue);text-align:center;"><b style="color:var(--blue-l);">1. Iceberg (GCS)</b><br/>Checks 50K past visits for <i>Austin + spring + age 25–34</i> (890 hits)</div>
            <div class="card" style="background:var(--card2);border-color:var(--green);text-align:center;"><b style="color:var(--green-l);">2. Live Catalog</b><br/>Joins 120 items, prices, photos &amp; 4 store links</div>
            <div class="card" style="background:var(--card2);border-color:var(--amber);text-align:center;"><b style="color:var(--amber-l);">3. Live Feedback</b><br/>Includes Aarav&rsquo;s likes made 2 seconds ago!</div>
            <div class="card" style="background:var(--card2);border-color:var(--purple);text-align:center;"><b style="color:var(--purp-l);">4. Instant Badge</b><br/>Displays <b>+26% to +56.5%</b> lift in <b>583.7 ms</b>!</div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Act 4 (Deep-Dive 3/3) · Pronounce Parquet as &ldquo;par-kay&rdquo; · ETL = Extract-Transform-Load copy jobs</span><span>10 / {T}</span></div>
    </section>

    <!-- SLIDE 11: ACT 5A — ADMIN DEMO: LOOKBOOK & TRY-ON (VIDEO 2 EMBEDDED) -->
    <section class="slide">
      <div class="eyebrow p">Act 5 · Full Admin Demo (Part A) — Storefront &amp; Virtual Try-On (/lookbook)</div>
      <h1 class="stitle">Precomputed Top-100, Before/After Virtual Try-On &amp; Online Stores</h1>
      <div class="ssub">4 stored profiles · 120 embedded items (86 editorial photos) · 1,000 ready-made picks · Silent video ready for your voice-over!</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.85fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--purple);border-width:2px;">
              <video id="vid2" controls preload="metadata" poster="../screenshots/aarav_lb_04_tryon_cognac.png">
                <source src="videos/02_admin_lookbook_tryon_silent.mp4" type="video/mp4" />
              </video>
            </div>
            <div class="cap" style="color:var(--purp-l);">▶ Silent Video 2: <code>videos/02_admin_lookbook_tryon_silent.mp4</code> (00:58 · 2.2 MB · No AI Voice)</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.5px,0.72vw,10px);font-weight:800;color:var(--purp-l);letter-spacing:0.05em;">VOICE-OVER STEP CUES (CLICK TO SEEK)</div>
            <div class="step-cue p" onclick="seekVid('vid2',4)"><b>0:04</b> <b>Aarav SF (29 ms DB!)</b> + 4 stored profiles + Smart-Batch AI (100)</div>
            <div class="step-cue p" onclick="seekVid('vid2',13)"><b>0:13</b> <b>Shoppable Cards</b> — Try-On Saved, +26%–50% Iceberg lift, 4 store links</div>
            <div class="step-cue p" onclick="seekVid('vid2',21.5)"><b>0:21</b> <b>Ranked List #1–#100</b> — all 100 stored SF picks in <b>45 ms DB</b></div>
            <div class="step-cue p" onclick="seekVid('vid2',29.5)"><b>0:29</b> <b>Cognac Suede Try-On</b> — <code>3.1-flash-lite-image</code> + 3-model picker</div>
            <div class="step-cue p" onclick="seekVid('vid2',41.5)"><b>0:41</b> <b>4-Look Gallery</b> — all 4 Aarav looks in AlloyDB + GCS (<b>29 ms DB</b>)</div>
            <div class="step-cue p" onclick="seekVid('vid2',49.5)"><b>0:49</b> <b>Olive Field Jacket</b> — 92% match · +26.4% lift · 4 menswear links</div>
            <div class="card" style="border-color:var(--purple);background:rgba(167,139,250,0.08);">
              <b>Zero Old 2.5 Models:</b> Fresh renders take <b>3.71 s</b> (3.1× faster!) + 4 direct links (Google Shopping, Nordstrom, Banana Republic, Amazon).
            </div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Act 5A · Live route: http://127.0.0.1:8080/lookbook · Press N for voice-over notes</span><span>11 / {T}</span></div>
    </section>

    <!-- SLIDE 12: ACT 5B — ADMIN DEMO: TRAVEL & AUDIT (VIDEO 3 EMBEDDED) -->
    <section class="slide">
      <div class="eyebrow b">Act 5 · Full Admin Demo (Part B) — Future Travel &amp; Audit Log (/lookbook)</div>
      <h1 class="stitle">Instant Trip Switching, Future Travel Recompute &amp; Full Audit</h1>
      <div class="ssub">Picks automatically follow you to any new city or future trip — and every single action is recorded for admin auditability.</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.85fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--blue);border-width:2px;">
              <video id="vid3" controls preload="metadata" poster="../screenshots/aarav_lb_07_austin_trip.png">
                <source src="videos/03_admin_travel_and_audit_silent.mp4" type="video/mp4" />
              </video>
            </div>
            <div class="cap">▶ Silent Video 3: <code>videos/03_admin_travel_and_audit_silent.mp4</code> (00:38 · 1.2 MB · No AI Voice)</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.5px,0.72vw,10px);font-weight:800;color:var(--blue-l);letter-spacing:0.05em;">VOICE-OVER STEP CUES (CLICK TO SEEK)</div>
            <div class="step-cue b" onclick="seekVid('vid3',4)"><b>0:04</b> <b>Home: SF (47°F · 29 ms)</b> — warm jackets, coats &amp; local SF dining</div>
            <div class="step-cue b" onclick="seekVid('vid3',11)"><b>0:11</b> <b>Austin Summit (66°F)</b> — 1-click switch · 890 Iceberg cohort events!</div>
            <div class="step-cue b" onclick="seekVid('vid3',20)"><b>0:20</b> <b>Plan Future Travel</b> — pick Tokyo / GPS · Fast (<b>944 ms</b>) or Smart-Batch AI</div>
            <div class="step-cue b" onclick="seekVid('vid3',29)"><b>0:29</b> <b>Audit Dashboard (20 ms)</b> — 300 rows, 3 trips (0.94s–1.30s) &amp; 4 Try-Ons!</div>
            <div class="card" style="border-color:var(--blue);background:rgba(56,189,248,0.08);">
              <h4 style="color:var(--blue-l);">Weather Intelligence</h4>
              • Today → live Open-Meteo<br/>
              • Next 14 days → live forecast<br/>
              • Future months → seasonal climate
            </div>
            <div class="card" style="border-color:var(--amber);background:rgba(245,158,11,0.08);">
              <h4 style="color:var(--amber-l);">Everything Recorded!</h4>
              Batch jobs + SQL EXPLAIN + cached Try-Ons + exact outbound retailer URLs clicked.
            </div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Act 5B · 13 global destination presets + custom lat/lon + browser GPS</span><span>12 / {T}</span></div>
    </section>

    <!-- SLIDE 13: ACT 5C & 5D — ONLINE LIVE STUDIO, SMART BATCHING & ICEBERG (VIDEOS 4 & 5!) -->
    <section class="slide">
      <div class="eyebrow a">Act 5 · Online Live Demo — Real-Time Studio, Smart Batching, 50K Iceberg &amp; APIs</div>
      <h1 class="stitle">Under-the-Hood Live Proof: SQL, EXPLAIN, Smart Batch &amp; 24 APIs</h1>
      <div class="ssub" style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
        <span>Switch between Demo 4 &amp; Demo 5 below — or jump to your live browser tab (<code>scripts/local_proxy.py</code>)!</span>
        <span style="display:flex;gap:5px;">
          <button class="vtab active" id="vt4" onclick="switchLiveVid(4)">▶ Video 4: Live Studio (00:54)</button>
          <button class="vtab" id="vt5" onclick="switchLiveVid(5)">▶ Video 5: Batch + Iceberg + API (00:50)</button>
        </span>
      </div>
      <div class="body">
        <!-- Panel 4 -->
        <div id="vp4" class="two" style="grid-template-columns:1.85fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--green);border-width:2px;">
              <video id="vid4" controls preload="metadata" poster="../screenshots/03_recommend_persona_and_dress.png">
                <source src="videos/04_live_realtime_studio_silent.mp4" type="video/mp4" />
              </video>
            </div>
            <div class="cap" style="color:var(--green-l);">▶ Silent Video 4: <code>videos/04_live_realtime_studio_silent.mp4</code> (00:54 · Includes smooth Hybrid Search scroll!)</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.5px,0.72vw,10px);font-weight:800;color:var(--green-l);">DEMO 4 CUES (CLICK TO SEEK)</div>
            <div class="step-cue" onclick="seekVid('vid4',4)"><b>0:04</b> <b>Live Studio</b> — connected to PG 18.4 + Iceberg LIVE</div>
            <div class="step-cue" onclick="seekVid('vid4',10.5)"><b>0:10</b> <b>Upload Photo</b> + GPS + &ldquo;strictly avoid peanuts!&rdquo;</div>
            <div class="step-cue" onclick="seekVid('vid4',17)"><b>0:16</b> <b>Live Result (23.14s)</b> — weather, palette, <code>ai.extract()</code>, Day Plan</div>
            <div class="step-cue" onclick="seekVid('vid4',27)"><b>0:26</b> <b>Food Cards</b> — PostGIS km, <code>ai.if()</code>, +56.5% Iceberg, 👍 sentiment</div>
            <div class="step-cue" onclick="seekVid('vid4',36)"><b>0:35</b> <b>Live SQL &amp; EXPLAIN</b> — full query traceability</div>
            <div class="step-cue" onclick="seekVid('vid4',45)"><b>0:44</b> <b>Hybrid Search (492 ms)</b> — ScaNN + BM25 + RRF</div>
            <div class="code" style="border-color:var(--blue);font-size:clamp(6.4px,0.60vw,8.4px);">LIVE: .venv/bin/python scripts/local_proxy.py
→ http://127.0.0.1:8080/  (and /docs)</div>
          </div>
        </div>
        <!-- Panel 5 -->
        <div id="vp5" class="two" style="display:none;grid-template-columns:1.85fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--amber);border-width:2px;">
              <video id="vid5" controls preload="metadata" poster="../screenshots/08_smart_batching_explain.png">
                <source src="videos/05_live_smart_batch_and_iceberg_silent.mp4" type="video/mp4" />
              </video>
            </div>
            <div class="cap" style="color:var(--amber-l);">▶ Silent Video 5: <code>videos/05_live_smart_batch_and_iceberg_silent.mp4</code> (00:50 · Smart Batching + 50K Iceberg + 24 APIs)</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.5px,0.72vw,10px);font-weight:800;color:var(--amber-l);">DEMO 5 CUES (CLICK TO SEEK)</div>
            <div class="step-cue a" onclick="seekVid('vid5',4)"><b>0:04</b> <b>Smart Batching ON vs OFF</b> — <code>AIFunctionApply</code> (12.5× / 25× cost!)</div>
            <div class="step-cue a" onclick="seekVid('vid5',15.5)"><b>0:15</b> <b>Catalog Enrichment</b> — 3 AI fns in 1 SQL query (4.80s)</div>
            <div class="step-cue a" onclick="seekVid('vid5',23.5)"><b>0:23</b> <b>50K Iceberg HTAP</b> — 301 ms agg · <b>583.7 ms</b> 3-way live join!</div>
            <div class="step-cue a" onclick="seekVid('vid5',34.5)"><b>0:34</b> <b>System Introspection</b> — 8 active PG 18 extensions &amp; flags</div>
            <div class="step-cue a" onclick="seekVid('vid5',42.5)"><b>0:42</b> <b>OpenAPI Swagger</b> — 24 documented REST endpoints (<code>/docs</code>)</div>
            <div class="code" style="border-color:var(--blue);font-size:clamp(6.4px,0.60vw,8.4px);">Full combined silent clip (04:08):
videos/00_full_combined_silent_for_voiceover.mp4</div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Act 5C/D · Note: Studio / captures show initial live run (90 items); live rev 00006 serves 120 items + gemini-4-neon</span><span>13 / {T}</span></div>
    </section>

    <!-- SLIDE 14: VERIFIED BENCHMARKS + FRICTION LOG -->
    <section class="slide">
      <div class="eyebrow">Hackathon Proof · Verified Live Benchmarks &amp; Category 5 Friction Log</div>
      <h1 class="stitle">Real Cloud Measurements + 18 Verified Findings for Product Engineering</h1>
      <div class="ssub">Measured live on <code>aurarec-express-v2</code> (PG 18.4, 1 vCPU, <code>us-west1</code>) &amp; Cloud Run <code>rev 00006-jb4</code> — 5/5 pytest passed.</div>
      <div class="body">
        <div class="img-fit" style="flex:1.25;"><img src="../images/live-benchmarks-chart.png" alt="Live Benchmarks Chart" /></div>
        <div style="font-size:clamp(7px,0.66vw,9.2px);font-weight:800;color:var(--amber-l);letter-spacing:0.04em;flex-shrink:0;">TOP HIGHLIGHTS FROM <code>FRICTION_LOG.md</code> (18 TOTAL: 1 CRITICAL · 6 HIGH · 7 MEDIUM · 4 LOW — PLAIN ENGLISH)</div>
        <table class="ft" style="flex-shrink:0;font-size:clamp(6.8px,0.64vw,9.1px);">
          <thead><tr><th style="width:7%;">ID</th><th style="width:9%;">Level</th><th style="width:48%;">What We Hit (Plain English)</th><th style="width:36%;">How We Worked Around It</th></tr></thead>
          <tbody>
            <tr><td><code><b>F14</b></code></td><td><span class="sev crit">CRITICAL</span></td><td>Force-loading Iceberg into memory hung the 1-vCPU DB &amp; stalled restart (state stayed <code>READY</code>).</td><td style="color:var(--green-l);">Skip force-load — normal SELECT already uses Columnar Engine (301 ms)!</td></tr>
            <tr><td><code><b>F16</b></code></td><td><span class="sev high">HIGH</span></td><td><code>model_info_view</code> only showed deprecated <code>gemini-4-argon</code> ($4/$20), hiding cheaper GA <code>neon</code> ($3/$15) &amp; <code>hydrogen</code> ($1.50/$7.50).</td><td style="color:var(--green-l);">Called <code>gemini-4-neon</code> directly (0 setup!) → saved 25%.</td></tr>
            <tr><td><code><b>F5</b></code></td><td><span class="sev high">HIGH</span></td><td>Smart Batching has a fixed ~20s startup delay whether checking 6 or 50 rows (&lt;1s actual AI work!).</td><td style="color:var(--green-l);">Adaptive: direct calls ≤25 rows; Smart Batch for bulk / Top-100.</td></tr>
            <tr><td><code><b>F4/F12</b></code></td><td><span class="sev high">HIGH</span></td><td>Embeddings ignored 768 limit (returned 3072); Iceberg required per-cluster SA, not project SA.</td><td style="color:var(--green-l);">768-dim Matryoshka SQL helper; auto-discovered cluster SA.</td></tr>
            <tr><td><code><b>F17/F18</b></code></td><td><span class="sev med">MEDIUM</span></td><td>Gemini 4 empty text on tiny token limit; sync DB stalled async FastAPI (2.99s cached Try-On).</td><td style="color:var(--green-l);"><code>thinking_level=LOW</code> + <code>asyncio.to_thread</code> + LRU → <b>255 ms (11×↑)</b>.</td></tr>
          </tbody>
        </table>
      </div>
      <div class="sfoot"><span>Full repro SQL, C++ log lines &amp; GCP op IDs in FRICTION_LOG.md (Category 5 Deliverable)</span><span>14 / {T}</span></div>
    </section>

    <!-- SLIDE 15: BUSINESS VALUE & Q&A -->
    <section class="slide">
      <div class="eyebrow">Summary · Real-World Business Impact &amp; Live Q&amp;A</div>
      <h1 class="stitle">One Database. Zero ETL. $0 Idle. — Ready for Real Customers!</h1>
      <div class="ssub">Prototype in 6 seconds on AlloyDB Express, then upgrade smoothly to enterprise high-availability AlloyDB with zero code rewrites.</div>
      <div class="body" style="justify-content:space-between;">
        <div class="five" style="gap:10px;">
          <div class="kpi b" style="padding:10px 8px;"><b>6 sec</b><span>DB Creation</span><small>Instant Express spin-up</small></div>
          <div class="kpi g" style="padding:10px 8px;"><b>38.7 ms</b><span>Top-100 Read</span><small>~600× faster than live AI</small></div>
          <div class="kpi p" style="padding:10px 8px;"><b>25×</b><span>Lower Batch Cost</span><small>100-row AIFunctionApply</small></div>
          <div class="kpi b" style="padding:10px 8px;"><b>584 ms</b><span>50K Iceberg Join</span><small>Zero ETL copy jobs</small></div>
          <div class="kpi a" style="padding:10px 8px;"><b>$0 idle</b><span>Serverless Bill</span><small>Auto-pause + Cloud Run 0</small></div>
        </div>
        <div class="three" style="gap:12px;">
          <div class="card" style="border-color:var(--green);padding:14px 16px;font-size:clamp(8.8px,0.85vw,12px);line-height:1.48;">
            <h4 style="font-size:clamp(10.5px,1vw,14px);margin-bottom:6px;">🛍 Retail &amp; Fashion</h4>
            Shoppers see outfits <b>on themselves</b> in seconds (3.71s new / 255 ms cached) and jump straight to buy online — every click tracked for attribution.
          </div>
          <div class="card" style="border-color:var(--blue);padding:14px 16px;font-size:clamp(8.8px,0.85vw,12px);line-height:1.48;">
            <h4 style="color:var(--blue-l);font-size:clamp(10.5px,1vw,14px);margin-bottom:6px;">✈️ Travel &amp; Hospitality</h4>
            Airlines, hotels &amp; concierges auto-update wardrobe, restaurant &amp; activity tips the moment a customer books a trip to a new city.
          </div>
          <div class="card" style="border-color:var(--purple);padding:14px 16px;font-size:clamp(8.8px,0.85vw,12px);line-height:1.48;">
            <h4 style="color:var(--purp-l);font-size:clamp(10.5px,1vw,14px);margin-bottom:6px;">💳 Loyalty &amp; Super-Apps</h4>
            Blend years of historical purchase data (Iceberg on GCS) with a tap made 2 seconds ago — without building slow nightly data pipelines.
          </div>
        </div>
        <div class="card" style="background:var(--card2);padding:11px 16px;font-size:clamp(8.5px,0.82vw,11.5px);">
          <h4 style="color:var(--blue-l);margin-bottom:5px;">WHAT&rsquo;S READY IN THIS HACKATHON PRESENTATION KIT</h4>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;line-height:1.55;">
            <div>
              ✅ <b>3 Live Web Apps</b> (<code>/for-you</code> · <code>/lookbook</code> · <code>/</code>) — 0 console errors<br/>
              ✅ <b>24 OpenAPI REST Endpoints</b> (<code>/docs</code>) + <code>scripts/local_proxy.py</code><br/>
              ✅ <b>120 Items · 1,000 Stored Picks · 51,560 Iceberg Rows</b>
            </div>
            <div>
              ✅ <b>5 Silent Short Videos + Combined Master (04:08)</b> for your voice-over<br/>
              ✅ <b>15-Slide Presentation</b> (PPTX + HTML) + Layman Speaking Script<br/>
              ✅ <b>Category 5 Friction Log:</b> 18 Verified Findings (<code>FRICTION_LOG.md</code>)
            </div>
          </div>
        </div>
        <div class="card" style="background:rgba(16,185,129,0.14);border-color:var(--green);border-width:2px;text-align:center;padding:12px;">
          <div style="font-size:clamp(15px,1.75vw,24px);font-weight:900;color:#fff;">Thank You! &nbsp;—&nbsp; Questions &amp; Live Demo Requests?</div>
          <div style="font-family:var(--mono);font-size:clamp(7.5px,0.74vw,10.5px);color:var(--green-l);margin-top:3px;">.venv/bin/python scripts/local_proxy.py &nbsp;→&nbsp; http://127.0.0.1:8080/for-you &nbsp;|&nbsp; /lookbook &nbsp;|&nbsp; / &nbsp;|&nbsp; /docs</div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · AlloyDB Express Hackathon (Dec 2026) · pso-query-benchmark · us-west1</span><span>15 / {T}</span></div>
    </section>
  </div>

  <div class="notes-drawer" id="notesDrawer">
    <div class="nh" id="notesTitle">🗣 Plain-English Voice-Over / Speaking Notes — Slide 1</div>
    <div id="notesBody"></div>
  </div>

  <script>
    const NOTES = {notes_js};
    const slides = Array.from(document.querySelectorAll(".slide"));
    const abtns = Array.from(document.querySelectorAll(".abtn"));
    let idx = 0;

    function pauseAllVideos() {{
      document.querySelectorAll("video").forEach(v => {{ try {{ v.pause(); }} catch (e) {{}} }});
    }}
    function show(n) {{
      pauseAllVideos();
      slides[idx].classList.remove("active");
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add("active");
      document.getElementById("counter").textContent = `${{idx + 1}} / ${{slides.length}}`;
      document.getElementById("pbar").style.width = `${{((idx + 1) / slides.length) * 100}}%`;
      document.getElementById("notesTitle").textContent = `🗣 Plain-English Voice-Over / Speaking Notes — Slide ${{idx + 1}} of ${{slides.length}}`;
      document.getElementById("notesBody").textContent = NOTES[idx] || "";
      abtns.forEach(b => {{
        const [a, z] = b.dataset.range.split(",").map(Number);
        b.classList.toggle("cur", idx >= a && idx <= z);
      }});
    }}
    function go(d) {{ show(idx + d); }}
    function toggleNotes() {{
      const on = document.body.classList.toggle("notes-open");
      document.getElementById("notesBtn").classList.toggle("on", on);
    }}
    function seekVid(id, sec) {{
      const v = document.getElementById(id);
      if (!v) return;
      v.currentTime = sec;
      v.play().catch(() => {{}});
    }}
    function switchLiveVid(which) {{
      pauseAllVideos();
      document.getElementById("vp4").style.display = (which === 4) ? "grid" : "none";
      document.getElementById("vp5").style.display = (which === 5) ? "grid" : "none";
      document.getElementById("vt4").classList.toggle("active", which === 4);
      document.getElementById("vt5").classList.toggle("active", which === 5);
    }}
    document.addEventListener("keydown", e => {{
      if (e.target.tagName === "VIDEO") return;
      if (["ArrowRight","PageDown"," "].includes(e.key)) {{ e.preventDefault(); go(1); }}
      else if (["ArrowLeft","PageUp"].includes(e.key)) {{ e.preventDefault(); go(-1); }}
      else if (e.key === "Home") show(0);
      else if (e.key === "End") show(slides.length - 1);
      else if (e.key === "n" || e.key === "N") toggleNotes();
    }});
    show(0);
  </script>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")
    print(f"[HTML OK] {out_path} ({out_path.stat().st_size / 1024:.1f} KB, {T} slides, 5 embedded silent videos + Press-N notes)")


def main() -> None:
    KIT.mkdir(parents=True, exist_ok=True)
    build_pptx(KIT / "AuraRec_Hackathon_Presentation.pptx")
    build_html(KIT / "AuraRec_Hackathon_Presentation.html")


if __name__ == "__main__":
    main()
