"""Generate standalone, Google-Drive-ready Hackathon submission kits for ALL 4 categories:

  docs/category-submissions/
    README.md                      — Master comparison matrix + 2/3/4-choice guide + Drive upload steps
    01-ai-search/                  — 8-slide PPTX + standalone HTML (3 videos + master modal + Press-N) + Notes + README + images/
    02-ai-functions/               — 8-slide PPTX + standalone HTML (3 videos + master modal + Press-N) + Notes + README + images/
    03-apache-iceberg/             — 8-slide PPTX + standalone HTML (3 videos + master modal + Press-N) + Notes + README + images/
    04-best-combo/                 — Standalone 15-slide Flagship PPTX + HTML (local images/ + videos/) + Notes + README

Prerequisites: run `.venv/bin/python scripts/build_category_videos.py` first so each track's
videos/video_timings.json and silent MP4s exist.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _category_specs import TRACKS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
KIT = DOCS / "presentation-kit"
SUB_ROOT = DOCS / "category-submissions"

# Shared PPTX dark palette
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
C_AMBER   = RGBColor(245, 158, 11)
C_AMBER_L = RGBColor(252, 211, 77)
C_RED     = RGBColor(244, 63, 94)
C_WHITE   = RGBColor(255, 255, 255)
C_IVORY   = RGBColor(248, 246, 242)
C_CODE    = RGBColor(8, 12, 20)


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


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


def add_txt(slide, l, t, w, h, text, size=10.5, color=C_TEXT, bold=False, align=PP_ALIGN.LEFT,
            font="Arial", valign=MSO_ANCHOR.TOP, space_after=1.8):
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


def add_table(slide, rows, col_widths, l, t, h, font_sz=7.4, hdr_sz=8.0, mono_cols=(0,), accent_map=None, center_cols=()):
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
            tf = cell.text_frame
            for li, ln in enumerate(val.split("\n")):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                p.text = ln
                p.alignment = PP_ALIGN.CENTER if ci in center_cols else PP_ALIGN.LEFT
                p.font.name = "Courier New" if (ri > 0 and ci in mono_cols and li == 0) else "Arial"
                p.font.size = Pt(hdr_sz if ri == 0 else (font_sz if li == 0 else font_sz - 0.6))
                p.font.bold = (ri == 0 or (ci == 0 and li == 0))
                if ri == 0:
                    p.font.color.rgb = C_BLUE_L
                elif accent_map and ci in accent_map:
                    fn = accent_map[ci]
                    p.font.color.rgb = fn(val) if callable(fn) else fn
                else:
                    p.font.color.rgb = C_TEXT if li == 0 else C_MUTED
    return tb


def stage_track_images(tr: dict, tdir: Path) -> None:
    """Copy every image used by this track's HTML into <track>/images/ so folder is 100% standalone."""
    idir = tdir / "images"
    idir.mkdir(parents=True, exist_ok=True)
    pairs = [
        (tr["hero_img_top"][0], tr["hero_img_top"][1]),
        (tr["hero_img_bot"][0], tr["hero_img_bot"][1]),
        (tr["s3_diagram"][0], tr["s3_diagram"][1]),
        (tr["s8_preview_img"][0], tr["s8_preview_img"][1]),
        (tr["s8_preview_img2"][0], tr["s8_preview_img2"][1]),
    ]
    for vs in tr["video_slides"]:
        pairs.append((vs["poster"][0], vs["poster"][1]))
    seen = set()
    for src, dst_name in pairs:
        if dst_name in seen:
            continue
        seen.add(dst_name)
        if not src.exists():
            raise FileNotFoundError(f"Missing image asset: {src}")
        # Resize tall fullpage posters slightly if needed? No, object-fit:contain displays crisp,
        # except for fp_hybrid_food.png crop top 16:10 or full so poster looks razor sharp!
        if dst_name == "hybrid_food_bench.png":
            with Image.open(src) as im:
                iw, ih = im.size
                # Keep top 820px (header + query bar + 268.7 ms pill + top 6 crisp rows)
                crop_h = min(ih, int(iw * 0.62))
                im.crop((0, 0, iw, crop_h)).save(idir / dst_name, format="PNG")
        else:
            shutil.copy2(src, idir / dst_name)


def build_track_pptx(tr: dict, timings: dict, tdir: Path) -> float:
    T = 8
    acc = RGBColor(*tr["accent_rgb"])
    acc_l = RGBColor(*tr["accent_light_rgb"])
    acc2 = RGBColor(*tr["accent2_rgb"])
    idir = tdir / "images"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def chrome(sl, num: int, eyebrow: str, title: str, sub: str, foot_l: str, note: str):
        set_bg(sl)
        for col, x, w in [(acc, 0.0, 6.67), (acc2, 6.67, 6.663)]:
            b = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0), Inches(w), Inches(0.06))
            b.fill.solid(); b.fill.fore_color.rgb = col; b.line.fill.background()
        add_txt(sl, 0.48, 0.17, 11.8, 0.24, eyebrow.upper(), size=9.0, color=acc_l, bold=True, space_after=0)
        add_txt(sl, 0.48, 0.40, 12.37, 0.44, title, size=20.5, color=C_WHITE, bold=True, space_after=0)
        add_txt(sl, 0.48, 0.84, 12.37, 0.28, sub, size=10.2, color=C_MUTED, space_after=0)
        fl = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.48), Inches(7.09), Inches(12.37), Inches(0.014))
        fl.fill.solid(); fl.fill.fore_color.rgb = C_BORDER; fl.line.fill.background()
        add_txt(sl, 0.48, 7.14, 10.8, 0.24, foot_l, size=8.3, color=C_MUTED)
        add_txt(sl, 11.5, 7.14, 1.35, 0.24, f"{num} / {T}", size=9.0, color=acc_l, bold=True, align=PP_ALIGN.RIGHT)
        sl.notes_slide.notes_text_frame.text = note

    def kpi_color(code: str):
        return {"g": C_GREEN, "b": C_BLUE, "p": C_PURPLE, "a": C_AMBER}.get(code, acc)

    def add_video_slide(vs: dict):
        sl = prs.slides.add_slide(blank)
        cm = timings["clips"][vs["clip_idx"]]
        chrome(
            sl, vs["slide_num"], vs["eyebrow"], vs["title"], vs["sub"],
            f"{tr['short_label']}  ·  Live route: {vs['footer_route']}  ·  Silent clip: videos/{cm['filename']}",
            tr["slide_notes"][vs["slide_num"] - 1],
        )
        # Left poster with play tag
        poster_path = idir / vs["poster"][1]
        is_ivory = vs["poster"][2]
        add_img(sl, poster_path, 0.48, 1.22, 8.05, 5.20, border=acc, bg=C_IVORY if is_ivory else C_CODE, pt=1.8)
        add_rect(sl, 0.48, 6.50, 8.05, 0.40, fill=C_CARD2, border=acc, pt=0.9, radius=0.14)
        add_txt(
            sl, 0.62, 6.56, 7.77, 0.28,
            f"▶  SILENT VIDEO:  videos/{cm['filename']}   ({cm['duration']}  ·  {cm['size_mb']:.2f} MB  ·  No AI Voice — Ready for Your Narration)",
            size=8.6, color=acc_l, bold=True, align=PP_ALIGN.CENTER, font="Courier New",
        )
        # Right step cues
        add_txt(sl, 8.74, 1.22, 4.10, 0.24, "VOICE-OVER STEP CUES (TIMESTAMPS)", size=8.6, color=acc_l, bold=True)
        cues = vs["cues"]
        ch = min(0.67, (4.22 - (len(cues) - 1) * 0.10) / len(cues))
        y = 1.52
        for ts, _, label, desc in cues:
            add_rect(sl, 8.74, y, 4.10, ch, fill=C_CARD2, border=C_BORDER, pt=0.8, radius=0.10)
            bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.74), Inches(y + 0.04), Inches(0.06), Inches(ch - 0.08))
            bar.fill.solid(); bar.fill.fore_color.rgb = acc; bar.line.fill.background()
            add_txt(sl, 8.88, y + 0.05, 3.88, ch - 0.08, f"{ts}  {label}\n{desc}", size=8.1, color=C_TEXT, bold=False, valign=MSO_ANCHOR.MIDDLE, space_after=1.0)
            y += ch + 0.10
        # Callout card
        ct, cb = vs["callout"]
        add_rect(sl, 8.74, 5.90, 4.10, 1.00, fill=C_CARD, border=acc, pt=1.2, radius=0.08)
        add_txt(sl, 8.88, 5.97, 3.82, 0.24, ct, size=8.6, color=acc_l, bold=True)
        add_txt(sl, 8.88, 6.20, 3.82, 0.65, cb, size=8.0, color=C_TEXT, space_after=1.0)

    # --- SLIDE 1: TITLE ---
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    for col, x, w in [(acc, 0.0, 6.67), (acc2, 6.67, 6.663)]:
        b = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0), Inches(w), Inches(0.07))
        b.fill.solid(); b.fill.fore_color.rgb = col; b.line.fill.background()
    add_rect(s1, 0.55, 0.72, 6.95, 0.36, fill=C_CARD2, border=acc, pt=1.2, radius=0.45)
    add_txt(s1, 0.70, 0.79, 6.65, 0.24, tr["badge"], size=8.1, color=acc_l, bold=True, align=PP_ALIGN.CENTER)
    add_txt(s1, 0.55, 1.30, 7.15, 0.85, tr["brand_title"], size=40, color=C_WHITE, bold=True, space_after=0)
    add_txt(s1, 0.55, 2.20, 7.15, 0.90, tr["hero_tagline"], size=16.0, color=acc_l, bold=True, space_after=2)
    add_txt(s1, 0.55, 3.16, 7.10, 0.95, tr["hero_desc"], size=10.5, color=C_MUTED, space_after=2)
    add_txt(s1, 0.55, 4.30, 7.10, 0.24, f"FOCUSED 8-SLIDE TRACK WALKTHROUGH  ·  FULL SILENT DEMO: {timings['master']['duration']}", size=8.4, color=acc_l, bold=True)
    wt = tr["walkthrough"]
    ww = (7.10 - 0.36) / 4
    for i, (tag, lbl, sub, _) in enumerate(wt):
        wx = 0.55 + i * (ww + 0.12)
        c = acc if i % 2 == 0 else acc2
        add_rect(s1, wx, 4.62, ww, 0.96, fill=C_CARD, border=c, pt=1.2, radius=0.10)
        add_txt(s1, wx + 0.08, 4.71, ww - 0.16, 0.22, tag, size=7.8, color=c, bold=True, align=PP_ALIGN.CENTER)
        add_txt(s1, wx + 0.08, 4.94, ww - 0.16, 0.26, lbl, size=10.0, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_txt(s1, wx + 0.08, 5.22, ww - 0.16, 0.24, sub, size=7.8, color=C_MUTED, align=PP_ALIGN.CENTER)
    add_rect(s1, 0.55, 5.82, 7.10, 0.50, fill=C_CARD2, border=C_BORDER, pt=1.0, radius=0.14)
    add_txt(s1, 0.68, 5.93, 6.84, 0.28, tr["live_strip"], size=8.2, color=C_TEXT, bold=True, align=PP_ALIGN.CENTER)
    # Right stacked previews
    t_path, t_name, t_ivory, t_cap = tr["hero_img_top"]
    b_path, b_name, b_ivory, b_cap = tr["hero_img_bot"]
    add_img(s1, idir / t_name, 7.95, 0.65, 4.88, 3.00, border=acc, bg=C_IVORY if t_ivory else C_CODE, pt=1.8,
            crop=(0.08, 0.02, 0.92, 0.98) if t_ivory else None)
    add_txt(s1, 7.95, 3.69, 4.88, 0.24, t_cap, size=8.0, color=acc_l, bold=True, align=PP_ALIGN.CENTER)
    add_img(s1, idir / b_name, 7.95, 4.02, 4.88, 2.66, border=acc2, bg=C_IVORY if b_ivory else C_CODE, pt=1.4)
    add_txt(s1, 7.95, 6.72, 4.88, 0.24, b_cap, size=8.0, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)
    fl = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.09), Inches(12.28), Inches(0.014))
    fl.fill.solid(); fl.fill.fore_color.rgb = C_BORDER; fl.line.fill.background()
    add_txt(s1, 0.55, 7.14, 10.6, 0.24, f"Featuring Aarav Sharma (San Francisco 47°F · Warm Autumn)  ·  Full silent video: videos/{timings['master']['filename']} ({timings['master']['duration']})", size=8.2, color=C_MUTED)
    add_txt(s1, 11.5, 7.14, 1.33, 0.24, f"1 / {T}", size=9.0, color=acc_l, bold=True, align=PP_ALIGN.RIGHT)
    s1.notes_slide.notes_text_frame.text = tr["slide_notes"][0]

    # --- SLIDE 2: DEMO 1 ---
    add_video_slide(tr["video_slides"][0])

    # --- SLIDE 3: CONCEPT & ARCHITECTURE ---
    s3 = prs.slides.add_slide(blank)
    chrome(s3, 3, tr["s3_eyebrow"], tr["s3_title"], tr["s3_sub"],
           f"{tr['short_label']}  ·  Plain-English Design & Architecture  ·  See Presenter Notes for speaking script",
           tr["slide_notes"][2])
    add_img(s3, idir / tr["s3_diagram"][1], 0.48, 1.24, 7.50, 4.46, border=acc, pt=1.3)
    add_txt(s3, 0.48, 5.74, 7.50, 0.24, f"▲  {tr['s3_diagram'][2]}", size=7.9, color=acc_l, bold=True, align=PP_ALIGN.CENTER)
    cy = 1.24
    for ctitle, chex, cbody in tr["s3_cards"]:
        cc = hex_to_rgb(chex)
        add_rect(s3, 8.18, cy, 4.67, 1.07, fill=C_CARD, border=cc, pt=1.1, radius=0.08)
        add_txt(s3, 8.32, cy + 0.07, 4.39, 0.22, ctitle, size=8.8, color=cc, bold=True)
        add_txt(s3, 8.32, cy + 0.30, 4.39, 0.72, cbody, size=7.7, color=C_TEXT, space_after=1.0)
        cy += 1.18
    kw = (12.37 - 0.36) / 4
    for i, (num_s, lbl_s, sub_s, code) in enumerate(tr["s3_kpis"]):
        kx = 0.48 + i * (kw + 0.12)
        kc = kpi_color(code)
        add_rect(s3, kx, 6.08, kw, 0.86, fill=C_CARD, border=kc, pt=1.3, radius=0.10)
        add_txt(s3, kx + 0.08, 6.13, kw - 0.16, 0.36, num_s, size=18.5, color=kc, bold=True, align=PP_ALIGN.CENTER, space_after=0)
        add_txt(s3, kx + 0.08, 6.49, kw - 0.16, 0.20, lbl_s, size=8.6, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0)
        add_txt(s3, kx + 0.08, 6.69, kw - 0.16, 0.18, sub_s, size=7.3, color=C_MUTED, align=PP_ALIGN.CENTER, space_after=0)

    # --- SLIDE 4: EXACT FEATURES & SQL ---
    s4 = prs.slides.add_slide(blank)
    chrome(s4, 4, tr["s4_eyebrow"], tr["s4_title"], tr["s4_sub"],
           f"{tr['short_label']}  ·  Verified live on AlloyDB Express PG 18.4 (aurarec-express-v2, us-west1)",
           tr["slide_notes"][3])
    hdr = ["AlloyDB Feature", "What It Does (Plain English)", "Everyday Analogy", "EXACT Place Used in AuraRec", "Live Proof"]
    rows = [hdr] + tr["s4_rows"]
    add_table(
        s4, rows, [2.25, 3.25, 2.35, 2.82, 1.70], 0.48, 1.20, 4.18,
        font_sz=7.2 if len(rows) > 7 else 7.5, hdr_sz=8.0, mono_cols=(0,),
        accent_map={0: acc_l, 2: C_AMBER_L, 4: C_BLUE_L},
    )
    add_rect(s4, 0.48, 5.52, 12.37, 1.44, fill=C_CODE, border=acc, pt=1.1, radius=0.05)
    add_txt(s4, 0.62, 5.59, 12.09, 1.30, tr["s4_sql"], size=7.0, color=RGBColor(219, 234, 254), font="Courier New", space_after=1.2)

    # --- SLIDE 5 & 6: DEMO 2 & DEMO 3 ---
    add_video_slide(tr["video_slides"][1])
    add_video_slide(tr["video_slides"][2])

    # --- SLIDE 7: BENCHMARKS + TRACK FRICTION LOG ---
    s7 = prs.slides.add_slide(blank)
    chrome(s7, 7, tr["s7_eyebrow"], tr["s7_title"], tr["s7_sub"],
           f"{tr['short_label']}  ·  Full repro SQL, C++ logs & GCP op IDs in FRICTION_LOG.md (18 total findings)",
           tr["slide_notes"][6])
    add_txt(s7, 0.48, 1.18, 5.75, 0.24, "VERIFIED LIVE MEASUREMENTS (CLOUD RUN us-west1)", size=8.6, color=acc_l, bold=True)
    brows = [["Operation / Model", "Measured", "Notes"]] + tr["s7_bench_rows"]
    add_table(s7, brows, [2.68, 1.20, 1.87], 0.48, 1.44, 3.30, font_sz=7.4, hdr_sz=8.0, mono_cols=(1,),
              accent_map={1: acc_l})
    add_rect(s7, 0.48, 4.86, 5.75, 2.08, fill=C_CODE, border=acc2, pt=1.0, radius=0.05)
    add_txt(s7, 0.60, 4.94, 5.51, 1.92, tr["s7_explain"], size=6.7, color=RGBColor(219, 234, 254), font="Courier New", space_after=1.1)

    add_txt(s7, 6.45, 1.18, 6.40, 0.24, "TRACK-SPECIFIC FRICTION LOG HIGHLIGHTS (CAT. 5 BONUS)", size=8.6, color=C_AMBER_L, bold=True)
    frows = [["ID", "Sev", "What We Hit (Verified Live)", "Workaround Applied"]] + tr["s7_friction"]
    def sev_col(v: str):
        if "CRIT" in v: return C_RED
        if "HIGH" in v: return C_AMBER_L
        return C_BLUE_L
    add_table(s7, frows, [0.58, 0.84, 2.78, 2.20], 6.45, 1.44, 4.85, font_sz=7.5, hdr_sz=8.0,
              mono_cols=(0,), center_cols=(0, 1), accent_map={0: C_WHITE, 1: sev_col, 3: C_GREEN_L})
    add_rect(s7, 6.45, 6.42, 6.40, 0.52, fill=C_CARD2, border=C_AMBER, pt=1.0, radius=0.10)
    add_txt(s7, 6.60, 6.51, 6.10, 0.34,
            "Full 18-item Friction Log (1 Critical · 6 High · 7 Medium · 4 Low) in repo root FRICTION_LOG.md — ready to submit for Category 5 alongside this track!",
            size=7.8, color=C_AMBER_L, bold=True, valign=MSO_ANCHOR.MIDDLE)

    # --- SLIDE 8: BUSINESS VALUE & CHECKLIST ---
    s8 = prs.slides.add_slide(blank)
    chrome(s8, 8, tr["s8_eyebrow"], tr["s8_title"], tr["s8_sub"],
           f"{tr['short_label']}  ·  Thank you!  ·  Launch live: .venv/bin/python scripts/local_proxy.py -> http://127.0.0.1:8080/for-you",
           tr["slide_notes"][7])
    add_rect(s8, 0.48, 1.24, 4.25, 5.10, fill=C_CARD, border=acc, pt=1.2, radius=0.06)
    add_txt(s8, 0.66, 1.38, 3.89, 0.28, "ENTERPRISE & CUSTOMER VALUE", size=9.6, color=acc_l, bold=True)
    uy = 1.76
    for ut, ub in tr["s8_use_cases"]:
        add_txt(s8, 0.66, uy, 3.89, 0.24, ut, size=9.0, color=C_WHITE, bold=True, space_after=0)
        add_txt(s8, 0.66, uy + 0.24, 3.89, 0.80, ub, size=8.0, color=C_MUTED, space_after=1.5)
        uy += 1.12
    # Center two screenshots
    add_img(s8, idir / tr["s8_preview_img"][1], 4.94, 1.24, 3.72, 2.30, border=acc2, pt=1.2)
    add_txt(s8, 4.94, 3.57, 3.72, 0.22, f"▲  {tr['s8_preview_img'][2]}", size=7.3, color=C_BLUE_L, bold=True, align=PP_ALIGN.CENTER)
    add_img(s8, idir / tr["s8_preview_img2"][1], 4.94, 3.85, 3.72, 2.25, border=C_BORDER, pt=1.1)
    add_txt(s8, 4.94, 6.13, 3.72, 0.22, f"▲  {tr['s8_preview_img2'][2]}", size=7.3, color=C_MUTED, bold=True, align=PP_ALIGN.CENTER)
    # Right checklist
    add_rect(s8, 8.87, 1.24, 3.98, 5.10, fill=C_CARD, border=acc2, pt=1.2, radius=0.06)
    add_txt(s8, 9.05, 1.38, 3.62, 0.28, "STANDALONE SUBMISSION KIT", size=9.6, color=C_BLUE_L, bold=True)
    chy = 1.78
    for item in tr["s8_checklist"]:
        add_rect(s8, 9.05, chy, 3.62, 0.78, fill=C_CARD2, border=C_BORDER, pt=0.8, radius=0.10)
        add_txt(s8, 9.18, chy + 0.06, 3.36, 0.66, f"✅  {item}", size=7.9, color=C_TEXT, valign=MSO_ANCHOR.MIDDLE, space_after=1.0)
        chy += 0.88
    # Bottom CTA bar
    add_rect(s8, 0.48, 6.48, 12.37, 0.46, fill=C_CARD2, border=acc, pt=1.2, radius=0.16)
    add_txt(
        s8, 0.65, 6.57, 12.03, 0.28,
        f"Thank You!  ·  Live Online Demo:  .venv/bin/python scripts/local_proxy.py  →  http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs",
        size=8.8, color=acc_l, bold=True, align=PP_ALIGN.CENTER, font="Courier New",
    )

    out = tdir / f"{tr['base_name']}.pptx"
    prs.save(str(out))
    mb = out.stat().st_size / (1024 * 1024)
    print(f"  [PPTX OK] {out.relative_to(ROOT)} ({mb:.2f} MB, {T} slides, {T}/{T} notes)")
    return round(mb, 2)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def build_track_html(tr: dict, timings: dict, tdir: Path) -> float:
    T = 8
    e = esc
    acc = tr["accent_hex"]
    acc_l = tr["accent_light"]
    acc2 = tr["accent2_hex"]
    acc2_l = tr["accent2_light"]
    master = timings["master"]

    def render_video_section(vs: dict) -> str:
        cm = timings["clips"][vs["clip_idx"]]
        vid_id = f"vid{vs['clip_idx'] + 1}"
        ivory_cls = " ivory" if vs["poster"][2] else ""
        cues_html = []
        for ts, sec, label, desc in vs["cues"]:
            cues_html.append(
                f'<div class="step-cue {vs["cue_cls"]}" onclick="seekVid(\'{vid_id}\',{sec})">'
                f'<b>{e(ts)}</b> <b>{e(label)}</b> — {e(desc)}</div>'
            )
        ct, cb = vs["callout"]
        return f"""
    <!-- SLIDE {vs['slide_num']}: {e(cm['filename'])} -->
    <section class="slide">
      <div class="eyebrow">{e(vs['eyebrow'])}</div>
      <h1 class="stitle">{e(vs['title'])}</h1>
      <div class="ssub">{e(vs['sub'])}</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.85fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit{ivory_cls}" style="border-color:var(--acc);border-width:2px;">
              <video id="{vid_id}" controls preload="metadata" poster="images/{e(vs['poster'][1])}">
                <source src="videos/{e(cm['filename'])}" type="video/mp4" />
              </video>
            </div>
            <div class="cap" style="color:var(--acc-l);">▶ Silent Clip: <code>videos/{e(cm['filename'])}</code> ({e(cm['duration'])} · {cm['size_mb']:.2f} MB · No AI Voice)</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:5px;justify-content:space-between;min-height:0;">
            <div style="font-size:clamp(7.4px,0.70vw,9.8px);font-weight:800;color:var(--acc-l);letter-spacing:0.05em;">VOICE-OVER STEP CUES (CLICK TO SEEK)</div>
            {''.join(cues_html)}
            <div class="card" style="border-color:var(--acc);background:rgba(255,255,255,0.035);">
              <b style="color:var(--acc-l);">{e(ct)}</b> {e(cb)}
            </div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>{e(tr['short_label'])} · Live route: {e(vs['footer_route'])} · Press <b>N</b> for speaking script</span><span>{vs['slide_num']} / {T}</span></div>
    </section>"""

    # Walkthrough cards on Slide 1
    wt_html = "".join(
        f'<div class="card" style="border-color:{acc if i%2==0 else acc2};text-align:center;cursor:pointer;" onclick="show({idx})">'
        f'<div style="color:{acc_l if i%2==0 else acc2_l};font-weight:800;font-size:0.80em;">{e(tag)}</div>'
        f'<b style="color:#fff;">{e(lbl)}</b>'
        f'<div style="color:var(--muted);font-size:0.80em;">{e(sub)}</div></div>'
        for i, (tag, lbl, sub, idx) in enumerate(tr["walkthrough"])
    )

    # Slide 3 cards & KPIs
    s3_cards_html = "".join(
        f'<div class="card" style="border-color:{chex};"><h4 style="color:{chex};">{e(ct)}</h4>{e(cb)}</div>'
        for ct, chex, cb in tr["s3_cards"]
    )
    s3_kpis_html = "".join(
        f'<div class="kpi {code}"><b>{e(nv)}</b><span>{e(lv)}</span><small>{e(sv)}</small></div>'
        for nv, lv, sv, code in tr["s3_kpis"]
    )

    # Slide 4 feature table rows
    def br(s: str) -> str:
        parts = s.split("\n")
        if len(parts) == 1:
            return e(parts[0])
        return f'<b>{e(parts[0])}</b><br><span style="color:var(--muted);font-size:0.88em;font-family:var(--sans);">{e(parts[1])}</span>'

    s4_rows_html = "".join(
        f'<tr>'
        f'<td style="font-family:var(--mono);color:var(--acc-l);white-space:nowrap;">{br(r[0])}</td>'
        f'<td>{e(r[1])}</td>'
        f'<td style="color:var(--amber-l);">{e(r[2])}</td>'
        f'<td>{e(r[3])}</td>'
        f'<td style="color:var(--blue-l);white-space:nowrap;">{"<br>".join(e(x) for x in r[4].split(chr(10)))}</td>'
        f'</tr>'
        for r in tr["s4_rows"]
    )

    # Slide 7 benchmarks + friction
    s7_b_html = "".join(
        f'<tr><td><b>{e(r[0])}</b></td>'
        f'<td style="font-family:var(--mono);color:var(--acc-l);font-weight:800;white-space:nowrap;">{e(r[1])}</td>'
        f'<td style="color:var(--muted);">{e(r[2])}</td></tr>'
        for r in tr["s7_bench_rows"]
    )
    def sev_badge(sv: str) -> str:
        cls = "crit" if "CRIT" in sv else ("high" if "HIGH" in sv else "med")
        return f'<span class="sev {cls}">{e(sv)}</span>'
    s7_f_html = "".join(
        f'<tr><td style="font-family:var(--mono);font-weight:800;color:#fff;">{e(r[0])}</td>'
        f'<td>{sev_badge(r[1])}</td>'
        f'<td>{e(r[2])}</td>'
        f'<td style="color:var(--green-l);">{e(r[3])}</td></tr>'
        for r in tr["s7_friction"]
    )

    # Slide 8
    s8_uc_html = "".join(
        f'<div class="card" style="background:var(--card2);padding:7px 10px;"><b style="color:#fff;font-size:1.01em;">{e(ut)}</b>'
        f'<div style="color:var(--muted);margin-top:2px;line-height:1.36;">{e(ub)}</div></div>'
        for ut, ub in tr["s8_use_cases"]
    )
    s8_ck_html = "".join(
        f'<div class="card" style="background:var(--card2);padding:6px 9px;">✅ {e(it)}</div>'
        for it in tr["s8_checklist"]
    )

    # Master video chapter jump buttons in modal
    m_chaps_html = "".join(
        f'<button class="tbtn" onclick="seekVid(\'vidMaster\',{ch["start_s"]})">{e(ch["start"])} · Part {i+1} ({e(ch["duration"])})</button>'
        for i, ch in enumerate(master["chapters"])
    )

    top_ivory = " ivory fy-zoom" if tr["hero_img_top"][2] else ""
    notes_js = json.dumps(tr["slide_notes"])

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{e(tr['brand_title'])} — {e(tr['short_label'])} Submission Deck</title>
<style>
  :root {{
    --bg:#0b0f17; --card:#121826; --card2:#182133; --border:#263249;
    --text:#eef2f8; --muted:#93a2bd; --ivory:#f8f6f2;
    --green:#10b981; --green-l:#6ee7b7; --blue:#38bdf8; --blue-l:#7dd3fc;
    --purple:#a78bfa; --purp-l:#ddd6fe; --amber:#f59e0b; --amber-l:#fcd34d; --red:#f43f5e;
    --acc:{acc}; --acc-l:{acc_l}; --acc2:{acc2}; --acc2-l:{acc2_l};
    --sans:-apple-system,BlinkMacSystemFont,"Inter","Segoe UI",Roboto,Arial,sans-serif;
    --mono:"SF Mono",Menlo,Consolas,monospace;
  }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    font-family:var(--sans); background:#05080f; color:var(--text);
    height:100vh; overflow:hidden; display:flex; flex-direction:column;
  }}
  .topbar {{
    height:40px; background:#0a0f1c; border-bottom:1px solid var(--border);
    display:flex; align-items:center; justify-content:space-between; padding:0 12px;
    font-size:11.5px; flex-shrink:0; gap:8px;
  }}
  .topbar .left {{ display:flex; align-items:center; gap:8px; font-weight:800; color:#fff; white-space:nowrap; }}
  .topbar .acts {{ display:flex; align-items:center; gap:3px; overflow:hidden; }}
  .topbar .controls {{ display:flex; align-items:center; gap:5px; white-space:nowrap; }}
  .tbtn {{
    background:var(--card2); border:1px solid var(--border); color:var(--text);
    padding:3px 8px; border-radius:6px; cursor:pointer; font-size:10.8px; font-weight:600;
  }}
  .tbtn:hover, .tbtn.on {{ border-color:var(--acc); color:var(--acc-l); background:rgba(255,255,255,0.06); }}
  .tbtn.master {{ border-color:var(--acc); color:var(--acc-l); }}
  .abtn {{
    background:transparent; border:1px solid transparent; color:var(--muted);
    padding:3px 7px; border-radius:5px; cursor:pointer; font-size:10.3px; font-weight:700;
  }}
  .abtn:hover {{ color:#fff; border-color:var(--border); }}
  .abtn.cur {{ color:var(--acc-l); border-color:var(--acc); background:rgba(255,255,255,0.06); }}

  .progress {{ height:3px; background:#111827; flex-shrink:0; }}
  .progress-bar {{ height:100%; background:linear-gradient(90deg,var(--acc),var(--acc2)); transition:width 0.22s ease; }}

  .stage {{ flex:1; display:grid; place-items:center; padding:8px; overflow:hidden; min-height:0; }}
  .slide {{
    display:none;
    width:min(97vw, calc((100vh - 60px) * 16 / 9));
    aspect-ratio:16 / 9;
    background:var(--bg); border:1px solid var(--border); border-radius:12px;
    box-shadow:0 20px 56px rgba(0,0,0,0.68);
    position:relative; overflow:hidden; padding:1.7% 3.0% 3.3%;
    flex-direction:column;
  }}
  body.notes-open .slide {{ width:min(96vw, calc((100vh - 182px) * 16 / 9)); }}
  .slide::before {{
    content:""; position:absolute; top:0; left:0; right:0; height:4px;
    background:linear-gradient(90deg,var(--acc),var(--acc2));
  }}
  .slide.active {{ display:flex; animation:fadeIn 0.16s ease; }}
  @keyframes fadeIn {{ from {{ opacity:0.35; }} to {{ opacity:1; }} }}

  .notes-drawer {{
    display:none; height:122px; background:#0c1322; border-top:2px solid var(--acc);
    padding:9px 18px; overflow-y:auto; flex-shrink:0; font-size:12.8px; line-height:1.48; color:#e2e8f0;
  }}
  body.notes-open .notes-drawer {{ display:block; }}
  .notes-drawer .nh {{ font-size:10.3px; font-weight:800; color:var(--acc-l); text-transform:uppercase; letter-spacing:0.08em; margin-bottom:3px; }}

  .eyebrow {{ font-size:clamp(7.6px,0.72vw,10.2px); font-weight:800; letter-spacing:0.08em; text-transform:uppercase; color:var(--acc-l); flex-shrink:0; }}
  h1.stitle {{ font-size:clamp(14.5px,1.82vw,26px); font-weight:800; margin-top:1px; color:#fff; letter-spacing:-0.02em; line-height:1.14; flex-shrink:0; }}
  .ssub {{ font-size:clamp(8.2px,0.82vw,11.6px); color:var(--muted); margin-top:2px; margin-bottom:7px; flex-shrink:0; }}
  .body {{ flex:1; display:flex; flex-direction:column; gap:7px; min-height:0; overflow:hidden; }}

  .img-fit {{
    flex:1; min-height:0; display:flex; align-items:center; justify-content:center;
    background:#080c14; border:1px solid var(--border); border-radius:9px; overflow:hidden;
  }}
  .img-fit.ivory {{ background:var(--ivory); }}
  .img-fit img, .img-fit video {{ width:100%; height:100%; object-fit:contain; display:block; }}
  .fy-zoom img {{ transform:scale(1.18); transform-origin:center 52%; }}

  .two {{ display:grid; grid-template-columns:1fr 1fr; gap:11px; flex:1; min-height:0; }}
  .three {{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; flex:1; min-height:0; }}
  .four {{ display:grid; grid-template-columns:repeat(4,1fr); gap:8px; flex-shrink:0; }}
  .col {{ display:flex; flex-direction:column; min-height:0; gap:4px; }}

  .card {{
    background:var(--card); border:1px solid var(--border); border-radius:9px; padding:7px 10px;
    font-size:clamp(7.3px,0.72vw,10.0px); line-height:1.34;
  }}
  .card h4 {{ font-size:clamp(8.0px,0.78vw,10.8px); margin-bottom:2px; font-weight:800; }}
  .kpi {{
    background:var(--card); border:1px solid var(--border); border-radius:9px; padding:5px 7px; text-align:center;
  }}
  .kpi.g {{ border-color:var(--green); }} .kpi.b {{ border-color:var(--blue); }}
  .kpi.p {{ border-color:var(--purple); }} .kpi.a {{ border-color:var(--amber); }}
  .kpi b {{ display:block; font-size:clamp(13px,1.45vw,21px); color:var(--green); line-height:1.1; }}
  .kpi.b b {{ color:var(--blue); }} .kpi.p b {{ color:var(--purple); }} .kpi.a b {{ color:var(--amber); }}
  .kpi span {{ display:block; font-size:clamp(7.5px,0.70vw,10px); color:#fff; font-weight:700; margin-top:1px; }}
  .kpi small {{ display:block; font-size:clamp(6.6px,0.60vw,8.5px); color:var(--muted); }}

  .code {{
    background:#080c14; border:1px solid var(--acc); border-radius:7px; padding:6px 9px;
    font-family:var(--mono); font-size:clamp(6.4px,0.60vw,8.5px); color:#dbeafe;
    white-space:pre-wrap; line-height:1.33; flex-shrink:0;
  }}
  .cap {{ font-size:clamp(6.8px,0.63vw,8.9px); color:var(--blue-l); text-align:center; font-weight:700; flex-shrink:0; }}
  code {{ font-family:var(--mono); font-size:0.93em; }}

  .step-cue {{
    background:var(--card2); border-left:3px solid var(--acc); border-radius:6px;
    padding:4.5px 8px; font-size:clamp(7.2px,0.68vw,9.5px); line-height:1.28;
    cursor:pointer; transition:background 0.15s;
  }}
  .step-cue:hover {{ background:rgba(255,255,255,0.09); }}
  .step-cue b {{ font-family:var(--mono); color:var(--acc-l); margin-right:3px; font-size:0.92em; }}
  .step-cue.b {{ border-left-color:var(--blue); }} .step-cue.b b {{ color:var(--blue-l); }}
  .step-cue.p {{ border-left-color:var(--purple); }} .step-cue.p b {{ color:var(--purp-l); }}
  .step-cue.a {{ border-left-color:var(--amber); }} .step-cue.a b {{ color:var(--amber-l); }}

  table.ft {{ width:100%; border-collapse:collapse; font-size:clamp(7.0px,0.68vw,9.6px); line-height:1.30; }}
  table.ft.tall {{ height:100%; font-size:clamp(7.4px,0.72vw,10.2px); line-height:1.35; }}
  table.ft.tall td {{ padding:7px 8px; }}
  table.ft.tall th {{ padding:7px 8px; }}
  table.ft th {{ text-align:left; padding:5px 6px; background:var(--card2); color:var(--blue-l); border-bottom:1px solid var(--border); font-weight:800; }}
  table.ft td {{ padding:5px 6px; border-bottom:1px solid var(--border); vertical-align:middle; }}
  table.ft tr:last-child td {{ border-bottom:none; }}
  table.ft tr:nth-child(even) td {{ background:rgba(255,255,255,0.018); }}
  .sev {{ display:inline-block; padding:1px 5px; border-radius:999px; font-weight:800; font-size:0.78em; border:1px solid; }}
  .sev.crit {{ color:var(--red); border-color:var(--red); background:rgba(244,63,94,0.14); }}
  .sev.high {{ color:var(--amber-l); border-color:var(--amber); background:rgba(245,158,11,0.14); }}
  .sev.med  {{ color:var(--blue-l); border-color:var(--blue); background:rgba(56,189,248,0.14); }}

  .sfoot {{
    position:absolute; bottom:0; left:3.0%; right:3.0%; height:22px;
    border-top:1px solid var(--border); display:flex; align-items:center; justify-content:space-between;
    font-size:clamp(6.8px,0.60vw,8.8px); color:var(--muted); background:var(--bg);
  }}
  .modal {{
    display:none; position:fixed; inset:0; background:rgba(4,7,14,0.88); z-index:99;
    align-items:center; justify-content:center; padding:18px;
  }}
  .modal.open {{ display:flex; }}
  .modal-box {{
    width:min(1040px,95vw); background:var(--card); border:2px solid var(--acc);
    border-radius:12px; padding:12px 14px; display:flex; flex-direction:column; gap:8px;
  }}
  .modal-box video {{ width:100%; max-height:70vh; border-radius:8px; background:#000; }}
  @media print {{
    body {{ height:auto; overflow:visible; background:#0b0f17; }}
    .topbar, .progress, .notes-drawer, .modal {{ display:none !important; }}
    .stage {{ display:block; padding:0; }}
    .slide {{ display:flex !important; width:100% !important; border:none; border-radius:0; page-break-after:always; box-shadow:none; }}
  }}
</style>
</head>
<body>
  <div class="topbar">
    <div class="left">
      <span style="display:inline-grid;place-items:center;width:21px;height:21px;border-radius:5px;background:linear-gradient(135deg,var(--acc),var(--acc2));color:#04131a;font-weight:900;">{tr['num']}</span>
      <span>{e(tr['brand_title'])} · {e(tr['short_label'])}</span>
    </div>
    <div class="acts">
      <button class="abtn" data-range="0,0" onclick="show(0)">Title</button>
      <button class="abtn" data-range="1,1" onclick="show(1)">Demo 1</button>
      <button class="abtn" data-range="2,2" onclick="show(2)">Concept</button>
      <button class="abtn" data-range="3,3" onclick="show(3)">Features &amp; SQL</button>
      <button class="abtn" data-range="4,4" onclick="show(4)">Demo 2</button>
      <button class="abtn" data-range="5,5" onclick="show(5)">Demo 3</button>
      <button class="abtn" data-range="6,6" onclick="show(6)">Bench &amp; Friction</button>
      <button class="abtn" data-range="7,7" onclick="show(7)">Summary</button>
    </div>
    <div class="controls">
      <button class="tbtn master" onclick="openMaster()" title="Play combined full silent master video">▶ Full {e(master['duration'])}</button>
      <button class="tbtn" onclick="go(-1)">←</button>
      <span id="counter" style="font-family:var(--mono);color:var(--acc-l);min-width:42px;text-align:center;">1 / {T}</span>
      <button class="tbtn" onclick="go(1)">→</button>
      <button class="tbtn" id="notesBtn" onclick="toggleNotes()">🗣 Notes (N)</button>
      <button class="tbtn" onclick="document.documentElement.requestFullscreen?.()">⛶</button>
      <button class="tbtn" onclick="window.print()">🖨 PDF</button>
    </div>
  </div>
  <div class="progress"><div class="progress-bar" id="pbar"></div></div>

  <div class="stage">
    <!-- SLIDE 1: TITLE -->
    <section class="slide active">
      <div class="two" style="grid-template-columns:1.35fr 1fr;gap:18px;align-items:center;">
        <div style="display:flex;flex-direction:column;gap:10px;">
          <div><span style="background:rgba(255,255,255,0.06);border:1px solid var(--acc);color:var(--acc-l);padding:3px 12px;border-radius:999px;font-size:clamp(7.0px,0.66vw,9.4px);font-weight:800;letter-spacing:0.05em;">{e(tr['badge'])}</span></div>
          <div style="font-size:clamp(28px,3.6vw,52px);font-weight:900;letter-spacing:-0.03em;line-height:1.02;background:linear-gradient(135deg,#fff 35%,var(--acc-l) 75%,var(--acc2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;">{e(tr['brand_title'])}</div>
          <div style="font-size:clamp(12px,1.34vw,19px);color:var(--acc-l);line-height:1.25;font-weight:700;">{e(tr['hero_tagline'])}</div>
          <div style="font-size:clamp(8.2px,0.80vw,11.4px);color:var(--muted);line-height:1.45;">{e(tr['hero_desc'])}</div>
          <div style="font-size:clamp(7.0px,0.66vw,9.2px);font-weight:800;color:var(--acc-l);letter-spacing:0.06em;margin-top:2px;">FOCUSED 8-SLIDE TRACK WALKTHROUGH · COMBINED SILENT DEMO: {e(master['duration'])}</div>
          <div class="four">{wt_html}</div>
          <div class="card" style="background:var(--card2);text-align:center;font-size:clamp(6.4px,0.61vw,8.6px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;"><b>{e(tr['live_strip'])}</b></div>
        </div>
        <div style="display:flex;flex-direction:column;gap:6px;height:95%;min-height:0;">
          <div class="col" style="flex:1.15;">
            <div class="img-fit{top_ivory}" style="border-color:var(--acc);border-width:2px;"><img src="images/{e(tr['hero_img_top'][1])}" alt="{e(tr['hero_img_top'][3])}" /></div>
            <div class="cap" style="color:var(--acc-l);">{e(tr['hero_img_top'][3])}</div>
          </div>
          <div class="col" style="flex:1;">
            <div class="img-fit" style="border-color:var(--acc2);"><img src="images/{e(tr['hero_img_bot'][1])}" alt="{e(tr['hero_img_bot'][3])}" /></div>
            <div class="cap" style="color:var(--acc2-l);">{e(tr['hero_img_bot'][3])}</div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>Featuring Aarav Sharma (San Francisco 47°F · Warm Autumn) · Press <b>N</b> for plain-English voice-over script · Click <b>▶ Full {e(master['duration'])}</b> for master video</span><span>1 / {T}</span></div>
    </section>

    {render_video_section(tr['video_slides'][0])}

    <!-- SLIDE 3: CONCEPT & ARCHITECTURE -->
    <section class="slide">
      <div class="eyebrow">{e(tr['s3_eyebrow'])}</div>
      <h1 class="stitle">{e(tr['s3_title'])}</h1>
      <div class="ssub">{e(tr['s3_sub'])}</div>
      <div class="body">
        <div class="two" style="grid-template-columns:1.58fr 1fr;gap:11px;">
          <div class="col">
            <div class="img-fit" style="border-color:var(--acc);"><img src="images/{e(tr['s3_diagram'][1])}" alt="Track Architecture Diagram" /></div>
            <div class="cap" style="color:var(--acc-l);">▲ {e(tr['s3_diagram'][2])}</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:6px;justify-content:space-between;min-height:0;">
            {s3_cards_html}
          </div>
        </div>
        <div class="four">{s3_kpis_html}</div>
      </div>
      <div class="sfoot"><span>{e(tr['short_label'])} · Plain-English Design &amp; Architecture · Press <b>N</b> for speaking script</span><span>3 / {T}</span></div>
    </section>

    <!-- SLIDE 4: EXACT FEATURES & SQL -->
    <section class="slide">
      <div class="eyebrow">{e(tr['s4_eyebrow'])}</div>
      <h1 class="stitle">{e(tr['s4_title'])}</h1>
      <div class="ssub">{e(tr['s4_sub'])}</div>
      <div class="body" style="gap:9px;">
        <div style="flex:1;min-height:0;overflow:hidden;border:1px solid var(--border);border-radius:8px;display:flex;flex-direction:column;">
          <table class="ft tall">
            <thead><tr><th>AlloyDB Feature</th><th>What It Does (Plain English)</th><th>Everyday Analogy</th><th>EXACT Place Used in AuraRec</th><th>Live Proof</th></tr></thead>
            <tbody>{s4_rows_html}</tbody>
          </table>
        </div>
        <div class="code" style="padding:8px 11px;font-size:clamp(6.7px,0.63vw,8.9px);line-height:1.40;">{e(tr['s4_sql'])}</div>
      </div>
      <div class="sfoot"><span>{e(tr['short_label'])} · Verified live on AlloyDB Express PG 18.4 (aurarec-express-v2, us-west1)</span><span>4 / {T}</span></div>
    </section>

    {render_video_section(tr['video_slides'][1])}

    {render_video_section(tr['video_slides'][2])}

    <!-- SLIDE 7: BENCHMARKS & FRICTION LOG -->
    <section class="slide">
      <div class="eyebrow">{e(tr['s7_eyebrow'])}</div>
      <h1 class="stitle">{e(tr['s7_title'])}</h1>
      <div class="ssub">{e(tr['s7_sub'])}</div>
      <div class="body">
        <div class="two" style="grid-template-columns:0.94fr 1.06fr;gap:12px;">
          <div class="col" style="gap:7px;">
            <div style="font-size:clamp(7.2px,0.68vw,9.4px);font-weight:800;color:var(--acc-l);letter-spacing:0.05em;flex-shrink:0;">VERIFIED LIVE MEASUREMENTS (CLOUD RUN us-west1)</div>
            <div style="border:1px solid var(--border);border-radius:8px;overflow:hidden;flex:1.15;min-height:0;">
              <table class="ft tall" style="font-size:clamp(7.0px,0.68vw,9.6px);">
                <thead><tr><th>Operation / Model</th><th>Measured</th><th>Notes</th></tr></thead>
                <tbody>{s7_b_html}</tbody>
              </table>
            </div>
            <div class="code" style="border-color:var(--acc2);font-size:clamp(6.4px,0.60vw,8.5px);line-height:1.42;padding:9px 11px;flex:0.85;display:flex;align-items:center;">{e(tr['s7_explain'])}</div>
          </div>
          <div class="col" style="gap:7px;">
            <div style="font-size:clamp(7.2px,0.68vw,9.4px);font-weight:800;color:var(--amber-l);letter-spacing:0.05em;flex-shrink:0;">TRACK-SPECIFIC FRICTION LOG HIGHLIGHTS (CAT. 5 BONUS)</div>
            <div style="border:1px solid var(--border);border-radius:8px;overflow:hidden;flex:1;min-height:0;">
              <table class="ft tall" style="font-size:clamp(7.2px,0.70vw,9.8px);">
                <thead><tr><th>ID</th><th>Sev</th><th>What We Hit (Verified Live)</th><th>Workaround Applied</th></tr></thead>
                <tbody>{s7_f_html}</tbody>
              </table>
            </div>
            <div class="card" style="border-color:var(--amber);background:rgba(245,158,11,0.08);color:var(--amber-l);font-weight:700;flex-shrink:0;padding:8px 11px;">
              📝 Full 18-item Friction Log (1 Critical · 6 High · 7 Medium · 4 Low) with exact repro SQL, C++ logs &amp; GCP op IDs in repo root <code>FRICTION_LOG.md</code> — attach for Category 5!
            </div>
          </div>
        </div>
      </div>
      <div class="sfoot"><span>{e(tr['short_label'])} · Full evidence in FRICTION_LOG.md · 5/5 pytest passed on rev 00006-jb4</span><span>7 / {T}</span></div>
    </section>

    <!-- SLIDE 8: BUSINESS VALUE & CHECKLIST -->
    <section class="slide">
      <div class="eyebrow">{e(tr['s8_eyebrow'])}</div>
      <h1 class="stitle">{e(tr['s8_title'])}</h1>
      <div class="ssub">{e(tr['s8_sub'])}</div>
      <div class="body">
        <div class="three" style="grid-template-columns:1.05fr 0.96fr 0.99fr;gap:11px;">
          <div class="card" style="border-color:var(--acc);padding:10px 12px;display:flex;flex-direction:column;gap:7px;">
            <h4 style="color:var(--acc-l);letter-spacing:0.04em;">🏢 ENTERPRISE &amp; CUSTOMER VALUE</h4>
            {s8_uc_html}
          </div>
          <div class="col" style="gap:6px;">
            <div class="col" style="flex:1;">
              <div class="img-fit" style="border-color:var(--acc2);"><img src="images/{e(tr['s8_preview_img'][1])}" alt="{e(tr['s8_preview_img'][2])}" /></div>
              <div class="cap">▲ {e(tr['s8_preview_img'][2])}</div>
            </div>
            <div class="col" style="flex:1;">
              <div class="img-fit"><img src="images/{e(tr['s8_preview_img2'][1])}" alt="{e(tr['s8_preview_img2'][2])}" /></div>
              <div class="cap" style="color:var(--muted);">▲ {e(tr['s8_preview_img2'][2])}</div>
            </div>
          </div>
          <div class="card" style="border-color:var(--acc2);padding:10px 12px;display:flex;flex-direction:column;gap:6px;">
            <h4 style="color:var(--acc2-l);letter-spacing:0.04em;">📦 STANDALONE SUBMISSION KIT</h4>
            {s8_ck_html}
            <button class="tbtn master" style="padding:6px;margin-top:auto;" onclick="openMaster()">▶ Play Full Combined Video ({e(master['duration'])} · {master['size_mb']:.2f} MB)</button>
          </div>
        </div>
        <div class="card" style="background:var(--card2);border-color:var(--acc);text-align:center;font-family:var(--mono);color:var(--acc-l);font-size:clamp(6.8px,0.66vw,9.2px);padding:5px;">
          Thank You! · Live Online Demo: .venv/bin/python scripts/local_proxy.py → http://127.0.0.1:8080/for-you | /lookbook | / | /docs
        </div>
      </div>
      <div class="sfoot"><span>{e(tr['short_label'])} · Standalone Google-Drive-ready folder: docs/category-submissions/{e(tr['slug'])}/</span><span>8 / {T}</span></div>
    </section>
  </div>

  <!-- COLLAPSIBLE PRESS-N SPEAKER NOTES TELEPROMPTER -->
  <div class="notes-drawer" id="notesDrawer">
    <div class="nh" id="notesTitle">🗣 Plain-English Voice-Over Notes — Slide 1 of {T}</div>
    <div id="notesBody"></div>
  </div>

  <!-- FULL COMBINED SILENT MASTER VIDEO MODAL -->
  <div class="modal" id="masterModal" onclick="if(event.target===this)closeMaster()">
    <div class="modal-box">
      <div style="display:flex;align-items:center;justify-content:space-between;">
        <b style="color:var(--acc-l);font-size:13px;">▶ Full Combined Silent Demo ({e(master['duration'])} · {master['size_mb']:.2f} MB) — <code>videos/{e(master['filename'])}</code></b>
        <button class="tbtn" onclick="closeMaster()">✕ Close (Esc)</button>
      </div>
      <video id="vidMaster" controls preload="metadata" poster="images/{e(tr['video_slides'][0]['poster'][1])}">
        <source src="videos/{e(master['filename'])}" type="video/mp4" />
      </video>
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
        <span style="font-size:11px;color:var(--muted);font-weight:700;">Jump to chapter:</span>
        {m_chaps_html}
      </div>
    </div>
  </div>

  <script>
    const NOTES = {notes_js};
    const slides = Array.from(document.querySelectorAll(".slide"));
    const abtns = Array.from(document.querySelectorAll(".abtn"));
    let idx = 0;
    function pauseAll() {{ document.querySelectorAll("video").forEach(v => {{ try {{ v.pause(); }} catch(e) {{}} }}); }}
    function show(n) {{
      pauseAll();
      slides[idx].classList.remove("active");
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add("active");
      document.getElementById("counter").textContent = `${{idx + 1}} / ${{slides.length}}`;
      document.getElementById("pbar").style.width = `${{((idx + 1) / slides.length) * 100}}%`;
      document.getElementById("notesTitle").textContent = `🗣 Plain-English Voice-Over Notes — Slide ${{idx + 1}} of ${{slides.length}}`;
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
    function openMaster() {{ pauseAll(); document.getElementById("masterModal").classList.add("open"); }}
    function closeMaster() {{ pauseAll(); document.getElementById("masterModal").classList.remove("open"); }}
    document.addEventListener("keydown", e => {{
      if (e.key === "Escape") {{ closeMaster(); return; }}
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
    out = tdir / f"{tr['base_name']}.html"
    out.write_text(doc, encoding="utf-8")
    kb = out.stat().st_size / 1024
    print(f"  [HTML OK] {out.relative_to(ROOT)} ({kb:.1f} KB, {T} slides, 3 clips + full master modal + Press-N)")
    return round(kb, 1)


def fmt_mmss(sec: float) -> str:
    m = int(sec) // 60
    s = int(round(sec)) % 60
    if s == 60:
        m += 1; s = 0
    return f"{m:02d}:{s:02d}"


def build_track_notes_and_readme(tr: dict, timings: dict, tdir: Path, pptx_mb: float) -> None:
    master = timings["master"]
    clips = timings["clips"]

    # --- SPEAKER_NOTES_VOICEOVER.md ---
    gloss_rows = "\n".join(f"| {term} | {pron} | {plain} |" for term, pron, plain in tr["glossary"])
    slide_titles = [
        f"Slide 1 — Title: {tr['brand_title']}",
        f"Slide 2 — {tr['video_slides'][0]['title']} *(Plays Clip 1 · {clips[0]['duration']})*",
        f"Slide 3 — {tr['s3_title']}",
        f"Slide 4 — {tr['s4_title']}",
        f"Slide 5 — {tr['video_slides'][1]['title']} *(Plays Clip 2 · {clips[1]['duration']})*",
        f"Slide 6 — {tr['video_slides'][2]['title']} *(Plays Clip 3 · {clips[2]['duration']})*",
        f"Slide 7 — {tr['s7_title']}",
        f"Slide 8 — {tr['s8_title']}",
    ]
    slides_md = "\n\n".join(
        f"### {st}\n> {note}" for st, note in zip(slide_titles, tr["slide_notes"])
    )

    clip_sections = []
    offset = 0.0
    for ci, cm in enumerate(clips):
        lines = tr["vo_lines"][ci]
        rows = []
        for si, st in enumerate(cm["steps"]):
            say = lines[si] if si < len(lines) else st["caption"]
            m_start = fmt_mmss(offset + st["start_s"])
            m_end = fmt_mmss(offset + st["end_s"])
            rows.append(
                f"| `{st['start']}–{st['end']}` | `{m_start}–{m_end}` | **{st['tag']}** ({st['route'] or 'Bumper'}) | {say} |"
            )
        clip_sections.append(
            f"### Clip {ci+1}: `{cm['filename']}` ({cm['duration']} · {cm['size_mb']:.2f} MB — Master `{fmt_mmss(offset)}–{fmt_mmss(offset+cm['duration_s'])}`)\n"
            f"*{cm['title']}*\n\n"
            f"| Clip Time | Master Time | Screen / Step | What to Say (Plain English) |\n"
            f"| :---: | :---: | :--- | :--- |\n"
            + "\n".join(rows)
        )
        offset += cm["duration_s"]

    live_md = "\n".join(f"{i+1}. {s}" for i, s in enumerate(tr["live_steps"]))
    qna_md = "\n\n".join(f"**Q{i+1}. {q}**  \n{a}" for i, (q, a) in enumerate(tr["qna"]))

    notes_doc = f"""# {tr['brand_title']} — Plain-English Speaker Notes & Voice-Over Script

> **Hackathon Track:** **{tr['short_label']}** *(+ Category 5: Best Friction Log)*  
> **Example Persona:** **Aarav Sharma** (Cloud Architect · San Francisco, CA `47°F` · Warm Autumn · `nut-free` · Austin `66°F` Summit & Chicago `27°F` Client trips)  
> **Full Silent Demo Master:** `videos/{master['filename']}` (**`{master['duration']}`** · `{master['size_mb']:.2f} MB` · `-91.0 dB` pure silence — right inside the official **3–5 minute** video window!)  
> **Tip:** Open `{tr['base_name']}.html` and press **`N`** at any time for the built-in live teleprompter.

---

## 1. Quick Plain-English Glossary & Pronunciation Guide

| Term | How to Say It | Plain-English Meaning |
| :--- | :--- | :--- |
{gloss_rows}

---

## 2. Pacing Guide

- **Fast 3–4 Min Recorded Video (Recommended for Drive Submission):** Drop `videos/{master['filename']}` (`{master['duration']}`) into QuickTime / iMovie / Loom and read **Section 4** word-for-word from top to bottom! Every scene has a visible bottom progress bar so you know exactly when the next screen appears.
- **5–6 Min Live Demo Slam Pitch:** Walk through Slides 1–8 in `{tr['base_name']}.html` (press **`N`** for notes) — spend ~30s on each concept/SQL slide and play the 3 short clips (or switch live via Section 5).

---

## 3. Slide-by-Slide Speaking Script (Slides 1–8)

*(Also embedded inside the Presenter Notes of every slide in `{tr['base_name']}.pptx` and the Press-`N` drawer in `{tr['base_name']}.html`.)*

{slides_md}

---

## 4. Exact Second-by-Second Voice-Over Script (Synced to Silent Videos!)

Use the **Clip Time** column when narrating clips individually, or the **Master Time** column when recording one continuous `{master['duration']}` take over `videos/{master['filename']}`:

{chr(10).join(clip_sections)}

---

## 5. Optional Live Online Demo Runbook (Zero 403s)

Start the authenticated local proxy in one terminal:
```bash
.venv/bin/python scripts/local_proxy.py
# Live URLs: http://127.0.0.1:8080/for-you  |  /lookbook  |  /  |  /docs
```

Then click through:
{live_md}

*(Note: Live Cloud Run `rev 00006-jb4` also includes all 4 profiles — click **Aarav Sharma** at the top if not already selected, or redeploy local `app/static/` for Aarav as the default.)*

---

## 6. Anticipated Judge Q&A

{qna_md}
"""
    (tdir / "SPEAKER_NOTES_VOICEOVER.md").write_text(notes_doc, encoding="utf-8")

    # --- Track README.md ---
    vrows = "\n".join(
        f"| [{cm['filename']}](videos/{cm['filename']}) | `{cm['duration']}` | `{cm['size_mb']:.2f} MB` | Slide {tr['video_slides'][i]['slide_num']} | {cm['title']} |"
        for i, cm in enumerate(clips)
    )
    readme_doc = f"""# {tr['brand_title']} — Standalone Submission Kit ({tr['short_label']})

> **{tr['hero_tagline']}**  
> All examples feature **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag it directly into your Google Drive subfolder for submission!

## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`{tr['base_name']}.html`]({tr['base_name']}.html)** | **8-slide interactive presentation** — embeds all 3 silent clips w/ clickable jump cues, topbar **▶ Full {master['duration']}** master modal & **Press-`N` teleprompter** (zero external links!) |
| **[`{tr['base_name']}.pptx`]({tr['base_name']}.pptx)** | **8-slide editable PowerPoint / Google Slides deck (`{pptx_mb:.2f} MB`)** — plain-English speaker notes inside all 8 slides |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Pronunciation glossary, slide scripts, **exact second-by-second voice-over tables**, live demo runbook & 6 judge Q&As |
| **[`videos/{master['filename']}`](videos/{master['filename']})** | **Combined `{master['duration']}` silent master (`{master['size_mb']:.2f} MB`, `-91.0 dB` AAC)** — right inside the official 3–5 min video rule, ready for your voice-over! |

## Silent Demo Videos (`1280×720 @ 24fps` · H.264 High · `-91.0 dB` Silence)

| Video | Length | Size | Slide | What It Shows |
| :--- | :---: | :---: | :---: | :--- |
{vrows}
| **[`{master['filename']}`](videos/{master['filename']})** | **`{master['duration']}`** | **`{master['size_mb']:.2f} MB`** | **Full Master** | **All 3 clips stitched for one continuous voice-over (`3–5 min` target!)** |

## Core AlloyDB Express SQL Highlight

```sql
{tr['s4_sql']}
```

## Google Drive Submission Checklist

- [ ] Record your voice-over on `videos/{master['filename']}` (`{master['duration']}`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §4 (iMovie / QuickTime / Loom).
- [ ] Upload this folder (with your voiced MP4 + `{tr['base_name']}.pptx`) into the **Hackathon Submissions Drive folder** under a subfolder like `RamGopisetty_AuraRec_{tr['slug']}`.
- [ ] Also attach the repo root [`FRICTION_LOG.md`](../../../FRICTION_LOG.md) (18 verified findings) to qualify for **Category 5: Best Friction Log**!
"""
    (tdir / "README.md").write_text(readme_doc, encoding="utf-8")
    print(f"  [DOCS OK] {(tdir / 'SPEAKER_NOTES_VOICEOVER.md').relative_to(ROOT)} + README.md")


def package_track4_standalone() -> tuple[float, float, dict]:
    """Bundle docs/presentation-kit/ into a 100% self-contained 04-best-combo/ folder."""
    print("\n=== 04-best-combo — Packaging Standalone 15-Slide Flagship Kit ===")
    tdir = SUB_ROOT / "04-best-combo"
    idir = tdir / "images"
    idir.mkdir(parents=True, exist_ok=True)

    # 1. Copy PPTX
    src_pptx = KIT / "AuraRec_Hackathon_Presentation.pptx"
    dst_pptx = tdir / "AuraRec_Cat4_Best_Combo.pptx"
    shutil.copy2(src_pptx, dst_pptx)
    pptx_mb = round(dst_pptx.stat().st_size / (1024 * 1024), 2)

    # 2. Copy HTML & localize EVERY relative image path into 04-best-combo/images/
    raw_html = (KIT / "AuraRec_Hackathon_Presentation.html").read_text(encoding="utf-8")
    copied_imgs = 0
    def repl_attr(m: re.Match) -> str:
        nonlocal copied_imgs
        attr, val = m.group(1), m.group(2)
        if val.startswith(("http://", "https://", "data:", "#", "videos/")):
            return m.group(0)
        src_file = (KIT / val).resolve()
        if src_file.exists() and src_file.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
            dst_file = idir / src_file.name
            if not dst_file.exists():
                shutil.copy2(src_file, dst_file)
                copied_imgs += 1
            return f'{attr}="images/{src_file.name}"'
        return m.group(0)

    local_html = re.sub(r'(src|poster)="([^"]+)"', repl_attr, raw_html)
    local_html = local_html.replace(
        "00_full_combined_silent_for_voiceover.mp4",
        "00_cat4_best_combo_full_silent.mp4",
    )
    local_html = local_html.replace(
        "AuraRec AI · Presentation Kit",
        "AuraRec AI · Cat 4: Best Combo",
    )
    dst_html = tdir / "AuraRec_Cat4_Best_Combo.html"
    dst_html.write_text(local_html, encoding="utf-8")
    html_kb = round(dst_html.stat().st_size / 1024, 1)

    # 3. Copy & update speaker notes
    raw_notes = (KIT / "SPEAKER_NOTES_AND_VOICEOVER_SCRIPT.md").read_text(encoding="utf-8")
    local_notes = (
        raw_notes
        .replace("00_full_combined_silent_for_voiceover.mp4", "00_cat4_best_combo_full_silent.mp4")
        .replace("AuraRec_Hackathon_Presentation.html", "AuraRec_Cat4_Best_Combo.html")
        .replace("AuraRec_Hackathon_Presentation.pptx", "AuraRec_Cat4_Best_Combo.pptx")
    )
    (tdir / "SPEAKER_NOTES_VOICEOVER.md").write_text(local_notes, encoding="utf-8")

    # 4. Write Track 4 README.md
    timings = json.loads((tdir / "videos" / "video_timings.json").read_text(encoding="utf-8"))
    master = timings["master"]
    vrows = "\n".join(
        f"| [{c['filename']}](videos/{c['filename']}) | `{c['duration']}` | `{c['size_mb']:.2f} MB` | {c['act']} | {c['title']} |"
        for c in timings["clips"]
    )
    readme_t4 = f"""# AuraRec AI — Standalone Submission Kit (Cat 4 · Best Combo — Flagship!)

> **All 3 Hackathon Pillars Combined in ONE Auto-Pausing AlloyDB Express Database** — AI Search (`ScaNN` + `gemini-embedding-2` + `BM25` + `PostGIS` + 3-Way RRF) + AI Functions (**7/7** `ai.*` + **25× Smart Batching** + `gemini-4-neon` + `3.71s` Try-On) + Direct Apache Iceberg Access (**50K+ GCS Parquet** + `400 MB` Columnar Engine + `583.7 ms` 3-way HTAP join).  
> Featuring **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`). This folder is **100% self-contained** — drag straight into Google Drive with zero broken links!

## Files in This Folder

| File | Details |
| :--- | :--- |
| **[`AuraRec_Cat4_Best_Combo.html`](AuraRec_Cat4_Best_Combo.html)** | **15-slide 5-Act interactive presentation** — embeds all 5 silent clips w/ clickable jump cues, top Act bar, **4 dedicated AlloyDB Feature-to-UI mapping slides** & **Press-`N` teleprompter** (zero external links!) |
| **[`AuraRec_Cat4_Best_Combo.pptx`](AuraRec_Cat4_Best_Combo.pptx)** | **15-slide editable PowerPoint / Google Slides deck (`{pptx_mb:.2f} MB`)** — plain-English speaker notes inside all 15/15 slides |
| **[`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md)** | Complete layman meeting notes: pronunciation glossary, 5-min & 10-min pacing plans, word-for-word Slides 1–15 script, **second-by-second voice-over tables for all 5 clips**, live runbook & 10 judge Q&As |
| **[`videos/{master['filename']}`](videos/{master['filename']})** | **Combined `{master['duration']}` silent master (`{master['size_mb']:.2f} MB`, `-91.0 dB` AAC)** — right inside the official 3–5 min video window! |

## Silent Demo Videos (`1280×720 @ 24fps` · H.264 High · `-91.0 dB` Silence)

| Video | Length | Size | Act | What It Shows |
| :--- | :---: | :---: | :--- | :--- |
{vrows}
| **[`{master['filename']}`](videos/{master['filename']})** | **`{master['duration']}`** | **`{master['size_mb']:.2f} MB`** | **Full Master** | **All 5 clips stitched back-to-back (`04:08` — inside 3–5 min rule!)** |

## Google Drive Submission Checklist

- [ ] Record your voice-over over `videos/{master['filename']}` (`{master['duration']}`) using [`SPEAKER_NOTES_VOICEOVER.md`](SPEAKER_NOTES_VOICEOVER.md) §5.
- [ ] Upload this folder (with your voiced MP4 + `AuraRec_Cat4_Best_Combo.pptx`) into the **Hackathon Submissions Drive folder** under `RamGopisetty_AuraRec_BestCombo`.
- [ ] Attach repo root [`FRICTION_LOG.md`](../../../FRICTION_LOG.md) (18 verified findings) for **Category 5: Best Friction Log**!
"""
    (tdir / "README.md").write_text(readme_t4, encoding="utf-8")
    print(f"  [OK] PPTX={pptx_mb:.2f} MB | HTML={html_kb:.1f} KB (localized {copied_imgs} imgs into images/) | Notes + README written")
    return pptx_mb, html_kb, timings


def write_master_index(summary: list[dict]) -> None:
    rows = []
    for s in summary:
        rows.append(
            f"| **{s['num']}** | **[{s['label']}]({s['slug']}/README.md)** | {s['strength']} | "
            f"[{s['slides']} slides]({s['slug']}/{s['pptx']}) (`{s['pptx_mb']:.2f} MB`) · [HTML]({s['slug']}/{s['html']}) | "
            f"**[`{s['master_dur']}`]({s['slug']}/videos/{s['master_file']})** (`{s['master_mb']:.2f} MB`) + {s['n_clips']} clips | "
            f"[Script]({s['slug']}/SPEAKER_NOTES_VOICEOVER.md) |"
        )
    master_md = f"""# AuraRec AI — Per-Category Hackathon Submission Kits

> **Deadline:** **Monday, Dec 14, 2026 at 11:59 PM PT**  
> **All 4 demo tracks split into 100% self-contained, Google-Drive-ready folders** — every deck, diagram, silent video (`-91.0 dB`, **3–4 min** right inside the official **3–5 min** video window), and plain-English voice-over script features **Aarav Sharma** (`San Francisco 47°F · Warm Autumn · nut-free`).

---

## Can You Submit to 2, 3, or All 4 Categories? (Feasibility & Rules Check)

- **Official Requirements Check** ([`alloydb-express-hackathon-requirements.md`](../../alloydb-express-hackathon-requirements.md)): The Participant Guide does **not** prohibit entering multiple tracks, and **Category 5 (Best Friction Log)** is explicitly open to all alongside any demo category.
- **Recommended Quick Check:** Before uploading multiple folders, drop a 1-line note in the **AlloyDB Express Hackathon Chat space** (organizers: `@shambhuhegde`, `@vinks`, `@darshanasivak`) confirming whether one codebase can be judged across multiple demo tracks (1–4) or if each project selects one primary demo track.
- **Technical Readiness:** AuraRec AI genuinely implements deep, production-verified capabilities in **all 4 tracks** — nothing is padded or bolted on.

---

## All 4 Standalone Submission Kits (+ Category 5 Bonus)

| # | Category Folder | Strength | Presentation Decks | Silent Demo Video (3–5 min rule) | Layman Voice-Over |
| :-: | :--- | :---: | :--- | :--- | :---: |
{chr(10).join(rows)}
| **5** | **[Best Friction Log](../../FRICTION_LOG.md)** | **10/10** | *(No demo required — markdown report)* | **18 verified findings** (`1 Critical · 6 High · 7 Medium · 4 Low`) w/ repro SQL, C++ logs & GCP op IDs | Attach to every track! |

---

## Recommended Submission Combinations

| If Organizers Allow... | Best Choice(s) to Submit | Why This Maximizes Your Odds |
| :--- | :--- | :--- |
| **1 Demo Track + Cat 5** | **`04-best-combo/`** + `FRICTION_LOG.md` | Showcases all 16 AlloyDB features, 3 live pages, and zero-ETL HTAP in one cohesive `04:08` flagship demo. |
| **2 Demo Tracks + Cat 5** | **`02-ai-functions/`** + **`04-best-combo/`** *(or `03-apache-iceberg/` + `04-best-combo/`)* | Cat 2 nails **all 7 `ai.*` functions** + the explicit **Smart Batching bonus (25× cost, flat O(1) curve)** + **Gemini 4 Neon**! |
| **3 Demo Tracks + Cat 5** | **`01-ai-search/`** + **`02-ai-functions/`** + **`03-apache-iceberg/`** *(or swap `01` → `04-best-combo/`)* | Every single track gets its own laser-focused `03:10–03:20` demo video & 8-slide deck — zero wasted seconds for track judges! |
| **All 4 Demo Tracks + Cat 5** | **All 4 folders** + `FRICTION_LOG.md` | Every folder is already separated, self-contained, and tailored to that exact rubric. |

---

## What Makes Each Track Unique (Zero Copy-Paste Fluff!)

1. **[`01-ai-search/`](01-ai-search/README.md) (`03:15` · 8 slides):** Spotlights `alloydb_scann` (768d MRL + inline filtering), unified text + raw photo `gemini-embedding-2`, native PG 18 `pg_textsearch` BM25 (`<@>`), 3-Way RRF `EXPLAIN`, PostGIS `ST_DWithin` exact km, `ai.rank()` rerank, and the **`268.7 ms`** live SQL Hybrid Search bench (`72.5% ScaNN + 20.861 BM25`).
2. **[`02-ai-functions/`](02-ai-functions/README.md) (`03:20` · 8 slides):** Spotlights **all 7** `ai.*` SQL functions (`extract`, `classify`, `if`, `rank`, `generate`, `analyze_sentiment`, `summarize`), the **Smart Batching `AIFunctionApply` bonus** (flat O(1) 6–50 rows ~`20.9s`, **`12.5×` cost @ 50 / `25×` @ 100**, Adaptive Batching `≤25` scalar), **Gemini 4 Neon (`$3/$15`, 25% < Argon)**, and **`3.71s`** Virtual Try-On (zero legacy 2.5!).
3. **[`03-apache-iceberg/`](03-apache-iceberg/README.md) (`03:10` · 8 slides):** Spotlights 2 live zero-ETL `USING iceberg` v2 Snappy Parquet tables on GCS (**50,000 + 1,560 rows**), **400 MB Columnar Engine** (`301.5 ms` agg), **`583.7 ms` live 3-way HTAP join** (Aarav's Espresso Overshirt #1 at `81.6% CTR`!), dynamic travel cohort switches (**SF `797` → Austin `890` → CHI `831` events** in `0.94–1.30s`), and our **CRITICAL F14** discovery.
4. **[`04-best-combo/`](04-best-combo/README.md) (`04:08` · 15 slides):** The complete 5-Act flagship story uniting all 3 pillars across `/for-you`, `/lookbook`, `/`, and 24 OpenAPI endpoints — including 4 dedicated AlloyDB Feature-to-UI mapping slides (Pins 1–9).

---

## Fast Workflow: Voice-Over & Upload to Google Drive

1. Pick the folder(s) you're submitting (e.g., `02-ai-functions/` and `04-best-combo/`).
2. Drop `videos/00_cat*_full_silent.mp4` into **QuickTime / iMovie / Loom** and record your voice-over reading **§4** of that folder's `SPEAKER_NOTES_VOICEOVER.md` (or present the `.html` deck with **Press `N`** teleprompter!).
3. Drag each chosen folder into the **Hackathon Submissions Drive folder** (each folder has its own local `images/` and `videos/` — zero broken links!), plus copy in repo root [`FRICTION_LOG.md`](../../FRICTION_LOG.md) for **Category 5**.
4. *(Optional)* Upload `AuraRec_Cat*.pptx` → **Open with Google Slides** for live Demo Slam presenting.

## Rebuild All 4 Kits
```bash
.venv/bin/python scripts/build_category_videos.py
.venv/bin/python scripts/build_category_decks_and_docs.py
```

*(Original master 15-slide kit remains untouched at [`docs/presentation-kit/`](../presentation-kit/README.md).)*
"""
    out = SUB_ROOT / "README.md"
    out.write_text(master_md, encoding="utf-8")
    print(f"\n[INDEX OK] {out.relative_to(ROOT)}")


def main() -> None:
    summary = []
    strengths = {1: "9.5/10", 2: "10/10 (Bonus!)", 3: "9/10"}
    for tr in TRACKS:
        slug = tr["slug"]
        print(f"\n=== {slug} — {tr['short_label']} ===")
        tdir = SUB_ROOT / slug
        timings_path = tdir / "videos" / "video_timings.json"
        if not timings_path.exists():
            raise FileNotFoundError(f"Run scripts/build_category_videos.py first (missing {timings_path})")
        timings = json.loads(timings_path.read_text(encoding="utf-8"))
        stage_track_images(tr, tdir)
        pptx_mb = build_track_pptx(tr, timings, tdir)
        build_track_html(tr, timings, tdir)
        build_track_notes_and_readme(tr, timings, tdir, pptx_mb)
        summary.append({
            "num": tr["num"],
            "slug": slug,
            "label": tr["short_label"],
            "strength": strengths[tr["num"]],
            "slides": 8,
            "pptx": f"{tr['base_name']}.pptx",
            "html": f"{tr['base_name']}.html",
            "pptx_mb": pptx_mb,
            "master_file": timings["master"]["filename"],
            "master_dur": timings["master"]["duration"],
            "master_mb": timings["master"]["size_mb"],
            "n_clips": len(timings["clips"]),
        })

    t4_mb, _, t4_timings = package_track4_standalone()
    summary.append({
        "num": 4,
        "slug": "04-best-combo",
        "label": "Cat 4 · Best Combo (Flagship)",
        "strength": "10/10",
        "slides": 15,
        "pptx": "AuraRec_Cat4_Best_Combo.pptx",
        "html": "AuraRec_Cat4_Best_Combo.html",
        "pptx_mb": t4_mb,
        "master_file": t4_timings["master"]["filename"],
        "master_dur": t4_timings["master"]["duration"],
        "master_mb": t4_timings["master"]["size_mb"],
        "n_clips": len(t4_timings["clips"]),
    })

    write_master_index(summary)
    print("\nALL 4 STANDALONE CATEGORY SUBMISSION KITS BUILT SUCCESSFULLY.")


if __name__ == "__main__":
    main()
