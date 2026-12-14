"""Build the updated 3-page narrated 1280x720 H.264 + AAC Demo Slam video
(docs/AuraRec_Demo_Video.mp4) showcasing Cloud Run rev aurarec-api-00006-jb4:
  - /for-you   (warm-ivory minimalist consumer persona + in-place Item -> On Me cross-dissolve!)
  - /lookbook  (precomputed Top-100, 3.1-flash-lite-image Virtual Try-On + 3-model picker, Miami trip switch, audit)
  - /          (real-time 4-tab Developer SQL Studio, live EXPLAIN, Smart Batching, 50K Iceberg HTAP, 24-path Swagger)
  - gemini-4-neon ($3/$15 vs deprecated argon $4/$20) + gemini-3.1-flash-lite-image (3.71s, 3.1x faster than 2.5)
  - 18-finding Category 5 Friction Log + refreshed live-benchmarks-chart.png

Target runtime: ~4m 30s - 4m 45s (strictly within the 3-5 minute hackathon window).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Reuse core font/title/audio helpers cleanly
sys.path.insert(0, str(Path(__file__).resolve().parent))
from record_demo_video import (  # noqa: E402
    FFMPEG,
    FPS,
    HEIGHT,
    IMG_DIR,
    OUT_MP4,
    SHOT_DIR,
    WIDTH,
    ease_in_out,
    get_voice,
    load_font,
    make_title_card,
    probe_duration,
    run_ff,
    synthesize_narration,
)

WORK = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video_v2"
)
FP_DIR = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video/fullpages"
)
CHAPTERS_JSON = WORK / "chapters.json"


def make_caption_bar(out_png: Path, chapter: str, caption: str, badge_text: str | None = None, light_page: bool = False) -> None:
    """Crisp lower-third chapter bar with automatic caption font-fit so text never clips."""
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    bar_h = 46
    y0 = HEIGHT - bar_h - 10
    bg_rgba = (16, 20, 28, 232) if light_page else (8, 12, 21, 228)
    border_rgba = (16, 185, 129, 215)
    draw.rounded_rectangle((18, y0, WIDTH - 18, y0 + bar_h), radius=11, fill=bg_rgba, outline=border_rgba, width=2)

    f_ch = load_font(12, bold=True)
    cb = draw.textbbox((0, 0), chapter, font=f_ch)
    cw = cb[2] - cb[0] + 20
    draw.rounded_rectangle((30, y0 + 10, 30 + cw, y0 + bar_h - 10), radius=6, fill=(16, 185, 129, 255))
    cy = y0 + (bar_h - (cb[3] - cb[1])) // 2 - cb[1]
    draw.text((40, cy), chapter, font=f_ch, fill=(4, 19, 26, 255))

    max_cap_w = WIDTH - 36 - (30 + cw + 14)
    sz = 15
    f_cap = load_font(sz, bold=False)
    while sz > 10:
        f_cap = load_font(sz, bold=False)
        tb = draw.textbbox((0, 0), caption, font=f_cap)
        if (tb[2] - tb[0]) <= max_cap_w:
            break
        sz -= 1
    tb = draw.textbbox((0, 0), caption, font=f_cap)
    ty = y0 + (bar_h - (tb[3] - tb[1])) // 2 - tb[1]
    draw.text((30 + cw + 14, ty), caption, font=f_cap, fill=(240, 244, 250, 255))

    if badge_text:
        fb = load_font(11, bold=True)
        bb = draw.textbbox((0, 0), badge_text, font=fb)
        bw = bb[2] - bb[0] + 26
        by0 = 10 if light_page else 58
        draw.rounded_rectangle((WIDTH - bw - 14, by0, WIDTH - 14, by0 + 22), radius=11,
                               fill=(9, 34, 27, 224), outline=(16, 185, 129, 210), width=1)
        draw.ellipse((WIDTH - bw - 5, by0 + 7, WIDTH - bw + 3, by0 + 15), fill=(16, 185, 129, 255))
        bty = by0 + (22 - (bb[3] - bb[1])) // 2 - bb[1]
        draw.text((WIDTH - bw + 8, bty), badge_text, font=fb, fill=(110, 231, 183, 255))

    ov.save(out_png)


def fit_canvas(src: Path, bg_rgb: tuple[int, int, int] = (11, 15, 23), bottom_reserve: int = 0) -> Image.Image:
    """Scale src with LANCZOS to fit cleanly inside 1280x(720-bottom_reserve)."""
    avail_h = HEIGHT - bottom_reserve
    with Image.open(src) as im:
        im = im.convert("RGB")
        # If very close to 16:9 and slight padding, keep full fidelity with matching background
        im.thumbnail((WIDTH, avail_h), Image.Resampling.LANCZOS)
        bg = Image.new("RGB", (WIDTH, HEIGHT), bg_rgb)
        bg.paste(im, ((WIDTH - im.width) // 2, (avail_h - im.height) // 2))
        return bg


def load_scroll_canvas(src: Path, bg_rgb: tuple[int, int, int] = (11, 15, 23)) -> Image.Image:
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width != WIDTH:
            nh = int(round(im.height * (WIDTH / im.width)))
            im = im.resize((WIDTH, nh), Image.Resampling.LANCZOS)
        if im.height < HEIGHT:
            bg = Image.new("RGB", (WIDTH, HEIGHT), bg_rgb)
            bg.paste(im, (0, 0))
            return bg
        return im


def render_segment(
    clips: list[dict],
    wav_path: Path,
    out_mp4: Path,
    overlay_png: Path | None = None,
    pad_tail: float = 0.55,
    xfade_sec: float = 0.42,
) -> float:
    dur = probe_duration(wav_path) + pad_tail
    total_frames = max(12, int(round(dur * FPS)))

    loaded = []
    total_w = sum(c.get("weight", 1.0) for c in clips)
    for c in clips:
        bg_rgb = c.get("bg", (11, 15, 23))
        if c.get("mode", "fit") == "fit":
            im = fit_canvas(Path(c["img"]), bg_rgb=bg_rgb, bottom_reserve=c.get("reserve", 50))
            arr = np.asarray(im, dtype=np.uint8)
            y0 = y1 = 0
        else:
            im = load_scroll_canvas(Path(c["img"]), bg_rgb=bg_rgb)
            max_y = max(0, im.height - HEIGHT)
            arr = np.asarray(im, dtype=np.uint8)
            y0 = max(0, min(max_y, int(c.get("y0", 0))))
            y1_raw = c.get("y1", max_y)
            y1 = max_y if y1_raw == "bottom" else max(0, min(max_y, int(y1_raw)))
        loaded.append({
            "arr": arr,
            "y0": y0,
            "y1": y1,
            "weight": c.get("weight", 1.0) / total_w,
            "hs": c.get("hold_start", 0.14),
            "he": c.get("hold_end", 0.14),
            "xfade": int(round(c.get("xfade", xfade_sec) * FPS)),
        })

    spans = []
    cursor = 0
    for i, lc in enumerate(loaded):
        nf = (total_frames - cursor) if i == len(loaded) - 1 else max(8, int(round(lc["weight"] * total_frames)))
        spans.append((cursor, cursor + nf, lc))
        cursor += nf

    ov_rgb = ov_a = None
    if overlay_png and overlay_png.exists():
        ov = np.asarray(Image.open(overlay_png).convert("RGBA"), dtype=np.float32)
        ov_rgb = ov[:, :, :3]
        ov_a = ov[:, :, 3:4] / 255.0

    # Pre-composite static frames for ~15x faster lossless RGB streaming
    for lc in loaded:
        if lc["y0"] == lc["y1"]:
            base = lc["arr"]
            if ov_rgb is not None and ov_a is not None:
                comp = (base.astype(np.float32) * (1.0 - ov_a) + ov_rgb * ov_a).astype(np.uint8)
            else:
                comp = base
            lc["static_comp"] = comp
            lc["static_bytes"] = comp.tobytes()
        else:
            lc["static_comp"] = None
            lc["static_bytes"] = None

    def sample(lc, lt: float) -> np.ndarray:
        if lc["y0"] == lc["y1"]:
            return lc["arr"]
        hs, he = lc["hs"], lc["he"]
        if lt <= hs:
            p = 0.0
        elif lt >= 1.0 - he:
            p = 1.0
        else:
            p = ease_in_out((lt - hs) / max(1e-4, 1.0 - hs - he))
        y = int(round(lc["y0"] + (lc["y1"] - lc["y0"]) * p))
        return lc["arr"][y : y + HEIGHT, 0:WIDTH, :]

    fade_io = int(0.22 * FPS)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(wav_path),
        "-filter_complex", f"[1:a]apad=pad_dur={pad_tail:.2f},atrim=0:{dur:.2f}[a]",
        "-map", "0:v:0", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(total_frames):
        idx = 0
        for i, (s0, s1, _) in enumerate(spans):
            if s0 <= f < s1:
                idx = i
                break
        s0, s1, lc = spans[idx]
        xf = min(lc["xfade"], max(1, (s1 - s0) // 3))
        in_xfade = (idx + 1 < len(spans)) and ((s1 - f) <= xf)
        in_fade = (f < fade_io) or (f >= total_frames - fade_io)

        if lc["static_bytes"] is not None and not in_xfade and not in_fade:
            proc.stdin.write(lc["static_bytes"])
            continue

        lt = (f - s0) / max(1, (s1 - s0 - 1))
        if lc["static_comp"] is not None and not in_xfade:
            frame = lc["static_comp"]
        else:
            frame = sample(lc, lt)
            if in_xfade:
                alpha = 1.0 - (s1 - f) / float(xf + 1)
                nxt = sample(spans[idx + 1][2], 0.0)
                frame = (frame.astype(np.float32) * (1.0 - alpha) + nxt.astype(np.float32) * alpha).astype(np.uint8)
            if ov_rgb is not None and ov_a is not None:
                frame = (frame.astype(np.float32) * (1.0 - ov_a) + ov_rgb * ov_a).astype(np.uint8)

        if f < fade_io:
            k = f / float(fade_io)
            frame = (frame.astype(np.float32) * k).astype(np.uint8)
        elif f >= total_frames - fade_io:
            k = (total_frames - 1 - f) / float(fade_io)
            frame = (frame.astype(np.float32) * k).astype(np.uint8)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed on {out_mp4} (rc={rc})")
    return probe_duration(out_mp4)


def fmt_ts(sec: float) -> str:
    m = int(sec) // 60
    s = int(round(sec)) % 60
    if s == 60:
        m += 1
        s = 0
    return f"{m:02d}:{s:02d}"


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    render_only = "--render-only" in sys.argv
    tts_only = "--tts-only" in sys.argv
    voice = "Samantha" if render_only else get_voice()
    print(f"Using macOS TTS voice: {voice}")

    # Generate crisp auto-fitted Title & Closing cards
    title_png = WORK / "card_title.png"
    closing_png = WORK / "card_closing.png"
    make_title_card(
        title_png,
        eyebrow="ALLOYDB EXPRESS HACKATHON  ·  CATEGORY 4: BEST COMBO + CAT 5: FRICTION LOG",
        title="AuraRec AI",
        subtitle="3-Page Serverless Multimodal Recommendation Platform\nFor You  ·  Top-100 Lookbook & Virtual Try-On  ·  Developer SQL Studio",
        bullets=[
            "38.7 ms Precomputed Top-100 (600x Faster)",
            "gemini-4-neon + 3.1-flash-lite-image (3.71s)",
            "100-Row Smart Batching (25x Lower Cost)",
            "50K Direct Apache Iceberg Rows (Zero ETL)",
            "120 Embedded Items · 1,000 Stored Ranks",
            "18 Verified Friction Log Findings (F1–F18)",
        ],
        footer="LIVE ON CLOUD RUN (rev 00006-jb4)  ·  ALLOYDB EXPRESS PG 18.4  ·  us-west1  ·  $0 IDLE",
    )
    make_title_card(
        closing_png,
        eyebrow="READY FOR DEMO SLAM  ·  PSO-QUERY-BENCHMARK  ·  US-WEST1",
        title="One Database. Zero ETL. $0 Idle.",
        subtitle="Prototype on AlloyDB Express in 6 seconds — scale seamlessly to HA AlloyDB.\n3 Cross-Linked Web Apps · 24 OpenAPI Paths · 0 Console Errors",
        bullets=[
            "/for-you : Minimal Persona + On-Me Toggle",
            "/lookbook : 38.7 ms Top-100 + Try-On + Travel",
            "/ : Real-Time 16-Feature SQL & EXPLAIN Lab",
            "gemini-4-neon ($3/$15 · 25% < Argon)",
            "50K GCS Iceberg HTAP Join in 583.7 ms",
            "FRICTION_LOG.md : 18 Verified Findings",
        ],
        footer="aurarec-api-815285974600.us-west1.run.app  ·  scripts/local_proxy.py  ·  Thank You!",
    )

    # Color constants matching live page backgrounds
    DARK = (11, 15, 23)
    IVORY = (248, 246, 242)
    LIVE_TAG = "LIVE · Cloud Run rev 00006 + PG 18.4"
    LIVE_STUDIO = "LIVE · Developer SQL Studio (/)"

    has_fp_sql = (FP_DIR / "fp_sql_expanded.png").exists()
    has_fp_sb = (FP_DIR / "fp_smart_batching.png").exists()

    # 14 concise, crisp chapters (~790 words @ 186 wpm ≈ 4m 28s + pauses ≈ 4m 38s!)
    segments = [
        {
            "id": "01_title",
            "label": "Title & Platform Overview",
            "chapter": None,
            "caption": None,
            "badge": None,
            "light": False,
            "pad": 0.7,
            "clips": [{"img": title_png, "mode": "fit", "reserve": 0, "weight": 1.0}],
            "narration": (
                "Welcome to AuraRec AI — a hundred percent serverless, multimodal lifestyle recommendation "
                "platform built on AlloyDB Express Postgres 18.4 and Google Cloud Run, targeting Best Combo "
                "and Best Friction Log. Powered by Gemini 4 Neon and Gemini 3.1 Flash-Lite Image, it delivers "
                "three tailored web experiences from one auto-pausing database."
            ),
        },
        {
            "id": "02_problem",
            "label": "5 Services to 1 Engine",
            "chapter": "01 · PROBLEM",
            "caption": "5 fragmented services consolidated into 1 auto-pausing AlloyDB Express PG 18.4 engine (6s setup · $0 idle)",
            "badge": None,
            "light": False,
            "pad": 0.5,
            "clips": [{"img": IMG_DIR / "before-after-consolidation.jpg", "mode": "fit", "weight": 1.0}],
            "narration": (
                "Normally, recommending outfits, restaurants, and local experiences from a photo, demographics, "
                "GPS, and free-text notes forces teams to stitch together five services: a vector database, "
                "search cluster, geospatial store, lakehouse ETL pipeline, and LLM middleware. With AlloyDB Express, "
                "everything runs inside one PostgreSQL 18 engine provisioned in six seconds that auto-pauses to zero dollars."
            ),
        },
        {
            "id": "03_architecture",
            "label": "Serverless Cloud Architecture",
            "chapter": "02 · ARCHITECTURE",
            "caption": "Co-located us-west1: Cloud Run rev 00006 -> AlloyDB Connector (1.2 ms) -> PG 18.4 -> 51.5K Iceberg rows + Vertex AI global",
            "badge": None,
            "light": False,
            "pad": 0.5,
            "clips": [{"img": IMG_DIR / "architecture-diagram.jpg", "mode": "fit", "weight": 1.0}],
            "narration": (
                "Our entire stack is co-located in us-west1. Scale-to-zero Cloud Run connects over mutual TLS "
                "using the pooled AlloyDB Python Connector in 1.2 milliseconds warm, with credentials in Secret Manager. "
                "AlloyDB Express hosts nine operational tables, eight extensions, and two live Apache Iceberg v2 tables "
                "directly over Cloud Storage, paired with Gemini 4 Neon on Vertex AI global."
            ),
        },
        {
            "id": "04_pipeline",
            "label": "3-Way RRF & Precompute Pattern",
            "chapter": "03 · PIPELINE",
            "caption": "Offline 100-row Smart Batching (25x lower cost) -> 1,000 stored rows -> 38.7 ms online reads (~600x faster than live AI)",
            "badge": None,
            "light": False,
            "pad": 0.5,
            "clips": [{"img": IMG_DIR / "recommendation-pipeline.jpg", "mode": "fit", "weight": 1.0}],
            "narration": (
                "A key lesson from running real-time AI functions: a full sixteen-feature pipeline takes twenty-three "
                "seconds warm — great for developer debugging, too slow for shoppers. So we added a Batch-to-Instant "
                "architecture: precompute each user's Top 100 picks ahead of time using 100-row Smart Batching, "
                "and serve them online in 38.7 milliseconds — roughly six hundred times faster."
            ),
        },
        {
            "id": "05_for_you",
            "label": "LIVE 1/7 · /for-you Consumer Persona",
            "chapter": "LIVE · /for-you",
            "caption": "Minimalist consumer review: Item Photo -> in-place On Me try-on, Today's Plan trio, photo wall & 3-field trip sheet",
            "badge": LIVE_TAG,
            "light": True,
            "pad": 0.6,
            "clips": [
                {"img": SHOT_DIR / "17_for_you_minimal_review.png", "mode": "fit", "bg": IVORY, "weight": 1.25, "xfade": 0.65},
                {"img": SHOT_DIR / "18_for_you_on_me_toggle.png",   "mode": "fit", "bg": IVORY, "weight": 1.45, "xfade": 0.45},
                {"img": SHOT_DIR / "19_for_you_todays_plan.png",    "mode": "fit", "bg": IVORY, "weight": 1.15, "xfade": 0.40},
                {"img": SHOT_DIR / "25_for_you_browse_all.png",     "mode": "fit", "bg": IVORY, "weight": 0.85, "xfade": 0.40},
                {"img": SHOT_DIR / "27_for_you_trip_sheet.png",     "mode": "fit", "bg": IVORY, "weight": 0.85},
            ],
            "narration": (
                "Let's jump straight into our live Cloud Run deployment, starting with slash for-you — a calm, "
                "warm-ivory consumer persona view with zero database jargon. Maya reviews one pick at a time: "
                "skip, save, love, or shop online. Tap On Me, and the flatlay transforms right inside the card "
                "into Maya wearing the exact outfit. Today's Plan pairs one cohesive evening of what to wear, "
                "where to eat, and what to do — alongside a clean photo wall and a minimalist three-field trip updater."
            ),
        },
        {
            "id": "06_lookbook_top100",
            "label": "LIVE 2/7 · /lookbook Precomputed Top-100",
            "chapter": "LIVE · /lookbook",
            "caption": "4 stored profiles · 120 embedded items · 1,000 Top-100 rows · 4 online shop links each · Ranked #1-#100 in 60 ms DB",
            "badge": LIVE_TAG,
            "light": False,
            "pad": 0.55,
            "clips": [
                {"img": SHOT_DIR / "13_lookbook_top100_hero.png",  "mode": "fit", "bg": DARK, "weight": 1.15},
                {"img": SHOT_DIR / "20_lookbook_cards_links.png",  "mode": "fit", "bg": DARK, "weight": 1.25},
                {"img": SHOT_DIR / "24_lookbook_ranked_100.png",   "mode": "fit", "bg": DARK, "weight": 1.10},
            ],
            "narration": (
                "Next is slash lookbook — our power-user precomputed storefront storing four demographic profiles, "
                "a hundred twenty embedded items with eighty-six editorial photos, and one thousand pre-ranked rows "
                "across ten travel plans. Every card includes PostGIS distances, Iceberg trend lifts, and four online "
                "purchase or booking links — or flip to the Ranked List to inspect all one hundred items in sixty milliseconds."
            ),
        },
        {
            "id": "07_tryon_travel_audit",
            "label": "LIVE 3/7 · Virtual Try-On, Travel & Audit",
            "chapter": "LIVE · TRY-ON & TRAVEL",
            "caption": "3.1-flash-lite-image (255 ms cache / 3.71s raw) + 3-model picker · Miami switch 36 ms · Full recorded audit 22 ms",
            "badge": LIVE_TAG,
            "light": False,
            "pad": 0.6,
            "clips": [
                {"img": SHOT_DIR / "14_lookbook_virtual_tryon.png", "mode": "fit", "bg": DARK, "weight": 1.35},
                {"img": SHOT_DIR / "22_lookbook_tryon_gallery.png", "mode": "fit", "bg": DARK, "weight": 0.90},
                {"img": SHOT_DIR / "21_lookbook_tryon_aarav.png",   "mode": "fit", "bg": DARK, "weight": 0.95},
                {"img": SHOT_DIR / "15_lookbook_miami_trip.png",    "mode": "fit", "bg": DARK, "weight": 0.95},
                {"img": SHOT_DIR / "23_lookbook_travel_modal.png",  "mode": "fit", "bg": DARK, "weight": 0.75},
                {"img": SHOT_DIR / "16_lookbook_batch_audit.png",   "mode": "fit", "bg": DARK, "weight": 0.95},
            ],
            "narration": (
                "Clicking any outfit opens our before-and-after Virtual Try-On modal. Cached renders open in "
                "255 milliseconds, while fresh renders on Gemini 3.1 Flash-Lite Image run in 3.71 seconds — "
                "over three times faster than the retired 2.5 model — with a live three-model picker and four "
                "clickable retailer cards. It adapts across every profile, like Aarav in San Francisco. "
                "Switch Maya's destination to Miami in 36 milliseconds, add future travel to recompute in under a second, "
                "and audit every batch job, try-on, and outbound link click in 22 milliseconds."
            ),
        },
        {
            "id": "08_studio_realtime",
            "label": "LIVE 4/7 · / Real-Time Developer Studio",
            "chapter": "LIVE · DEV STUDIO",
            "caption": "Real-time 16-feature Best Combo (23.14s warm): photo embed + ai.extract/classify/if/rank/generate + PostGIS + Iceberg",
            "badge": LIVE_STUDIO,
            "light": False,
            "pad": 0.55,
            "clips": [
                {"img": SHOT_DIR / "02_photo_uploaded.png",              "mode": "fit", "bg": DARK, "weight": 0.75},
                {"img": SHOT_DIR / "03_recommend_persona_and_dress.png", "mode": "fit", "bg": DARK, "weight": 1.35},
                {"img": SHOT_DIR / "04_recommend_cards_iceberg.png",     "mode": "fit", "bg": DARK, "weight": 1.00},
                {"img": SHOT_DIR / "05_recommend_food_postgis.png",      "mode": "fit", "bg": DARK, "weight": 1.15},
            ],
            "narration": (
                "Finally, our root route is the real-time four-tab Developer SQL Studio. Upload a fashion photo "
                "alongside GPS and messy notes about spicy Thai food with no peanuts. Gemini 4 Neon extracts Maya's "
                "Deep Autumn palette ephemerally while AlloyDB embeds the raw photo directly in SQL with Gemini Embedding 2. "
                "In one pipeline, ai.extract, ai.classify, ai.if, ai.rank, and ai.generate blend PostGIS distances "
                "and Iceberg trend lifts — and clicking Like scores sentiment live via ai.analyze_sentiment."
            ),
        },
        {
            "id": "09_sql_explain",
            "label": "LIVE 5/7 · Live SQL Trace & EXPLAIN",
            "chapter": "LIVE · SQL & EXPLAIN",
            "caption": "Every API call emits full SQL trace, 16 active feature pills & live PostgreSQL EXPLAIN (RRF + Iceberg join)",
            "badge": LIVE_STUDIO,
            "light": False,
            "pad": 0.5,
            "clips": (
                [
                    {"img": SHOT_DIR / "06_live_sql_and_explain.png", "mode": "fit", "bg": DARK, "weight": 1.3},
                    {"img": SHOT_DIR / "07_hybrid_search.png",        "mode": "fit", "bg": DARK, "weight": 1.0},
                ]
                if not has_fp_sql
                else [
                    {"img": SHOT_DIR / "06_live_sql_and_explain.png", "mode": "fit", "bg": DARK, "weight": 1.35},
                    {"img": SHOT_DIR / "07_hybrid_search.png",        "mode": "fit", "bg": DARK, "weight": 1.05},
                ]
            ),
            "narration": (
                "The built-in SQL Inspector records every query, stage latency, and live PostgreSQL EXPLAIN plan, "
                "proving our three-way Reciprocal Rank Fusion over ScaNN cosine vectors, native pg_textsearch BM25, "
                "PostGIS GiST geography, and our Iceberg hash left join — with warm hybrid search completing in 492 milliseconds."
            ),
        },
        {
            "id": "10_smart_batching",
            "label": "LIVE 6/7 · Smart Batching & Enrichment",
            "chapter": "LIVE · SMART BATCHING",
            "caption": "Custom Scan (AIFunctionApply): 12.5x lower cost at 50 rows (1.51x faster), 25x lower at 100 rows (500K vs 12.5M)!",
            "badge": LIVE_STUDIO,
            "light": False,
            "pad": 0.55,
            "clips": (
                [
                    {"img": SHOT_DIR / "08_smart_batching_explain.png", "mode": "fit", "bg": DARK, "weight": 1.35},
                    {"img": SHOT_DIR / "09_catalog_enrich_ai.png",      "mode": "fit", "bg": DARK, "weight": 0.90},
                ]
                if not has_fp_sb
                else [
                    {"img": SHOT_DIR / "08_smart_batching_explain.png", "mode": "fit", "bg": DARK, "weight": 1.35},
                    {"img": SHOT_DIR / "09_catalog_enrich_ai.png",      "mode": "fit", "bg": DARK, "weight": 0.90},
                ]
            ),
            "narration": (
                "In the Smart Batching Lab, toggling enable_ai_function_acceleration rewrites row-by-row filtering "
                "into Custom Scan AIFunctionApply with zero SQL changes — slashing planner cost twelve-and-a-half times "
                "at fifty rows, and twenty-five times at one hundred rows for our offline Lookbook precompute. "
                "Below, ai.classify, ai.extract, and ai.summarize enrich catalog rows in one declarative SQL statement."
            ),
        },
        {
            "id": "11_benchmarks",
            "label": "Live Benchmarks & Gemini 4 Cost",
            "chapter": "04 · BENCHMARKS",
            "caption": "Flat O(1) curve · 38.7 ms Top-100 · 3.71s Try-On (3.1x faster) · gemini-4-neon ($3/$15) is 25% cheaper than Argon ($4/$20)",
            "badge": None,
            "light": False,
            "pad": 0.55,
            "clips": [{"img": IMG_DIR / "live-benchmarks-chart.png", "mode": "fit", "bg": DARK, "weight": 1.0}],
            "narration": (
                "Here are our verified live benchmarks. On the left, AIFunctionApply exhibits a flat O of 1 curve "
                "at roughly twenty-one seconds from six to fifty rows, beating scalar past thirty-three rows — "
                "and our blue precomputed line sits down at 38.7 milliseconds. On the right, we upgraded Try-On from "
                "11.4 seconds to 3.71 seconds, and chose Gemini 4 Neon at three and fifteen dollars per million tokens — "
                "twenty-five percent cheaper than deprecated Argon — keeping Gemini 3.5 Flash-Lite for sub-second interactive SQL."
            ),
        },
        {
            "id": "12_iceberg_diagram",
            "label": "Direct Apache Iceberg Architecture",
            "chapter": "05 · ICEBERG HTAP",
            "caption": "Zero-ETL USING iceberg over GCS Parquet · 400 MB Columnar Engine · Authenticated by per-cluster AlloyDB SA (F12)",
            "badge": None,
            "light": False,
            "pad": 0.45,
            "clips": [{"img": IMG_DIR / "iceberg-htap-diagram.jpg", "mode": "fit", "bg": DARK, "weight": 1.0}],
            "narration": (
                "For historical cohort intelligence, AuraRec reads Apache Iceberg v2 Snappy Parquet tables straight "
                "from Cloud Storage using CREATE TABLE USING iceberg — zero ETL, zero BigQuery sync jobs, "
                "accelerated natively inside Express's 400 megabyte Columnar Engine, and secured via the per-cluster service account."
            ),
        },
        {
            "id": "13_iceberg_live",
            "label": "LIVE 7/7 · 50K Iceberg HTAP & OpenAPI",
            "chapter": "LIVE · ICEBERG & API",
            "caption": "50,000 GCS events: 301.5 ms filtered agg · 583.7 ms 3-way HTAP join · 8 PG 18 extensions · 24 OpenAPI paths",
            "badge": LIVE_STUDIO,
            "light": False,
            "pad": 0.55,
            "clips": [
                {"img": SHOT_DIR / "10_iceberg_htap_trends.png",  "mode": "fit", "bg": DARK, "weight": 1.25},
                {"img": SHOT_DIR / "11_system_introspection.png", "mode": "fit", "bg": DARK, "weight": 0.90},
                {"img": SHOT_DIR / "12_openapi_swagger.png",      "mode": "fit", "bg": DARK, "weight": 0.95},
            ],
            "narration": (
                "Live in Cloud Run, a filtered aggregate over fifty thousand Iceberg events returns in 301 milliseconds, "
                "and a three-way HTAP join against live catalog items and user feedback finishes in 584 milliseconds. "
                "System Introspection confirms all eight extensions and active flags, alongside twenty-four documented "
                "OpenAPI endpoints ready for any mobile or web client."
            ),
        },
        {
            "id": "14_closing",
            "label": "Closing & 18-Finding Friction Log",
            "chapter": None,
            "caption": None,
            "badge": None,
            "light": False,
            "pad": 0.9,
            "clips": [{"img": closing_png, "mode": "fit", "reserve": 0, "weight": 1.0}],
            "narration": (
                "Finally, for Category 5, our Friction Log documents eighteen real engineering findings with logs "
                "and workarounds — including a critical 1-vCPU Iceberg columnar population hang, deprecated Gemini 4 "
                "Argon shadowing cheaper GA Neon and Hydrogen in model_info_view, and the flat twenty-second batch "
                "initialization overhead. One database, zero ETL, zero dollars idle — thank you for watching AuraRec AI!"
            ),
        },
    ]

    # Step 1: Synthesize all narrations & check total duration
    tts_only = "--tts-only" in sys.argv
    render_only = "--render-only" in sys.argv

    raw_durs = []
    wavs = [WORK / f"{seg['id']}.wav" for seg in segments]
    if not render_only:
        for seg, wav in zip(segments, wavs):
            d = synthesize_narration(seg["narration"], wav, voice=voice, rate=182)
            raw_durs.append(d + seg["pad"])
            print(f"  [TTS] {seg['id']:22s}  {d:5.2f}s (+{seg['pad']:.2f}s pad)")
        est_total = sum(raw_durs)
        print(f"Estimated raw total duration: {est_total:.2f}s ({fmt_ts(est_total)})")
        if est_total > 288.0:
            scale = est_total / 274.0
            new_rate = min(215, int(round(182 * scale)))
            print(f"Re-synthesizing at rate={new_rate} to land ~4:34...")
            raw_durs = []
            for seg, wav in zip(segments, wavs):
                d = synthesize_narration(seg["narration"], wav, voice=voice, rate=new_rate)
                raw_durs.append(d + seg["pad"])
            print(f"Adjusted total: {sum(raw_durs):.2f}s ({fmt_ts(sum(raw_durs))})")
        if tts_only:
            print("[TTS ONLY DONE]")
            return
    else:
        for seg, wav in zip(segments, wavs):
            if not wav.exists():
                raise FileNotFoundError(f"Missing TTS wav: {wav}")
            d = probe_duration(wav)
            print(f"  [WAV] {seg['id']:22s}  {d:5.2f}s (+{seg['pad']:.2f}s pad)")

    # Step 1b: Trim overly long TTS silences (>0.24s) & gently pace if needed so runtime lands ~4:36 (inside 3-5 min)
    trimmed_wavs = []
    trimmed_audio_sum = 0.0
    pad_sum = sum(seg["pad"] for seg in segments)
    for seg, wav in zip(segments, wavs):
        tw = WORK / f"{seg['id']}_trim.wav"
        run_ff([
            "-i", str(wav),
            "-af", "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.25:stop_threshold=-42dB:stop_silence=0.14",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(tw),
        ])
        td = probe_duration(tw)
        trimmed_wavs.append(tw)
        trimmed_audio_sum += td

    total_after_trim = trimmed_audio_sum + pad_sum
    print(f"After silence-tightening: {total_after_trim:.2f}s ({fmt_ts(total_after_trim)})")
    final_wavs = trimmed_wavs
    target_total = 276.0  # 04:36 — cleanly inside 3:00-5:00 hackathon window
    if total_after_trim > 286.0:
        tempo = min(1.28, trimmed_audio_sum / max(150.0, target_total - pad_sum))
        print(f"Applying gentle pitch-preserving atempo={tempo:.4f} -> target {fmt_ts(target_total)}...")
        final_wavs = []
        for seg, tw in zip(segments, trimmed_wavs):
            pw = WORK / f"{seg['id']}_paced.wav"
            run_ff(["-i", str(tw), "-af", f"atempo={tempo:.4f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(pw)])
            final_wavs.append(pw)
    wavs = final_wavs

    # Step 2: Render each 1280x720@24fps segment
    seg_mp4s = []
    chapters = []
    t_cursor = 0.0
    for seg, wav in zip(segments, wavs):
        ov_png = None
        if seg["chapter"]:
            ov_png = WORK / f"ov_{seg['id']}.png"
            make_caption_bar(ov_png, seg["chapter"], seg["caption"], badge_text=seg["badge"], light_page=seg["light"])
        mp4 = WORK / f"{seg['id']}.mp4"
        actual = render_segment(seg["clips"], wav, mp4, overlay_png=ov_png, pad_tail=seg["pad"])
        seg_mp4s.append(mp4)
        chapters.append({
            "id": seg["id"],
            "label": seg["label"],
            "start_s": round(t_cursor, 2),
            "end_s": round(t_cursor + actual, 2),
            "start": fmt_ts(t_cursor),
            "end": fmt_ts(t_cursor + actual),
            "duration_s": round(actual, 2),
        })
        print(f"  [SEG] {seg['id']:22s}  {fmt_ts(t_cursor)} -> {fmt_ts(t_cursor + actual)}  ({actual:.2f}s)")
        t_cursor += actual

    # Step 3: Concatenate with +faststart (clean re-mux + audio sync safety)
    concat_txt = WORK / "concat.txt"
    concat_txt.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_mp4s), encoding="utf-8")
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    run_ff([
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ])

    final_dur = probe_duration(OUT_MP4)
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    CHAPTERS_JSON.write_text(json.dumps({
        "file": str(OUT_MP4),
        "duration_s": round(final_dur, 2),
        "duration": fmt_ts(final_dur),
        "size_mb": round(size_mb, 2),
        "chapters": chapters,
    }, indent=2), encoding="utf-8")

    print(f"\n[VIDEO OK] {OUT_MP4}  |  {final_dur:.2f}s ({fmt_ts(final_dur)})  |  {size_mb:.2f} MB")
    # Print stream summary
    p = subprocess.run([FFMPEG, "-i", str(OUT_MP4)], capture_output=True, text=True)
    for line in p.stderr.splitlines():
        if "Duration:" in line or "Stream #" in line:
            print(" ", line.strip())


if __name__ == "__main__":
    main()
