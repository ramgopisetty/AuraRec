"""Capture live Cloud Run Chrome screenshots & produce a crisp, narrated 3-minute 1280x720 MP4 Demo Slam video.

Drives real Google Chrome (Playwright, authenticated with Cloud Run identity token) against:
  https://aurarec-api-815285974600.us-west1.run.app
backed by AlloyDB Express PG 18.4 (`aurarec-express-v2`) + Direct Apache Iceberg Access on GCS.

Uses lossless full-resolution live Chrome screenshots + silky 24fps ffmpeg eased scroll/crossfade
encoding + verified ffmpeg 9.0 + macOS `say` voiceover narration + sleek lower-third chapter bars.
(Much sharper SQL/EXPLAIN text than VP8 WebM, zero scroll jank, zero dead spinner waiting!)

Outputs:
  - docs/AuraRec_Demo_Video.mp4       (1280x720 @ 24fps H.264 + AAC, ~3m 15s, Drive/QuickTime ready)
  - docs/screenshots/01_*.png .. 12_*.png  (12 HD live screenshots for Pitch Deck & README)
"""
from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "docs" / "images"
SHOT_DIR = ROOT / "docs" / "screenshots"
WORK_DIR = Path("/Users/ramgopisetty/.gemini/antigravity/brain/d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video")
OUT_MP4 = ROOT / "docs" / "AuraRec_Demo_Video.mp4"

CLOUD_RUN_URL = "https://aurarec-api-815285974600.us-west1.run.app"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
WIDTH, HEIGHT = 1280, 720
FPS = 24


def get_voice() -> str:
    out = subprocess.check_output(["say", "-v", "?"], text=True)
    for preferred in ("Ava (Premium)", "Zoe (Premium)", "Samantha (Enhanced)", "Samantha", "Daniel", "Karen"):
        if preferred in out:
            return preferred
    return "Samantha"


def get_id_token() -> str:
    env = os.environ.copy()
    prev = env.get("CLOUDSDK_METRICS_ENVIRONMENT", "")
    env["CLOUDSDK_METRICS_ENVIRONMENT"] = f"{prev} datacloud.antigravity".strip()
    return subprocess.check_output(
        ["gcloud", "-q", "--configuration=default", "auth", "print-identity-token"],
        env=env, text=True,
    ).strip()


def run_ff(args: list[str]) -> None:
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *args]
    subprocess.run(cmd, check=True)


def probe_duration(path: Path) -> float:
    p = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True)
    for line in p.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 5.0


def synthesize_narration(text: str, out_wav: Path, voice: str, rate: int = 176) -> float:
    aiff = out_wav.with_suffix(".aiff")
    subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(aiff), text], check=True)
    run_ff(["-i", str(aiff), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)])
    aiff.unlink(missing_ok=True)
    return probe_duration(out_wav)


def load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/SFNS.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/SFNS.ttf",
        ]
    )
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_title_card(out_png: Path, eyebrow: str, title: str, subtitle: str, bullets: list[str], footer: str) -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT), (11, 15, 23))
    draw = ImageDraw.Draw(img)
    for r in range(340, 0, -14):
        a = (340 - r) / 340.0
        draw.ellipse((-120 - r // 2, -120 - r // 2, 240 + r, 200 + r), fill=(int(11 + 8 * a), int(15 + 42 * a), int(23 + 31 * a)))
    for r in range(300, 0, -14):
        a = (300 - r) / 300.0
        draw.ellipse((WIDTH - 200 - r, HEIGHT - 160 - r, WIDTH + 120 + r // 2, HEIGHT + 120 + r // 2), fill=(int(11 + 12 * a), int(15 + 28 * a), int(23 + 56 * a)))

    draw.rectangle((0, 0, WIDTH // 3, 6), fill=(16, 185, 129))
    draw.rectangle((WIDTH // 3, 0, 2 * WIDTH // 3, 6), fill=(56, 189, 248))
    draw.rectangle((2 * WIDTH // 3, 0, WIDTH, 6), fill=(167, 139, 250))

    f_eye = load_font(15, bold=True)
    bbox = draw.textbbox((0, 0), eyebrow, font=f_eye)
    pw = bbox[2] - bbox[0] + 36
    px = (WIDTH - pw) // 2
    draw.rounded_rectangle((px, 114, px + pw, 152), radius=19, fill=(13, 46, 38), outline=(16, 185, 129), width=2)
    draw.text((px + 18, 124), eyebrow, font=f_eye, fill=(110, 231, 183))

    f_title = load_font(56, bold=True)
    tb = draw.textbbox((0, 0), title, font=f_title)
    draw.text(((WIDTH - (tb[2] - tb[0])) // 2, 186), title, font=f_title, fill=(255, 255, 255))

    f_sub = load_font(22, bold=False)
    for idx, line in enumerate(subtitle.split("\n")):
        sb = draw.textbbox((0, 0), line, font=f_sub)
        draw.text(((WIDTH - (sb[2] - sb[0])) // 2, 268 + idx * 34), line, font=f_sub, fill=(165, 184, 212))

    cols = 2 if len(bullets) <= 4 else 3
    cw, ch, gap = (500, 66, 24) if cols == 2 else (386, 66, 16)
    sx = (WIDTH - (cols * cw + (cols - 1) * gap)) // 2
    sy = 376
    # Auto-fit bullet font size so every pill fits comfortably with right margin
    font_size = 17 if cols == 2 else 15
    max_text_w = cw - 36
    while font_size > 11:
        f_b = load_font(font_size, bold=True)
        if all((draw.textbbox((0, 0), t, font=f_b)[2] - draw.textbbox((0, 0), t, font=f_b)[0]) <= max_text_w for t in bullets):
            break
        font_size -= 1
    accents = [(16, 185, 129), (167, 139, 250), (56, 189, 248), (245, 158, 11), (16, 185, 129), (56, 189, 248)]
    for i, btxt in enumerate(bullets):
        r, c = divmod(i, cols)
        x1, y1 = sx + c * (cw + gap), sy + r * (ch + 18)
        ac = accents[i % len(accents)]
        draw.rounded_rectangle((x1, y1, x1 + cw, y1 + ch), radius=12, fill=(18, 24, 38), outline=ac, width=2)
        draw.rectangle((x1, y1 + 14, x1 + 6, y1 + ch - 14), fill=ac)
        btb = draw.textbbox((0, 0), btxt, font=f_b)
        ty = y1 + (ch - (btb[3] - btb[1])) // 2 - btb[1]
        draw.text((x1 + 20, ty), btxt, font=f_b, fill=(238, 242, 248))

    f_ft = load_font(15, bold=False)
    fb = draw.textbbox((0, 0), footer, font=f_ft)
    draw.text(((WIDTH - (fb[2] - fb[0])) // 2, HEIGHT - 54), footer, font=f_ft, fill=(125, 211, 252))
    img.save(out_png)


def make_caption_overlay(out_png: Path, chapter: str, caption: str, show_live: bool = True) -> None:
    ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    bar_h = 50
    y0 = HEIGHT - bar_h - 12
    draw.rounded_rectangle((20, y0, WIDTH - 20, y0 + bar_h), radius=12, fill=(8, 12, 21, 224), outline=(16, 185, 129, 190), width=2)
    f_ch = load_font(13, bold=True)
    f_cap = load_font(15, bold=False)
    cb = draw.textbbox((0, 0), chapter, font=f_ch)
    cw = cb[2] - cb[0] + 22
    draw.rounded_rectangle((34, y0 + 12, 34 + cw, y0 + bar_h - 12), radius=7, fill=(16, 185, 129, 255))
    draw.text((45, y0 + 17), chapter, font=f_ch, fill=(4, 19, 26, 255))
    draw.text((34 + cw + 14, y0 + 16), caption, font=f_cap, fill=(238, 242, 248, 255))
    if show_live:
        badge = "LIVE · Cloud Run + AlloyDB Express PG18"
        fb = load_font(11, bold=True)
        bb = draw.textbbox((0, 0), badge, font=fb)
        bw = bb[2] - bb[0] + 26
        draw.rounded_rectangle((WIDTH - bw - 14, 62, WIDTH - 14, 84), radius=11, fill=(9, 34, 27, 220), outline=(16, 185, 129, 200), width=1)
        draw.ellipse((WIDTH - bw - 5, 69, WIDTH - bw + 3, 77), fill=(16, 185, 129, 255))
        draw.text((WIDTH - bw + 8, 66), badge, font=fb, fill=(110, 231, 183, 255))
    ov.save(out_png)


def fit_16x9(src: Path) -> Image.Image:
    with Image.open(src) as im:
        im = im.convert("RGB")
        bg = Image.new("RGB", (WIDTH, HEIGHT), (11, 15, 23))
        im.thumbnail((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
        bg.paste(im, ((WIDTH - im.width) // 2, (HEIGHT - im.height) // 2))
        return bg


def load_fullpage_width(src: Path) -> Image.Image:
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width != WIDTH:
            nh = int(im.height * (WIDTH / im.width))
            im = im.resize((WIDTH, nh), Image.Resampling.LANCZOS)
        if im.height < HEIGHT:
            bg = Image.new("RGB", (WIDTH, HEIGHT), (11, 15, 23))
            bg.paste(im, (0, 0))
            return bg
        return im


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def render_storyboard_segment(
    clips: list[dict],
    wav_path: Path,
    out_mp4: Path,
    overlay_png: Path | None = None,
    pad_tail: float = 0.65,
) -> float:
    """Render silky 24fps RGB frames via piped ffmpeg from live full-page screenshots.

    Each clip dict supports:
      {"img": Path, "weight": float, "y0": int, "y1": int, "mode": "scroll"|"fit", "hold_start": 0.12, "hold_end": 0.12}
    Adjacent clips cross-dissolve smoothly over 0.35s!
    """
    dur = probe_duration(wav_path) + pad_tail
    total_frames = max(12, int(round(dur * FPS)))

    # Pre-load images & optional RGBA overlay
    loaded = []
    total_w = sum(c.get("weight", 1.0) for c in clips)
    for c in clips:
        if c.get("mode") == "fit":
            arr = np.asarray(fit_16x9(Path(c["img"])), dtype=np.uint8)
            y0 = y1 = 0
        else:
            im = load_fullpage_width(Path(c["img"]))
            max_y = max(0, im.height - HEIGHT)
            arr = np.asarray(im, dtype=np.uint8)
            y0 = max(0, min(max_y, int(c.get("y0", 0))))
            y1_raw = c.get("y1", max_y)
            y1 = max_y if y1_raw == "bottom" else max(0, min(max_y, int(y1_raw)))
        loaded.append({
            "arr": arr, "y0": y0, "y1": y1,
            "weight": c.get("weight", 1.0) / total_w,
            "hs": c.get("hold_start", 0.15), "he": c.get("hold_end", 0.15),
        })

    # Assign frame spans
    spans = []
    cursor = 0
    for i, lc in enumerate(loaded):
        nf = (total_frames - cursor) if i == len(loaded) - 1 else max(6, int(round(lc["weight"] * total_frames)))
        spans.append((cursor, cursor + nf, lc))
        cursor += nf

    ov_rgb = ov_a = None
    if overlay_png and overlay_png.exists():
        ov = np.asarray(Image.open(overlay_png).convert("RGBA"), dtype=np.float32)
        ov_rgb = ov[:, :, :3]
        ov_a = ov[:, :, 3:4] / 255.0

    def sample_clip(lc, local_t: float) -> np.ndarray:
        hs, he = lc["hs"], lc["he"]
        if local_t <= hs:
            p = 0.0
        elif local_t >= 1.0 - he:
            p = 1.0
        else:
            p = ease_in_out((local_t - hs) / max(1e-4, 1.0 - hs - he))
        y = int(round(lc["y0"] + (lc["y1"] - lc["y0"]) * p))
        return lc["arr"][y : y + HEIGHT, 0:WIDTH, :]

    xfade = int(0.35 * FPS)
    fade_io = int(0.25 * FPS)

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(wav_path),
        "-filter_complex", f"[1:a]apad=pad_dur={pad_tail:.2f},atrim=0:{dur:.2f}[a]",
        "-map", "0:v:0", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(total_frames):
        # Find active span
        idx = 0
        for i, (s0, s1, _) in enumerate(spans):
            if s0 <= f < s1:
                idx = i
                break
        s0, s1, lc = spans[idx]
        lt = (f - s0) / max(1, (s1 - s0 - 1))
        frame = sample_clip(lc, lt)

        # Smooth cross-dissolve into next clip at end of span
        if idx + 1 < len(spans) and (s1 - f) <= xfade:
            alpha = 1.0 - (s1 - f) / float(xfade + 1)
            nxt = sample_clip(spans[idx + 1][2], 0.0)
            frame = (frame.astype(np.float32) * (1.0 - alpha) + nxt.astype(np.float32) * alpha).astype(np.uint8)

        # Composite translucent lower-third overlay
        if ov_rgb is not None and ov_a is not None:
            frame = (frame.astype(np.float32) * (1.0 - ov_a) + ov_rgb * ov_a).astype(np.uint8)

        # Subtle fade in / out at segment edges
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
        raise RuntimeError(f"ffmpeg failed with exit code {rc} for {out_mp4}")
    return probe_duration(out_mp4)


def main() -> None:
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    fp_dir = WORK_DIR / "fullpages"
    fp_dir.mkdir(exist_ok=True)

    voice = get_voice()
    print(f"TTS voice: {voice}")
    id_token = get_id_token()
    print(f"Cloud Run target: {CLOUD_RUN_URL}")

    # ================================================================
    # STEP 1: Drive LIVE Cloud Run app in Chrome & capture crisp shots
    # ================================================================
    print("\n==> STEP 1: Driving LIVE Cloud Run UI in Chrome & capturing HD states...")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1,
            extra_http_headers={"Authorization": f"Bearer {id_token}"},
        )
        page = context.new_page()
        page.set_default_timeout(118_000)

        # 1. Landing + green live health pill
        print("  [1/6] Loading Demo Studio & waiting for live AlloyDB Express health check...")
        page.goto(CLOUD_RUN_URL + "/", wait_until="networkidle")
        page.wait_for_selector("#healthDot.ok", timeout=45_000)
        health_txt = page.locator("#healthText").inner_text()
        print(f"        Health pill: {health_txt}")
        page.screenshot(path=str(SHOT_DIR / "01_studio_landing.png"))

        # 2. Upload Deep Autumn fashion flatlay + enable Capture EXPLAIN
        print("  [2/6] Uploading docs/images/sample-demo-look.jpg & triggering LIVE recommendation...")
        page.set_input_files("#photoInput", str(IMG_DIR / "sample-demo-look.jpg"))
        time.sleep(0.8)
        page.check("#opt_explain")
        page.screenshot(path=str(SHOT_DIR / "02_photo_uploaded.png"))
        page.screenshot(path=str(fp_dir / "fp_uploaded_form.png"), full_page=True)

        # Click Recommend & wait for full live response
        t0 = time.perf_counter()
        page.click("#runRecBtn")
        time.sleep(0.6)
        page.screenshot(path=str(fp_dir / "vp_loading.png"))
        page.wait_for_selector(".rec-card", timeout=118_000)
        print(f"        Live 16-feature recommendation rendered in {time.perf_counter()-t0:.1f}s!")
        time.sleep(0.6)

        # Save viewport shots & full page of live recommendations
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "03_recommend_persona_and_dress.png"))
        page.screenshot(path=str(fp_dir / "fp_recommend_full.png"), full_page=True)

        # Measure key vertical anchors on results page for precision panning!
        anchors = page.evaluate("""() => {
            const headings = Array.from(document.querySelectorAll('#recOutput .domain-heading'));
            const cards = Array.from(document.querySelectorAll('#recOutput .card'));
            const lastCard = cards[cards.length - 1];
            const firstBtn = document.querySelector('.rec-actions button');
            return {
                docH: document.documentElement.scrollHeight,
                dressY: headings[0] ? Math.round(headings[0].getBoundingClientRect().top + window.scrollY - 72) : 380,
                foodY: headings[1] ? Math.round(headings[1].getBoundingClientRect().top + window.scrollY - 72) : 920,
                actY: headings[2] ? Math.round(headings[2].getBoundingClientRect().top + window.scrollY - 72) : 1460,
                traceY: lastCard ? Math.round(lastCard.getBoundingClientRect().top + window.scrollY - 72) : 1900,
                likeY: firstBtn ? Math.round(firstBtn.getBoundingClientRect().top + window.scrollY - 480) : 450,
            };
        }""")
        print(f"        Layout anchors: {anchors}")

        # Scroll to dress & click Like -> live OLTP + ai.analyze_sentiment()!
        page.evaluate(f"window.scrollTo(0, {max(0, anchors['dressY'])})")
        time.sleep(0.3)
        page.locator(".rec-actions button", has_text="Like").first.click()
        try:
            page.wait_for_selector("#toast", state="visible", timeout=15_000)
            print(f"        Feedback toast: {page.locator('#toast').inner_text()}")
        except Exception as e:
            print(f"        Toast info: {e}")
        time.sleep(0.4)
        page.screenshot(path=str(SHOT_DIR / "04_recommend_cards_iceberg.png"))

        # Scroll to Food (PostGIS km + Iceberg + ai.if)
        page.evaluate(f"window.scrollTo(0, {max(0, anchors['foodY'])})")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "05_recommend_food_postgis.png"))

        # Expand Hybrid Retrieval SQL trace + capture EXPLAIN (AIFunctionApply)
        details = page.locator("#recOutput details")
        for i in range(details.count()):
            stxt = details.nth(i).locator("summary").inner_text()
            if "Hybrid Retrieval [dress]" in stxt or "Hybrid Retrieval [food]" in stxt:
                details.nth(i).locator("summary").click()
                break
        time.sleep(0.4)
        page.evaluate(f"window.scrollTo(0, {max(0, anchors['traceY'])})")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "06_live_sql_and_explain.png"))
        page.screenshot(path=str(fp_dir / "fp_sql_expanded.png"), full_page=True)
        sql_doc_h = page.evaluate("document.documentElement.scrollHeight")

        # 3. Hybrid AI Search Tab (2 live queries!)
        print("  [3/6] Running LIVE Hybrid AI Search (ScaNN + BM25 RRF)...")
        page.evaluate("window.scrollTo(0, 0)")
        page.click('button.tab[data-tab="search"]')
        time.sleep(0.3)
        page.click("#hsBtn")
        page.wait_for_selector("#hsOutput table", timeout=35_000)
        time.sleep(0.4)
        page.screenshot(path=str(SHOT_DIR / "07_hybrid_search.png"))
        page.screenshot(path=str(fp_dir / "fp_hybrid_dress.png"), full_page=True)

        page.fill("#hs_query", "spicy gluten-free peanut-free rooftop Thai Indian curry")
        page.select_option("#hs_domain", "food")
        page.click("#hsBtn")
        time.sleep(0.4)
        page.wait_for_function("() => document.querySelector('#hsOutput table') && document.querySelector('#hsOutput').innerText.includes('Thai')", timeout=35_000)
        time.sleep(0.4)
        page.screenshot(path=str(fp_dir / "fp_hybrid_food.png"), full_page=True)

        # 4. Smart Batching Lab (50 rows!) + AI Catalog Enricher (3 rows!)
        print("  [4/6] Running LIVE 50-row Smart Batching benchmark + AI Catalog Enrichment...")
        page.evaluate("window.scrollTo(0, 0)")
        page.click('button.tab[data-tab="batching"]')
        time.sleep(0.3)
        page.fill("#en_limit", "3")
        page.click("#enBtn")
        page.wait_for_selector("#enOutput table", timeout=60_000)
        print("        AI Enrichment rendered!")
        page.fill("#sb_size", "50")
        page.click("#sbBtn")
        page.wait_for_selector("#sbOutput .metric-strip", timeout=95_000)
        print("        50-row Smart Batching benchmark rendered!")
        time.sleep(0.4)
        page.screenshot(path=str(fp_dir / "fp_smart_batching.png"), full_page=True)
        sb_y = page.evaluate("Math.round(document.getElementById('sbOutput').getBoundingClientRect().top + window.scrollY - 72)")
        en_y = page.evaluate("Math.round(document.getElementById('enOutput').getBoundingClientRect().top + window.scrollY - 72)")
        page.evaluate(f"window.scrollTo(0, {max(0, sb_y)})")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "08_smart_batching_explain.png"))
        page.evaluate(f"window.scrollTo(0, {max(0, en_y)})")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "09_catalog_enrich_ai.png"))

        # 5. Direct Apache Iceberg HTAP & System Introspection
        print("  [5/6] Loading LIVE 50,000-row Direct Iceberg HTAP Trends & System Introspection...")
        page.evaluate("window.scrollTo(0, 0)")
        page.click('button.tab[data-tab="iceberg"]')
        page.wait_for_selector("#icebergOutput .metric-strip", timeout=45_000)
        page.wait_for_selector("#systemOutput table", timeout=30_000)
        time.sleep(0.5)
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "10_iceberg_htap_trends.png"))
        page.screenshot(path=str(fp_dir / "fp_iceberg_system.png"), full_page=True)
        sys_y = page.evaluate("Math.round(document.getElementById('systemOutput').getBoundingClientRect().top + window.scrollY - 110)")
        page.evaluate(f"window.scrollTo(0, {max(0, sys_y)})")
        time.sleep(0.3)
        page.screenshot(path=str(SHOT_DIR / "11_system_introspection.png"))

        # 6. OpenAPI / Swagger UI
        print("  [6/6] Capturing live OpenAPI /docs...")
        page.goto(CLOUD_RUN_URL + "/docs", wait_until="networkidle")
        page.wait_for_selector(".swagger-ui .opblock-tag", timeout=30_000)
        time.sleep(0.5)
        page.screenshot(path=str(SHOT_DIR / "12_openapi_swagger.png"))
        page.screenshot(path=str(fp_dir / "fp_swagger.png"), full_page=True)

        context.close()
        browser.close()

    # ================================================================
    # STEP 2: Title cards + synchronized Samantha voiceover + 24fps MP4
    # ================================================================
    print("\n==> STEP 2: Synthesizing narration & encoding crisp 24fps HD segments...")
    title_png = WORK_DIR / "card_title.png"
    make_title_card(
        title_png,
        eyebrow="ALLOYDB EXPRESS HACKATHON  ·  CATEGORY 4: BEST COMBO + CATEGORY 5: FRICTION LOG",
        title="AuraRec AI",
        subtitle="Multimodal Personal Style, Cuisine & Lifestyle Recommendation API\n100% Serverless on Google Cloud Run + AlloyDB Express (PostgreSQL 18.4)",
        bullets=[
            "1. AI Search: ScaNN + BM25 + Image Embed + PostGIS",
            "2. AI Functions: 7x SQL AI Fns + Smart Batching",
            "3. Direct Iceberg: 50K GCS Parquet Rows (Zero-ETL)",
            "4. Serverless: 6s Provision + $0 Auto-Pause",
        ],
        footer="Live Production Demo  ·  https://aurarec-api-815285974600.us-west1.run.app  ·  pso-query-benchmark (us-west1)",
    )

    closing_png = WORK_DIR / "card_closing.png"
    make_title_card(
        closing_png,
        eyebrow="THANK YOU  ·  ALLOYDB EXPRESS HACKATHON DEMO SLAM",
        title="One Database. Zero ETL. $0 Idle.",
        subtitle="15 AlloyDB Express features unified into one serverless Recommendation API\nPlus 15 verified engineering findings in FRICTION_LOG.md (Category 5)",
        bullets=[
            "6s Provision · PG 18.4 · 1.2ms Pooled mTLS",
            "492ms Warm Hybrid Search (ScaNN + BM25)",
            "301ms 50K-Row Direct Iceberg GCS Aggregate",
            "9x–12.5x Lower Cost · 1.51x 50-Row Batch",
            "23.1s Full Photo + AI Combo (5.76s RRF)",
            "15 Verified Findings w/ Logs & Repro SQL",
        ],
        footer="AuraRec AI  ·  aurarec-express-v2 + Cloud Run (us-west1)  ·  Dec 2026",
    )

    storyboard = [
        ("01_title", None, None,
         [{"img": title_png, "mode": "fit", "weight": 1}],
         "Welcome to AuraRec AI — a 100 percent serverless, multimodal personal style, cuisine, and lifestyle recommendation API built on AlloyDB Express PostgreSQL 18 for Best Combo and Best Friction Log."),

        ("02_before_after", None, None,
         [{"img": IMG_DIR / "before-after-consolidation.jpg", "mode": "fit", "weight": 1}],
         "Traditionally, recommending outfits, restaurants, and local experiences from a user's photo, demographics, GPS location, and free-text notes demands five separate services: a vector store, a BM25 search engine, a geospatial database, a lakehouse ETL pipeline, and custom LLM glue. With AlloyDB Express, all five run inside one scale-to-zero PostgreSQL 18 engine provisioned in six seconds."),

        ("03_architecture", None, None,
         [{"img": IMG_DIR / "architecture-diagram.jpg", "mode": "fit", "weight": 1}],
         "Here is our live serverless stack in us-west-1. Google Cloud Run connects over mTLS using the pooled AlloyDB Python Connector in 1.2 milliseconds. Vertex AI Gemini Vision extracts a non-sensitive 12-season color palette ephemerally, Open-Meteo adds real-time weather, and AlloyDB Express unifies AI Search, seven native SQL AI Functions, PostGIS, and zero-ETL Direct Iceberg reads straight from Cloud Storage."),

        ("04_pipeline", None, None,
         [{"img": IMG_DIR / "recommendation-pipeline.jpg", "mode": "fit", "weight": 1}],
         "Each request executes a five-stage pipeline: gemini-embedding-2 maps both text and raw uploaded photos into the same 768-dimension vector space; three-way Reciprocal Rank Fusion merges ScaNN text vectors, ScaNN image vectors, and native BM25 with PostGIS radius filtering; then Direct Iceberg history and SQL AI functions filter, rerank, and personalize every result."),

        ("05_live_upload", "LIVE DEMO · 1/6", "Uploading Deep Autumn wardrobe photo + Austin GPS + demographics + free-text allergen notes",
         [
             {"img": SHOT_DIR / "01_studio_landing.png", "mode": "fit", "weight": 0.25},
             {"img": fp_dir / "fp_uploaded_form.png", "mode": "scroll", "y0": 0, "y1": 620, "weight": 0.62, "hold_start": 0.25, "hold_end": 0.15},
             {"img": fp_dir / "vp_loading.png", "mode": "fit", "weight": 0.13},
         ],
         "Now let's watch the live app running on Cloud Run. The green header pill confirms PostgreSQL 18.4, 90 embedded catalog items, and live Direct Iceberg tables. For our Maya persona in Austin, we upload this emerald scarf and terracotta blazer flatlay — processed ephemerally, never saved — verify her GPS coordinates and free-text note saying she strictly avoids peanuts, check Capture EXPLAIN, and hit Generate."),

        ("06_live_results", "LIVE DEMO · 2/6", "Gemini Vision swatches + ai.extract() + ai.classify() + PostGIS km + Iceberg trend lift + ai.analyze_sentiment()",
         [
             {"img": fp_dir / "fp_recommend_full.png", "mode": "scroll", "y0": 0, "y1": anchors["dressY"] + 80, "weight": 0.34, "hold_start": 0.30, "hold_end": 0.12},
             {"img": SHOT_DIR / "04_recommend_cards_iceberg.png", "mode": "fit", "weight": 0.22},
             {"img": fp_dir / "fp_recommend_full.png", "mode": "scroll", "y0": anchors["foodY"] - 30, "y1": anchors["actY"] + 280, "weight": 0.44, "hold_start": 0.22, "hold_end": 0.20},
         ],
         "Here is the live response uniting all 16 AlloyDB Express features. At the top: live Austin weather, Gemini Vision's seasonal color palette swatches, ai.classify labeling Smart Casual and Spicy Bold, ai.extract catching avoid allergens: peanuts directly in SQL, and ai.generate crafting a cohesive day plan. Clicking Like on an outfit persists real-time OLTP feedback and tags sentiment with ai.analyze_sentiment. Scrolling into Food and Activities, every card displays exact PostGIS kilometer distances, ai.if compatibility gates, ai.rank scores out of 10, and real Apache Iceberg regional trend lifts from 50,000 Cloud Storage events."),

        ("07_live_sql", "LIVE DEMO · 3/6", "Transparent SQL trace & live PostgreSQL EXPLAIN (Custom Scan: AIFunctionApply)",
         [
             {"img": fp_dir / "fp_sql_expanded.png", "mode": "scroll", "y0": anchors["traceY"], "y1": min(sql_doc_h - HEIGHT, anchors["traceY"] + 950), "weight": 1.0, "hold_start": 0.20, "hold_end": 0.18},
         ],
         "Every recommendation response also exposes the live executed SQL trace and PostgreSQL EXPLAIN plans right in the UI. Notice all feature badges, the Custom Scan AIFunctionApply node for Smart Batching, and our single hybrid SQL query combining ScaNN vectors, image embeddings, native BM25, PostGIS ST_DWithin, and Apache Iceberg CTEs."),

        ("08_hybrid_search", "LIVE DEMO · 4/6", "Direct Hybrid AI Search: ScaNN (gemini-embedding-2) + pg_textsearch BM25 + RRF (~492 ms warm)",
         [
             {"img": fp_dir / "fp_hybrid_dress.png", "mode": "scroll", "y0": 0, "y1": 260, "weight": 0.55, "hold_start": 0.30, "hold_end": 0.20},
             {"img": fp_dir / "fp_hybrid_food.png", "mode": "scroll", "y0": 0, "y1": 220, "weight": 0.45, "hold_start": 0.25, "hold_end": 0.25},
         ],
         "On the Hybrid AI Search tab, searching for a breathable emerald linen rooftop dress returns live in roughly half a second — including real-time in-database embedding generation — ranking our Emerald Silk-Linen Wrap Midi Dress first with both top ScaNN cosine similarity and BM25 score. Filtering to spicy, gluten-free, peanut-free Thai and Indian food immediately surfaces top-matching restaurants."),

        ("09_smart_batching", "LIVE DEMO · 5/6", "Live 50-row Smart Batching benchmark (AIFunctionApply ON vs OFF) + ai.classify / extract / summarize",
         [
             {"img": fp_dir / "fp_smart_batching.png", "mode": "scroll", "y0": max(0, sb_y - 20), "y1": max(0, en_y + 180), "weight": 1.0, "hold_start": 0.28, "hold_end": 0.28},
         ],
         "Next, our Smart Batching Lab benchmarks ai.if across 50 catalog rows live on AlloyDB Express. Turning acceleration on replaces row-by-row filtering with Custom Scan AIFunctionApply, slashing planner cost nine-fold from 4.5 million to 500 thousand and beating warm scalar latency. Below, one SQL statement runs ai.classify, ai.extract, and ai.summarize together to enrich catalog rows."),

        ("10_benchmark_chart", None, None,
         [{"img": IMG_DIR / "live-benchmarks-chart.png", "mode": "fit", "weight": 1}],
         "This chart captures our standout empirical finding: AIFunctionApply executes in flat O-of-1 time — about 20.9 seconds for 6, 12, 36, or 50 rows — meaning roughly 20 seconds of fixed setup and under one second of parallel inference across 50 rows. We documented this in our 15-item Friction Log and built Adaptive Smart Batching to cut full interactive recommendation latency 3.7-fold, while keeping live Cloud Run hybrid search at 492 milliseconds and 50K Iceberg aggregates at 301 milliseconds."),

        ("11_iceberg_diag", None, None,
         [{"img": IMG_DIR / "iceberg-htap-diagram.jpg", "mode": "fit", "weight": 1}],
         "For Direct Apache Iceberg Access, two Iceberg v2 Parquet tables sit directly in Cloud Storage — 50,000 historical interaction events and 1,560 regional trends — secured via AlloyDB Express's per-cluster service account and read straight through PostgreSQL's native USING iceberg access method with zero ETL."),

        ("12_iceberg_live", "LIVE DEMO · 6/6", "Live 50,000-row GCS Iceberg HTAP join + PostgreSQL 18 extensions, flags & ScaNN/BM25/GiST indexes",
         [
             {"img": fp_dir / "fp_iceberg_system.png", "mode": "scroll", "y0": 0, "y1": max(0, sys_y - 20), "weight": 0.55, "hold_start": 0.28, "hold_end": 0.15},
             {"img": fp_dir / "fp_iceberg_system.png", "mode": "scroll", "y0": max(0, sys_y), "y1": "bottom", "weight": 0.45, "hold_start": 0.25, "hold_end": 0.25},
         ],
         "Here is Direct Iceberg running live on Cloud Run: 50,000 Cloud Storage events joined on the fly with operational catalog items and our real-time feedback table inside AlloyDB Express's 400-megabyte Columnar Engine. Scrolling down to Live System Introspection confirms all eight extensions — alloydb_scann, pg_textsearch, google_ml_integration 1.6.5, google_columnar_engine, and PostGIS 3.6.4 — alongside our active flags and ScaNN, BM25, and GiST indexes."),

        ("13_openapi", "API-FIRST · SERVERLESS", "15 documented OpenAPI 3.1 REST endpoints on Cloud Run (JSON + multipart photo upload)",
         [
             {"img": fp_dir / "fp_swagger.png", "mode": "scroll", "y0": 0, "y1": 720, "weight": 1.0, "hold_start": 0.25, "hold_end": 0.25},
         ],
         "Everything is served as a clean, API-first OpenAPI 3.1 service on Cloud Run — supporting both JSON and multipart image upload endpoints, ready to power any retail stylist, travel concierge, or loyalty app."),

        ("14_closing", None, None,
         [{"img": closing_png, "mode": "fit", "weight": 1}],
         "AuraRec unifies multimodal AI search, seven native SQL AI functions with Smart Batching, and zero-ETL Direct Apache Iceberg Access inside one scale-to-zero AlloyDB Express database — complete with a 15-item Friction Log. Thank you for watching!"),
    ]

    seg_files: list[Path] = []
    total_dur = 0.0
    for sid, chapter, caption, clips, narration in storyboard:
        wav = WORK_DIR / f"{sid}.wav"
        seg = WORK_DIR / f"{sid}.mp4"
        adur = synthesize_narration(narration, wav, voice=voice, rate=180)
        ov_png = None
        if chapter and caption:
            ov_png = WORK_DIR / f"{sid}_ov.png"
            make_caption_overlay(ov_png, chapter, caption, show_live=True)
        sdur = render_storyboard_segment(clips, wav, seg, overlay_png=ov_png, pad_tail=0.6)
        total_dur += sdur
        seg_files.append(seg)
        print(f"  [SEG OK] {sid:20s}: {sdur:5.1f}s (voice {adur:.1f}s)")

    concat_txt = WORK_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{f}'" for f in seg_files), encoding="utf-8")
    print(f"\n==> STEP 3: Concatenating {len(seg_files)} segments ({total_dur:.1f}s) -> {OUT_MP4}...")
    run_ff([
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ])
    final_dur = probe_duration(OUT_MP4)
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"\n==============================================================")
    print(f" DEMO VIDEO READY: {OUT_MP4}")
    print(f" Duration: {int(final_dur//60)}m {final_dur%60:04.1f}s | Size: {size_mb:.2f} MB | {WIDTH}x{HEIGHT} @ {FPS}fps")
    print(f" Live HD Screenshots: {len(list(SHOT_DIR.glob('*.png')))} PNGs in {SHOT_DIR}")
    print(f"==============================================================")


if __name__ == "__main__":
    main()
