"""Generate two crisp, layman-friendly executive visual diagrams for docs/presentation-kit/images/:
  1. precompute_vs_realtime_diagram.png — The "Restaurant Kitchen Prep" analogy explaining
     Real-Time Live AI (23.1s) vs Offline 100-Row Smart Batching -> Instant Top-100 (38.7 ms, ~600x faster!)
     and automatic Future Travel refresh (913 ms).
  2. alloydb_feature_map_visual.png — Real screenshots of all 3 AuraRec pages (/for-you, /lookbook, /)
     paired with clean color-coded numbered badges (1..10) showing EXACTLY where every AlloyDB Express
     feature works behind the scenes (in plain English + exact SQL feature name).
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "docs" / "presentation-kit" / "images"
OUT.mkdir(parents=True, exist_ok=True)

# Palette
BG = (11, 15, 23)
CARD = (18, 24, 38)
CARD2 = (24, 33, 51)
BORDER = (40, 54, 78)
WHITE = (255, 255, 255)
TEXT = (232, 238, 247)
MUTED = (150, 166, 194)
GREEN = (16, 185, 129)
GREEN_L = (110, 231, 183)
GREEN_BG = (11, 37, 31)
BLUE = (56, 189, 248)
BLUE_L = (125, 211, 252)
BLUE_BG = (11, 31, 48)
PURPLE = (167, 139, 250)
PURP_L = (221, 214, 254)
PURP_BG = (28, 22, 52)
AMBER = (245, 158, 11)
AMBER_L = (252, 211, 77)
AMBER_BG = (42, 30, 13)
RED = (244, 63, 94)
RED_L = (253, 164, 175)
RED_BG = (45, 17, 26)
IVORY = (248, 246, 242)


def font(size: int, bold: bool = False, mono: bool = False):
    if mono:
        cands = [
            "/System/Library/Fonts/Supplemental/Courier New Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Courier New.ttf",
            "/System/Library/Fonts/Menlo.ttc",
        ]
    elif bold:
        cands = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    else:
        cands = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ]
    for c in cands:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_centered(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, f, fill):
    bb = draw.textbbox((0, 0), text, font=f)
    w = bb[2] - bb[0]
    draw.text((cx - w // 2, y - bb[1]), text, font=f, fill=fill)


def draw_wrapped(draw: ImageDraw.ImageDraw, x: int, y: int, max_w: int, text: str, f, fill, line_gap: int = 5) -> int:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textbbox((0, 0), test, font=f)[2] <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    yy = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=f)
        draw.text((x, yy), ln, font=f, fill=fill)
        yy += (bb[3] - bb[1]) + line_gap
    return yy


def draw_arrow_r(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color, label: str = ""):
    draw.line((x1, y, x2 - 10, y), fill=color, width=4)
    draw.polygon([(x2, y), (x2 - 13, y - 8), (x2 - 13, y + 8)], fill=color)
    if label:
        f = font(14, bold=True)
        draw_centered(draw, (x1 + x2) // 2, y - 24, label, f, color)


def draw_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, num: str, bg_col, r: int = 18):
    # Subtle dark outer ring so pin pops on both dark & ivory screenshots
    draw.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), fill=(8, 12, 20))
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg_col, outline=WHITE, width=2)
    f = font(18 if len(num) == 1 else 15, bold=True)
    bb = draw.textbbox((0, 0), num, font=f)
    draw.text((cx - (bb[2] - bb[0]) // 2, cy - (bb[3] - bb[1]) // 2 - bb[1]), num, font=f, fill=(5, 14, 22))


def build_precompute_diagram() -> None:
    """1920x900 ultra-crisp layman infographic: Restaurant Kitchen Prep Analogy."""
    W, H = 1920, 880
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Subtle header band
    draw_centered(d, W // 2, 26, "WHY PRECOMPUTE?  THE \"RESTAURANT KITCHEN\" DESIGN INSIGHT", font(28, bold=True), WHITE)
    draw_centered(d, W // 2, 66, "Just like a great restaurant preps dishes before guests arrive, AuraRec runs heavy AI ahead of time in AlloyDB — so every tap feels instant.", font(18), MUTED)

    # ---- TOP LANE: OLD WAY (COOK EVERYTHING FROM SCRATCH ON EVERY CLICK) ----
    lx, ly, lw, lh = 56, 122, W - 112, 232
    d.rounded_rectangle((lx, ly, lx + lw, ly + lh), radius=18, fill=RED_BG, outline=RED, width=2)
    d.rounded_rectangle((lx + 22, ly + 18, lx + 430, ly + 54), radius=18, fill=(85, 22, 39), outline=RED, width=1)
    draw_centered(d, lx + 226, ly + 27, "BEFORE:  ALL LIVE ON EVERY CLICK", font(16, bold=True), RED_L)
    d.text((lx + 455, ly + 26), "Great for our Developer SQL Lab (/) — too slow for everyday shoppers!", font=font(16), fill=MUTED)

    steps_old = [
        ("1. Shopper Opens App", "Uploads photo & fills\nprofile every visit", (40, 26, 36)),
        ("2. Check Weather & AI", "AI reads photo + parses\nnotes from scratch", (40, 26, 36)),
        ("3. Search + History", "Matches catalog + scans\n50K trend events", (40, 26, 36)),
        ("4. AI Checks & Ranks", "Multiple live LLM calls\nwhile user stares at spinner", (40, 26, 36)),
    ]
    bx = lx + 30
    bw, bh, gap = 315, 132, 64
    by = ly + 74
    for i, (t, sub, bgc) in enumerate(steps_old):
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=14, fill=bgc, outline=(160, 62, 85), width=2)
        draw_centered(d, bx + bw // 2, by + 26, t, font(18, bold=True), WHITE)
        for j, ln in enumerate(sub.split("\n")):
            draw_centered(d, bx + bw // 2, by + 64 + j * 24, ln, font(15), (225, 200, 208))
        draw_arrow_r(d, bx + bw + 8, bx + bw + gap - 8, by + bh // 2, RED_L)
        bx += bw + gap
    # Result pill on right
    rx = bx
    rw = lx + lw - rx - 26
    d.rounded_rectangle((rx, by, rx + rw, by + bh), radius=14, fill=(92, 20, 38), outline=RED, width=3)
    draw_centered(d, rx + rw // 2, by + 18, "23.1 sec", font(38, bold=True), RED_L)
    draw_centered(d, rx + rw // 2, by + 72, "Wait Every Time", font(17, bold=True), WHITE)
    draw_centered(d, rx + rw // 2, by + 98, "(~153s before optimization)", font(13), RED_L)

    # ---- MIDDLE LANE: OUR DESIGN — TWO-STAGE BATCH-TO-INSTANT ----
    ly2, lh2 = 382, 304
    d.rounded_rectangle((lx, ly2, lx + lw, ly2 + lh2), radius=18, fill=(10, 28, 28), outline=GREEN, width=2)
    d.rounded_rectangle((lx + 22, ly2 + 18, lx + 492, ly2 + 54), radius=18, fill=GREEN_BG, outline=GREEN, width=2)
    draw_centered(d, lx + 257, ly2 + 27, "AFTER:  AURAREC \"KITCHEN PREP\" PATTERN", font(16, bold=True), GREEN_L)
    d.text((lx + 516, ly2 + 26), "Do the heavy thinking ONCE in the background  ->  Serve 100 ready-made picks instantaneously!", font=font(16, bold=True), fill=GREEN_L)

    # Left half: Background Prep (Purple)
    px, py, pw, ph = lx + 28, ly2 + 76, 810, 200
    d.rounded_rectangle((px, py, px + pw, py + ph), radius=14, fill=PURP_BG, outline=PURPLE, width=2)
    d.text((px + 20, py + 14), "STAGE A · BACKGROUND \"PREP\"  (Runs ahead of time, not while user waits)", font=font(16, bold=True), fill=PURP_L)
    prep_boxes = [
        ("Stored Profile", "Saved photo, sizes,\ncolors, food & allergies\nin AlloyDB"),
        ("Smart Batch AI", "100 items checked in\nONE batch (25x lower\nDB planner cost!)"),
        ("50K History + Geo", "Blends live weather,\nGPS distance & GCS\nIceberg trends"),
    ]
    sx = px + 20
    for i, (t, sub) in enumerate(prep_boxes):
        d.rounded_rectangle((sx, py + 52, sx + 236, py + 180), radius=11, fill=CARD, outline=PURPLE, width=1)
        draw_centered(d, sx + 118, py + 66, t, font(17, bold=True), WHITE)
        for j, ln in enumerate(sub.split("\n")):
            draw_centered(d, sx + 118, py + 100 + j * 21, ln, font(14), PURP_L)
        if i < 2:
            draw_arrow_r(d, sx + 240, sx + 268, py + 116, PURPLE)
        sx += 268

    # Center Storage Cylinder-card: Top 100 Table
    draw_arrow_r(d, px + pw + 8, px + pw + 66, py + ph // 2, GREEN_L, "Save")
    tx, tw = px + pw + 72, 266
    d.rounded_rectangle((tx, py, tx + tw, py + ph), radius=14, fill=BLUE_BG, outline=BLUE, width=3)
    draw_centered(d, tx + tw // 2, py + 20, "READY-TO-SERVE", font(14, bold=True), BLUE_L)
    draw_centered(d, tx + tw // 2, py + 48, "Top 100", font(36, bold=True), WHITE)
    draw_centered(d, tx + tw // 2, py + 96, "Stored per Person & Trip", font(15, bold=True), BLUE_L)
    draw_centered(d, tx + tw // 2, py + 128, "1,000 ranked rows", font(15), TEXT)
    draw_centered(d, tx + tw // 2, py + 150, "4 people x 10 locations", font(13), MUTED)
    draw_centered(d, tx + tw // 2, py + 172, "user_precomputed_recommendations", font(11, mono=True), BLUE_L)

    # Right side: Instant Tap Serving
    draw_arrow_r(d, tx + tw + 8, tx + tw + 66, py + ph // 2, GREEN_L, "Read")
    ix = tx + tw + 72
    iw = lx + lw - ix - 26
    d.rounded_rectangle((ix, py, ix + iw, py + ph), radius=14, fill=GREEN_BG, outline=GREEN, width=3)
    draw_centered(d, ix + iw // 2, py + 16, "STAGE B · USER TAPS APP", font(14, bold=True), GREEN_L)
    draw_centered(d, ix + iw // 2, py + 46, "38.7 ms", font(44, bold=True), GREEN)
    draw_centered(d, ix + iw // 2, py + 104, "~600x FASTER!", font(21, bold=True), WHITE)
    draw_centered(d, ix + iw // 2, py + 136, "Faster than a human blink (300 ms)", font(14), GREEN_L)
    draw_centered(d, ix + iw // 2, py + 164, "Miami trip switch: 36 ms · Audit: 22 ms", font(13), TEXT)

    # ---- BOTTOM STRIP: 3 REAL-WORLD TRIGGERS THAT KEEP IT FRESH ----
    by3, bh3 = 716, 134
    triggers = [
        ("YOU TRAVEL SOMEWHERE NEW", "913 ms – 1.38 s", "Add Miami, Tokyo, or NYC dates (or tap GPS). Checks 14-day/seasonal forecast & refreshes a brand-new Top 100 automatically.", BLUE, BLUE_BG),
        ("YOU CLICK A PHOTO TO TRY IT ON", "255 ms cache · 3.71 s new", "First click renders YOU wearing the outfit via Gemini 3.1 Flash-Lite Image & saves it. Every click after is instant!", PURPLE, PURP_BG),
        ("EVERY ACTION IS RECORDED", "22 ms audit read", "Skips, saves, loves, try-ons, batch jobs & online store link clicks are all saved in AlloyDB for full audit & future learning.", AMBER, AMBER_BG),
    ]
    cw = (lw - 44) // 3
    for i, (head, stat, desc, col, bgc) in enumerate(triggers):
        cx0 = lx + i * (cw + 22)
        d.rounded_rectangle((cx0, by3, cx0 + cw, by3 + bh3), radius=14, fill=bgc, outline=col, width=2)
        d.text((cx0 + 20, by3 + 16), head, font=font(14, bold=True), fill=col)
        # Right-aligned pill stat
        sf = font(14, bold=True)
        sbb = d.textbbox((0, 0), stat, font=sf)
        sw = sbb[2] - sbb[0] + 20
        d.rounded_rectangle((cx0 + cw - sw - 16, by3 + 12, cx0 + cw - 16, by3 + 39), radius=12, fill=CARD, outline=col, width=1)
        draw_centered(d, cx0 + cw - sw // 2 - 16, by3 + 18, stat, sf, WHITE)
        draw_wrapped(d, cx0 + 20, by3 + 52, cw - 40, desc, font(15), TEXT, line_gap=5)

    out_p = OUT / "precompute_vs_realtime_diagram.png"
    img.save(out_p, optimize=True)
    print(f"Saved: {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


def paste_fit_box(canvas: Image.Image, draw: ImageDraw.ImageDraw, src: Path,
                  x: int, y: int, w: int, h: int, border_col, bg_col, title: str, crop=None):
    draw.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=bg_col, outline=border_col, width=3)
    # Header tag
    draw.rounded_rectangle((x, y, x + w, y + 36), radius=12, fill=CARD2, outline=border_col, width=2)
    draw_centered(draw, x + w // 2, y + 10, title, font(15, bold=True), border_col)
    inner_y, inner_h = y + 40, h - 44
    with Image.open(src) as im:
        im = im.convert("RGB")
        if crop:
            iw, ih = im.size
            im = im.crop((int(iw * crop[0]), int(ih * crop[1]), int(iw * crop[2]), int(ih * crop[3])))
        im.thumbnail((w - 8, inner_h - 4), Image.Resampling.LANCZOS)
        px = x + (w - im.width) // 2
        py = inner_y + (inner_h - im.height) // 2
        canvas.paste(im, (px, py))
        return (px, py, im.width, im.height)


def build_feature_map_visual() -> None:
    """1920x900 visual map pinning AlloyDB features 1..9 directly onto the 3 real live screens."""
    W, H = 1920, 900
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    draw_centered(d, W // 2, 20, "WHERE EVERY ALLOYDB EXPRESS FEATURE ACTUALLY WORKS ON SCREEN", font(26, bold=True), WHITE)
    draw_centered(d, W // 2, 56, "Follow the numbered pins (1–9) from what a user sees on our 3 live screens straight down to the exact AlloyDB feature powering it.", font(16), MUTED)

    # 3 real live screen previews across the top
    sy, sh = 96, 420
    sw, gap = 588, 28
    x1 = (W - (3 * sw + 2 * gap)) // 2
    x2 = x1 + sw + gap
    x3 = x2 + sw + gap

    r1 = paste_fit_box(img, d, SHOTS / "aarav_fy_02_on_me.png", x1, sy, sw, sh, GREEN, IVORY,
                       "SCREEN 1 · /for-you  (Everyday Shopper · Aarav)")
    r2 = paste_fit_box(img, d, SHOTS / "aarav_lb_01_hero.png", x2, sy, sw, sh, PURPLE, (12, 16, 26),
                       "SCREEN 2 · /lookbook  (Admin / Top-100 · Aarav)")
    r3 = paste_fit_box(img, d, SHOTS / "05_recommend_food_postgis.png", x3, sy, sw, sh, BLUE, (12, 16, 26),
                       "SCREEN 3 · /  (Live SQL Studio & 50K Iceberg)")

    def pin_rel(rect, fx, fy, num, col):
        rx, ry, rw, rh = rect
        draw_badge(d, int(rx + rw * fx), int(ry + rh * fy), num, col, r=14)

    # Screen 1 pins (/for-you) — tucked neatly beside labels so underlying text stays legible
    pin_rel(r1, 0.25, 0.78, "1", GREEN)   # Photo / Multimodal + On-Me Try-On
    pin_rel(r1, 0.70, 0.51, "2", GREEN)   # Next to "93% for you" (BM25 + RRF)
    pin_rel(r1, 0.79, 0.87, "3", AMBER)   # Next to Skip / Save / Love -> live OLTP + sentiment

    # Screen 2 pins (/lookbook — Aarav SF Home, 29 ms DB!)
    pin_rel(r2, 0.94, 0.19, "4", GREEN)   # Top-right corner of 29 ms DB Read Time box
    pin_rel(r2, 0.85, 0.45, "5", PURPLE)  # Left edge of Smart-Batch AI (100) button
    pin_rel(r2, 0.29, 0.48, "6", BLUE)    # Beside San Francisco / Chicago / Austin travel pills

    # Screen 3 pins (/ Dev Studio food cards)
    pin_rel(r3, 0.35, 0.36, "7", BLUE)    # Beside PostGIS km badge
    pin_rel(r3, 0.67, 0.36, "8", PURPLE)  # Beside ai.if() ✓ & ai.rank 9.5/10
    pin_rel(r3, 0.35, 0.56, "9", BLUE)    # Beside Surging +56.5% Iceberg badge

    # ---- 3x3 LEGEND GRID BELOW (numbered 1..9 matching exact pin colors!) ----
    legend = [
        ("1", GREEN,  "Photo + Text Meaning Search", "alloydb_scann + gemini-embedding-2", "Understands style & uploaded photos in the same vector space (768-dim) to pick looks that match your vibe."),
        ("2", GREEN,  "Exact Words + Smart Ranking", "pg_textsearch BM25 + 3-Way RRF", "Catches exact terms like 'suede', 'camel', or 'nut-free' and blends them with vector match for '89% for you'."),
        ("3", AMBER,  "Live Feedback & Mood Score", "OLTP Tables + ai.analyze_sentiment()", "Every Like, Save, Skip & Shop Link click is stored immediately; comments auto-score positive/negative in SQL."),
        ("4", GREEN,  "Instant Top-100 & Scale-to-Zero", "AlloyDB Express PG 18.4 + mTLS Pool", "Precomputed Top-100 loads in 38.7 ms via 1.2 ms Connector. Spins up in 6s & auto-pauses to $0 when idle."),
        ("5", PURPLE, "Smart Batching (25x Lower Cost)", "Custom Scan (AIFunctionApply)", "Checks 100 catalog items in ONE AI batch instead of 100 separate calls — powering offline Top-100 precompute."),
        ("6", BLUE,   "Stored Profiles & Future Travel", "PostgreSQL 18 + Open-Meteo + PostGIS", "Stores demographics, portraits & future trips (SF, Austin, Chicago). New trip recomputes in 0.94s–1.30s."),
        ("7", BLUE,   "Exact GPS Distance Filtering", "PostGIS 3.6.4 (GiST ST_DWithin)", "Finds real nearby restaurants & activities from your latitude/longitude (e.g., 1.51 km · East Austin)."),
        ("8", PURPLE, "Built-In SQL AI Brain (7 Fns)", "ai.extract · classify · if · rank · generate", "Reads messy notes ('no peanuts!'), enforces allergen safety, scores 1–10 & writes the Day Plan — inside SQL!"),
        ("9", BLUE,   "Zero-Copy 50K Trend History", "USING iceberg + 400 MB Columnar Engine", "Reads 50,000 GCS Parquet events directly with zero ETL ('+56.5% surging') joined live in 583.7 ms."),
    ]
    gy0 = 540
    gw, gh, ggx, ggy = 588, 102, 28, 16
    for idx, (num, col, title, tech, desc) in enumerate(legend):
        r, c = divmod(idx, 3)
        bx = x1 + c * (gw + ggx)
        by = gy0 + r * (gh + ggy)
        d.rounded_rectangle((bx, by, bx + gw, by + gh), radius=12, fill=CARD, outline=col, width=2)
        draw_badge(d, bx + 32, by + 34, num, col, r=16)
        d.text((bx + 60, by + 13), title, font=font(16, bold=True), fill=WHITE)
        d.text((bx + 60, by + 35), tech, font=font(13, bold=True, mono=True), fill=col)
        draw_wrapped(d, bx + 20, by + 58, gw - 36, desc, font(13), MUTED, line_gap=3)

    out_p = OUT / "alloydb_feature_map_visual.png"
    img.save(out_p, optimize=True)
    print(f"Saved: {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_precompute_diagram()
    build_feature_map_visual()
