"""Build both an editable 12-slide PowerPoint / Google Slides deck (docs/AuraRec_Pitch_Deck.pptx)
with full presenter speaker notes AND an interactive 13-slide 16:9 HTML keynote deck
(docs/AuraRec_Pitch_Deck.html) featuring an embedded playable demo video on Slide 12.

Updated for Cloud Run rev aurarec-api-00006-jb4:
  - 3 cross-linked web apps: /for-you (alias /persona), /lookbook, /
  - 120 embedded catalog items, 1,000 stored Top-100 rows, 24 OpenAPI paths, 51,560 Iceberg rows
  - Tiered models: gemini-4-neon ($3/$15 vs deprecated argon $4/$20), gemini-3.1-flash-lite-image (3.71s),
    gemini-3.5-flash-lite (797 ms interactive scalar), gemini-embedding-2 (768-dim MRL)
  - 18 verified Category 5 Friction Log findings (F1-F18)
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
IMG = DOCS / "images"
SHOTS = DOCS / "screenshots"

# Theme palette (matches AuraRec Demo Studio, Lookbook & benchmark chart)
C_BG      = RGBColor(11, 15, 23)     # #0B0F17
C_CARD    = RGBColor(18, 24, 38)     # #121826
C_CARD2   = RGBColor(24, 33, 51)     # #182133
C_BORDER  = RGBColor(38, 50, 73)     # #263249
C_TEXT    = RGBColor(238, 242, 248)  # #EEF2F8
C_MUTED   = RGBColor(147, 162, 189)  # #93A2BD
C_GREEN   = RGBColor(16, 185, 129)   # #10B981
C_GREEN_L = RGBColor(110, 231, 183)  # #6EE7B7
C_BLUE    = RGBColor(56, 189, 248)   # #38BDF8
C_BLUE_L  = RGBColor(125, 211, 252)  # #7DD3FC
C_PURPLE  = RGBColor(167, 139, 250)  # #A78BFA
C_PURP_L  = RGBColor(221, 214, 254)  # #DDD6FE
C_AMBER   = RGBColor(245, 158, 11)   # #F59E0B
C_AMBER_L = RGBColor(252, 211, 77)   # #FCD34D
C_RED     = RGBColor(244, 63, 94)    # #F43F5E
C_WHITE   = RGBColor(255, 255, 255)
C_IVORY   = RGBColor(248, 246, 242)
C_CODEBG  = RGBColor(8, 12, 20)


def set_bg(slide, color=C_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill=C_CARD, border=C_BORDER, border_pt=1.0, radius=0.05):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if border:
        shape.line.color.rgb = border
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, left, top, width, height, text, size=13, color=C_TEXT, bold=False,
             align=PP_ALIGN.LEFT, font="Arial", valign=MSO_ANCHOR.TOP, space_after=2.5):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_picture_fit(slide, path: Path, left: float, top: float, max_w: float, max_h: float,
                    border=C_BORDER, frame_bg=C_CODEBG, border_pt=1.25, crop_box: tuple[float, float, float, float] | None = None):
    if not path.exists():
        add_rect(slide, left, top, max_w, max_h, fill=C_CARD2, border=C_AMBER)
        add_text(slide, left + 0.15, top + max_h / 2 - 0.18, max_w - 0.3, 0.36,
                 f"[Missing: {path.name}]", size=11, color=C_AMBER, align=PP_ALIGN.CENTER)
        return
    use_path = path
    if crop_box is not None:
        from io import BytesIO
        with Image.open(path) as im:
            iw, ih = im.size
            cx0, cy0, cx1, cy1 = crop_box
            cropped = im.crop((int(iw * cx0), int(ih * cy0), int(iw * cx1), int(ih * cy1)))
            iw, ih = cropped.size
            buf = BytesIO()
            cropped.save(buf, format="PNG")
            buf.seek(0)
            use_path = buf
    else:
        with Image.open(path) as im:
            iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    if border:
        frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x - 0.02), Inches(y - 0.02), Inches(w + 0.04), Inches(h + 0.04))
        frame.fill.solid()
        frame.fill.fore_color.rgb = frame_bg
        frame.line.color.rgb = border
        frame.line.width = Pt(border_pt)
    slide.shapes.add_picture(str(use_path) if isinstance(use_path, Path) else use_path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_chrome(slide, slide_num: int, total: int, eyebrow: str, title: str, subtitle: str = "",
               footer_left: str = "AuraRec AI  ·  AlloyDB Express Hackathon (Dec 2026)  ·  Category 4: Best Combo + Category 5: Friction Log (18 Findings)"):
    set_bg(slide)
    for col, x, w in [(C_GREEN, 0.0, 4.45), (C_BLUE, 4.45, 4.45), (C_PURPLE, 8.90, 4.433)]:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0), Inches(w), Inches(0.06))
        bar.fill.solid()
        bar.fill.fore_color.rgb = col
        bar.line.fill.background()

    add_text(slide, 0.50, 0.19, 10.5, 0.25, eyebrow.upper(), size=9.5, color=C_GREEN_L, bold=True)
    add_text(slide, 0.50, 0.42, 12.3, 0.46, title, size=22, color=C_WHITE, bold=True)
    if subtitle:
        add_text(slide, 0.50, 0.86, 12.3, 0.30, subtitle, size=11, color=C_MUTED)

    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.50), Inches(7.08), Inches(12.33), Inches(0.014))
    fline.fill.solid()
    fline.fill.fore_color.rgb = C_BORDER
    fline.line.fill.background()
    add_text(slide, 0.50, 7.13, 10.4, 0.26, footer_left, size=8.5, color=C_MUTED)
    add_text(slide, 11.4, 7.13, 1.43, 0.26, f"{slide_num} / {total}", size=9.2, color=C_BLUE_L, bold=True, align=PP_ALIGN.RIGHT)


def set_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def add_kpi(slide, left, top, w, h, value, label, sub="", accent=C_GREEN):
    add_rect(slide, left, top, w, h, fill=C_CARD, border=accent, border_pt=1.3, radius=0.09)
    add_text(slide, left + 0.08, top + 0.07, w - 0.16, 0.36, value, size=19, color=accent, bold=True, align=PP_ALIGN.CENTER, space_after=0)
    add_text(slide, left + 0.06, top + 0.44, w - 0.12, 0.22, label, size=9.3, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0)
    if sub:
        add_text(slide, left + 0.06, top + 0.64, w - 0.12, 0.20, sub, size=7.8, color=C_MUTED, align=PP_ALIGN.CENTER, space_after=0)


def build_pptx(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 12

    # ---------------------------------------------------------------- SLIDE 1: TITLE
    s = prs.slides.add_slide(blank)
    set_bg(s)
    for col, x, w in [(C_GREEN, 0.0, 4.45), (C_BLUE, 4.45, 4.45), (C_PURPLE, 8.90, 4.433)]:
        b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0), Inches(w), Inches(0.08))
        b.fill.solid(); b.fill.fore_color.rgb = col; b.line.fill.background()

    add_rect(s, 0.60, 0.85, 6.75, 0.38, fill=RGBColor(13, 46, 38), border=C_GREEN, border_pt=1.2, radius=0.5)
    add_text(s, 0.72, 0.92, 6.50, 0.25, "ALLOYDB EXPRESS HACKATHON  ·  DEC 7–14, 2026  ·  CAT. 4 BEST COMBO",
             size=9.5, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)

    add_text(s, 0.60, 1.48, 7.2, 0.90, "AuraRec AI", size=52, color=C_WHITE, bold=True)
    add_text(s, 0.60, 2.40, 7.2, 0.90,
             "3-Page Serverless Multimodal Lifestyle\nRecommendation Platform on AlloyDB Express",
             size=20, color=C_BLUE_L)
    add_text(s, 0.60, 3.36, 7.0, 0.88,
             "Consumer /for-you persona review, instant 38.7 ms /lookbook Top-100 with Virtual Try-On\n"
             "& online purchase links, future-travel auto-recompute, and a live SQL/EXPLAIN Studio —\n"
             "powered by one auto-pausing PostgreSQL 18.4 engine, gemini-4-neon & 3.1-flash-lite-image.",
             size=11.5, color=C_MUTED)

    pillars = [
        ("AI Search + Geo", "ScaNN + Image Embed + BM25 + PostGIS", C_GREEN),
        ("AI Functions + Batch", "7x SQL ai.* + 100-Row 25x Lower Cost", C_PURPLE),
        ("Direct Iceberg HTAP", "50K GCS Parquet Rows · Zero-ETL", C_BLUE),
        ("Friction Log (Cat. 5)", "18 Verified PG 18 & Gemini 4 Findings", C_AMBER),
    ]
    for i, (t, sub, col) in enumerate(pillars):
        r, c = divmod(i, 2)
        x, y = 0.60 + c * 3.55, 4.46 + r * 0.84
        add_rect(s, x, y, 3.36, 0.72, fill=C_CARD, border=col, border_pt=1.3, radius=0.12)
        add_text(s, x + 0.16, y + 0.11, 3.04, 0.26, t, size=11.5, color=col, bold=True)
        add_text(s, x + 0.16, y + 0.39, 3.04, 0.24, sub, size=9.2, color=C_TEXT)

    # Bottom 3-page route chips
    for i, (rt, desc, col) in enumerate([
        ("/for-you", "Minimal Persona", C_GREEN),
        ("/lookbook", "Top-100 + Try-On", C_PURPLE),
        ("/", "SQL & EXPLAIN Lab", C_BLUE),
    ]):
        x = 0.60 + i * 2.34
        add_rect(s, x, 6.26, 2.20, 0.50, fill=C_CARD2, border=col, border_pt=1.0, radius=0.15)
        add_text(s, x + 0.10, 6.32, 2.00, 0.20, rt, size=9.8, color=col, bold=True, align=PP_ALIGN.CENTER, font="Courier New", space_after=0)
        add_text(s, x + 0.10, 6.52, 2.00, 0.18, desc, size=8.0, color=C_MUTED, align=PP_ALIGN.CENTER, space_after=0)

    # Right hero visual + live deployment box
    add_picture_fit(s, IMG / "sample-demo-look.jpg", 8.05, 0.90, 4.70, 3.55, border=C_GREEN, border_pt=1.6)
    add_rect(s, 8.05, 4.62, 4.70, 2.14, fill=C_CARD, border=C_BORDER, border_pt=1.1, radius=0.08)
    add_text(s, 8.25, 4.75, 4.30, 0.24, "LIVE PRODUCTION DEPLOYMENT (us-west1)", size=9.2, color=C_GREEN_L, bold=True)
    add_text(s, 8.25, 5.02, 4.30, 1.62,
             "• Cloud Run: aurarec-api-00006-jb4 (min=0, 24 API paths)\n"
             "• AlloyDB Express: PG 18.4 · 6s setup · auto-pause $0 idle\n"
             "• Data: 120 embedded items · 1,000 Top-100 rows · 86 JPEGs\n"
             "• Direct Iceberg v2: 51,560 GCS Parquet rows (zero ETL)\n"
             "• Models: gemini-4-neon + 3.1-flash-lite-image (zero 2.5!)\n"
             "• Verified: 0 console errors across all 3 pages",
             size=9.3, color=C_TEXT, space_after=3.5)

    add_text(s, 0.60, 7.12, 10.5, 0.25, "https://aurarec-api-815285974600.us-west1.run.app  ·  Project: pso-query-benchmark  ·  100% Serverless", size=8.5, color=C_MUTED)
    add_text(s, 11.4, 7.12, 1.43, 0.25, f"1 / {TOTAL}", size=9.2, color=C_BLUE_L, bold=True, align=PP_ALIGN.RIGHT)
    set_notes(s, (
        "Hi judges! AuraRec AI is a 100% serverless multimodal lifestyle recommendation platform built on "
        "AlloyDB Express PostgreSQL 18.4 and Cloud Run (rev 00006-jb4) in us-west1. We target Category 4 (Best Combo: "
        "AI Search + AI Functions + Direct Iceberg Access) and Category 5 (Best Friction Log, 18 verified findings). "
        "One backend serves 3 cross-linked pages: /for-you for minimalist consumer review, /lookbook for precomputed "
        "38.7 ms Top-100 shopping + Virtual Try-On, and / for our real-time SQL & EXPLAIN Developer Studio. "
        "Powered by gemini-4-neon and gemini-3.1-flash-lite-image — zero legacy gemini-2.5 anywhere."
    ))

    # ---------------------------------------------------------------- SLIDE 2: BEFORE / AFTER
    s = prs.slides.add_slide(blank)
    add_chrome(s, 2, TOTAL, "01 · The Problem & Why AlloyDB Express",
               "From 5 Fragmented Services to 1 Serverless Database Engine",
               "Multimodal personalization shouldn't require maintaining a vector DB, search cluster, geo DB, ETL lakehouse & LLM middleware.")
    add_picture_fit(s, IMG / "before-after-consolidation.jpg", 0.55, 1.24, 12.23, 4.65, border=C_BORDER)
    kpis2 = [
        ("5 → 1", "Unified PG 18 Engine", "Vector+BM25+Geo+AI+Iceberg", C_GREEN),
        ("6 sec", "Cluster + Primary Setup", "3s cluster + 3s instance", C_BLUE),
        ("0 ETL", "Direct GCS Iceberg", "51,560 live Parquet rows", C_PURPLE),
        ("$0 idle", "True Scale-to-Zero", "Auto-pause + Cloud Run min=0", C_AMBER),
    ]
    for i, (v, l, sub, col) in enumerate(kpis2):
        add_kpi(s, 0.55 + i * 3.10, 6.02, 2.93, 0.90, v, l, sub, accent=col)
    set_notes(s, (
        "Traditional recommendation engines sprawl across five separate systems: a vector store, Elasticsearch for BM25, "
        "a geospatial database, an ETL pipeline syncing lakehouse history into OLTP, and custom LLM orchestration middleware. "
        "AlloyDB Express consolidates all five into one PostgreSQL 18.4 database provisioned in 6 seconds (3s cluster + 3s primary) "
        "that auto-pauses to $0 when idle."
    ))

    # ---------------------------------------------------------------- SLIDE 3: ARCHITECTURE
    s = prs.slides.add_slide(blank)
    add_chrome(s, 3, TOTAL, "02 · Serverless Cloud Architecture",
               "Co-Located End-to-End Serverless Stack in us-west1",
               "Pooled AlloyDB Python Connector (mTLS, 1.2 ms warm) + Secret Manager + Direct GCS Iceberg + Vertex AI global.")
    add_picture_fit(s, IMG / "architecture-diagram.jpg", 0.55, 1.24, 12.23, 4.78, border=C_BLUE)
    add_rect(s, 0.55, 6.14, 12.23, 0.78, fill=C_CARD, border=C_BLUE, border_pt=1.0, radius=0.08)
    add_text(s, 0.75, 6.22, 11.83, 0.62,
             "LIVE IN pso-query-benchmark (us-west1):  Cloud Run aurarec-api-00006-jb4 (min=0, 1 vCPU/1 GiB, IAM-auth + local_proxy.py)  ·  "
             "AlloyDB Express aurarec-express-v2 (PG 18.4, 8 extensions, 9 flags, 400 MB Columnar Engine, 9 PG + 2 Iceberg tables)\n"
             "GCS gs://pso-query-benchmark-aurarec-usw1 (UBLA, PAP, CSEK-restricted, 1d uploads/ TTL, per-cluster SA IAM)  ·  "
             "Vertex AI global: gemini-4-neon, gemini-3.1-flash-lite-image, gemini-embedding-2",
             size=9.1, color=C_BLUE_L, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    set_notes(s, (
        "All infrastructure is co-located in us-west1 to eliminate cross-region egress and latency. Cloud Run connects via "
        "pooled google-cloud-alloydb-connector mTLS (1.2 ms warm, credentials in Secret Manager) and never exposes static DB IPs. "
        "We pin Vertex AI to the global endpoint to avoid ~10% regional pricing uplift. Direct Iceberg reads GCS via the "
        "per-cluster AlloyDB service account (finding F12) on a hardened bucket (UBLA, PAP, CSEK-restricted, 1-day upload TTL)."
    ))

    # ---------------------------------------------------------------- SLIDE 4: PIPELINE & PRECOMPUTE PATTERN
    s = prs.slides.add_slide(blank)
    add_chrome(s, 4, TOTAL, "03 · Multimodal Pipeline & Production Precompute Pattern",
               "From 23.1s Live AI SQL to 38.7 ms Instant Storefront Reads (~600x Faster)",
               "Pair offline 100-row Smart Batching (AIFunctionApply) with atomic Top-100 snapshots in AlloyDB Express.")
    add_picture_fit(s, IMG / "recommendation-pipeline.jpg", 0.55, 1.24, 12.23, 4.18, border=C_BORDER)
    cards4 = [
        ("Batch-to-Instant Precompute",
         "• Live 16-feature AI pipeline: 23.14s warm (great for SQL lab)\n"
         "• Offline 100-row Smart Batching: 25x lower planner cost\n"
         "• Persists Top-100 per (user, trip) → 38.7 ms online reads\n"
         "• Future-travel HTAP recompute: 913 ms – 1.38s warm", C_GREEN),
        ("Unified Multimodal Search + Geo",
         "• gemini-embedding-2 (768-dim MRL L2-normalized, F4)\n"
         "• Text + raw photo share one vector space inside SQL\n"
         "• 3-way RRF: ScaNN cosine + pg_textsearch BM25 + photo\n"
         "• PostGIS GiST ST_DWithin exact km + 13 travel presets", C_BLUE),
        ("Responsible AI & Privacy-First",
         "• gemini-4-neon maps complexion → 12-season color palette\n"
         "• Height/weight → constructive proportion & fit guidance\n"
         "• Studio / uploads are ephemeral (not stored; 1d GCS TTL)\n"
         "• /for-you & /lookbook portraits are explicit user opt-in", C_PURPLE),
    ]
    for i, (h, body, col) in enumerate(cards4):
        x = 0.55 + i * 4.14
        add_rect(s, x, 5.56, 3.95, 1.38, fill=C_CARD, border=col, border_pt=1.2, radius=0.08)
        add_text(s, x + 0.14, 5.65, 3.67, 0.24, h, size=10.5, color=col, bold=True)
        add_text(s, x + 0.14, 5.91, 3.67, 0.96, body, size=8.6, color=C_TEXT, space_after=2.5)
    set_notes(s, (
        "Here is our single biggest architectural win. Running 5+ LLM SQL functions at request time takes 23.14 seconds warm — "
        "amazing for a live developer SQL debugger, but far too slow for an everyday shopper. So we built db/05_precomputed_lookbook.sql: "
        "precompute Top 100 recommendations ahead of time for every stored demographic profile and home/future-travel plan using "
        "100-row Smart Batching (25x lower cost), then serve consumer pages from indexed PostgreSQL rows in 38.7 ms (~600x faster!). "
        "When a user changes GPS or plans a future trip, warm HTAP recomputes a fresh Top 100 in 913 ms to 1.38 seconds."
    ))

    # ---------------------------------------------------------------- SLIDE 5: NEW /for-you MINIMAL PERSONA
    s = prs.slides.add_slide(blank)
    add_chrome(s, 5, TOTAL, "04 · New Experience: Consumer Persona App (/for-you · alias /persona)",
               "Zero-Jargon Minimalist Review — With 1-Tap In-Place \"On Me\" Flip",
               "Warm-ivory editorial UX designed for everyday shoppers: no SQL, no ScaNN scores, just calm decisions recorded to AlloyDB.")
    fy_shots = [
        (SHOTS / "aarav_fy_01_review_item.png", "1. Review Picks — Aarav Flatlay (89% · $310 · Shop ↗)", C_GREEN),
        (SHOTS / "aarav_fy_02_on_me.png",       "2. Tap \"On Me\" — Aarav In-Place Try-On", C_PURPLE),
        (SHOTS / "aarav_fy_03_todays_plan.png", "3. Today's Plan — SF Wear + Eat + Golden Gate", C_BLUE),
    ]
    for i, (path, cap, col) in enumerate(fy_shots):
        x = 0.50 + i * 4.16
        # Trim only empty outer ivory margins so full card + all 3 Today's Plan columns stay unclipped
        add_picture_fit(s, path, x, 1.28, 4.00, 3.82, border=col, frame_bg=C_IVORY, border_pt=1.5, crop_box=(0.11, 0.05, 0.89, 0.99))
        add_text(s, x, 5.14, 4.00, 0.28, cap, size=8.6, color=col, bold=True, align=PP_ALIGN.CENTER)

    fy_cards = [
        ("Keyboard & Card Flow", "← Skip  ·  S Save  ·  → Love  ·  Space Try On  ·  Undo\nProgressive disclosure: More details & stores collapsed ▾", C_GREEN),
        ("Seamless In-Place Try-On", "Item Photo | ✨ On Me segmented toggle swaps flatlay\ninto the user wearing the look without leaving the card", C_PURPLE),
        ("Browse, Saved Bag & Trips", "Clean photo wall + Saved wardrobe budget estimate ($310)\n+ 3-field \"Going somewhere?\" trip sheet recomputes Top 100", C_BLUE),
        ("100% Backed by AlloyDB", "Same 38.7 ms precomputed API, zero separate backend;\nevery skip, save, love & outbound link click logged live", C_AMBER),
    ]
    for i, (h, b, col) in enumerate(fy_cards):
        x = 0.50 + i * 3.11
        add_rect(s, x, 5.52, 2.97, 1.38, fill=C_CARD, border=col, border_pt=1.1, radius=0.08)
        add_text(s, x + 0.12, 5.62, 2.73, 0.24, h, size=9.8, color=col, bold=True)
        add_text(s, x + 0.12, 5.90, 2.73, 0.92, b, size=8.2, color=C_TEXT, space_after=2.5)
    set_notes(s, (
        "When we asked 'how would a real non-technical user review recommendations with minimal info?', we built /for-you "
        "(also accessible at /persona). It strips away all database terminology into a warm-ivory editorial flow. "
        "Left: one pick at a time with a single clean match label, 1-sentence reason, Shop Online button, and Skip/Save/Love "
        "(with full keyboard shortcuts and Undo). Middle: tapping 'On Me' flips the flatlay right inside the card to Aarav "
        "wearing the exact outfit in 255 ms from cache! Right: Today's Plan pairs one cohesive evening of What to Wear, "
        "Where to Eat, and What to Do. Plus Browse All photo wall, Saved packing bag with budget total, and a 3-field trip sheet."
    ))

    # ---------------------------------------------------------------- SLIDE 6: NEW /lookbook TOP-100 & TRY-ON
    s = prs.slides.add_slide(blank)
    add_chrome(s, 6, TOTAL, "05 · New Experience: Precomputed Top-100 Lookbook (/lookbook)",
               "Click-Photo Virtual Try-On, Online Shopping Links & Future Travel",
               "4 stored profiles · 120 embedded items (86 editorial JPEGs) · 1,000 ranked rows · 4 curated retailer links per item.")
    add_picture_fit(s, SHOTS / "aarav_lb_04_tryon_cognac.png", 0.50, 1.24, 7.15, 4.48, border=C_PURPLE, border_pt=1.6)
    add_text(s, 0.50, 5.73, 7.15, 0.23,
             "▲ Aarav Before/After Try-On: gemini-3.1-flash-lite-image + 3-model picker · +26.4% Iceberg · 4 online shop links · dressing room",
             size=8.1, color=C_PURP_L, bold=True, align=PP_ALIGN.CENTER)

    add_picture_fit(s, SHOTS / "aarav_lb_07_austin_trip.png", 7.82, 1.24, 5.01, 2.13, border=C_GREEN, border_pt=1.3)
    add_text(s, 7.82, 3.38, 5.01, 0.20, "▲ Aarav Austin Summit Trip (66°F · 890 cohort events)", size=7.8, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)

    add_picture_fit(s, SHOTS / "aarav_lb_03_ranked_100.png", 7.82, 3.60, 5.01, 2.12, border=C_BLUE, border_pt=1.3)
    add_text(s, 7.82, 5.73, 5.01, 0.23, "▲ Ranked List #1–#100 (45 ms DB · ScaNN/BM25/Iceberg/Links)", size=7.8, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)

    kpis6 = [
        ("38.7 ms", "Top-100 DB Read", "36 ms Miami switch", C_GREEN),
        ("1,000", "Stored Top-100 Rows", "4 users × 10 contexts", C_BLUE),
        ("3.71 s", "Live Try-On (3.1×↑)", "5.27s e2e · 255ms cache", C_PURPLE),
        ("913 ms", "Future Travel Sync", "Warm HTAP 120 items", C_BLUE),
        ("22 ms", "Recorded Audit Log", "Jobs, try-ons & clicks", C_AMBER),
    ]
    for i, (v, l, sub, col) in enumerate(kpis6):
        add_kpi(s, 0.50 + i * 2.50, 6.02, 2.34, 0.90, v, l, sub, accent=col)
    set_notes(s, (
        "For power users and merchandisers, /lookbook exposes the full precomputed Top-100 storefront backed by "
        "4 stored demographic profiles (led by Aarav Sharma, plus Priya, Liam & more), 120 embedded catalog items, 86 generated editorial JPEGs, "
        "and 1,000 stored Top-100 rows across 10 home and future-travel plans. Clicking any outfit launches the Before/After "
        "Virtual Try-On modal powered by gemini-3.1-flash-lite-image (3.71s raw, 3.1x faster than removed 2.5; 255 ms from cache!) "
        "with a live 3-model picker (3.1-flash-lite-image, 3.1-flash-image, gemini-nano-banana-3), Destination/Studio backdrop toggle, "
        "quick-switch dressing room, and 4 clickable online purchase/booking links (every click logged to user_activity_events!)."
    ))

    # ---------------------------------------------------------------- SLIDE 7: REAL-TIME DEV STUDIO (/)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 7, TOTAL, "06 · Real-Time Developer SQL & AI Studio (/)",
               "Live 16-Feature Best-Combo Pipeline With Full SQL & EXPLAIN Trace",
               "Captured live from Cloud Run: photo upload + live weather + 7x ai.* functions + PostGIS + Direct Iceberg + OLTP feedback.")
    add_picture_fit(s, SHOTS / "03_recommend_persona_and_dress.png", 0.50, 1.26, 6.08, 4.02, border=C_GREEN, border_pt=1.4)
    add_text(s, 0.50, 5.31, 6.08, 0.22, "▲ Live Persona: Warm Autumn palette + ai.extract() + ai.classify() + Day Plan + Dress", size=8.1, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)

    add_picture_fit(s, SHOTS / "05_recommend_food_postgis.png", 6.75, 1.26, 6.08, 4.02, border=C_BLUE, border_pt=1.4)
    add_text(s, 6.75, 5.31, 6.08, 0.22, "▲ Food Cards: PostGIS exact km + ai.if() allergen gate + Iceberg lift & cohort CTR", size=8.1, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)

    st_cards = [
        ("Multimodal Photo Input", "gemini-4-neon color season + in-SQL ai.image_embedding('gemini-embedding-2') in 5.76s (no AI fns)", C_GREEN),
        ("Allergen & Climate Gate", "ai.extract() pulls avoid_allergens: peanuts from prose; ai.if() blocks unsafe dishes semantically", C_PURPLE),
        ("Exact Geo + Iceberg Lift", "PostGIS ST_Distance km badges joined live with 50K GCS Iceberg cohort CTR & regional trend lift", C_BLUE),
        ("Live Loop + SQL Trace", "Click Like → ai.analyze_sentiment() in 771 ms! Every call ships SQL queries + live EXPLAIN plan", C_AMBER),
    ]
    for i, (h, b, col) in enumerate(st_cards):
        x = 0.50 + i * 3.11
        add_rect(s, x, 5.62, 2.97, 1.30, fill=C_CARD, border=col, border_pt=1.1, radius=0.08)
        add_text(s, x + 0.12, 5.72, 2.73, 0.24, h, size=9.6, color=col, bold=True)
        add_text(s, x + 0.12, 5.98, 2.73, 0.86, b, size=8.2, color=C_TEXT, space_after=2.0)
    set_notes(s, (
        "Our root route / remains a full 4-tab Developer SQL & AI Studio so engineers and judges can inspect every single "
        "AlloyDB Express capability in real time: Recommend Studio (23.14s warm full 16-feature combo, down from 153s via "
        "Adaptive Smart Batching), Hybrid AI Search (492 ms warm ScaNN + BM25 RRF), Smart Batching Lab, and Direct Iceberg HTAP "
        "+ System Introspection. Clicking Like saves to user_feedback and scores sentiment right inside SQL via ai.analyze_sentiment()."
    ))

    # ---------------------------------------------------------------- SLIDE 8: SMART BATCHING + GEMINI 4 STACK
    s = prs.slides.add_slide(blank)
    add_chrome(s, 8, TOTAL, "07 · In-DB AI Functions, 100-Row Smart Batching & Tiered Gemini 4 Stack",
               "25× Lower Planner Cost + 25% Cheaper Gemini 4 Neon (Zero Legacy 2.5)",
               "Smart Batching rewrites ai.if() to Custom Scan (AIFunctionApply) with zero SQL edits; right-sized models per latency tier.")

    # Left: Smart Batching screenshot + 100-row EXPLAIN code box
    add_picture_fit(s, SHOTS / "08_smart_batching_explain.png", 0.50, 1.24, 6.18, 3.65, border=C_PURPLE, border_pt=1.4)
    add_text(s, 0.50, 4.91, 6.18, 0.20, "▲ Live Smart Batching Lab: 50-row AIFunctionApply = 12.5× lower cost · 1.51× faster warm", size=7.9, color=C_PURP_L, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.50, 5.18, 6.18, 1.72, fill=C_CODEBG, border=C_GREEN, border_pt=1.1, radius=0.06)
    add_text(s, 0.64, 5.26, 5.90, 1.56,
             "-- STORED 100-ROW PRECOMPUTE EXPLAIN (recommendation_batch_jobs):\n"
             "Custom Scan (AIFunctionApply)\n"
             "  (cost=500044.06..500045.05 rows=33 width=9)\n"
             "  Filter: ai.if(..., model_id => 'gemini-4-neon')\n"
             "  -> Scan on catalog_items (rows=100)\n\n"
             "vs. Row-by-Row Scalar: ~12,500,000 cost  =>  25× LOWER!\n"
             "All 7 SQL ai.* fns: extract · classify · if · rank · generate · sentiment · summarize",
             size=8.3, color=RGBColor(219, 234, 254), font="Courier New", space_after=1.5)

    # Right: Gemini 4 & Image Model Matrix (real native PPTX table!)
    add_text(s, 6.90, 1.22, 5.93, 0.26, "VERIFIED LIVE MODEL & GLOBAL PRICING MATRIX (Dec 14, 2026)", size=9.2, color=C_BLUE_L, bold=True)
    m_rows = [
        ["Model ID", "Global $/1M", "Live Latency", "Role / Status"],
        ["gemini-4-neon", "$3.00 / $15", "3.82s Vis · 3.52s SQL", "ACTIVE · 25% < Argon"],
        ["gemini-4-hydrogen", "$1.50 / $7.50", "4.92s Vis · 4.02s SQL", "GA alt (free tier)"],
        ["gemini-4-argon", "$4.00 / $20", "2.99s Vis · 2.05s SQL", "DEPRECATED (→ Carbon)"],
        ["gemini-3.5-flash-lite", "Low-cost", "797 ms SQL ai.if", "ACTIVE scalar SQL"],
        ["3.1-flash-lite-image", "Image tier", "3.71s raw · 5.27s e2e", "ACTIVE Try-On (3.1×↑)"],
        ["3.1-flash-image", "Image tier", "8.10s raw (HD)", "Modal picker option"],
        ["gemini-nano-banana-3", "Image tier", "15.34s raw (no temp)", "Modal picker option"],
        ["gemini-2.5-flash-img", "Removed", "11.4s avg", "REMOVED (0 left!)"],
        ["gemini-embedding-2", "Embed tier", "207 ms warm (768d)", "ACTIVE text + photo"],
    ]
    tbl_shape = s.shapes.add_table(len(m_rows), 4, Inches(6.90), Inches(1.52), Inches(5.93), Inches(3.78))
    tbl = tbl_shape.table
    col_w = [1.86, 1.04, 1.50, 1.53]
    for ci, cw in enumerate(col_w):
        tbl.columns[ci].width = Inches(cw)
    for ri, row in enumerate(m_rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Pt(4)
            cell.margin_top = cell.margin_bottom = Pt(2)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = C_CARD2
            elif "ACTIVE" in row[3]:
                cell.fill.fore_color.rgb = RGBColor(12, 36, 31)
            elif "DEPRECATED" in row[3] or "REMOVED" in row[3]:
                cell.fill.fore_color.rgb = RGBColor(38, 18, 26)
            else:
                cell.fill.fore_color.rgb = C_CARD
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Courier New" if (ci == 0 and ri > 0) else "Arial"
            p.font.size = Pt(7.8 if ri > 0 else 8.1)
            p.font.bold = (ri == 0 or ci == 0 or "ACTIVE" in val)
            if ri == 0:
                p.font.color.rgb = C_BLUE_L
            elif "ACTIVE" in row[3] and ci == 3:
                p.font.color.rgb = C_GREEN_L
            elif ("DEPRECATED" in row[3] or "REMOVED" in row[3]) and ci == 3:
                p.font.color.rgb = C_RED
            else:
                p.font.color.rgb = C_TEXT

    # Note card under table
    add_rect(s, 6.90, 5.42, 5.93, 1.48, fill=C_CARD, border=C_AMBER, border_pt=1.1, radius=0.08)
    add_text(s, 7.06, 5.51, 5.61, 0.24, "WHY TIERED MODELS + GLOBAL ENDPOINT WIN", size=9.2, color=C_AMBER_L, bold=True)
    add_text(s, 7.06, 5.77, 5.61, 1.06,
             "• gemini-4-neon ran natively in SQL with ZERO create_model() (ai.if 3.52s,\n"
             "  ai.classify 4.38s, ai.generate 5.03s, ai.rank 5.20s) & fixed Vision accuracy\n"
             "  (Deep Autumn vs bright_spring on 3.5-flash-lite) — 25% cheaper than Argon!\n"
             "• Pinning VERTEX_AI_LOCATION=global avoids ~10% regional pricing uplift.\n"
             "• Interactive scalar SQL stays on 3.5-flash-lite (797 ms = 4.4× faster!).",
             size=8.1, color=C_TEXT, space_after=2.2)
    set_notes(s, (
        "On the left: live proof of AlloyDB Express PG 18 Smart Batching. Enabling enable_ai_function_acceleration turns "
        "row-by-row ai.if() filters into Custom Scan (AIFunctionApply) — 9x lower planner cost at 36 rows, 12.5x at 50 rows "
        "(1.51x measured wall-clock speedup!), and 25x lower at 100 rows (500K vs 12.5M) stored in our Lookbook batch audit! "
        "On the right: our live-benchmarked Gemini 4 & Image Model matrix. We benchmarked all Gemini 4 models and chose "
        "gemini-4-neon ($3/$15) — 25% cheaper than deprecated argon ($4/$20, which routes to Carbon and is the ONLY Gemini 4 "
        "currently shown in model_info_view — see F16!). We also upgraded Virtual Try-On to gemini-3.1-flash-lite-image "
        "(3.71s raw, 3.1x faster than removed 2.5) and left gemini-4-hydrogen ($1.50/$7.50) verified as a 1-env-var swap."
    ))

    # ---------------------------------------------------------------- SLIDE 9: DIRECT APACHE ICEBERG
    s = prs.slides.add_slide(blank)
    add_chrome(s, 9, TOTAL, "08 · Direct Apache Iceberg Access (Zero-ETL HTAP)",
               "Live 3-Way Join Over 50,000 GCS Parquet Rows in 583.7 ms",
               "No BigQuery export, no CDC sync jobs: AlloyDB Express queries Iceberg v2 natively via the 400 MB Columnar Engine.")
    add_picture_fit(s, IMG / "iceberg-htap-diagram.jpg", 0.50, 1.26, 6.08, 3.96, border=C_BLUE, border_pt=1.4)
    add_text(s, 0.50, 5.25, 6.08, 0.22, "▲ Zero-ETL Architecture: GCS Iceberg v2 Parquet → Columnar Engine (400 MB) → OLTP", size=8.0, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)

    add_picture_fit(s, SHOTS / "10_iceberg_htap_trends.png", 6.75, 1.26, 6.08, 3.96, border=C_GREEN, border_pt=1.4)
    add_text(s, 6.75, 5.25, 6.08, 0.22, "▲ Live Cloud Run Tab: 50,000 Events + 1,560 Regional Trends + Live user_feedback", size=8.0, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s, 0.50, 5.56, 6.08, 1.34, fill=C_CODEBG, border=C_BLUE, border_pt=1.1, radius=0.06)
    add_text(s, 0.65, 5.66, 5.78, 1.14,
             "CREATE TABLE iceberg_user_interactions (\n"
             "  event_id BIGINT NOT NULL, item_id TEXT NOT NULL,\n"
             "  city TEXT NOT NULL, season TEXT NOT NULL, ...\n"
             ") USING iceberg WITH (\n"
             "  uri = 'gs://pso-query-benchmark-aurarec-usw1/iceberg/user_interaction_history'\n"
             ");  -- 50,000 rows (1.0 MB Snappy Parquet) + 1,560 trends (39 KB)",
             size=8.1, color=RGBColor(219, 234, 254), font="Courier New", space_after=1.5)

    add_rect(s, 6.75, 5.56, 6.08, 1.34, fill=C_CODEBG, border=C_GREEN, border_pt=1.1, radius=0.06)
    add_text(s, 6.90, 5.66, 5.78, 1.14,
             "-> Custom Scan (columnar scan) on iceberg_user_interactions\n"
             "     Filter: (season = 'winter') · search mode: native\n\n"
             "✓ COUNT(*) 50,000 rows: 513 ms   |  ✓ Filtered Agg: 301.5 ms\n"
             "✓ 3-Way Live HTAP Join (Iceberg + catalog + feedback): 583.7 ms\n"
             "✓ Per-cluster SA IAM (c-...@gcp-sa-alloydb · see F12 & F14!)",
             size=8.1, color=C_GREEN_L, font="Courier New", space_after=1.5)
    set_notes(s, (
        "Direct Apache Iceberg Access lets AuraRec join 50,000 historical interaction events and 1,560 regional seasonal trend "
        "rows (clean Iceberg v2 Snappy Parquet on GCS) straight against operational catalog_items and live OLTP user_feedback "
        "in a single SQL query — zero ETL! A filtered aggregate returns in 301.5 ms, COUNT(*) in 513 ms, and our live 3-way "
        "HTAP join finishes in 583.7 ms via Custom Scan (columnar scan) in native mode (we do NOT call force_foreground add per F14)."
    ))

    # ---------------------------------------------------------------- SLIDE 10: VERIFIED LIVE BENCHMARKS
    s = prs.slides.add_slide(blank)
    add_chrome(s, 10, TOTAL, "09 · Verified Live Benchmarks (Cloud Run rev 00006-jb4 + PG 18.4)",
               "Smart Batching O(1) Scaling Curve & End-to-End Production Latencies",
               "Every number measured live on aurarec-express-v2 (1 vCPU, us-west1-a) and Cloud Run — 5/5 pytest + 0 console errors.")
    add_picture_fit(s, IMG / "live-benchmarks-chart.png", 0.50, 1.24, 12.33, 4.66, border=C_BORDER)
    kpis10 = [
        ("38.7 ms", "Top-100 DB Read", "36 ms Miami · 22 ms audit", C_GREEN),
        ("~600×", "Online Speedup", "vs 23.14s warm live AI", C_GREEN),
        ("25×", "Lower EXPLAIN Cost", "100-row AIFunctionApply", C_PURPLE),
        ("3.71 s", "Try-On (3.1×↑)", "vs 11.4s old 2.5 model", C_PURPLE),
        ("301 ms", "50K Iceberg Agg", "584 ms 3-way HTAP join", C_BLUE),
    ]
    for i, (v, l, sub, col) in enumerate(kpis10):
        add_kpi(s, 0.50 + i * 2.50, 6.02, 2.34, 0.90, v, l, sub, accent=col)
    set_notes(s, (
        "Here are our verified live benchmarks. On the left, our controlled Smart Batching experiment proves a flat O(1) "
        "scaling curve (~20.8–21.0s for 6, 12, 36, and 50 rows) due to a fixed ~20s channel-setup overhead (F5), beating scalar "
        "past ~33 rows (1.51x at 50 rows). And the full 100-row cold precompute + HTAP + atomic insert ran in 42.7s with 25x "
        "lower EXPLAIN cost — delivering our flat 38.7 ms blue online read baseline (~600x faster than 23.14s live AI!). "
        "Note: fixing the 20s init in F5 would make 50-row AIFunctionApply run in ~1s (30x speedup!)."
    ))

    # ---------------------------------------------------------------- SLIDE 11: FRICTION LOG (18 FINDINGS)
    s = prs.slides.add_slide(blank)
    add_chrome(s, 11, TOTAL, "10 · Category 5 Bonus: Best Friction Log (18 Verified Findings · F1–F18)",
               "Actionable Engineering Feedback With Exact Errors, Logs & Op IDs",
               "1 Critical · 6 High · 7 Medium · 4 Low — top 9 highlights below (full repro SQL & C++ source lines in FRICTION_LOG.md).",
               footer_left="AuraRec AI  ·  FRICTION_LOG.md (Category 5 Deliverable — 18 Verified Findings, Dec 13–14, 2026)")

    f_rows = [
        ["ID", "Severity", "Area", "Verified Observation", "Workaround Applied"],
        ["F14", "CRITICAL", "Iceberg / Columnar", "google_columnar_engine_add(iceberg, force_foreground=>true) spawns 2 workers on 1 vCPU, wedges PG (state stays READY) & fails restart.", "Skip force_foreground; direct SELECT already runs native columnar scan (301 ms)."],
        ["F16", "HIGH", "Model Registry", "model_info_view ONLY lists deprecated gemini-4-argon ($4/$20 → Carbon) and omits cheaper GA gemini-4-neon ($3/$15) & hydrogen ($1.50/$7.50) — yet all 3 work in SQL!", "Pass explicit model_id=>'gemini-4-neon'; tiered 3.5-flash-lite for fast scalar SQL."],
        ["F5",  "HIGH", "Smart Batching", "AIFunctionApply & array TVFs incur flat ~20.0s fixed setup overhead per op (6 rows=20.9s, 50 rows=20.97s; <1s actual parallel inference!).", "Adaptive Batching: scalar ≤25 rows, AIFunctionApply >25 rows / offline Top-100."],
        ["F6",  "HIGH", "AI Query Planner", "Wrapping table in FROM (SELECT ... LIMIT n) silently disables AIFunctionApply (falls back to row-by-row Subquery Scan).", "Flat single-table query: WHERE item_id = ANY(ARRAY[...])."],
        ["F3",  "HIGH", "Model Catalog", "Retired gemini-2.5-flash / 2.5-flash-lite still marked GOOGLE_AVAILABLE in model_info_view → HTTP 404 from Vertex AI.", "Removed all gemini-2.5; use default 3.5-flash-lite or explicit gemini-4-neon."],
        ["F4",  "HIGH", "Embeddings", "ai.text_embedding & ai.image_embedding ignore out_dimensions=>768, always returning 3072 dims (which also timed out ScaNN on 1 vCPU, F8).", "l2_normalize(subvector(..., 1, 768)) Matryoshka SQL helper."],
        ["F12", "HIGH", "Iceberg IAM", "Direct Iceberg reads GCS as per-cluster SA (c-...@gcp-sa-alloydb), NOT project agent service-<NUM>@gcp-sa-alloydb.", "Auto-discover via clusters describe --format='value(serviceAccountEmail)'."],
        ["F17", "MEDIUM", "Gemini 4 / NB3 API", "Gemini 4 rejects thinking_level=MINIMAL/NONE & returns empty text on small max_output_tokens; opaque 400 on IMAGE; NB3 rejects temperature.", "thinking_level=LOW + max_output_tokens=1536; 3.1-flash-lite-image; strip temp for NB3."],
        ["F18", "MEDIUM", "Async Connector", "Sync pg8000 AlloyDB Connector in async def FastAPI stalls event loop (2.99s cached Try-On); request-time ai.* (23.1s) too slow for UX.", "asyncio.to_thread + column projection + LRU (255 ms!) + offline Top-100 (38.7 ms)."],
    ]
    ft_shape = s.shapes.add_table(len(f_rows), 5, Inches(0.50), Inches(1.26), Inches(12.33), Inches(5.32))
    ft = ft_shape.table
    for ci, cw in enumerate([0.60, 0.96, 1.56, 5.42, 3.79]):
        ft.columns[ci].width = Inches(cw)
    sev_colors = {"CRITICAL": C_RED, "HIGH": C_AMBER_L, "MEDIUM": C_BLUE_L}
    for ri, row in enumerate(f_rows):
        for ci, val in enumerate(row):
            cell = ft.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Pt(5)
            cell.margin_top = cell.margin_bottom = Pt(2)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_CARD2 if ri == 0 else (C_CARD if ri % 2 == 1 else RGBColor(15, 20, 32))
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.CENTER if ci in (0, 1) else PP_ALIGN.LEFT
            p.font.name = "Courier New" if (ci == 0 and ri > 0) else "Arial"
            p.font.size = Pt(8.2 if ri == 0 else 7.6)
            p.font.bold = (ri == 0 or ci in (0, 1))
            if ri == 0:
                p.font.color.rgb = C_BLUE_L
            elif ci == 1:
                p.font.color.rgb = sev_colors.get(val, C_TEXT)
            elif ci == 4:
                p.font.color.rgb = C_GREEN_L
            elif ci == 0:
                p.font.color.rgb = C_WHITE
            else:
                p.font.color.rgb = C_TEXT

    add_text(s, 0.50, 6.68, 12.33, 0.28,
             "+ 9 more verified items in FRICTION_LOG.md:  F1 (--cpu-count=2 rejected vs --help) · F2 (alpha-only flag / no cluster --labels) · "
             "F7 (20s cold session init) · F8 (ScaNN 3072d timeout + opclass) · F9 (trailing DNS dot) · F10 (region) · F11 (no flags list) · "
             "F13 (deferred NOT NULL) · F15 (warm-pool 55s flag restart).",
             size=7.9, color=C_MUTED)
    set_notes(s, (
        "For Category 5 (Best Friction Log), we didn't just file vague notes — we captured 18 verified engineering findings "
        "with exact error strings, Cloud Logging C++ file/line numbers, request/operation IDs, controlled benchmarks, and working workarounds. "
        "Highlights: F14 (Critical P0 1-vCPU Iceberg force_foreground hang + failed restart), F16 (High — model_info_view only shows "
        "deprecated gemini-4-argon while omitting cheaper GA neon & hydrogen that work natively!), F5 (flat 20s batch init overhead), "
        "F17 (Gemini 4 thinking floor + NB3 temperature rejection), and F18 (sync pg8000 stalling FastAPI async loop → 2.99s down to 255 ms)."
    ))

    # ---------------------------------------------------------------- SLIDE 12: IMPACT & DELIVERABLES
    s = prs.slides.add_slide(blank)
    add_chrome(s, 12, TOTAL, "11 · Enterprise Impact, Full Auditability & Submission Deliverables",
               "One Database. Zero ETL. $0 Idle. — Ready for Demo Slam",
               "Prototype on AlloyDB Express in 6 seconds at $0 idle, then upgrade seamlessly to production HA AlloyDB.")

    # Col 1: Enterprise Use Cases
    add_rect(s, 0.50, 1.28, 3.88, 4.92, fill=C_CARD, border=C_GREEN, border_pt=1.3, radius=0.08)
    add_text(s, 0.70, 1.44, 3.48, 0.28, "ENTERPRISE USE CASES", size=10.5, color=C_GREEN_L, bold=True)
    uc = [
        ("Retail & Fashion", "1-tap Virtual Try-On + 12-season color discovery + precomputed Top-100 + tracked outbound shop links."),
        ("Travel & Hospitality", "Future-travel auto-recompute with live/14-day/seasonal climate + PostGIS dining & activities."),
        ("Loyalty & Super-Apps", "Real-time OLTP likes/saves/clicks joined directly with GCS Iceberg cohorts — zero ETL."),
        ("Why AlloyDB Express Wins", "6s spin-up · auto-pause to $0 idle · 100% PostgreSQL 18 · seamless upgrade to HA AlloyDB · full SQL governance & auditability."),
    ]
    yy = 1.84
    for h, b in uc:
        add_text(s, 0.70, yy, 3.48, 0.24, h, size=10.0, color=C_WHITE, bold=True)
        add_text(s, 0.70, yy + 0.24, 3.48, 0.74, b, size=8.6, color=C_MUTED, space_after=2.0)
        yy += 1.06

    # Col 2: Stacked Audit Log + Swagger screenshots
    add_picture_fit(s, SHOTS / "aarav_lb_09_audit.png", 4.58, 1.28, 4.18, 2.26, border=C_BLUE, border_pt=1.3)
    add_text(s, 4.58, 3.55, 4.18, 0.20, "▲ Aarav Recorded Batch Jobs & Audit (20 ms DB)", size=7.8, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)
    add_picture_fit(s, SHOTS / "12_openapi_swagger.png", 4.58, 3.79, 4.18, 2.22, border=C_PURPLE, border_pt=1.3)
    add_text(s, 4.58, 6.02, 4.18, 0.20, "▲ 24 Documented OpenAPI Paths (Swagger /docs)", size=7.8, color=C_PURP_L, bold=True, align=PP_ALIGN.CENTER)

    # Col 3: Deliverables Checklist
    add_rect(s, 8.95, 1.28, 3.88, 4.92, fill=C_CARD, border=C_PURPLE, border_pt=1.3, radius=0.08)
    add_text(s, 9.15, 1.44, 3.48, 0.28, "DELIVERABLES CHECKLIST", size=10.5, color=C_PURP_L, bold=True)
    items12 = [
        ("✓  Narrated 3-Page Demo Video", "docs/AuraRec_Demo_Video.mp4 (1280×720 H.264+AAC, 14 chapters, inside 3–5 min)"),
        ("✓  3 Live Web Apps (0 Console Errors)", "/for-you (/persona) · /lookbook · / on Cloud Run rev 00006-jb4"),
        ("✓  24 OpenAPI Paths + Local Proxy", "FastAPI + Swagger /docs + auto-refreshing scripts/local_proxy.py"),
        ("✓  Pitch Decks (PPTX + HTML)", "12-slide editable PPTX w/ speaker notes + 13-slide HTML w/ embedded MP4"),
        ("✓  5 SQL Scripts + Repro Repo", "120 embedded items, 1,000 Top-100 rows, 51,560 Iceberg rows, 5/5 pytest"),
        ("✓  Category 5 Friction Log", "FRICTION_LOG.md — 18 verified findings (F1–F18) w/ logs, SQL & op IDs"),
    ]
    yy = 1.84
    for h, b in items12:
        add_text(s, 9.15, yy, 3.48, 0.22, h, size=9.2, color=C_GREEN_L, bold=True)
        add_text(s, 9.15, yy + 0.22, 3.48, 0.44, b, size=7.9, color=C_TEXT, space_after=1.5)
        yy += 0.71

    # Bottom banner
    add_rect(s, 0.50, 6.34, 12.33, 0.58, fill=RGBColor(13, 46, 38), border=C_GREEN, border_pt=1.3, radius=0.14)
    add_text(s, 0.70, 6.46, 11.93, 0.34,
             "Thank You!   ·   Try it live (zero 403s):   .venv/bin/python scripts/local_proxy.py   →   http://127.0.0.1:8080/for-you  |  /lookbook  |  /",
             size=10.2, color=C_GREEN_L, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    set_notes(s, (
        "Wrapping up: AuraRec proves that retail, travel, and loyalty platforms can ship sub-40ms hyper-personalized "
        "experiences — complete with Virtual Try-On, future-travel recompute, online shopping link tracking, 50K-row "
        "Direct Iceberg analytics, and full audit logs (22 ms) — on ONE serverless AlloyDB Express PG 18.4 database at $0 idle. "
        "All deliverables are ready: narrated demo video, 12-slide editable deck + interactive HTML deck, 3 live web pages, "
        "24 OpenAPI endpoints, zero legacy gemini-2.5 models, and our 18-finding Category 5 Friction Log. Thank you!"
    ))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"[PPTX OK] {out_path} ({out_path.stat().st_size / (1024*1024):.2f} MB, {len(prs.slides)} slides, all w/ speaker notes)")


def build_html_deck(out_path: Path, video_duration_label: str = "~4m 30s") -> None:
    TOTAL = 13
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AuraRec AI — AlloyDB Express Hackathon Pitch Deck (13 Slides)</title>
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
    display: flex; align-items: center; justify-content: space-between; padding: 0 16px;
    font-size: 12px; flex-shrink: 0;
  }}
  .topbar .left {{ display: flex; align-items: center; gap: 9px; font-weight: 700; color: #fff; }}
  .topbar .controls {{ display: flex; align-items: center; gap: 7px; }}
  .tbtn {{
    background: var(--card2); border: 1px solid var(--border); color: var(--text);
    padding: 3px 10px; border-radius: 6px; cursor: pointer; font-size: 11.5px; font-weight: 600;
  }}
  .tbtn:hover {{ border-color: var(--green); color: var(--green-l); }}
  .progress {{ height: 3px; background: #111827; flex-shrink: 0; }}
  .progress-bar {{ height: 100%; background: linear-gradient(90deg, var(--green), var(--blue), var(--purple)); transition: width 0.25s ease; }}

  .stage {{ flex: 1; display: grid; place-items: center; padding: 10px; overflow: hidden; }}
  .slide {{
    display: none;
    width: min(97vw, calc((100vh - 64px) * 16 / 9));
    aspect-ratio: 16 / 9;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 12px;
    box-shadow: 0 22px 60px rgba(0,0,0,0.68);
    position: relative;
    overflow: hidden;
    padding: 1.9% 3.2% 3.5%;
    flex-direction: column;
  }}
  .slide::before {{
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px;
    background: linear-gradient(90deg, var(--green), var(--blue), var(--purple));
  }}
  .slide.active {{ display: flex; animation: fadeIn 0.2s ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0.35; transform: translateY(3px); }} to {{ opacity: 1; transform: none; }} }}

  .eyebrow {{ font-size: clamp(8px, 0.78vw, 11px); font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; color: var(--green-l); flex-shrink: 0; }}
  h1.stitle {{ font-size: clamp(16px, 2.0vw, 28px); font-weight: 800; margin-top: 1px; color: #fff; letter-spacing: -0.02em; line-height: 1.15; flex-shrink: 0; }}
  .ssub {{ font-size: clamp(9px, 0.90vw, 13px); color: var(--muted); margin-top: 2px; margin-bottom: 8px; flex-shrink: 0; }}
  .body {{ flex: 1; display: flex; flex-direction: column; gap: 8px; min-height: 0; overflow: hidden; }}

  .img-fit {{
    flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center;
    background: #080c14; border: 1px solid var(--border); border-radius: 9px; overflow: hidden;
  }}
  .img-fit.ivory {{ background: var(--ivory); }}
  .img-fit img, .img-fit video {{ width: 100%; height: 100%; object-fit: contain; display: block; }}

  .kpi-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(105px, 1fr)); gap: 9px; flex-shrink: 0; }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 9px;
    padding: 6px 8px; text-align: center;
  }}
  .kpi.g {{ border-color: var(--green); }} .kpi.b {{ border-color: var(--blue); }}
  .kpi.p {{ border-color: var(--purple); }} .kpi.a {{ border-color: var(--amber); }}
  .kpi b {{ display: block; font-size: clamp(14px, 1.6vw, 23px); color: var(--green); line-height: 1.1; }}
  .kpi.b b {{ color: var(--blue); }} .kpi.p b {{ color: var(--purple); }} .kpi.a b {{ color: var(--amber); }}
  .kpi span {{ display: block; font-size: clamp(8px, 0.76vw, 10.8px); color: var(--text); font-weight: 700; margin-top: 2px; }}
  .kpi small {{ display: block; font-size: clamp(7px, 0.64vw, 9px); color: var(--muted); }}

  .two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; flex: 1; min-height: 0; }}
  .three {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; min-height: 0; }}
  .four {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; flex-shrink: 0; }}
  .col {{ display: flex; flex-direction: column; min-height: 0; gap: 4px; }}

  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 9px; padding: 8px 11px;
    font-size: clamp(8px, 0.76vw, 10.8px); line-height: 1.38;
  }}
  .card h4 {{ font-size: clamp(8.5px, 0.84vw, 11.8px); color: var(--green-l); margin-bottom: 3px; font-weight: 800; }}
  .code {{
    background: #080c14; border: 1px solid var(--border); border-radius: 7px; padding: 6px 9px;
    font-family: var(--mono); font-size: clamp(7.2px, 0.68vw, 9.7px); color: #dbeafe;
    white-space: pre-wrap; line-height: 1.35; flex-shrink: 0;
  }}
  .cap {{ font-size: clamp(7.2px, 0.68vw, 9.6px); color: var(--blue-l); text-align: center; font-weight: 700; flex-shrink: 0; }}
  .rchip {{
    background: var(--card2); border: 1px solid var(--border); border-radius: 8px;
    padding: 5px 8px; text-align: center;
  }}
  .rchip code {{ display: block; font-family: var(--mono); font-weight: 800; font-size: clamp(8.5px, 0.8vw, 11px); }}
  .rchip span {{ font-size: clamp(7px, 0.64vw, 9px); color: var(--muted); }}

  .sfoot {{
    position: absolute; bottom: 0; left: 3.2%; right: 3.2%; height: 24px;
    border-top: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between;
    font-size: clamp(7.2px, 0.66vw, 9.5px); color: var(--muted); background: var(--bg);
  }}
  code {{ font-family: var(--mono); font-size: 0.94em; }}

  table.ft {{ width: 100%; border-collapse: collapse; font-size: clamp(7.8px, 0.74vw, 10.6px); line-height: 1.32; }}
  table.ft th {{ text-align: left; padding: 6px 8px; background: var(--card2); color: var(--blue-l); border-bottom: 1px solid var(--border); font-weight: 800; }}
  table.ft td {{ padding: 6px 8px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
  table.ft.flog {{ font-size: clamp(8.2px, 0.77vw, 11.0px); line-height: 1.35; }}
  table.ft.flog th {{ padding: 7px 9px; }}
  table.ft.flog td {{ padding: 7.5px 9px; }}
  .fy-zoom img {{ width: 100%; height: 100%; object-fit: contain; transform: scale(1.26); transform-origin: center 54%; }}
  table.ft tr.active-row td {{ background: rgba(16,185,129,0.09); }}
  table.ft tr.dead-row td {{ background: rgba(244,63,94,0.09); }}
  .sev {{ display: inline-block; padding: 1px 6px; border-radius: 999px; font-weight: 800; font-size: 0.82em; border: 1px solid; white-space: nowrap; }}
  .sev.crit {{ color: var(--red); border-color: var(--red); background: rgba(244,63,94,0.14); }}
  .sev.high {{ color: var(--amber-l); border-color: var(--amber); background: rgba(245,158,11,0.14); }}
  .sev.med  {{ color: var(--blue-l); border-color: var(--blue); background: rgba(56,189,248,0.14); }}

  @media print {{
    body {{ height: auto; overflow: visible; background: #0b0f17; }}
    .topbar, .progress {{ display: none !important; }}
    .stage {{ display: block; padding: 0; }}
    .slide {{ display: flex !important; width: 100%; border: none; border-radius: 0; page-break-after: always; box-shadow: none; }}
  }}
</style>
</head>
<body>
  <div class="topbar">
    <div class="left">
      <span style="display:inline-grid;place-items:center;width:22px;height:22px;border-radius:6px;background:linear-gradient(135deg,#10b981,#0ea5e9);color:#04131a;font-weight:900;">A</span>
      <span>AuraRec AI · AlloyDB Express Hackathon (rev 00006-jb4 · gemini-4-neon)</span>
    </div>
    <div class="controls">
      <button class="tbtn" onclick="go(-1)">← Prev</button>
      <span id="counter" style="font-family:var(--mono);color:var(--blue-l);min-width:58px;text-align:center;">1 / {TOTAL}</span>
      <button class="tbtn" onclick="go(1)">Next →</button>
      <button class="tbtn" onclick="show(11)">▶ Video</button>
      <button class="tbtn" onclick="document.documentElement.requestFullscreen?.()">⛶ Fullscreen</button>
      <button class="tbtn" onclick="window.print()">🖨 Print / PDF</button>
    </div>
  </div>
  <div class="progress"><div class="progress-bar" id="pbar"></div></div>

  <div class="stage">
    <!-- SLIDE 1: TITLE -->
    <section class="slide active">
      <div class="two" style="grid-template-columns:1.38fr 1fr;align-items:center;gap:20px;">
        <div style="display:flex;flex-direction:column;gap:10px;">
          <div><span style="background:rgba(16,185,129,0.14);border:1px solid var(--green);color:var(--green-l);padding:4px 12px;border-radius:999px;font-size:clamp(8px,0.75vw,10.5px);font-weight:800;letter-spacing:0.06em;">ALLOYDB EXPRESS HACKATHON · DEC 7–14, 2026 · CAT. 4 BEST COMBO</span></div>
          <div style="font-size:clamp(32px,4.2vw,60px);font-weight:900;letter-spacing:-0.03em;line-height:1.02;background:linear-gradient(135deg,#fff 40%,#6ee7b7 80%,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">AuraRec AI</div>
          <div style="font-size:clamp(13px,1.5vw,21px);color:var(--blue-l);line-height:1.26;">3-Page Serverless Multimodal Lifestyle Recommendation Platform on AlloyDB Express</div>
          <div style="font-size:clamp(9px,0.88vw,12.5px);color:var(--muted);line-height:1.45;">Minimalist consumer <code>/for-you</code> persona review, instant <b>38.7 ms</b> <code>/lookbook</code> Top-100 with Virtual Try-On &amp; online purchase links, future-travel auto-recompute, and a live SQL/EXPLAIN Studio — on <b style="color:#fff;">one auto-pausing PostgreSQL 18.4 database</b>.</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
            <div class="card" style="border-color:var(--green);"><h4>AI Search + Geo</h4><span style="color:var(--muted);">ScaNN + Image Embed + BM25 + PostGIS</span></div>
            <div class="card" style="border-color:var(--purple);"><h4 style="color:var(--purple);">AI Functions + Batch</h4><span style="color:var(--muted);">7× SQL ai.* + 100-Row 25× Lower Cost</span></div>
            <div class="card" style="border-color:var(--blue);"><h4 style="color:var(--blue-l);">Direct Iceberg HTAP</h4><span style="color:var(--muted);">50K GCS Parquet Rows · Zero-ETL</span></div>
            <div class="card" style="border-color:var(--amber);"><h4 style="color:var(--amber-l);">Friction Log (Cat. 5)</h4><span style="color:var(--muted);">18 Verified PG 18 &amp; Gemini 4 Findings</span></div>
          </div>
          <div class="three" style="gap:8px;">
            <div class="rchip" style="border-color:var(--green);"><code style="color:var(--green-l);">/for-you</code><span>Minimal Persona Review</span></div>
            <div class="rchip" style="border-color:var(--purple);"><code style="color:var(--purp-l);">/lookbook</code><span>Top-100 + Try-On + Travel</span></div>
            <div class="rchip" style="border-color:var(--blue);"><code style="color:var(--blue-l);">/</code><span>Real-Time SQL Studio</span></div>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:9px;height:94%;min-height:0;">
          <div class="img-fit" style="border-color:var(--green);border-width:2px;"><img src="images/sample-demo-look.jpg" alt="Deep Autumn fashion flatlay" style="object-fit:cover;" /></div>
          <div class="card" style="flex-shrink:0;">
            <h4>LIVE PRODUCTION DEPLOYMENT (us-west1)</h4>
            • <b>Cloud Run:</b> <code>aurarec-api-00006-jb4</code> (min=0 · 24 API paths)<br/>
            • <b>AlloyDB Express:</b> PG 18.4 · 6s setup · auto-pause $0 idle<br/>
            • <b>Catalog:</b> 120 items · 1,000 Top-100 rows · 86 editorial JPEGs<br/>
            • <b>Iceberg v2:</b> 51,560 GCS Parquet rows · <b>Zero ETL</b><br/>
            • <b>Models:</b> <code>gemini-4-neon</code> + <code>3.1-flash-lite-image</code> (0 legacy 2.5)
          </div>
        </div>
      </div>
      <div class="sfoot"><span>https://aurarec-api-815285974600.us-west1.run.app · Project: pso-query-benchmark · 100% Serverless</span><span>1 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 2: BEFORE / AFTER -->
    <section class="slide">
      <div class="eyebrow">01 · The Problem &amp; Why AlloyDB Express</div>
      <h1 class="stitle">From 5 Fragmented Services to 1 Serverless Database Engine</h1>
      <div class="ssub">Multimodal personalization shouldn't require maintaining a vector DB, search cluster, geo DB, ETL lakehouse, and LLM middleware.</div>
      <div class="body">
        <div class="img-fit"><img src="images/before-after-consolidation.jpg" alt="Before vs After consolidation" /></div>
        <div class="kpi-row">
          <div class="kpi g"><b>5 → 1</b><span>Unified PG 18 Engine</span><small>Vector+BM25+Geo+AI+Iceberg</small></div>
          <div class="kpi b"><b>6 sec</b><span>Cluster + Primary Setup</span><small>3s cluster + 3s instance</small></div>
          <div class="kpi p"><b>0 ETL</b><span>Direct GCS Iceberg</span><small>51,560 live Parquet rows</small></div>
          <div class="kpi a"><b>$0 idle</b><span>True Scale-to-Zero</span><small>Auto-pause + Cloud Run min=0</small></div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · AlloyDB Express Hackathon (Dec 2026) · Best Combo + Best Friction Log</span><span>2 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 3: ARCHITECTURE -->
    <section class="slide">
      <div class="eyebrow">02 · Serverless Cloud Architecture</div>
      <h1 class="stitle">Co-Located End-to-End Serverless Stack in us-west1</h1>
      <div class="ssub">Zero static IP exposure: Cloud Run connects over mTLS via pooled AlloyDB Python Connector (1.2 ms warm) with Secret Manager credentials.</div>
      <div class="body">
        <div class="img-fit" style="border-color:var(--blue);"><img src="images/architecture-diagram.jpg" alt="Serverless architecture diagram" /></div>
        <div class="card" style="text-align:center;color:var(--blue-l);border-color:var(--blue);flex-shrink:0;">
          <b>LIVE (pso-query-benchmark · us-west1):</b> Cloud Run <code>aurarec-api-00006-jb4</code> (min=0, IAM-auth + <code>local_proxy.py</code>) · AlloyDB Express <code>aurarec-express-v2</code> (PG 18.4, 8 ext, 9 flags, 400 MB Columnar, 9 PG + 2 Iceberg tables) · GCS <code>gs://pso-query-benchmark-aurarec-usw1</code> (UBLA, PAP, CSEK-restricted, per-cluster SA) · Vertex AI <code>global</code>: <code>gemini-4-neon</code> &amp; <code>3.1-flash-lite-image</code>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · AlloyDB Express Hackathon (Dec 2026)</span><span>3 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 4: PIPELINE & PRECOMPUTE PATTERN -->
    <section class="slide">
      <div class="eyebrow">03 · Multimodal Pipeline &amp; Production Precompute Pattern</div>
      <h1 class="stitle">From 23.1s Live AI SQL to 38.7 ms Instant Storefront Reads (~600× Faster)</h1>
      <div class="ssub">Pair offline 100-row Smart Batching (<code>AIFunctionApply</code>, 25× lower cost) with atomic Top-100 snapshots in AlloyDB Express.</div>
      <div class="body">
        <div class="img-fit"><img src="images/recommendation-pipeline.jpg" alt="3-Way Multimodal Recommendation Pipeline" /></div>
        <div class="three" style="flex-shrink:0;">
          <div class="card" style="border-color:var(--green);">
            <h4>Batch-to-Instant Precompute</h4>
            • Live 16-feature AI pipeline: <b>23.14s</b> warm (SQL Studio)<br/>
            • Offline 100-row Smart Batching: <b>25× lower</b> EXPLAIN cost<br/>
            • Atomic Top-100 per (user, trip) → <b>38.7 ms DB reads</b><br/>
            • Future-travel HTAP recompute: <b>913 ms – 1.38s</b> warm
          </div>
          <div class="card" style="border-color:var(--blue);">
            <h4 style="color:var(--blue-l);">Unified Multimodal Search + Geo</h4>
            • <code>gemini-embedding-2</code> (768-dim MRL L2-normalized, F4)<br/>
            • Text + raw photo share one vector space inside SQL<br/>
            • 3-way RRF: <b>ScaNN</b> + <code>pg_textsearch</code> <b>BM25</b> + photo<br/>
            • PostGIS GiST <code>ST_DWithin</code> exact km + 13 travel presets
          </div>
          <div class="card" style="border-color:var(--purple);">
            <h4 style="color:var(--purp-l);">Responsible AI &amp; Privacy-First</h4>
            • <code>gemini-4-neon</code> maps complexion → 12-season palette<br/>
            • Height/weight → constructive proportion &amp; fit tips<br/>
            • Studio <code>/</code> uploads ephemeral (not stored; 1d GCS TTL)<br/>
            • <code>/for-you</code> &amp; <code>/lookbook</code> avatars are explicit opt-in
          </div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · db/05_precomputed_lookbook.sql · Batch-to-Instant Architecture</span><span>4 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 5: NEW /for-you MINIMAL PERSONA -->
    <section class="slide">
      <div class="eyebrow">04 · New Experience: Consumer Persona App (/for-you · alias /persona)</div>
      <h1 class="stitle">Zero-Jargon Minimalist Review — With 1-Tap In-Place &ldquo;On Me&rdquo; Flip</h1>
      <div class="ssub">Warm-ivory editorial UX for everyday shoppers: no SQL or ScaNN jargon, just calm decisions recorded live to AlloyDB.</div>
      <div class="body">
        <div class="three" style="flex:1;min-height:0;">
          <div class="col">
            <div class="img-fit ivory fy-zoom" style="border-color:var(--green);border-width:2px;"><img src="screenshots/aarav_fy_01_review_item.png" alt="Aarav For You Review Item Photo" /></div>
            <div class="cap" style="color:var(--green-l);">1. Review Picks — Aarav Flatlay (89% · $310 · Shop ↗)</div>
          </div>
          <div class="col">
            <div class="img-fit ivory fy-zoom" style="border-color:var(--purple);border-width:2px;"><img src="screenshots/aarav_fy_02_on_me.png" alt="Aarav For You On Me Virtual Try-On" /></div>
            <div class="cap" style="color:var(--purp-l);">2. Tap &ldquo;✨ On Me&rdquo; — Aarav In-Place Try-On</div>
          </div>
          <div class="col">
            <div class="img-fit ivory fy-zoom" style="border-color:var(--blue);border-width:2px;"><img src="screenshots/aarav_fy_03_todays_plan.png" alt="Aarav For You Todays Plan Trio" /></div>
            <div class="cap" style="color:var(--blue-l);">3. Today&rsquo;s Plan — SF Wear + Eat + Golden Gate</div>
          </div>
        </div>
        <div class="four">
          <div class="card" style="border-color:var(--green);"><h4>Keyboard &amp; Card Flow</h4><code>← Skip · S Save · → Love · Space Try On · Undo</code> · Collapsed <i>More details &amp; stores ▾</i></div>
          <div class="card" style="border-color:var(--purple);"><h4 style="color:var(--purp-l);">In-Place Try-On Flip</h4><code>Item Photo | ✨ On Me</code> swaps flatlay onto Aarav without opening any modal or leaving flow</div>
          <div class="card" style="border-color:var(--blue);"><h4 style="color:var(--blue-l);">Browse, Bag &amp; Trips</h4>Pinterest photo wall + Saved wardrobe budget ($310) + 3-field <i>Going somewhere?</i> sheet</div>
          <div class="card" style="border-color:var(--amber);"><h4 style="color:var(--amber-l);">Zero Separate Backend</h4>Same <b>38.7 ms</b> AlloyDB API; every skip, save, love &amp; outbound link click recorded live</div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · Live Route: /for-you (alias /persona) · 0 Console Errors</span><span>5 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 6: NEW /lookbook TOP-100 & VIRTUAL TRY-ON -->
    <section class="slide">
      <div class="eyebrow">05 · New Experience: Precomputed Top-100 Lookbook (/lookbook)</div>
      <h1 class="stitle">Click-Photo Virtual Try-On, Online Shopping Links &amp; Future Travel</h1>
      <div class="ssub">4 stored demographic profiles · 120 embedded items (86 editorial JPEGs) · 1,000 ranked rows · 4 curated retailer links per item.</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.38fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--purple);border-width:2px;"><img src="screenshots/aarav_lb_04_tryon_cognac.png" alt="Virtual Try-On Before After Aarav" /></div>
            <div class="cap" style="color:var(--purp-l);">▲ Aarav Before/After Try-On: <code>gemini-3.1-flash-lite-image</code> + 3-model picker · +26.4% Iceberg · 4 shop links</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;min-height:0;">
            <div class="col" style="flex:1;">
              <div class="img-fit" style="border-color:var(--green);"><img src="screenshots/aarav_lb_07_austin_trip.png" alt="Aarav Austin Summit Trip Switch" /></div>
              <div class="cap" style="color:var(--green-l);">▲ Aarav Austin Summit Trip (66°F · 890 cohort events)</div>
            </div>
            <div class="col" style="flex:1;">
              <div class="img-fit" style="border-color:var(--blue);"><img src="screenshots/aarav_lb_03_ranked_100.png" alt="Aarav Ranked List 1 to 100" /></div>
              <div class="cap" style="color:var(--blue-l);">▲ Ranked List #1–#100 (45 ms DB · ScaNN/BM25/Iceberg/Links)</div>
            </div>
          </div>
        </div>
        <div class="kpi-row">
          <div class="kpi g"><b>38.7 ms</b><span>Top-100 DB Read</span><small>36 ms Miami switch</small></div>
          <div class="kpi b"><b>1,000</b><span>Stored Top-100 Rows</span><small>4 users × 10 contexts</small></div>
          <div class="kpi p"><b>3.71 s</b><span>Live Try-On (3.1×↑)</span><small>5.27s e2e · 255ms cache</small></div>
          <div class="kpi b"><b>913 ms</b><span>Future Travel Sync</span><small>Warm HTAP 120 items</small></div>
          <div class="kpi a"><b>22 ms</b><span>Recorded Audit Log</span><small>Jobs, try-ons &amp; clicks</small></div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · Live Route: /lookbook · 11 Lookbook API Paths + 3 Media Routes</span><span>6 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 7: REAL-TIME DEVELOPER STUDIO (/) -->
    <section class="slide">
      <div class="eyebrow">06 · Real-Time Developer SQL &amp; AI Studio (/)</div>
      <h1 class="stitle">Live 16-Feature Best-Combo Pipeline With Full SQL &amp; EXPLAIN Trace</h1>
      <div class="ssub">Captured live from Cloud Run: photo upload + live weather + 7× <code>ai.*</code> functions + PostGIS + Direct Iceberg + OLTP feedback.</div>
      <div class="body">
        <div class="two">
          <div class="col">
            <div class="img-fit" style="border-color:var(--green);"><img src="screenshots/03_recommend_persona_and_dress.png" alt="Recommend Studio Persona and Dress" /></div>
            <div class="cap" style="color:var(--green-l);">▲ Live Persona: Warm Autumn palette + <code>ai.extract()</code> + <code>ai.classify()</code> + Day Plan</div>
          </div>
          <div class="col">
            <div class="img-fit" style="border-color:var(--blue);"><img src="screenshots/05_recommend_food_postgis.png" alt="Food Cards PostGIS and Iceberg" /></div>
            <div class="cap">▲ Food Cards: PostGIS exact km + <code>ai.if()</code> allergen gate + Iceberg trend lift &amp; CTR</div>
          </div>
        </div>
        <div class="four">
          <div class="card" style="border-color:var(--green);"><h4>Multimodal Photo Input</h4><code>gemini-4-neon</code> color season + in-SQL <code>ai.image_embedding('gemini-embedding-2')</code> (5.76s)</div>
          <div class="card" style="border-color:var(--purple);"><h4 style="color:var(--purp-l);">Allergen &amp; Climate Gate</h4><code>ai.extract()</code> parses <code>avoid_allergens: peanuts</code> from prose; <code>ai.if()</code> filters semantically</div>
          <div class="card" style="border-color:var(--blue);"><h4 style="color:var(--blue-l);">Exact Geo + Iceberg Lift</h4>PostGIS <code>ST_Distance</code> km joined live with 50K GCS Iceberg cohort CTR &amp; trend lifts</div>
          <div class="card" style="border-color:var(--amber);"><h4 style="color:var(--amber-l);">Live Loop + SQL Trace</h4>Click Like → <code>ai.analyze_sentiment()</code> (771 ms) + full SQL &amp; <code>EXPLAIN</code> on every call</div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · Live Route: / · Warm 16-Feature Combo: 23.14s (down from 153s)</span><span>7 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 8: SMART BATCHING + GEMINI 4 STACK -->
    <section class="slide">
      <div class="eyebrow">07 · In-DB AI Functions, 100-Row Smart Batching &amp; Tiered Gemini 4 Stack</div>
      <h1 class="stitle">25× Lower Planner Cost + 25% Cheaper Gemini 4 Neon (Zero Legacy 2.5)</h1>
      <div class="ssub">Smart Batching rewrites <code>ai.if()</code> to <code>Custom Scan (AIFunctionApply)</code> with zero SQL edits; right-sized models per latency tier.</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.05fr 1fr;gap:12px;">
          <div style="display:flex;flex-direction:column;gap:6px;min-height:0;">
            <div class="img-fit" style="border-color:var(--purple);"><img src="screenshots/08_smart_batching_explain.png" alt="Smart Batching EXPLAIN ON vs OFF" /></div>
            <div class="cap" style="color:var(--purp-l);">▲ Live Smart Batching Lab: 50-row = 12.5× lower cost · 1.51× faster warm</div>
            <div class="code" style="border-color:var(--green);">-- STORED 100-ROW PRECOMPUTE EXPLAIN (recommendation_batch_jobs):
Custom Scan (AIFunctionApply)  (cost=500044.06..500045.05 rows=33)
  Filter: ai.if(..., model_id =&gt; 'gemini-4-neon')  [100 rows]
vs. Row-by-Row Scalar: ~12,500,000 cost  =&gt;  25× LOWER COST!
7× SQL ai.*: extract · classify · if · rank · generate · sentiment · summarize</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:8px;min-height:0;justify-content:center;">
            <div style="font-size:clamp(8.2px,0.78vw,11px);font-weight:800;color:var(--blue-l);letter-spacing:0.05em;">VERIFIED LIVE MODEL &amp; GLOBAL PRICING MATRIX (DEC 14, 2026)</div>
            <table class="ft">
              <thead><tr><th>Model ID</th><th>Global $/1M</th><th>Live Latency</th><th>Role / Status</th></tr></thead>
              <tbody>
                <tr class="active-row"><td><code>gemini-4-neon</code></td><td><b>$3 / $15</b></td><td>3.82s Vis · 3.52s SQL</td><td style="color:var(--green-l);font-weight:800;">ACTIVE · 25% &lt; Argon</td></tr>
                <tr><td><code>gemini-4-hydrogen</code></td><td><b>$1.50 / $7.50</b></td><td>4.92s Vis · 4.02s SQL</td><td>GA alt (free tier)</td></tr>
                <tr class="dead-row"><td><code>gemini-4-argon</code></td><td>$4 / $20</td><td>2.99s Vis · 2.05s SQL</td><td style="color:var(--red);font-weight:800;">DEPRECATED → Carbon</td></tr>
                <tr class="active-row"><td><code>gemini-3.5-flash-lite</code></td><td>Low-cost</td><td><b>797 ms</b> SQL ai.if</td><td style="color:var(--green-l);font-weight:800;">ACTIVE scalar SQL</td></tr>
                <tr class="active-row"><td><code>3.1-flash-lite-image</code></td><td>Image tier</td><td><b>3.71s</b> raw · 5.27s e2e</td><td style="color:var(--green-l);font-weight:800;">ACTIVE Try-On (3.1×↑)</td></tr>
                <tr><td><code>3.1-flash-image</code></td><td>Image tier</td><td>8.10s raw (HD)</td><td>Modal picker option</td></tr>
                <tr><td><code>gemini-nano-banana-3</code></td><td>Image tier</td><td>15.34s raw (no temp)</td><td>Modal picker option</td></tr>
                <tr class="dead-row"><td><code>gemini-2.5-flash-img</code></td><td>Removed</td><td>11.4s avg</td><td style="color:var(--red);font-weight:800;">REMOVED (0 left)</td></tr>
                <tr class="active-row"><td><code>gemini-embedding-2</code></td><td>Embed tier</td><td><b>207 ms</b> (768d MRL)</td><td style="color:var(--green-l);font-weight:800;">ACTIVE text + photo</td></tr>
              </tbody>
            </table>
            <div class="card" style="border-color:var(--amber);flex-shrink:0;">
              <h4 style="color:var(--amber-l);">Why Tiered Models + Global Endpoint Win</h4>
              • <code>gemini-4-neon</code> works natively in SQL with <b>zero <code>create_model()</code></b> (<code>ai.if</code> 3.52s, <code>classify</code> 4.38s, <code>generate</code> 5.03s, <code>rank</code> 5.20s) &amp; fixed Vision palette (<code>Deep Autumn</code> vs <code>bright_spring</code> on 3.5-flash-lite).<br/>
              • <code>VERTEX_AI_LOCATION=global</code> avoids ~10% regional uplift · Interactive scalar SQL keeps <code>3.5-flash-lite</code> (4.4× faster).
            </div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · All 7 AlloyDB PG 18 AI Functions + Live Tiered Vertex AI Models</span><span>8 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 9: DIRECT ICEBERG HTAP -->
    <section class="slide">
      <div class="eyebrow">08 · Direct Apache Iceberg Access (Zero-ETL HTAP)</div>
      <h1 class="stitle">Live 3-Way Join Over 50,000 GCS Parquet Rows in 583.7 ms</h1>
      <div class="ssub">No BigQuery export, no CDC sync: AlloyDB Express queries Iceberg v2 natively via the fixed 400 MB Columnar Engine.</div>
      <div class="body">
        <div class="two">
          <div class="col">
            <div class="img-fit" style="border-color:var(--blue);"><img src="images/iceberg-htap-diagram.jpg" alt="Iceberg HTAP Diagram" /></div>
            <div class="cap">▲ Zero-ETL Architecture: GCS Parquet → Columnar Engine (400 MB) → OLTP</div>
          </div>
          <div class="col">
            <div class="img-fit" style="border-color:var(--green);"><img src="screenshots/10_iceberg_htap_trends.png" alt="Live Iceberg HTAP UI" /></div>
            <div class="cap" style="color:var(--green-l);">▲ Live Cloud Run Tab: 50,000 GCS Events + 1,560 Trends + Live <code>user_feedback</code></div>
          </div>
        </div>
        <div class="two" style="flex:0 0 auto;">
          <div class="code" style="border-color:var(--blue);">CREATE TABLE iceberg_user_interactions (
  event_id BIGINT NOT NULL, item_id TEXT NOT NULL, ...
) USING iceberg WITH (
  uri='gs://pso-query-benchmark-aurarec-usw1/iceberg/user_interaction_history');</div>
          <div class="code" style="border-color:var(--green);color:var(--green-l);">-&gt; Custom Scan (columnar scan) on iceberg_user_interactions · mode: native
✓ COUNT(*) 50,000 rows: 513 ms   |   ✓ Filtered Agg: 301.5 ms
✓ 3-Way Live HTAP Join (Iceberg + catalog + feedback): 583.7 ms
✓ Secured via per-cluster SA (c-...@gcp-sa-alloydb · F12 &amp; F14)</div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · Direct Iceberg v2 Snappy Parquet on GCS (us-west1)</span><span>9 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 10: VERIFIED LIVE BENCHMARKS -->
    <section class="slide">
      <div class="eyebrow">09 · Verified Live Benchmarks (Cloud Run rev 00006-jb4 + PG 18.4)</div>
      <h1 class="stitle">Smart Batching O(1) Scaling Curve &amp; End-to-End Production Latencies</h1>
      <div class="ssub">Measured live on <code>aurarec-express-v2</code> (1 vCPU, <code>us-west1-a</code>) and Cloud Run — 5/5 pytest + 0 console errors across all 3 pages.</div>
      <div class="body">
        <div class="img-fit"><img src="images/live-benchmarks-chart.png" alt="Live Benchmarks Chart" /></div>
        <div class="kpi-row">
          <div class="kpi g"><b>38.7 ms</b><span>Top-100 DB Read</span><small>36 ms Miami · 22 ms audit</small></div>
          <div class="kpi g"><b>~600×</b><span>Online Speedup</span><small>vs 23.14s warm live AI</small></div>
          <div class="kpi p"><b>25×</b><span>Lower EXPLAIN Cost</span><small>100-row AIFunctionApply</small></div>
          <div class="kpi p"><b>3.71 s</b><span>Try-On (3.1×↑)</span><small>vs 11.4s old 2.5 model</small></div>
          <div class="kpi b"><b>301 ms</b><span>50K Iceberg Agg</span><small>584 ms 3-way HTAP join</small></div>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · 100% Live Verified Measurements (No Synthetic Latency Claims)</span><span>10 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 11: FRICTION LOG (18 FINDINGS) -->
    <section class="slide">
      <div class="eyebrow">10 · Category 5 Bonus: Best Friction Log (18 Verified Findings · F1–F18)</div>
      <h1 class="stitle">Actionable Engineering Feedback With Exact Errors, Logs &amp; Op IDs</h1>
      <div class="ssub"><b>1 Critical · 6 High · 7 Medium · 4 Low</b> — top 9 highlights from <code>FRICTION_LOG.md</code> (full repro SQL &amp; C++ lines included).</div>
      <div class="body" style="justify-content:center;gap:10px;">
        <table class="ft flog">
          <thead><tr><th style="width:4%;">ID</th><th style="width:8%;">Severity</th><th style="width:13%;">Area</th><th style="width:45%;">Verified Observation</th><th style="width:30%;">Workaround Applied</th></tr></thead>
          <tbody>
            <tr><td><code>F14</code></td><td><span class="sev crit">CRITICAL</span></td><td>Iceberg / Columnar</td><td><code>google_columnar_engine_add(iceberg, force_foreground=&gt;true)</code> spawns 2 workers on 1 vCPU, wedges PG (state stays <code>READY</code>) &amp; fails <code>instances restart</code>.</td><td style="color:var(--green-l);">Skip <code>force_foreground</code>; direct SELECT runs native columnar scan (301 ms).</td></tr>
            <tr><td><code>F16</code></td><td><span class="sev high">HIGH</span></td><td>Model Registry</td><td><code>model_info_view</code> ONLY lists <b>deprecated <code>gemini-4-argon</code></b> ($4/$20 → Carbon) and omits GA <code>gemini-4-neon</code> ($3/$15) &amp; <code>hydrogen</code> ($1.50/$7.50) — yet all 3 work natively in SQL!</td><td style="color:var(--green-l);">Pass explicit <code>model_id=&gt;'gemini-4-neon'</code>; 3.5-flash-lite for fast scalar SQL.</td></tr>
            <tr><td><code>F5</code></td><td><span class="sev high">HIGH</span></td><td>Smart Batching</td><td><code>AIFunctionApply</code> &amp; array TVFs incur flat ~20.0s fixed overhead per op (6 rows=20.9s, 50 rows=20.97s; &lt;1s actual parallel inference!).</td><td style="color:var(--green-l);">Adaptive Batching: scalar ≤25 rows, <code>AIFunctionApply</code> &gt;25 / offline Top-100.</td></tr>
            <tr><td><code>F6</code></td><td><span class="sev high">HIGH</span></td><td>AI Query Planner</td><td>Wrapping table in <code>FROM (SELECT ... LIMIT n)</code> silently disables <code>AIFunctionApply</code> (row-by-row <code>Subquery Scan</code>).</td><td style="color:var(--green-l);">Flat single-table query: <code>WHERE item_id = ANY(ARRAY[...])</code>.</td></tr>
            <tr><td><code>F3</code></td><td><span class="sev high">HIGH</span></td><td>Model Catalog</td><td>Retired <code>gemini-2.5-flash</code> still listed as <code>GOOGLE_AVAILABLE</code> in <code>model_info_view</code> → HTTP 404.</td><td style="color:var(--green-l);">Removed all 2.5; use default <code>3.5-flash-lite</code> or <code>gemini-4-neon</code>.</td></tr>
            <tr><td><code>F4</code></td><td><span class="sev high">HIGH</span></td><td>Embeddings</td><td><code>ai.text_embedding</code> &amp; <code>ai.image_embedding</code> ignore <code>out_dimensions=&gt;768</code>, always returning 3072 dims (also timed out ScaNN on 1 vCPU, F8).</td><td style="color:var(--green-l);"><code>l2_normalize(subvector(..., 1, 768))</code> Matryoshka SQL helper.</td></tr>
            <tr><td><code>F12</code></td><td><span class="sev high">HIGH</span></td><td>Iceberg IAM</td><td>Direct Iceberg authenticates as per-cluster SA (<code>c-...@gcp-sa-alloydb</code>), not project agent <code>service-&lt;NUM&gt;@</code>.</td><td style="color:var(--green-l);">Auto-discover via <code>clusters describe serviceAccountEmail</code>.</td></tr>
            <tr><td><code>F17</code></td><td><span class="sev med">MEDIUM</span></td><td>Gemini 4 / NB3 API</td><td>Gemini 4 rejects <code>thinking_level=MINIMAL/NONE</code> &amp; returns empty text on tiny <code>max_output_tokens</code>; opaque 400 on IMAGE; NB3 rejects <code>temperature</code>.</td><td style="color:var(--green-l);"><code>thinking_level=LOW</code> + 1536 tok; <code>3.1-flash-lite-image</code>; omit temp for NB3.</td></tr>
            <tr><td><code>F18</code></td><td><span class="sev med">MEDIUM</span></td><td>Async Connector</td><td>Sync <code>pg8000</code> Connector inside FastAPI <code>async def</code> stalls event loop (2.99s cached Try-On); request-time <code>ai.*</code> (23.1s) too slow for consumer UX.</td><td style="color:var(--green-l);"><code>asyncio.to_thread</code> + projection + LRU (<b>255 ms</b>) + Top-100 precompute (<b>38.7 ms</b>).</td></tr>
          </tbody>
        </table>
        <div style="font-size:clamp(7px,0.65vw,9.2px);color:var(--muted);flex-shrink:0;">+ 9 more verified findings in <code>FRICTION_LOG.md</code>: F1 (<code>--cpu-count=2</code> vs <code>--help</code>) · F2 (alpha-only / no cluster <code>--labels</code>) · F7 (20s cold session init) · F8 (ScaNN 3072d timeout + opclass) · F9 (trailing DNS dot) · F10 (region) · F11 (no <code>flags list</code>) · F13 (deferred <code>NOT NULL</code>) · F15 (warm-pool 55s flag restart).</div>
      </div>
      <div class="sfoot"><span>AuraRec AI · FRICTION_LOG.md (Category 5 Deliverable — 18 Verified Findings)</span><span>11 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 12: EMBEDDED LIVE DEMO VIDEO -->
    <section class="slide">
      <div class="eyebrow">11 · Recorded 3-Page Live Demo Video (1280×720 · {video_duration_label} · Narrated MP4)</div>
      <h1 class="stitle">Watch AuraRec AI Live: /for-you, /lookbook &amp; Developer SQL Studio</h1>
      <div class="ssub">14-chapter narrated walkthrough of Cloud Run <code>rev 00006-jb4</code> — <code>On Me</code> try-on, <code>3.1-flash-lite-image</code>, <code>36 ms</code> Miami switch, Smart Batching &amp; 50K Iceberg HTAP.</div>
      <div class="body">
        <div class="img-fit" style="border-color:var(--green);border-width:2px;">
          <video id="demoVid" controls preload="auto" poster="screenshots/aarav_fy_02_on_me.png">
            <source src="AuraRec_Demo_Video.mp4" type="video/mp4" />
            Open <code>docs/AuraRec_Demo_Video.mp4</code> in QuickTime or Chrome to play.
          </video>
        </div>
      </div>
      <div class="sfoot"><span>File: docs/AuraRec_Demo_Video.mp4 (H.264 High + AAC 48kHz · +faststart · Drive-ready)</span><span>12 / {TOTAL}</span></div>
    </section>

    <!-- SLIDE 13: IMPACT & DELIVERABLES -->
    <section class="slide">
      <div class="eyebrow">12 · Enterprise Impact, Full Auditability &amp; Submission Deliverables</div>
      <h1 class="stitle">One Database. Zero ETL. $0 Idle. — Ready for Demo Slam</h1>
      <div class="ssub">Prototype on AlloyDB Express in 6 seconds at $0 idle, then upgrade seamlessly to production HA AlloyDB.</div>
      <div class="body">
        <div class="three" style="flex:1;min-height:0;">
          <div class="card" style="border-color:var(--green);display:flex;flex-direction:column;gap:14px;padding:16px 18px;font-size:clamp(9.2px,0.88vw,12.2px);line-height:1.48;">
            <h4 style="font-size:clamp(11px,1.02vw,14px);margin-bottom:2px;">🏢 Enterprise Use Cases</h4>
            <div><b style="color:#fff;">Retail &amp; Fashion:</b> 1-tap Virtual Try-On + 12-season color harmony + precomputed Top-100 + tracked retailer purchase links.</div>
            <div><b style="color:#fff;">Travel &amp; Hospitality:</b> Future-travel auto-recompute w/ live, 14-day &amp; seasonal climate + PostGIS dining &amp; activities.</div>
            <div><b style="color:#fff;">Loyalty &amp; Super-Apps:</b> Real-time OLTP likes/saves/clicks joined directly with GCS Iceberg cohorts — zero ETL.</div>
            <div><b style="color:#fff;">Why Express Wins:</b> 6s spin-up · auto-pause $0 idle · PG 18.4 · seamless HA AlloyDB upgrade path · full SQL governance.</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px;min-height:0;">
            <div class="col" style="flex:1;">
              <div class="img-fit" style="border-color:var(--blue);"><img src="screenshots/aarav_lb_09_audit.png" alt="Aarav Recorded Batch Jobs and Audit" /></div>
              <div class="cap">▲ Aarav Recorded Batch Jobs &amp; Audit (20 ms DB)</div>
            </div>
            <div class="col" style="flex:1;">
              <div class="img-fit" style="border-color:var(--purple);"><img src="screenshots/12_openapi_swagger.png" alt="OpenAPI Swagger 24 paths" /></div>
              <div class="cap" style="color:var(--purp-l);">▲ 24 Documented OpenAPI Paths (<code>/docs</code>)</div>
            </div>
          </div>
          <div class="card" style="border-color:var(--purple);display:flex;flex-direction:column;gap:11px;padding:16px 18px;font-size:clamp(9.0px,0.85vw,11.8px);line-height:1.45;">
            <h4 style="color:var(--purp-l);font-size:clamp(11px,1.02vw,14px);margin-bottom:2px;">📦 Deliverables Checklist</h4>
            <div>✅ <b style="color:#fff;">Narrated 3-Page Video:</b> <code>docs/AuraRec_Demo_Video.mp4</code> ({video_duration_label}, 14 ch, 11.3 MB)</div>
            <div>✅ <b style="color:#fff;">3 Live Web Apps (0 errors):</b> <code>/for-you</code> · <code>/lookbook</code> · <code>/</code> (<code>rev 00006-jb4</code>)</div>
            <div>✅ <b style="color:#fff;">24 OpenAPI Paths + Proxy:</b> Swagger <code>/docs</code> + <code>scripts/local_proxy.py</code></div>
            <div>✅ <b style="color:#fff;">Pitch Decks:</b> 12-slide PPTX (w/ notes) + 13-slide HTML (w/ video)</div>
            <div>✅ <b style="color:#fff;">Repo &amp; 5 SQL Scripts:</b> 120 items · 1K stored · 51.5K Iceberg · 5/5 pytest</div>
            <div>✅ <b style="color:#fff;">Friction Log (Cat. 5):</b> <b>18 verified findings</b> in <code>FRICTION_LOG.md</code></div>
          </div>
        </div>
        <div class="card" style="background:rgba(16,185,129,0.12);border-color:var(--green);text-align:center;color:var(--green-l);font-weight:700;flex-shrink:0;padding:7px 10px;">
          Thank You! &nbsp;·&nbsp; Launch locally (zero 403s): &nbsp;<code>.venv/bin/python scripts/local_proxy.py</code> &nbsp;→&nbsp; <code>http://127.0.0.1:8080/for-you</code> | <code>/lookbook</code> | <code>/</code>
        </div>
      </div>
      <div class="sfoot"><span>AuraRec AI · AlloyDB Express Hackathon (Dec 2026) · pso-query-benchmark · us-west1</span><span>13 / {TOTAL}</span></div>
    </section>
  </div>

  <script>
    const slides = Array.from(document.querySelectorAll(".slide"));
    let idx = 0;
    function show(n) {{
      slides[idx].querySelectorAll("video").forEach(v => v.pause());
      slides[idx].classList.remove("active");
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add("active");
      document.getElementById("counter").textContent = `${{idx + 1}} / ${{slides.length}}`;
      document.getElementById("pbar").style.width = `${{((idx + 1) / slides.length) * 100}}%`;
    }}
    function go(d) {{ show(idx + d); }}
    document.addEventListener("keydown", e => {{
      if (["ArrowRight","PageDown"," "].includes(e.key) && e.target.tagName !== "VIDEO") {{ e.preventDefault(); go(1); }}
      if (["ArrowLeft","PageUp"].includes(e.key)) {{ e.preventDefault(); go(-1); }}
      if (e.key === "Home") show(0);
      if (e.key === "End") show(slides.length - 1);
    }});
    show(0);
  </script>
</body>
</html>
"""
    out_path.write_text(doc, encoding="utf-8")
    print(f"[HTML DECK OK] {out_path} ({out_path.stat().st_size / 1024:.1f} KB, {TOTAL} slides incl. embedded video)")


def detect_video_duration_label() -> str:
    import json
    ch_file = Path(
        "/Users/ramgopisetty/.gemini/antigravity/brain/d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video_v2/chapters.json"
    )
    if ch_file.exists():
        data = json.loads(ch_file.read_text(encoding="utf-8"))
        dur = data.get("duration")
        if dur:
            return dur
    return "~4m 30s"


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    build_pptx(DOCS / "AuraRec_Pitch_Deck.pptx")
    build_html_deck(DOCS / "AuraRec_Pitch_Deck.html", video_duration_label=detect_video_duration_label())


if __name__ == "__main__":
    main()
