"""Update docs/category-submissions/ (READMEs, HTML decks w/ playable Narrated Presentation
modal + Presenter/GitHub credit, and PPTX decks w/ Presenter/GitHub + Pros/Cons/Future +
Thank You slides) after build_narrated_category_videos.py finishes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "docs" / "category-submissions"
WORK = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/"
    "d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/narrated_cat_videos"
)
CARDS = WORK / "cards_preview"

PRESENTER = "Ramesh Gopisetty (PSO – Strategic Cloud Engineer)"
GITHUB = "https://github.com/ramgopisetty/AuraRec.git"

TRACK_HTML_PPTX = {
    "01-ai-search":      ("AuraRec_Cat1_AI_Search",      "Cat 1 · AI Search",             "9.5/10", "#10b981", "#6ee7b7"),
    "02-ai-functions":   ("AuraRec_Cat2_AI_Functions",   "Cat 2 · AI Functions",          "10/10 (Bonus!)", "#a78bfa", "#ddd6fe"),
    "03-apache-iceberg": ("AuraRec_Cat3_Apache_Iceberg", "Cat 3 · Apache Iceberg",        "9/10",   "#38bdf8", "#7dd3fc"),
    "04-best-combo":     ("AuraRec_Cat4_Best_Combo",     "Cat 4 · Best Combo (Flagship)", "10/10",  "#10b981", "#6ee7b7"),
}


def update_html_deck(slug: str, meta: dict, base_name: str, acc: str, acc_l: str) -> None:
    hp = SUB / slug / f"{base_name}.html"
    txt = hp.read_text(encoding="utf-8")

    # Skip if already injected cleanly (idempotent re-run)
    if 'id="narratedModal"' in txt:
        txt = re.sub(r'\s*<!-- NARRATED_BTN_START -->.*?<!-- NARRATED_BTN_END -->', '', txt, flags=re.S)
        txt = re.sub(r'\s*<!-- NARRATED_MODAL_START -->.*?<!-- NARRATED_MODAL_END -->', '', txt, flags=re.S)
        txt = re.sub(r'\s*// NARRATED_JS_START.*?// NARRATED_JS_END', '', txt, flags=re.S)

    # Copy Title card as poster into track images/ so HTML stays 100% standalone!
    title_card = CARDS / f"{slug}_card_title.png"
    poster_rel = f"images/{slug}_narrated_poster.png"
    if title_card.exists():
        (SUB / slug / poster_rel).write_bytes(title_card.read_bytes())

    fname = meta["filename"]
    dur = meta["duration"]
    mb = meta["size_mb"]

    # Add prominent 🔊 Narrated button at start of .controls
    btn_html = (
        f'<!-- NARRATED_BTN_START -->'
        f'<button class="tbtn" style="background:linear-gradient(135deg,{acc},#0ea5e9);color:#04131a;border-color:{acc};font-weight:800;" '
        f'onclick="openNarrated()" title="Watch full voice-over presentation by {PRESENTER}">🔊 Narrated {dur}</button>'
        f'<!-- NARRATED_BTN_END -->'
    )
    txt = txt.replace('<div class="controls">\n', f'<div class="controls">\n      {btn_html}\n', 1)

    # Also rename Track 1-3 topbar "▶ Full" to "▶ Silent" so Narrated vs Silent is crystal clear
    txt = re.sub(r'▶ Full (\d{2}:\d{2})', r'▶ Silent \1', txt)

    # Add chapter jump buttons
    chaps = "".join(
        f'<button class="tbtn" onclick="seekNarrated({c["start_s"]})">{c["start"]} · {c["part"]}</button>'
        for c in meta["chapters"]
    )
    modal_html = f"""
  <!-- NARRATED_MODAL_START -->
  <div id="narratedModal" style="display:none;position:fixed;inset:0;background:rgba(4,7,14,0.90);z-index:120;align-items:center;justify-content:center;padding:18px;" onclick="if(event.target===this)closeNarrated()">
    <div style="width:min(1040px,95vw);background:#121826;border:2px solid {acc};border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:8px;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
        <b style="color:{acc_l};font-size:12.8px;">🔊 Narrated Feature Presentation ({dur} · {mb:.2f} MB) — Presented &amp; Voiced by {PRESENTER}</b>
        <button class="tbtn" onclick="closeNarrated()">✕ Close (Esc)</button>
      </div>
      <video id="vidNarrated" controls preload="metadata" poster="{poster_rel}" style="width:100%;max-height:68vh;border-radius:8px;background:#000;">
        <source src="{fname}" type="video/mp4" />
      </video>
      <div style="display:flex;gap:5px;flex-wrap:wrap;align-items:center;">
        <span style="font-size:10.5px;color:#93a2bd;font-weight:700;">Jump:</span>
        {chaps}
        <span style="margin-left:auto;font-family:monospace;font-size:10.5px;color:#7dd3fc;">{GITHUB}</span>
      </div>
    </div>
  </div>
  <!-- NARRATED_MODAL_END -->
"""
    txt = txt.replace("  <script>\n", f"{modal_html}\n  <script>\n", 1)

    js_snip = """
    // NARRATED_JS_START
    function openNarrated() {
      document.querySelectorAll("video").forEach(v => { try { v.pause(); } catch(e) {} });
      const m = document.getElementById("narratedModal");
      if (m) m.style.display = "flex";
    }
    function closeNarrated() {
      document.querySelectorAll("video").forEach(v => { try { v.pause(); } catch(e) {} });
      const m = document.getElementById("narratedModal");
      if (m) m.style.display = "none";
    }
    function seekNarrated(sec) {
      const v = document.getElementById("vidNarrated");
      if (!v) return;
      v.currentTime = sec;
      v.play().catch(() => {});
    }
    document.addEventListener("keydown", e => { if (e.key === "Escape") closeNarrated(); });
    // NARRATED_JS_END
"""
    txt = txt.replace("    show(0);\n", f"{js_snip}\n    show(0);\n", 1)

    # Embed Presenter + GitHub cleanly on Slide 1 & last slide footer
    if "Ramesh Gopisetty" not in txt.split("<!-- NARRATED_MODAL_START -->")[0]:
        txt = txt.replace(
            "Featuring Aarav Sharma (San Francisco 47°F · Warm Autumn)",
            f"Presented by {PRESENTER} · {GITHUB}",
        )
        txt = txt.replace(
            "Tip: Press <b>N</b> anytime to open your plain-English voice-over script · All 5 demo videos are silent for your narration!",
            f"Presented by <b>{PRESENTER}</b> · <code>{GITHUB}</code> · Click <b>🔊 Narrated</b> or press <b>N</b> for notes",
        )
        # Update last slide footer with GitHub
        txt = txt.replace(
            f"Standalone Google-Drive-ready folder: docs/category-submissions/{slug}/",
            f"Presented by {PRESENTER} · GitHub: {GITHUB}",
        )

    hp.write_text(txt, encoding="utf-8")
    print(f"  [HTML OK] {hp.relative_to(ROOT)} (+ 🔊 Narrated {dur} modal & presenter/GitHub)")


def update_pptx_deck(slug: str, meta: dict, base_name: str) -> tuple[int, float]:
    """Ensure PPTX includes Presenter + GitHub credit, plus dedicated Pros/Cons/Future & Thank You slides."""
    pp = SUB / slug / f"{base_name}.pptx"
    prs = Presentation(str(pp))
    blank = prs.slide_layouts[6]

    # Check if already appended (idempotent)
    already = any(
        s.has_notes_slide and "GITHUB_REF_SLIDE_TAG" in s.notes_slide.notes_text_frame.text
        for s in prs.slides
    )
    if not already:
        # Add subtle presenter line on Slide 1 bottom-left above footer (or replace footer text cleanly)
        s1 = prs.slides[0]
        tb = s1.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(7.2), Inches(0.32))
        tf = tb.text_frame; tf.margin_left = tf.margin_top = Pt(0)
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = f"Presented by {PRESENTER}  ·  {GITHUB}"
        r.font.name = "Arial"; r.font.size = Pt(9.2); r.font.bold = True
        r.font.color.rgb = RGBColor(125, 211, 252)

        # Append full-bleed Pros / Cons / Future Scope slide + Thank You & GitHub slide
        pc_img = CARDS / f"{slug}_card_pros_cons.png"
        ty_img = CARDS / f"{slug}_card_thankyou.png"
        by_id = {c["id"]: c["narration"] for c in meta["chapters"]}
        if pc_img.exists():
            sl_pc = prs.slides.add_slide(blank)
            sl_pc.shapes.add_picture(str(pc_img), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
            sl_pc.notes_slide.notes_text_frame.text = by_id.get("06_pros_cons_future", "")
        if ty_img.exists():
            sl_ty = prs.slides.add_slide(blank)
            sl_ty.shapes.add_picture(str(ty_img), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
            sl_ty.notes_slide.notes_text_frame.text = (
                by_id.get("07_thank_you", "")
                + f"\n\n[GITHUB_REF_SLIDE_TAG] Reference: {GITHUB} | Presenter: {PRESENTER}"
            )
        prs.save(str(pp))

    mb = round(pp.stat().st_size / (1024 * 1024), 2)
    ns = len(prs.slides)
    print(f"  [PPTX OK] {pp.relative_to(ROOT)} ({ns} slides, {mb:.2f} MB — incl. Thank You + GitHub)")
    return ns, mb


def update_track_readme(slug: str, meta: dict, base_name: str, ns: int, pptx_mb: float) -> None:
    rp = SUB / slug / "README.md"
    txt = rp.read_text(encoding="utf-8")
    # Remove any previous narrated callout block for idempotency
    txt = re.sub(r'<!-- NARRATED_BLOCK_START -->.*?<!-- NARRATED_BLOCK_END -->\n*', '', txt, flags=re.S)

    chap_rows = "\n".join(
        f"| `{c['start']}–{c['end']}` | **{c['part']}** |"
        for c in meta["chapters"]
    )
    extra_real = (
        "\n> **🎙️ Pure Verbatim Live-Demo Cut:** **[`AuraRec_Cat1_AI_Search_Ramesh_LiveDemo_Cut.mp4`](AuraRec_Cat1_AI_Search_Ramesh_LiveDemo_Cut.mp4)** "
        "(`01:39` · `2.77 MB` · 100% original cleaned microphone audio + cleanly cropped live `/for-you` demo from `AI Search.mp4`)  "
        if slug == "01-ai-search"
        else ""
    )
    block = f"""<!-- NARRATED_BLOCK_START -->
## 🔊 Recorded Feature Presentation Video With Ramesh's Voice (~4 min · Ready to Submit!)

> **🎬 Watch / Submit:** **[`{meta['filename']}`]({meta['filename']})** (`{meta['duration']}` · `{meta['size_mb']:.2f} MB` · `1280×720 @ 24fps` · H.264 High + 128 kbps AAC `-16 LUFS` · `{meta['voice_engine']}`)  {extra_real}
> **👤 Presented By:** **{PRESENTER}**  
> **🔗 GitHub Repository:** {GITHUB} · **📝 Friction Log:** [`FRICTION_LOG.md`](FRICTION_LOG.md)  
> **📄 Full Spoken Transcript:** [`NARRATED_TRANSCRIPT.md`](NARRATED_TRANSCRIPT.md)  
> **📊 Editable Deck:** [`{base_name}.pptx`]({base_name}.pptx) (`{ns} slides`, `{pptx_mb:.2f} MB` — includes Thank-You & GitHub slide)

| Timestamp | 4-Part Plain-English Presentation Flow |
| :---: | :--- |
{chap_rows}

---

<!-- NARRATED_BLOCK_END -->"""
    # Insert right before "## Files in This Folder"
    if "## Files in This Folder" in txt:
        txt = txt.replace("## Files in This Folder", block + "## Files in This Folder", 1)
    else:
        txt = block + txt
    # Update PPTX size/count mentions if present
    txt = re.sub(r'\*\*\d+-slide editable PowerPoint / Google Slides deck \(`[0-9.]+ MB`\)\*\*',
                 f'**{ns}-slide editable PowerPoint / Google Slides deck (`{pptx_mb:.2f} MB`)**', txt)
    rp.write_text(txt, encoding="utf-8")
    print(f"  [README OK] {rp.relative_to(ROOT)}")


def update_master_readme(summary_rows: list[dict]) -> None:
    mp = SUB / "README.md"
    fl_tags = {
        "01-ai-search": "`F4·F8·F7·F18`",
        "02-ai-functions": "`F16·F5·F6·F3·F17`",
        "03-apache-iceberg": "**`F14 CRIT`** `· F12·F13·F15`",
        "04-best-combo": "`All F1–F18`",
    }
    label_extras = {
        "02-ai-functions": " *(Bonus!)*",
        "04-best-combo": " *(Flagship)*",
    }
    table_lines = []
    for r in summary_rows:
        slug = r["slug"]
        base_lbl = r["label"].replace(" (Flagship)", "")
        extra_clip = (
            " · [🎙️ Verbatim `01:39`](01-ai-search/AuraRec_Cat1_AI_Search_Ramesh_LiveDemo_Cut.mp4)"
            if slug == "01-ai-search" else ""
        )
        table_lines.append(
            f"| **{r['num']}** | **[{base_lbl}]({slug}/README.md)**{label_extras.get(slug, '')} | "
            f"**[🔊 `{r['nar_dur']}`]({slug}/{r['nar_file']})** (`{r['nar_mb']:.2f} MB`) · [Transcript]({slug}/NARRATED_TRANSCRIPT.md){extra_clip} | "
            f"[{r['ns']}s PPTX]({slug}/{r['base']}.pptx) (`{r['pptx_mb']:.2f} MB`) · [HTML]({slug}/{r['base']}.html) | "
            f"**[FRICTION_LOG.md]({slug}/FRICTION_LOG.md)** ({fl_tags[slug]}) | "
            f"[`{r['sil_dur']}`]({slug}/videos/{r['sil_file']}) |"
        )
    doc = f"""# AuraRec AI — Per-Category Hackathon Submission Kits

> **Presented & Voiced By:** **{PRESENTER}**  
> **GitHub Reference:** {GITHUB} · **Friction Log (18 Findings):** [`FRICTION_LOG.md`](../../FRICTION_LOG.md) ([GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md))  
> **Deadline:** **Monday, Dec 14, 2026 at 11:59 PM PT**  
> **Every folder is 100% self-contained & Drive-ready** — featuring **~4-minute feature-rich, plain-English narrated presentation videos** voiced in **Ramesh Gopisetty's voice** (from `AI Search.mp4`, with real cropped live `/for-you` trip-switch & Try-On footage embedded in Cat 1 & Cat 4!), plus editable PPTX, interactive HTML (`🔊 Narrated` modal + Press-`N` teleprompter), bundled `FRICTION_LOG.md`, transcripts, and optional silent clips.

---

## All 4 Standalone Submission Kits (+ Category 5 Bonus)

| # | Category Folder | 🔊 Narrated Video (~4 min · Ramesh's Voice) | Decks (PPTX + HTML) | 📝 Friction Log (Bundled) | Silent |
| :-: | :--- | :--- | :--- | :--- | :---: |
{chr(10).join(table_lines)}
| **5** | **[Best Friction Log](../../FRICTION_LOG.md)** *(Open to all)* | *(No video required — markdown report)* | **18 verified findings** (`1 Crit · 6 High · 7 Med · 4 Low`) | **[Master Doc](../../FRICTION_LOG.md)** · [GitHub](https://github.com/ramgopisetty/AuraRec/blob/main/FRICTION_LOG.md) | — |

---

## 4-Part Structure Inside Every Narrated Video (~4 min)

1. **Part 1 · Intro & Live Demo:** Title, **Ramesh Gopisetty (Google Cloud PSO – Strategic Cloud Engineer)**, and straight into the real **Aarav Sharma** app (live cropped SF `47°F` → Austin `66°F` trip switch → `✨ On Me` Try-On → `Save` in Cat 1 & Cat 4!).
2. **Part 2 · Simple Concept & Serverless Architecture:** Plain-English analogy + 4 serverless blocks in `us-west1` (Cloud Run → AlloyDB Express PG 18.4 [`6s` setup, `1.2 ms` mTLS, `$0` idle] → GCS Apache Iceberg → Vertex AI Gemini).
3. **Part 3 · AlloyDB Features Deep Dive & Live SQL Proof:** Feature-by-feature plain-English breakdown + full live walkthrough across Shopper UI, Admin Lookbook, Dev SQL Studio, smooth scrolls & `EXPLAIN` (`268.7 ms` Hybrid Bench, all `7 ai.*` + `25×` Smart Batching, `583.7 ms` 50K Iceberg HTAP join).
4. **Part 4 · Thank You & GitHub Reference:** Displays the Thank You & **`{GITHUB}`** card cleanly with a brief *"Thank you."* sign-off.

> **Voice Transparency Note:** `01-ai-search/AuraRec_Cat1_AI_Search_Ramesh_LiveDemo_Cut.mp4` (`01:39`) is 100% verbatim cleaned microphone audio from Ramesh's `AI Search.mp4`. The 4 full category videos use Ramesh's verbatim opening (Cat 1) plus local Apple Silicon voice-matched narration (`Qwen3-TTS-12Hz-1.7B-Base` ICL) generated from his own reference clip — nothing sent to any external voice service.

---

## Recommended Submission Combinations

> **Quick rule check ([`alloydb-express-hackathon-requirements.md`](../../alloydb-express-hackathon-requirements.md)):** The Participant Guide does not forbid multiple tracks, and Category 5 (Best Friction Log) is explicitly open to all. Post a quick note in the **Hackathon Chat space** (`@shambhuhegde`, `@vinks`, `@darshanasivak`) to confirm multi-track award eligibility.

| If Organizers Allow... | Recommended Folder(s) | Why |
| :--- | :--- | :--- |
| **1 Demo Track + Cat 5** | **`04-best-combo/`** + `FRICTION_LOG.md` | All 3 pillars in one crisp flagship demo. |
| **2 Demo Tracks + Cat 5** | **`02-ai-functions/`** + **`04-best-combo/`** | Cat 2 nails all 7 `ai.*` functions + **Smart Batching 25× bonus** + Gemini 4 Neon. |
| **3 Demo Tracks + Cat 5** | **`01-ai-search/`** + **`02-ai-functions/`** + **`03-apache-iceberg/`** | Each track judge gets a laser-focused ~4 min feature-rich narrated demo. |
| **All 4 Demo Tracks + Cat 5** | **All 4 folders** + `FRICTION_LOG.md` | Every folder is completely self-contained and Drive-ready. |

---

## 1-Step Google Drive Upload

1. Drag your chosen folder(s) (`01-ai-search/`, `02-ai-functions/`, `03-apache-iceberg/`, `04-best-combo/`) into the **Hackathon Submissions Drive folder**.
2. Each folder's **`AuraRec_Cat*_Narrated_Presentation.mp4`** is right at the top level — ready to play immediately!
3. Every folder **already includes a standalone copy of `FRICTION_LOG.md`** (18 verified findings) for **Category 5: Best Friction Log**.

## Rebuild Commands
```bash
# Cut-short narrated videos in Ramesh's voice (local Apple Silicon MLX Qwen3-TTS)
<voice_venv>/bin/python scripts/synthesize_ramesh_voice.py
.venv/bin/python scripts/build_narrated_category_videos.py --specs _narrated_specs_ramesh --manifest <synth_audio>/audio_manifest.json
.venv/bin/python scripts/update_category_kits_with_narrated.py
```
"""
    mp.write_text(doc, encoding="utf-8")
    print(f"\n[MASTER README OK] {mp.relative_to(ROOT)}")


def main() -> None:
    rendered = json.loads((WORK / "rendered_summary.json").read_text(encoding="utf-8"))
    summary_rows = []
    for idx, meta in enumerate(rendered, 1):
        slug = meta["track"]
        base_name, label, strength, acc, acc_l = TRACK_HTML_PPTX[slug]
        print(f"\n=== Updating {slug} ===")
        update_html_deck(slug, meta, base_name, acc, acc_l)
        ns, pptx_mb = update_pptx_deck(slug, meta, base_name)
        update_track_readme(slug, meta, base_name, ns, pptx_mb)
        sil = json.loads((SUB / slug / "videos" / "video_timings.json").read_text(encoding="utf-8"))["master"]
        summary_rows.append({
            "num": idx, "slug": slug, "label": label, "strength": strength, "base": base_name,
            "nar_file": meta["filename"], "nar_dur": meta["duration"], "nar_mb": meta["size_mb"],
            "ns": ns, "pptx_mb": pptx_mb,
            "sil_file": sil["filename"], "sil_dur": sil["duration"],
        })
    update_master_readme(summary_rows)
    print("\nALL CATEGORY KITS UPDATED WITH NARRATED PRESENTATIONS.")


if __name__ == "__main__":
    main()
