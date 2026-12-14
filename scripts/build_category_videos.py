"""Build separate, standalone SILENT (no AI voice-over, -91.0 dB AAC) short demo videos
+ a 3–4 minute combined silent master inside docs/category-submissions/<track>/videos/
for all 4 AlloyDB Express Hackathon demo categories — all featuring Aarav Sharma:

  1. 01-ai-search/videos/        -> 3 focused clips + 00_cat1_ai_search_full_silent.mp4       (03:15)
  2. 02-ai-functions/videos/     -> 3 focused clips + 00_cat2_ai_functions_full_silent.mp4    (03:20)
  3. 03-apache-iceberg/videos/   -> 3 focused clips + 00_cat3_apache_iceberg_full_silent.mp4  (03:10)
  4. 04-best-combo/videos/       -> Standalone bundle of 5 flagship clips + 00_cat4_best_combo_full_silent.mp4 (04:08)

Every video is 1280x720 @ 24fps H.264 High (yuv420p) + silent 48kHz stereo AAC (+faststart),
with zero covered UI pixels (664px live UI above a crisp 56px bottom step-cue & progress bar).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

# Reuse tested rendering helpers from build_short_silent_videos.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_short_silent_videos as base  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
IMGS = ROOT / "docs" / "images"
KIT_IMGS = ROOT / "docs" / "presentation-kit" / "images"
KIT_VIDS = ROOT / "docs" / "presentation-kit" / "videos"
FP_DIR = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/"
    "d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/demo_video/fullpages"
)
SUB_ROOT = ROOT / "docs" / "category-submissions"

W, H, VIEW_H, BAR_H, FPS = base.W, base.H, base.VIEW_H, base.BAR_H, base.FPS
DARK, IVORY = base.DARK, base.IVORY
GREEN = (16, 185, 129)
BLUE = (56, 189, 248)
PURPLE = (167, 139, 250)
TEAL = (20, 184, 166)
AMBER = (245, 158, 11)


def render_silent_clip(out_dir: Path, spec: dict) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / spec["filename"]
    accent = spec["accent"]
    steps = spec["steps"]

    prepared = []
    t_cur = 0.0
    step_meta = []
    for st in steps:
        dur = float(st["dur"])
        nf = int(round(dur * FPS))
        kind = st["kind"]
        if kind == "bumper":
            arr = base.make_bumper(
                st["eyebrow"], st["title"], st["subtitle"], st.get("chips", []), accent
            )
            prepared.append({"kind": "bumper", "arr": arr, "nf": nf, "xfade": int(0.45 * FPS)})
        elif kind == "fit":
            src = Path(st["img"])
            if not src.exists():
                raise FileNotFoundError(f"Missing screenshot: {src}")
            vp = base.fit_viewport(src, st.get("bg", DARK))
            bar = base.make_step_bar(st["tag"], st["caption"], st["route"], accent)
            comp = np.empty((H, W, 3), dtype=np.uint8)
            comp[0:VIEW_H, :, :] = vp
            comp[VIEW_H:H, :, :] = bar
            prepared.append(
                {"kind": "fit", "comp": comp, "nf": nf, "xfade": int(st.get("xfade", 0.50) * FPS)}
            )
        elif kind == "scroll":
            src = Path(st["img"])
            if not src.exists():
                raise FileNotFoundError(f"Missing fullpage screenshot: {src}")
            full_vp = base.load_scroll_viewport(src, st.get("bg", DARK))
            max_y = max(0, full_vp.shape[0] - VIEW_H)
            y0 = max(0, min(max_y, int(st.get("y0", 0))))
            y1_raw = st.get("y1", max_y)
            y1 = max_y if y1_raw == "bottom" else max(0, min(max_y, int(y1_raw)))
            bar = base.make_step_bar(st["tag"], st["caption"], st["route"], accent)
            prepared.append(
                {
                    "kind": "scroll",
                    "vp": full_vp,
                    "y0": y0,
                    "y1": y1,
                    "bar": bar,
                    "nf": nf,
                    "xfade": int(st.get("xfade", 0.45) * FPS),
                }
            )
        else:
            raise ValueError(f"Unknown step kind: {kind}")

        step_meta.append(
            {
                "tag": st.get("tag", "INTRO"),
                "caption": st.get("caption", st.get("title", "")),
                "route": st.get("route", ""),
                "start_s": round(t_cur, 1),
                "end_s": round(t_cur + dur, 1),
                "start": base.fmt_ts(t_cur),
                "end": base.fmt_ts(t_cur + dur),
                "dur_s": dur,
            }
        )
        t_cur += dur

    total_frames = sum(p["nf"] for p in prepared)
    total_dur = total_frames / float(FPS)

    spans = []
    c = 0
    for pr in prepared:
        spans.append((c, c + pr["nf"], pr))
        c += pr["nf"]

    buf = np.empty((H, W, 3), dtype=np.uint8)
    acc_arr = np.array(accent, dtype=np.uint8)

    def make_frame(pr: dict, local_t: float, gp: float, out: np.ndarray) -> np.ndarray:
        if pr["kind"] == "bumper":
            np.copyto(out, pr["arr"])
            return out
        if pr["kind"] == "fit":
            np.copyto(out, pr["comp"])
        else:
            hs, he = 0.16, 0.18
            if local_t <= hs:
                p = 0.0
            elif local_t >= 1.0 - he:
                p = 1.0
            else:
                p = base.ease_in_out((local_t - hs) / (1.0 - hs - he))
            y = int(round(pr["y0"] + (pr["y1"] - pr["y0"]) * p))
            out[0:VIEW_H, :, :] = pr["vp"][y : y + VIEW_H, 0:W, :]
            out[VIEW_H:H, :, :] = pr["bar"]
        pw = max(1, int(round(W * gp)))
        out[VIEW_H : VIEW_H + 3, 0:pw, :] = acc_arr
        return out

    nxt_buf = np.empty((H, W, 3), dtype=np.uint8)
    fade_io = int(0.25 * FPS)

    cmd = [
        base.FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-t", f"{total_dur:.3f}",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "64k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    idx = 0
    for f in range(total_frames):
        while idx + 1 < len(spans) and f >= spans[idx][1]:
            idx += 1
        s0, s1, pr = spans[idx]
        lt = (f - s0) / max(1, s1 - s0 - 1)
        gp = f / max(1, total_frames - 1)
        frame = make_frame(pr, lt, gp, buf)

        xf = min(pr["xfade"], max(1, (s1 - s0) // 3))
        if idx + 1 < len(spans) and (s1 - f) <= xf:
            alpha = 1.0 - (s1 - f) / float(xf + 1)
            nxt = make_frame(spans[idx + 1][2], 0.0, gp, nxt_buf)
            out_bytes = (
                frame.astype(np.float32) * (1.0 - alpha) + nxt.astype(np.float32) * alpha
            ).astype(np.uint8).tobytes()
        elif f < fade_io:
            out_bytes = (frame.astype(np.float32) * (f / float(fade_io))).astype(np.uint8).tobytes()
        elif f >= total_frames - fade_io:
            out_bytes = (
                frame.astype(np.float32) * ((total_frames - 1 - f) / float(fade_io))
            ).astype(np.uint8).tobytes()
        else:
            out_bytes = frame.tobytes()

        proc.stdin.write(out_bytes)

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed on {out_mp4} (rc={rc})")

    size_mb = round(out_mp4.stat().st_size / (1024 * 1024), 2)
    print(f"    [OK] {spec['filename']:46s}  {base.fmt_ts(total_dur)} ({total_dur:5.1f}s)  {size_mb:5.2f} MB")
    return {
        "filename": spec["filename"],
        "title": spec["title"],
        "act": spec["act"],
        "duration_s": round(total_dur, 1),
        "duration": base.fmt_ts(total_dur),
        "size_mb": size_mb,
        "steps": step_meta,
    }


def concat_master(out_dir: Path, clip_metas: list[dict], master_name: str) -> dict:
    list_file = out_dir / "_concat_list.txt"
    lines = [f"file '{(out_dir / cm['filename']).name}'\n" for cm in clip_metas]
    list_file.write_text("".join(lines), encoding="utf-8")
    master_mp4 = out_dir / master_name
    cmd = [
        base.FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c", "copy", "-movflags", "+faststart",
        str(master_mp4),
    ]
    subprocess.run(cmd, check=True)
    list_file.unlink(missing_ok=True)
    total_s = sum(cm["duration_s"] for cm in clip_metas)
    size_mb = round(master_mp4.stat().st_size / (1024 * 1024), 2)
    chapters = []
    cur = 0.0
    for cm in clip_metas:
        chapters.append(
            {
                "filename": cm["filename"],
                "title": cm["title"],
                "start_s": round(cur, 1),
                "end_s": round(cur + cm["duration_s"], 1),
                "start": base.fmt_ts(cur),
                "end": base.fmt_ts(cur + cm["duration_s"]),
                "duration": cm["duration"],
            }
        )
        cur += cm["duration_s"]
    print(f"    [MASTER] {master_name:42s}  {base.fmt_ts(total_s)} ({total_s:5.1f}s)  {size_mb:5.2f} MB")
    return {
        "filename": master_name,
        "duration_s": round(total_s, 1),
        "duration": base.fmt_ts(total_s),
        "size_mb": size_mb,
        "chapters": chapters,
    }


TRACK_SPECS: dict[str, dict] = {
    # =========================================================================
    # CATEGORY 1: AI SEARCH (03:15 total — 3 clips inside 3-5 min rule)
    # =========================================================================
    "01-ai-search": {
        "master": "00_cat1_ai_search_full_silent.mp4",
        "track_name": "Category 1 · AI Search",
        "clips": [
            {
                "filename": "01_aarav_search_in_action_silent.mp4",
                "title": "Demo 1 — Aarav's Search Results in Action (/for-you & /lookbook)",
                "act": "Part 1 · Everyday User Experience",
                "accent": GREEN,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 1 · AI SEARCH  ·  DEMO 1 OF 3 (SILENT)",
                        "title": "Meet Aarav: Instant Hybrid Search UX",
                        "subtitle": "How ScaNN + BM25 + PostGIS + RRF turn 120 items into calm, exact picks",
                        "chips": ["768-dim ScaNN Vectors", "Native PG 18 BM25", "29 ms Stored Top-100"],
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_01_review_item.png",
                        "tag": "STEP 1 / 6", "route": "/for-you",
                        "caption": "Aarav (SF 47°F · Warm Autumn · nut-free): 3-way RRF search surfaces Cognac Suede — 89% for you",
                    },
                    {
                        "kind": "fit", "dur": 10.5, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_03_todays_plan.png",
                        "tag": "STEP 2 / 6", "route": "/for-you",
                        "caption": "Cross-domain search in 1 SQL engine: Wear ($310) + Eat (Saffron Cypress 1.7 km) + Do (7.7 km)",
                    },
                    {
                        "kind": "fit", "dur": 9.0, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_04_browse_all.png",
                        "tag": "STEP 3 / 6", "route": "/for-you",
                        "caption": "ScaNN inline filtering: browse Wear, Eat, or Go cleanly without leaving the photo wall",
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_01_hero.png",
                        "tag": "STEP 4 / 6", "route": "/lookbook",
                        "caption": "Full Lookbook: 100 pre-ranked search results read from AlloyDB in 29 ms DB + instant facets",
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_03_ranked_100.png",
                        "tag": "STEP 5 / 6", "route": "/lookbook",
                        "caption": "Ranked List (#1–#100, 45 ms DB): see exact PostGIS km (0.5 km, 1.7 km) + ScaNN cosine % per row",
                    },
                    {
                        "kind": "fit", "dur": 9.0, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_06_trip_sheet.png",
                        "tag": "STEP 6 / 6", "route": "/for-you",
                        "caption": "Going somewhere? Change city/GPS -> re-runs ScaNN + BM25 + PostGIS for your destination",
                    },
                ],
            },
            {
                "filename": "02_photo_multimodal_search_silent.mp4",
                "title": "Demo 2 — Multimodal Photo + Text + PostGIS GPS Search (/)",
                "act": "Part 2 · Live Photo & Geo Retrieval",
                "accent": BLUE,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 1 · AI SEARCH  ·  DEMO 2 OF 3 (SILENT)",
                        "title": "Photo + Text + GPS in One SQL Query",
                        "subtitle": "Unified gemini-embedding-2 (768d MRL) + PostGIS 3.6.4 + 3-Way RRF",
                        "chips": ["ai.image_embedding()", "ai.text_embedding()", "PostGIS ST_DWithin"],
                    },
                    {
                        "kind": "fit", "dur": 8.0, "bg": DARK,
                        "img": SHOTS / "01_studio_landing.png",
                        "tag": "STEP 1 / 6", "route": "/",
                        "caption": "Live Search & SQL Studio connected directly to AlloyDB Express (PG 18.4, us-west1)",
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": DARK,
                        "img": SHOTS / "02_photo_uploaded.png",
                        "tag": "STEP 2 / 6", "route": "/",
                        "caption": "Upload raw fashion photo: SQL calls ai.image_embedding('gemini-embedding-2') -> 768d vector",
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": DARK,
                        "img": SHOTS / "04_recommend_cards_iceberg.png",
                        "tag": "STEP 3 / 6", "route": "/",
                        "caption": "Outfit hits blend Image + Text ScaNN cosine (59.9%) + BM25 (16.84) + ai.rank() rerank (7.5/10)",
                    },
                    {
                        "kind": "fit", "dur": 11.5, "bg": DARK,
                        "img": SHOTS / "05_recommend_food_postgis.png",
                        "tag": "STEP 4 / 6", "route": "/",
                        "caption": "PostGIS exact km (1.51 km East Austin · 4.96 km Mueller) + 75.5% ScaNN + 16.55 BM25 + ai.rank 9.5",
                    },
                    {
                        "kind": "fit", "dur": 12.0, "bg": DARK,
                        "img": SHOTS / "06_live_sql_and_explain.png",
                        "tag": "STEP 5 / 6", "route": "/ · EXPLAIN",
                        "caption": "Real PostgreSQL EXPLAIN: 3-way RRF (1/(60+v.r_vec) + 0.85/(60+bm25) + 0.45/(60+iv.r_img))",
                    },
                    {
                        "kind": "fit", "dur": 7.0, "bg": DARK,
                        "img": IMGS / "recommendation-pipeline.jpg",
                        "tag": "STEP 6 / 6", "route": "Architecture",
                        "caption": "End-to-end 3-Way Multimodal Retrieval: 1 database replaces separate Vector + Text + Geo engines",
                    },
                ],
            },
            {
                "filename": "03_hybrid_scann_bm25_rrf_silent.mp4",
                "title": "Demo 3 — Live Hybrid Search Bench (268.7 ms), Geo-Shift & APIs",
                "act": "Part 3 · ScaNN + BM25 + RRF Proof",
                "accent": TEAL,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 1 · AI SEARCH  ·  DEMO 3 OF 3 (SILENT)",
                        "title": "Live Hybrid Bench: ScaNN + BM25 + RRF",
                        "subtitle": "Real side-by-side vector cosine, exact BM25 tokens & optional ai.rank()",
                        "chips": ["268.7 ms Warm SQL", "72.5% ScaNN + 20.8 BM25", "Rerank w/ ai.rank()"],
                    },
                    {
                        "kind": "scroll", "dur": 13.0, "bg": DARK,
                        "img": FP_DIR / "fp_hybrid_dress.png", "y0": 0, "y1": "bottom",
                        "tag": "STEP 1 / 6", "route": "/ · Hybrid Search",
                        "caption": "Cross-domain query: 'breathable emerald linen outfit for rooftop dinner' — ScaNN + BM25 -> RRF",
                    },
                    {
                        "kind": "scroll", "dur": 16.5, "bg": DARK,
                        "img": FP_DIR / "fp_hybrid_food.png", "y0": 0, "y1": "bottom",
                        "tag": "STEP 2 / 6", "route": "/ · Hybrid Search",
                        "caption": "268.7 ms live SQL! 'spicy gluten-free peanut-free Thai Indian curry' -> 72.5% ScaNN + 20.861 BM25",
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_07_austin_trip.png",
                        "tag": "STEP 3 / 6", "route": "/lookbook",
                        "caption": "Geo-shifted search for Aarav's Austin Summit (66°F): PostGIS + climate re-rank local dining first",
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": DARK,
                        "img": SHOTS / "11_system_introspection.png",
                        "tag": "STEP 4 / 6", "route": "/ · System",
                        "caption": "Verified live PG 18.4 extensions: alloydb_scann, pg_textsearch (BM25), vector & postgis 3.6.4",
                    },
                    {
                        "kind": "fit", "dur": 9.0, "bg": DARK,
                        "img": SHOTS / "12_openapi_swagger.png",
                        "tag": "STEP 5 / 6", "route": "/docs · OpenAPI",
                        "caption": "Clean REST APIs: /api/v1/search/hybrid, /recommend/upload, /catalog + 21 more endpoints",
                    },
                    {
                        "kind": "fit", "dur": 7.0, "bg": DARK,
                        "img": IMGS / "live-benchmarks-chart.png",
                        "tag": "STEP 6 / 6", "route": "Benchmarks",
                        "caption": "Verified latencies: 29–38.7 ms stored Top-100 · 207 ms embed · 268.7–492 ms live Hybrid Search",
                    },
                ],
            },
        ],
    },

    # =========================================================================
    # CATEGORY 2: AI FUNCTIONS + SMART BATCHING BONUS (03:20 total — 3 clips)
    # =========================================================================
    "02-ai-functions": {
        "master": "00_cat2_ai_functions_full_silent.mp4",
        "track_name": "Category 2 · AI Functions (+ Smart Batching Bonus)",
        "clips": [
            {
                "filename": "01_aarav_ai_styled_and_tryon_silent.mp4",
                "title": "Demo 1 — Aarav's AI-Styled Picks & Virtual Try-On (/for-you, /lookbook)",
                "act": "Part 1 · Consumer & Try-On Experience",
                "accent": PURPLE,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 2 · AI FUNCTIONS  ·  DEMO 1 OF 3 (SILENT)",
                        "title": "Meet Aarav: AI Stylist Inside the DB",
                        "subtitle": "In-SQL Gemini 4 reasoning + 1-tap gemini-3.1-flash-lite-image Try-On",
                        "chips": ["7 SQL AI Functions", "gemini-4-neon ($3/$15)", "3.71s Try-On (3.1x Faster)"],
                    },
                    {
                        "kind": "fit", "dur": 9.0, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_01_review_item.png",
                        "tag": "STEP 1 / 6", "route": "/for-you",
                        "caption": "Aarav (SF 47°F · Warm Autumn): AI-written stylist note explains why camel & rust fit him",
                        "xfade": 0.75,
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_02_on_me.png",
                        "tag": "STEP 2 / 6", "route": "/for-you",
                        "caption": "1-tap 'On Me' flip: gemini-3.1-flash-lite-image renders Aarav on a San Francisco street!",
                    },
                    {
                        "kind": "fit", "dur": 9.5, "bg": DARK,
                        "img": SHOTS / "aarav_lb_01_hero.png",
                        "tag": "STEP 3 / 6", "route": "/lookbook",
                        "caption": "Admin Lookbook: 1-click 'Smart-Batch AI (100)' button runs 100-row ai.if() in AlloyDB SQL",
                    },
                    {
                        "kind": "fit", "dur": 13.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_04_tryon_cognac.png",
                        "tag": "STEP 4 / 6", "route": "/lookbook",
                        "caption": "Before/After Try-On: 3.1-flash-lite-image (3.71s raw, 3.1x faster than 2.5) + 3-model picker",
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_06_gallery.png",
                        "tag": "STEP 5 / 6", "route": "/lookbook",
                        "caption": "Aarav's 4-Look Cached Gallery: all renders persisted in AlloyDB + GCS (255 ms warm cache)",
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_05_tryon_olive.png",
                        "tag": "STEP 6 / 6", "route": "/lookbook",
                        "caption": "Quick-switch to Olive Waxed Field Jacket (92% match · Banana Republic · zero legacy 2.5 models)",
                    },
                ],
            },
            {
                "filename": "02_seven_sql_ai_functions_silent.mp4",
                "title": "Demo 2 — All 7 Live SQL AI Functions in Action (/)",
                "act": "Part 2 · Extract, Classify, If, Rank, Generate, Sentiment, Summarize",
                "accent": AMBER,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 2 · AI FUNCTIONS  ·  DEMO 2 OF 3 (SILENT)",
                        "title": "All 7 Built-In Gemini AI SQL Functions",
                        "subtitle": "Zero LangChain glue — every AI step runs natively in PostgreSQL 18 SQL",
                        "chips": ["extract · classify · summarize", "if · rank · generate", "analyze_sentiment()"],
                    },
                    {
                        "kind": "fit", "dur": 9.0, "bg": DARK,
                        "img": SHOTS / "02_photo_uploaded.png",
                        "tag": "STEP 1 / 5", "route": "/",
                        "caption": "Input: fashion flatlay + messy free-text note ('love spicy Thai, strictly avoid peanuts!')",
                    },
                    {
                        "kind": "fit", "dur": 13.5, "bg": DARK,
                        "img": SHOTS / "03_recommend_persona_and_dress.png",
                        "tag": "STEP 2 / 5", "route": "/",
                        "caption": "1) ai.extract() JSON + 2) ai.classify() Style/Cuisine + 3) ai.generate() Day Plan in SQL!",
                    },
                    {
                        "kind": "fit", "dur": 12.5, "bg": DARK,
                        "img": SHOTS / "04_recommend_cards_iceberg.png",
                        "tag": "STEP 3 / 5", "route": "/",
                        "caption": "4) ai.if() passed vs FLAGGED + 5) ai.rank() 7.5/10 + 6) ai.analyze_sentiment() = 'positive'!",
                    },
                    {
                        "kind": "fit", "dur": 11.5, "bg": DARK,
                        "img": SHOTS / "05_recommend_food_postgis.png",
                        "tag": "STEP 4 / 5", "route": "/",
                        "caption": "Food safety in SQL: ai.if() enforces strict allergen rules + ai.rank() scores 9.5/10",
                    },
                    {
                        "kind": "fit", "dur": 16.0, "bg": DARK,
                        "img": SHOTS / "09_catalog_enrich_ai.png",
                        "tag": "STEP 5 / 5", "route": "/ · AI Enrich",
                        "caption": "7) ai.summarize() + ai.classify() + ai.extract() JSON — 3 AI functions in ONE SQL query!",
                    },
                ],
            },
            {
                "filename": "03_smart_batching_25x_bonus_silent.mp4",
                "title": "Demo 3 — Smart Batching Bonus: AIFunctionApply (25x Lower Cost & O(1) Curve)",
                "act": "Part 3 · Smart Batching Proof & Audit",
                "accent": GREEN,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 2 · BONUS TRACK  ·  DEMO 3 OF 3 (SILENT)",
                        "title": "Smart Batching: 25x Lower Planner Cost",
                        "subtitle": "enable_ai_function_acceleration=on -> Custom Scan (AIFunctionApply)",
                        "chips": ["Flat O(1): 6-50 Rows ~21s", "12.5x @ 50 · 25x @ 100", "Adaptive <=25 Scalar"],
                    },
                    {
                        "kind": "scroll", "dur": 17.0, "bg": DARK,
                        "img": FP_DIR / "fp_smart_batching.png", "y0": 0, "y1": "bottom",
                        "tag": "STEP 1 / 5", "route": "/ · Smart Batch",
                        "caption": "Live ON vs OFF bench (50 rows): AIFunctionApply evaluates all 50 items in one batched ML op!",
                    },
                    {
                        "kind": "fit", "dur": 12.0, "bg": DARK,
                        "img": SHOTS / "08_smart_batching_explain.png",
                        "tag": "STEP 2 / 5", "route": "/ · EXPLAIN",
                        "caption": "EXPLAIN proof: cost=500,029 (ON) vs 6,250,111 (OFF) — 12.5x lower @ 50 rows, 25x @ 100 rows!",
                    },
                    {
                        "kind": "fit", "dur": 9.5, "bg": DARK,
                        "img": KIT_IMGS / "precompute_vs_realtime_diagram.png",
                        "tag": "STEP 3 / 5", "route": "Design Pattern",
                        "caption": "Kitchen Prep pattern: Smart-Batch 100 rows offline -> serve Aarav in 29–38.7 ms (~600x faster)",
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_09_audit.png",
                        "tag": "STEP 4 / 5", "route": "/lookbook · Audit",
                        "caption": "Full Audit Log (20 ms DB): every batch job, SQL EXPLAIN & Try-On model recorded in AlloyDB",
                    },
                    {
                        "kind": "fit", "dur": 13.0, "bg": DARK,
                        "img": IMGS / "live-benchmarks-chart.png",
                        "tag": "STEP 5 / 5", "route": "O(1) Curve",
                        "caption": "Measured O(1) curve: 6/12/36/50 rows = 20.9s flat! Crossover ~33 rows -> 100 rows 42.7s cold",
                    },
                ],
            },
        ],
    },

    # =========================================================================
    # CATEGORY 3: DIRECT APACHE ICEBERG ACCESS (03:10 total — 3 clips)
    # =========================================================================
    "03-apache-iceberg": {
        "master": "00_cat3_apache_iceberg_full_silent.mp4",
        "track_name": "Category 3 · Direct Apache Iceberg Access",
        "clips": [
            {
                "filename": "01_aarav_trending_and_lift_silent.mp4",
                "title": "Demo 1 — How 50K Iceberg Trends Power Aarav's Live UI (/for-you, /lookbook)",
                "act": "Part 1 · Zero-ETL Trends in the App",
                "accent": BLUE,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 3 · DIRECT ICEBERG  ·  DEMO 1 OF 3 (SILENT)",
                        "title": "Meet Aarav: Lakehouse Trends in 29 ms",
                        "subtitle": "50,000 GCS Iceberg Parquet events powering real-time shopping badges",
                        "chips": ["Zero ETL · USING iceberg", "50,000 + 1,560 GCS Rows", "+26% to +56% Lift"],
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_01_review_item.png",
                        "tag": "STEP 1 / 5", "route": "/for-you",
                        "caption": "See 'Trending in San Francisco'? Computed directly from Apache Iceberg v2 Parquet on GCS!",
                    },
                    {
                        "kind": "fit", "dur": 9.5, "bg": IVORY,
                        "img": SHOTS / "aarav_fy_03_todays_plan.png",
                        "tag": "STEP 2 / 5", "route": "/for-you",
                        "caption": "Every item in Aarav's SF evening plan (Wear + Eat + Do) is boosted by real cohort demand",
                    },
                    {
                        "kind": "fit", "dur": 11.5, "bg": DARK,
                        "img": SHOTS / "aarav_lb_01_hero.png",
                        "tag": "STEP 3 / 5", "route": "/lookbook",
                        "caption": "Admin header: 'Iceberg HTAP (797 cohort events)' + 1-click 'Iceberg Surging' filter pill",
                    },
                    {
                        "kind": "fit", "dur": 12.5, "bg": DARK,
                        "img": SHOTS / "aarav_lb_02_cards_links.png",
                        "tag": "STEP 4 / 5", "route": "/lookbook",
                        "caption": "Live cohort stats right on shoppable cards: +26% · 37% CTR and +50% · 64% CTR from GCS!",
                    },
                    {
                        "kind": "fit", "dur": 13.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_03_ranked_100.png",
                        "tag": "STEP 5 / 5", "route": "/lookbook",
                        "caption": "Ranked List (#1–#100, 45 ms DB): dedicated ICEBERG LIFT column (+48%, +26%) for all 100 picks",
                    },
                ],
            },
            {
                "filename": "02_travel_cohort_switch_audit_silent.mp4",
                "title": "Demo 2 — Zero-ETL Cohort Refresh Across Travel Cities & Audit (/lookbook)",
                "act": "Part 2 · Dynamic City & Season Cohorts",
                "accent": TEAL,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 3 · DIRECT ICEBERG  ·  DEMO 2 OF 3 (SILENT)",
                        "title": "Instant Cohort Shift When Aarav Travels",
                        "subtitle": "Predicate pushdown switches SF -> Austin -> Chicago Iceberg slices live",
                        "chips": ["SF: 797 · CHI: 831", "Austin: 890 Cohort Events", "0.94s–1.30s Recompute"],
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_01_hero.png",
                        "tag": "STEP 1 / 5", "route": "/lookbook",
                        "caption": "San Francisco Home (47°F winter): joins 797 winter-SF cohort events from GCS Parquet (29 ms)",
                    },
                    {
                        "kind": "fit", "dur": 13.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_07_austin_trip.png",
                        "tag": "STEP 2 / 5", "route": "/lookbook",
                        "caption": "1-click switch to Austin Summit (66°F spring): now backed by 890 Austin Iceberg cohort events!",
                    },
                    {
                        "kind": "fit", "dur": 12.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_08_travel_modal.png",
                        "tag": "STEP 3 / 5", "route": "/lookbook",
                        "caption": "Add Tokyo or any future trip -> queries GCS Iceberg live + writes fresh Top-100 in ~1 sec!",
                    },
                    {
                        "kind": "fit", "dur": 12.5, "bg": DARK,
                        "img": SHOTS / "aarav_lb_09_audit.png",
                        "tag": "STEP 4 / 5", "route": "/lookbook · Audit",
                        "caption": "Audit Log (20 ms DB): Chicago 0.94s (831 ev) · Austin 1.02s (890 ev) · SF 1.30s (797 ev)",
                    },
                    {
                        "kind": "fit", "dur": 11.0, "bg": DARK,
                        "img": SHOTS / "aarav_lb_04_tryon_cognac.png",
                        "tag": "STEP 5 / 5", "route": "/lookbook · Try-On",
                        "caption": "Lakehouse signal drives commerce: +26.4% Iceberg Lift shown beside Try-On & 4 store links",
                    },
                ],
            },
            {
                "filename": "03_live_50k_iceberg_htap_join_silent.mp4",
                "title": "Demo 3 — Live 3-Way HTAP Join (583.7 ms) & 400 MB Columnar Engine (/)",
                "act": "Part 3 · Zero-ETL GCS Parquet & SQL Proof",
                "accent": GREEN,
                "steps": [
                    {
                        "kind": "bumper",
                        "dur": 3.5,
                        "eyebrow": "CATEGORY 3 · DIRECT ICEBERG  ·  DEMO 3 OF 3 (SILENT)",
                        "title": "Live 3-Way HTAP Join Over 50K GCS Rows",
                        "subtitle": "Direct Apache Iceberg v2 + 400 MB Columnar Engine + Live OLTP Tables",
                        "chips": ["301.5 ms 50K Filtered Agg", "583.7 ms 3-Way HTAP Join", "Zero ETL / Zero Copies"],
                    },
                    {
                        "kind": "fit", "dur": 9.5, "bg": DARK,
                        "img": IMGS / "iceberg-htap-diagram.jpg",
                        "tag": "STEP 1 / 6", "route": "Architecture",
                        "caption": "How it works: GCS v2 Snappy Parquet -> USING iceberg -> Columnar Engine -> JOIN live PG OLTP",
                    },
                    {
                        "kind": "fit", "dur": 15.0, "bg": DARK,
                        "img": SHOTS / "10_iceberg_htap_trends.png",
                        "tag": "STEP 2 / 6", "route": "/ · Iceberg HTAP",
                        "caption": "LIVE! 50,000 rows · 583.7 ms 3-way join · #1 Espresso Tech-Wool Overshirt: 49 ev, 81.6% CTR!",
                    },
                    {
                        "kind": "scroll", "dur": 14.0, "bg": DARK,
                        "img": FP_DIR / "fp_iceberg_system.png", "y0": 0, "y1": "bottom",
                        "tag": "STEP 3 / 6", "route": "/ · Iceberg HTAP",
                        "caption": "Both tables live: iceberg_user_interactions (50K) + iceberg_regional_trends (1,560) + flags",
                    },
                    {
                        "kind": "fit", "dur": 10.0, "bg": DARK,
                        "img": SHOTS / "05_recommend_food_postgis.png",
                        "tag": "STEP 4 / 6", "route": "/",
                        "caption": "Live HTAP fusion: +56.5% Iceberg lift joined with fresh OLTP user_feedback in real time!",
                    },
                    {
                        "kind": "fit", "dur": 9.0, "bg": DARK,
                        "img": SHOTS / "06_live_sql_and_explain.png",
                        "tag": "STEP 5 / 6", "route": "/ · EXPLAIN",
                        "caption": "PostgreSQL EXPLAIN: Hash Left Joins on ic.cohort_ctr, it.trend_lift_pct & user_feedback",
                    },
                    {
                        "kind": "fit", "dur": 7.0, "bg": DARK,
                        "img": SHOTS / "11_system_introspection.png",
                        "tag": "STEP 6 / 6", "route": "/ · System",
                        "caption": "Flags enabled: columnar_engine=on (400 MB) + enable_iceberg_reads=on + predicate_pushdown=on",
                    },
                ],
            },
        ],
    },
}


def bundle_track4_videos() -> None:
    print("\n=== 04-best-combo (bundling standalone copies from docs/presentation-kit/videos/) ===")
    dst = SUB_ROOT / "04-best-combo" / "videos"
    dst.mkdir(parents=True, exist_ok=True)
    for mp4 in sorted(KIT_VIDS.glob("0[1-5]_*.mp4")):
        shutil.copy2(mp4, dst / mp4.name)
    # Copy combined master under clean category-specific name
    src_master = KIT_VIDS / "00_full_combined_silent_for_voiceover.mp4"
    dst_master = dst / "00_cat4_best_combo_full_silent.mp4"
    shutil.copy2(src_master, dst_master)
    # Also update timings json with renamed master filename
    timings = json.loads((KIT_VIDS / "video_timings.json").read_text(encoding="utf-8"))
    timings["master"]["filename"] = "00_cat4_best_combo_full_silent.mp4"
    (dst / "video_timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")
    mb = dst_master.stat().st_size / (1024 * 1024)
    print(f"    [OK] Copied 5 short clips + 00_cat4_best_combo_full_silent.mp4 ({mb:.2f} MB, 04:08)")


def main() -> None:
    only = set(sys.argv[1:])
    for slug, tspec in TRACK_SPECS.items():
        if only and slug not in only:
            continue
        print(f"\n=== {slug} — {tspec['track_name']} ===")
        vdir = SUB_ROOT / slug / "videos"
        metas = [render_silent_clip(vdir, c) for c in tspec["clips"]]
        master = concat_master(vdir, metas, tspec["master"])
        payload = {"track": slug, "track_name": tspec["track_name"], "master": master, "clips": metas}
        (vdir / "video_timings.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    if not only or "04-best-combo" in only:
        bundle_track4_videos()
    print("\nALL CATEGORY SILENT VIDEOS COMPLETE.")


if __name__ == "__main__":
    main()
