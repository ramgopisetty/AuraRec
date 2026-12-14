"""Build 5 clean, SILENT (no AI voice-over) short 1280x720@24fps demo videos + 1 combined master
inside docs/presentation-kit/videos/ so the presenter can record their own natural voice-over!

Features:
  - Zero AI narration (includes clean silent 48kHz stereo AAC track for universal QuickTime/iMovie/Slides compat)
  - Zero covered UI pixels: real screenshots fit cleanly above a dedicated 58px bottom step-cue + progress strip
  - Plain-English step labels & live MM:SS visual pacing cue bar (shows when the next screen is arriving!)
  - Silky cross-dissolves (0.75s morph for Item Photo -> On Me!) + smooth eased scroll on full-page captures
  - Exports docs/presentation-kit/videos/video_timings.json for exact voice-over script sync
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
FP_DIR = Path("/Users/ramgopisetty/.gemini/antigravity/brain/d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video/fullpages")
OUT_DIR = ROOT / "docs" / "presentation-kit" / "videos"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1280, 720
BAR_H = 56
VIEW_H = H - BAR_H  # 664px completely unobstructed UI viewport!
FPS = 24

DARK = (11, 15, 23)
IVORY = (248, 246, 242)
GREEN = (16, 185, 129)
GREEN_L = (110, 231, 183)
BLUE = (56, 189, 248)
BLUE_L = (125, 211, 252)
PURPLE = (167, 139, 250)
AMBER = (245, 158, 11)
WHITE = (255, 255, 255)
MUTED = (148, 163, 184)


def load_font(size: int, bold: bool = False, mono: bool = False):
    if mono:
        cands = ["/System/Library/Fonts/Supplemental/Courier New Bold.ttf", "/System/Library/Fonts/Menlo.ttc"]
    elif bold:
        cands = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    else:
        cands = ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    for c in cands:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def make_bumper(eyebrow: str, title: str, subtitle: str, chips: list[str], accent: tuple[int, int, int]) -> np.ndarray:
    """Clean 1280x720 dark intro bumper for each short clip (gives presenter 3.5s breath before demo)."""
    img = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(img)
    for r in range(300, 0, -16):
        a = (300 - r) / 300.0
        d.ellipse((-100 - r // 2, -100 - r // 2, 200 + r, 180 + r),
                  fill=(int(11 + accent[0] * 0.14 * a), int(15 + accent[1] * 0.14 * a), int(23 + accent[2] * 0.14 * a)))
    d.rectangle((0, 0, W // 3, 6), fill=GREEN)
    d.rectangle((W // 3, 0, 2 * W // 3, 6), fill=BLUE)
    d.rectangle((2 * W // 3, 0, W, 6), fill=PURPLE)

    fe = load_font(15, bold=True)
    eb = d.textbbox((0, 0), eyebrow, font=fe)
    pw = eb[2] - eb[0] + 40
    px = (W - pw) // 2
    d.rounded_rectangle((px, 178, px + pw, 218), radius=20, fill=(17, 25, 40), outline=accent, width=2)
    d.text((px + 20, 198 - (eb[3] - eb[1]) // 2 - eb[1]), eyebrow, font=fe, fill=accent)

    # Auto-fit title
    tsz = 48
    ft = load_font(tsz, bold=True)
    while tsz > 28 and (d.textbbox((0, 0), title, font=ft)[2]) > W - 120:
        tsz -= 2
        ft = load_font(tsz, bold=True)
    tb = d.textbbox((0, 0), title, font=ft)
    d.text(((W - (tb[2] - tb[0])) // 2, 254), title, font=ft, fill=WHITE)

    fs = load_font(22)
    sb = d.textbbox((0, 0), subtitle, font=fs)
    d.text(((W - (sb[2] - sb[0])) // 2, 330), subtitle, font=fs, fill=(170, 188, 216))

    # Row of 3 chips
    if chips:
        cw, ch, gap = 330, 56, 22
        sx = (W - (len(chips) * cw + (len(chips) - 1) * gap)) // 2
        csz = 15
        fc = load_font(csz, bold=True)
        while csz > 11 and any(d.textbbox((0, 0), c, font=fc)[2] > cw - 28 for c in chips):
            csz -= 1
            fc = load_font(csz, bold=True)
        for i, ctxt in enumerate(chips):
            x0 = sx + i * (cw + gap)
            d.rounded_rectangle((x0, 420, x0 + cw, 420 + ch), radius=12, fill=(18, 24, 38), outline=accent, width=2)
            cb = d.textbbox((0, 0), ctxt, font=fc)
            d.text((x0 + (cw - (cb[2] - cb[0])) // 2, 420 + (ch - (cb[3] - cb[1])) // 2 - cb[1]),
                   ctxt, font=fc, fill=WHITE)

    ff = load_font(14)
    ftxt = "LIVE CLOUD RUN RECORDING  ·  ALLOYDB EXPRESS PG 18.4  ·  SILENT CLIP FOR VOICE-OVER"
    fb = d.textbbox((0, 0), ftxt, font=ff)
    d.text(((W - (fb[2] - fb[0])) // 2, H - 64), ftxt, font=ff, fill=MUTED)
    return np.asarray(img, dtype=np.uint8)


def make_step_bar(step_tag: str, label: str, route_tag: str, accent: tuple[int, int, int]) -> np.ndarray:
    """56px crisp bottom bar placed BELOW the 664px UI viewport — covers 0 UI pixels!"""
    bar = Image.new("RGB", (W, BAR_H), (9, 13, 22))
    d = ImageDraw.Draw(bar)
    # 3px subtle track line along top of bar (progress fill drawn per-frame)
    d.rectangle((0, 0, W, 3), fill=(30, 41, 59))

    # Left pill: STEP badge
    fs = load_font(12, bold=True)
    sb = d.textbbox((0, 0), step_tag, font=fs)
    sw = sb[2] - sb[0] + 22
    d.rounded_rectangle((18, 14, 18 + sw, BAR_H - 12), radius=7, fill=accent)
    d.text((29, 14 + (BAR_H - 26 - (sb[3] - sb[1])) // 2 - sb[1]), step_tag, font=fs, fill=(5, 14, 22))

    # Right pill: route + LIVE indicator (leaves space for subtle timer too)
    fr = load_font(12, bold=True, mono=True)
    rb = d.textbbox((0, 0), route_tag, font=fr)
    rw = rb[2] - rb[0] + 28
    rx0 = W - rw - 18
    d.rounded_rectangle((rx0, 15, W - 18, BAR_H - 13), radius=13, fill=(17, 26, 40), outline=accent, width=1)
    d.ellipse((rx0 + 9, 25, rx0 + 17, 33), fill=GREEN)
    d.text((rx0 + 22, 15 + (BAR_H - 28 - (rb[3] - rb[1])) // 2 - rb[1]), route_tag, font=fr, fill=GREEN_L)

    # Center-left plain-English step caption (auto-fit)
    lx = 18 + sw + 16
    max_w = rx0 - lx - 18
    lsz = 16
    fl = load_font(lsz, bold=False)
    while lsz > 11 and d.textbbox((0, 0), label, font=fl)[2] > max_w:
        lsz -= 1
        fl = load_font(lsz, bold=False)
    lb = d.textbbox((0, 0), label, font=fl)
    d.text((lx, 3 + (BAR_H - 3 - (lb[3] - lb[1])) // 2 - lb[1]), label, font=fl, fill=(240, 244, 250))

    return np.asarray(bar, dtype=np.uint8)


def fit_viewport(src: Path, bg_rgb: tuple[int, int, int]) -> np.ndarray:
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail((W, VIEW_H), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (W, VIEW_H), bg_rgb)
        canvas.paste(im, ((W - im.width) // 2, (VIEW_H - im.height) // 2))
        return np.asarray(canvas, dtype=np.uint8)


def load_scroll_viewport(src: Path, bg_rgb: tuple[int, int, int]) -> np.ndarray:
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width != W:
            nh = int(round(im.height * (W / im.width)))
            im = im.resize((W, nh), Image.Resampling.LANCZOS)
        if im.height < VIEW_H:
            c = Image.new("RGB", (W, VIEW_H), bg_rgb)
            c.paste(im, (0, 0))
            return np.asarray(c, dtype=np.uint8)
        return np.asarray(im, dtype=np.uint8)


def fmt_ts(sec: float) -> str:
    m = int(sec) // 60
    s = int(round(sec)) % 60
    if s == 60:
        m += 1
        s = 0
    return f"{m:02d}:{s:02d}"


def build_silent_clip(spec: dict) -> dict:
    out_mp4 = OUT_DIR / spec["filename"]
    accent = spec["accent"]
    steps = spec["steps"]

    # Prepare frames/bars for each step
    prepared = []
    t_cur = 0.0
    step_meta = []
    for st in steps:
        dur = float(st["dur"])
        nframes = int(round(dur * FPS))
        if st["kind"] == "bumper":
            full = make_bumper(st["eyebrow"], st["title"], st["subtitle"], st.get("chips", []), accent)
            prepared.append({"kind": "bumper", "arr": full, "nf": nframes, "xfade": int(0.45 * FPS)})
        elif st["kind"] == "fit":
            vp = fit_viewport(Path(st["img"]), st.get("bg", DARK))
            bar = make_step_bar(st["tag"], st["caption"], st["route"], accent)
            prepared.append({"kind": "fit", "vp": vp, "bar": bar, "nf": nframes, "xfade": int(st.get("xfade", 0.50) * FPS)})
        elif st["kind"] == "scroll":
            full_vp = load_scroll_viewport(Path(st["img"]), st.get("bg", DARK))
            max_y = max(0, full_vp.shape[0] - VIEW_H)
            y0 = max(0, min(max_y, int(st.get("y0", 0))))
            y1_raw = st.get("y1", max_y)
            y1 = max_y if y1_raw == "bottom" else max(0, min(max_y, int(y1_raw)))
            bar = make_step_bar(st["tag"], st["caption"], st["route"], accent)
            prepared.append({"kind": "scroll", "vp": full_vp, "y0": y0, "y1": y1, "bar": bar, "nf": nframes, "xfade": int(st.get("xfade", 0.45) * FPS)})

        step_meta.append({
            "tag": st.get("tag", "INTRO"),
            "caption": st.get("caption", st.get("title", "")),
            "route": st.get("route", ""),
            "start_s": round(t_cur, 1),
            "end_s": round(t_cur + dur, 1),
            "start": fmt_ts(t_cur),
            "end": fmt_ts(t_cur + dur),
            "dur_s": dur,
        })
        t_cur += dur

    total_frames = sum(p["nf"] for p in prepared)
    total_dur = total_frames / float(FPS)

    # Spans
    spans = []
    c = 0
    for pr in prepared:
        spans.append((c, c + pr["nf"], pr))
        c += pr["nf"]

    def get_frame(pr: dict, local_t: float, global_progress: float) -> np.ndarray:
        if pr["kind"] == "bumper":
            return pr["arr"]
        if pr["kind"] == "fit":
            vp = pr["vp"]
        else:
            hs, he = 0.16, 0.18
            if local_t <= hs:
                p = 0.0
            elif local_t >= 1.0 - he:
                p = 1.0
            else:
                p = ease_in_out((local_t - hs) / (1.0 - hs - he))
            y = int(round(pr["y0"] + (pr["y1"] - pr["y0"]) * p))
            vp = pr["vp"][y : y + VIEW_H, 0:W, :]
        frame = np.empty((H, W, 3), dtype=np.uint8)
        frame[0:VIEW_H, :, :] = vp
        frame[VIEW_H:H, :, :] = pr["bar"]
        # Draw crisp 3px overall progress bar + subtle step indicator
        pw = max(1, int(round(W * global_progress)))
        frame[VIEW_H : VIEW_H + 3, 0:pw, :] = accent
        return frame

    fade_io = int(0.25 * FPS)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", f"{total_dur:.3f}",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "64k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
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
        s0, s1, pr = spans[idx]
        lt = (f - s0) / max(1, s1 - s0 - 1)
        gp = f / max(1, total_frames - 1)
        frame = get_frame(pr, lt, gp)

        xf = min(pr["xfade"], max(1, (s1 - s0) // 3))
        if idx + 1 < len(spans) and (s1 - f) <= xf:
            alpha = 1.0 - (s1 - f) / float(xf + 1)
            nxt = get_frame(spans[idx + 1][2], 0.0, gp)
            frame = (frame.astype(np.float32) * (1.0 - alpha) + nxt.astype(np.float32) * alpha).astype(np.uint8)

        if f < fade_io:
            frame = (frame.astype(np.float32) * (f / float(fade_io))).astype(np.uint8)
        elif f >= total_frames - fade_io:
            frame = (frame.astype(np.float32) * ((total_frames - 1 - f) / float(fade_io))).astype(np.uint8)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed on {out_mp4} (rc={rc})")

    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"  [OK] {spec['filename']:46s}  {fmt_ts(total_dur)} ({total_dur:5.1f}s)  {size_mb:5.2f} MB")
    return {
        "filename": spec["filename"],
        "title": spec["title"],
        "act": spec["act"],
        "duration_s": round(total_dur, 2),
        "duration": fmt_ts(total_dur),
        "size_mb": round(size_mb, 2),
        "steps": step_meta,
    }


def main() -> None:
    print("Building 5 silent voice-over-ready short demo videos (1280x720@24fps H.264 + silent AAC)...")
    hybrid_img = FP_DIR / "fp_hybrid_dress.png"
    has_hybrid_fp = hybrid_img.exists()

    clips = [
        # ---- VIDEO 1: USER PERSONA (/for-you — AARAV SHARMA) ----
        {
            "filename": "01_user_persona_demo_silent.mp4",
            "title": "Demo 1 — Everyday User Persona Experience: Aarav (/for-you)",
            "act": "Act 1 · Small User-Level Demo",
            "accent": GREEN,
            "steps": [
                {
                    "kind": "bumper", "dur": 3.5,
                    "eyebrow": "ACT 1 · USER PERSONA DEMO (SILENT FOR VOICE-OVER)",
                    "title": "Meet Aarav: Everyday Personal Styling",
                    "subtitle": "Simple, calm recommendations with zero technical jargon",
                    "chips": ["1-at-a-Time Review", "1-Tap \"On Me\" Try-On", "Today's Evening Plan"],
                },
                {
                    "kind": "fit", "dur": 7.5, "bg": IVORY, "xfade": 0.80,
                    "img": SHOTS / "aarav_fy_01_review_item.png",
                    "tag": "STEP 1 / 6", "route": "/for-you",
                    "caption": "Morning greeting, local weather (47°F San Francisco) & Cognac Suede Jacket — 89% for you",
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": IVORY, "xfade": 0.50,
                    "img": SHOTS / "aarav_fy_02_on_me.png",
                    "tag": "STEP 2 / 6", "route": "/for-you",
                    "caption": "Tap \"On Me\" — the flatlay flips right inside the card to show Aarav wearing the exact outfit!",
                },
                {
                    "kind": "fit", "dur": 8.0, "bg": IVORY, "xfade": 0.45,
                    "img": SHOTS / "aarav_fy_03_todays_plan.png",
                    "tag": "STEP 3 / 6", "route": "/for-you",
                    "caption": "Today's Plan: one complete San Francisco evening — What to Wear + Where to Eat + What to Do",
                },
                {
                    "kind": "fit", "dur": 6.0, "bg": IVORY, "xfade": 0.45,
                    "img": SHOTS / "aarav_fy_04_browse_all.png",
                    "tag": "STEP 4 / 6", "route": "/for-you",
                    "caption": "Browse All: clean visual photo wall with saved hearts & Try-On ready badges",
                },
                {
                    "kind": "fit", "dur": 6.0, "bg": IVORY, "xfade": 0.45,
                    "img": SHOTS / "aarav_fy_05_saved_bag.png",
                    "tag": "STEP 5 / 6", "route": "/for-you",
                    "caption": "Saved Bag: collects Aarav's liked picks & calculates estimated wardrobe budget ($310)",
                },
                {
                    "kind": "fit", "dur": 8.0, "bg": IVORY,
                    "img": SHOTS / "aarav_fy_06_trip_sheet.png",
                    "tag": "STEP 6 / 6", "route": "/for-you",
                    "caption": "Going somewhere? 3-field trip sheet refreshes Aarav's picks for any new city & weather",
                },
            ],
        },

        # ---- VIDEO 2: FULL ADMIN LOOKBOOK & VIRTUAL TRY-ON (/lookbook — AARAV SHARMA) ----
        {
            "filename": "02_admin_lookbook_tryon_silent.mp4",
            "title": "Demo 2 — Admin Lookbook, Top-100 & Virtual Try-On: Aarav (/lookbook)",
            "act": "Act 5A · Full Admin Storefront Demo",
            "accent": PURPLE,
            "steps": [
                {
                    "kind": "bumper", "dur": 3.5,
                    "eyebrow": "ACT 5A · ADMIN & POWER-USER DEMO (SILENT)",
                    "title": "Precomputed Top-100 & Virtual Try-On",
                    "subtitle": "Aarav Sharma (SF) + 3 more profiles · 120 items · 1,000 instant ranked picks",
                    "chips": ["29 ms Top-100 Read", "3.71s Live Try-On", "4 Online Store Links"],
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_01_hero.png",
                    "tag": "STEP 1 / 6", "route": "/lookbook",
                    "caption": "Aarav Sharma (Warm Autumn · 29 ms DB!) + 4 stored profiles + Smart-Batch AI (100) button",
                },
                {
                    "kind": "fit", "dur": 8.5, "bg": DARK,
                    "img": SHOTS / "aarav_lb_02_cards_links.png",
                    "tag": "STEP 2 / 6", "route": "/lookbook",
                    "caption": "Shoppable menswear cards: Try-On Saved, Iceberg trend lift & 4 direct online store links",
                },
                {
                    "kind": "fit", "dur": 8.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_03_ranked_100.png",
                    "tag": "STEP 3 / 6", "route": "/lookbook",
                    "caption": "Ranked List (#1–#100): inspect all 100 stored SF picks with ScaNN/BM25/Iceberg in 45 ms DB",
                },
                {
                    "kind": "fit", "dur": 12.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_04_tryon_cognac.png",
                    "tag": "STEP 4 / 6", "route": "/lookbook",
                    "caption": "Cognac Suede Jacket Try-On: gemini-3.1-flash-lite-image + 3-model picker + 4 online stores",
                },
                {
                    "kind": "fit", "dur": 8.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_06_gallery.png",
                    "tag": "STEP 5 / 6", "route": "/lookbook",
                    "caption": "Aarav's 4-Look Try-On Gallery: every render cached in AlloyDB + Cloud Storage (29 ms DB)",
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_05_tryon_olive.png",
                    "tag": "STEP 6 / 6", "route": "/lookbook",
                    "caption": "Quick-switch to Olive Waxed Field Jacket (92% match · +26.4% Iceberg lift · 4 store links)",
                },
            ],
        },

        # ---- VIDEO 3: FUTURE TRAVEL & FULL RECORDED AUDIT (/lookbook — AARAV SHARMA) ----
        {
            "filename": "03_admin_travel_and_audit_silent.mp4",
            "title": "Demo 3 — Location Switch, Future Travel & Audit Log: Aarav (/lookbook)",
            "act": "Act 5B · Travel Refresh & Full Audit",
            "accent": BLUE,
            "steps": [
                {
                    "kind": "bumper", "dur": 3.5,
                    "eyebrow": "ACT 5B · TRAVEL & AUDIT DEMO (SILENT)",
                    "title": "Future Travel & Full Recorded Audit",
                    "subtitle": "Aarav's picks adapt automatically to where he is — or where he's traveling",
                    "chips": ["SF -> Austin -> Chicago", "944 ms Trip Precompute", "20 ms Full Audit Log"],
                },
                {
                    "kind": "fit", "dur": 7.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_01_hero.png",
                    "tag": "STEP 1 / 4", "route": "/lookbook",
                    "caption": "Aarav at Home: San Francisco, CA (47°F cool winter) — warm jackets, coats & SF dining (29 ms)",
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_07_austin_trip.png",
                    "tag": "STEP 2 / 4", "route": "/lookbook",
                    "caption": "1-click switch to Austin, TX Summit trip (66°F mild spring) — local Austin dining & conference picks!",
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": DARK,
                    "img": SHOTS / "aarav_lb_08_travel_modal.png",
                    "tag": "STEP 3 / 4", "route": "/lookbook",
                    "caption": "Plan Future Travel: pick Tokyo or My GPS -> Fast HTAP (~944 ms) or 100-row Smart-Batch AI",
                },
                {
                    "kind": "fit", "dur": 9.5, "bg": DARK,
                    "img": SHOTS / "aarav_lb_09_audit.png",
                    "tag": "STEP 4 / 4", "route": "/lookbook",
                    "caption": "Aarav's Audit Dashboard (20 ms DB): 300 stored rows, 3 trips (0.94s–1.30s) & 4 cached Try-Ons",
                },
            ],
        },

        # ---- VIDEO 4: ONLINE LIVE REAL-TIME STUDIO (/) ----
        {
            "filename": "04_live_realtime_studio_silent.mp4",
            "title": "Demo 4 — Online Live Real-Time Studio & Hybrid Search (/)",
            "act": "Act 5C · Live AI Pipeline & SQL Inspector",
            "accent": GREEN,
            "steps": [
                {
                    "kind": "bumper", "dur": 3.5,
                    "eyebrow": "ACT 5C · ONLINE LIVE STUDIO DEMO (SILENT)",
                    "title": "Real-Time 16-Feature AI & SQL Studio",
                    "subtitle": "See every single AlloyDB SQL query and database EXPLAIN plan run live",
                    "chips": ["Photo + Notes -> AI", "Live SQL & EXPLAIN", "492 ms Hybrid Search"],
                },
                {
                    "kind": "fit", "dur": 6.5, "bg": DARK,
                    "img": SHOTS / "01_studio_landing.png",
                    "tag": "STEP 1 / 6", "route": "/",
                    "caption": "Developer Studio landing — live green pill confirms AlloyDB Express PG 18.4 + Iceberg LIVE",
                },
                {
                    "kind": "fit", "dur": 6.5, "bg": DARK,
                    "img": SHOTS / "02_photo_uploaded.png",
                    "tag": "STEP 2 / 6", "route": "/",
                    "caption": "Upload fashion flatlay + GPS + free-text note ('love spicy Thai, strictly avoid peanuts!')",
                },
                {
                    "kind": "fit", "dur": 10.0, "bg": DARK,
                    "img": SHOTS / "03_recommend_persona_and_dress.png",
                    "tag": "STEP 3 / 6", "route": "/",
                    "caption": "Live result (23.14s): Open-Meteo weather, color palette, ai.extract(), ai.classify() & Day Plan",
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": DARK,
                    "img": SHOTS / "05_recommend_food_postgis.png",
                    "tag": "STEP 4 / 6", "route": "/",
                    "caption": "Food cards: PostGIS km, ai.if() allergy gate, Iceberg +56.5% lift & Like -> ai.analyze_sentiment()",
                },
                {
                    "kind": "fit", "dur": 9.0, "bg": DARK,
                    "img": SHOTS / "06_live_sql_and_explain.png",
                    "tag": "STEP 5 / 6", "route": "/",
                    "caption": "Live SQL Trace & EXPLAIN: every executed query, timing & 3-way RRF + Iceberg join plan",
                },
                (
                    {
                        "kind": "scroll", "dur": 9.5, "bg": DARK, "y0": 0, "y1": "bottom",
                        "img": hybrid_img,
                        "tag": "STEP 6 / 6", "route": "/ · Hybrid Search",
                        "caption": "Hybrid AI Search (492 ms warm): ScaNN semantic vector + native BM25 exact keywords + RRF",
                    }
                    if has_hybrid_fp
                    else {
                        "kind": "fit", "dur": 9.5, "bg": DARK,
                        "img": SHOTS / "07_hybrid_search.png",
                        "tag": "STEP 6 / 6", "route": "/ · Hybrid Search",
                        "caption": "Hybrid AI Search (492 ms warm): ScaNN semantic vector + native BM25 exact keywords + RRF",
                    }
                ),
            ],
        },

        # ---- VIDEO 5: SMART BATCHING, 50K ICEBERG HTAP & OPENAPI ----
        {
            "filename": "05_live_smart_batch_and_iceberg_silent.mp4",
            "title": "Demo 5 — Smart Batching, 50K Direct Iceberg & OpenAPI (/, /docs)",
            "act": "Act 5D · Under-the-Hood Proof & APIs",
            "accent": AMBER,
            "steps": [
                {
                    "kind": "bumper", "dur": 3.5,
                    "eyebrow": "ACT 5D · UNDER-THE-HOOD PROOF (SILENT)",
                    "title": "Smart Batching, 50K Iceberg & 24 APIs",
                    "subtitle": "25x lower planner cost · Zero-ETL GCS Parquet · Production OpenAPI docs",
                    "chips": ["AIFunctionApply Batch", "50K Iceberg (584 ms)", "24 REST Endpoints"],
                },
                {
                    "kind": "fit", "dur": 11.0, "bg": DARK,
                    "img": SHOTS / "08_smart_batching_explain.png",
                    "tag": "STEP 1 / 5", "route": "/ · Smart Batch",
                    "caption": "Smart Batching ON vs OFF: AIFunctionApply (12.5x lower cost @ 50 rows · 25x @ 100 rows!)",
                },
                {
                    "kind": "fit", "dur": 8.0, "bg": DARK,
                    "img": SHOTS / "09_catalog_enrich_ai.png",
                    "tag": "STEP 2 / 5", "route": "/ · AI Enrich",
                    "caption": "In-DB Enrichment: ai.classify() + ai.extract() + ai.summarize() in 1 SQL query (4.80s)",
                },
                {
                    "kind": "fit", "dur": 11.0, "bg": DARK,
                    "img": SHOTS / "10_iceberg_htap_trends.png",
                    "tag": "STEP 3 / 5", "route": "/ · Iceberg HTAP",
                    "caption": "Direct Apache Iceberg on GCS: 50,000 events · 301.5 ms agg · 583.7 ms 3-way live HTAP join",
                },
                {
                    "kind": "fit", "dur": 8.0, "bg": DARK,
                    "img": SHOTS / "11_system_introspection.png",
                    "tag": "STEP 4 / 5", "route": "/ · System",
                    "caption": "System Introspection: 8 PG 18 extensions (scann, bm25, postgis, iceberg, columnar) live",
                },
                {
                    "kind": "fit", "dur": 8.5, "bg": DARK,
                    "img": SHOTS / "12_openapi_swagger.png",
                    "tag": "STEP 5 / 5", "route": "/docs · OpenAPI",
                    "caption": "24 Documented OpenAPI 3.1 endpoints — ready for mobile apps, web storefronts & partners",
                },
            ],
        },
    ]

    meta_list = [build_silent_clip(c) for c in clips]

    # Also produce ONE seamless combined silent master cut (instant stream-copy concat!)
    master_name = "00_full_combined_silent_for_voiceover.mp4"
    master_path = OUT_DIR / master_name
    concat_file = OUT_DIR / "_concat.txt"
    concat_file.write_text("".join(f"file '{(OUT_DIR / m['filename']).as_posix()}'\n" for m in meta_list), encoding="utf-8")
    subprocess.run([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c", "copy", "-movflags", "+faststart", str(master_path),
    ], check=True)
    concat_file.unlink(missing_ok=True)

    tot_s = sum(m["duration_s"] for m in meta_list)
    m_mb = master_path.stat().st_size / (1024 * 1024)
    print(f"  [OK] {master_name:46s}  {fmt_ts(tot_s)} ({tot_s:5.1f}s)  {m_mb:5.2f} MB  (combined master)")

    # Write master windows too
    offset = 0.0
    master_chapters = []
    for m in meta_list:
        master_chapters.append({
            "filename": m["filename"],
            "title": m["title"],
            "start": fmt_ts(offset),
            "end": fmt_ts(offset + m["duration_s"]),
            "duration": m["duration"],
        })
        offset += m["duration_s"]

    out_json = OUT_DIR / "video_timings.json"
    out_json.write_text(json.dumps({
        "master": {"filename": master_name, "duration_s": round(tot_s, 2), "duration": fmt_ts(tot_s), "size_mb": round(m_mb, 2), "chapters": master_chapters},
        "clips": meta_list,
    }, indent=2), encoding="utf-8")
    print(f"Saved timings manifest: {out_json}")


if __name__ == "__main__":
    main()
