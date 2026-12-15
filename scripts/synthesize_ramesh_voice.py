"""Synthesize cut-short, plain-English narration for all 4 category presentations
using Ramesh Gopisetty's own voice sample (local Apple Silicon MLX Qwen3-TTS ICL).

For Category 1 Scene 1 (`01_intro`), uses Ramesh's verbatim cleaned opening from
`AI Search.mp4`. All remaining scenes are generated via Qwen3-TTS-12Hz-1.7B-Base-8bit
ICL (`temperature=0.70, top_k=50, top_p=0.95, repetition_penalty=1.05`) using his
clean un-spliced 8-second natural reference clip, with sentence-level chunking,
automatic duration/EOS validation + retry, and broadcast `-16 LUFS` normalization.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

import mlx.core as mx
import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model

ROOT = Path("/Users/ramgopisetty/Documents/2027/AlloyDB-Hackathon")
sys.path.insert(0, str(ROOT / "scripts"))
from _narrated_specs_ramesh import NARRATED_TRACKS  # noqa: E402

RVOICE = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/"
    "d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/ramesh_voice"
)
OUT_DIR = RVOICE / "synth_audio"
MANIFEST_PATH = OUT_DIR / "audio_manifest.json"
REF_8S = RVOICE / "ramesh_ref_8s_natural.wav"
REF_8S_TEXT = (
    "I'm from Google Cloud PSO, Strategic Cloud Engineer. "
    "Today I'm going to present you on AuraRec AI Search."
)
REAL_INTRO_WAV = RVOICE / "ramesh_ref_clean.wav"
FFMPEG = str(
    ROOT / ".venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0"
)
MODEL_ID = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
SR = 24000


def to_spoken_text(text: str) -> str:
    """Light phonetic cleanups for crystal-clear TTS pronunciation (transcript keeps original)."""
    s = text.replace("—", ", ").replace("–", ", ").replace("'", "'")
    subs = [
        (r"\bcatalog_items\b", "catalog items"),
        (r"\buser_feedback\b", "user feedback"),
        (r"\biceberg_user_interactions\b", "iceberg user interactions"),
        (r"\biceberg_regional_trends\b", "iceberg regional trends"),
        (r"\balloydb_scann\b", "AlloyDB Scan"),
        (r"\bpg_textsearch\b", "P G text search"),
        (r"\bgoogle_ml_integration\b", "google M L integration"),
        (r"\benable_ai_function_acceleration\b", "enable AI function acceleration"),
        (r"\benable_iceberg_reads\b", "enable iceberg reads"),
        (r"\benable_iceberg_predicate_pushdown\b", "enable iceberg predicate pushdown"),
        (r"\bai\.text_embedding\b", "AI dot text embedding"),
        (r"\bai\.image_embedding\b", "AI dot image embedding"),
        (r"\bai\.analyze_sentiment\b", "AI dot analyze sentiment"),
        (r"\bai\.extract\b", "AI dot extract"),
        (r"\bai\.classify\b", "AI dot classify"),
        (r"\bai\.generate\b", "AI dot generate"),
        (r"\bai\.summarize\b", "AI dot summarize"),
        (r"\bai\.rank\b", "AI dot rank"),
        (r"\bai\.if\b", "AI dot if"),
        (r"\bST_DWithin\b", "S T D within"),
        (r"\bST_Distance\b", "S T distance"),
        (r"\bCOUNT FILTER\b", "count filter"),
        (r"\bNOT NULL\b", "not null"),
        (r"\bWHERE ANY\b", "where any"),
        (r"\bSUM\b", "sum"),
        (r"\bACID\b", "acid"),
        (r"\bmTLS\b", "M T L S"),
        (r"\bGIN\b", "gin"),
        (r"\bIAM\b", "I A M"),
        (r"\bURI\b", "U R I"),
        (r"\bL2-normalize\b", "L 2 normalize"),
        (r"\bFastAPI\b", "Fast A P I"),
        (r"\bEXPLAIN\b", "explain"),
        (r"\bOFF\b", "off"),
        (r"\bON\b", "on"),
        (r"\bScaNN\b", "Scan"),
        (r"\bPostGIS\b", "Post G I S"),
        (r"\bBM25\b", "B M 25"),
        (r"\bRRF\b", "R R F"),
        (r"\bHTAP\b", "H tap"),
        (r"\bGCS\b", "G C S"),
        (r"\bETL\b", "E T L"),
        (r"\bSQL\b", "S Q L"),
        (r"\bUS west one\b", "U S west one"),
        (r"\bPG 18\.4\b", "Postgres 18.4"),
        (r"\b1-vCPU\b", "one v C P U"),
        (r"\bHA AlloyDB\b", "high availability AlloyDB"),
        (r"\bF14\b", "F 14"),
        (r"\bv2\b", "version 2"),
        (r"\bCREATE TABLE USING iceberg\b", "create table using Iceberg"),
        (r"\bSELECT\b", "select"),
        (r"\bLIMIT\b", "limit"),
        (r"\bJSON\b", "JSON"),
        (r"\bCTR\b", "click through rate"),
        (r"\b1\.2-millisecond\b", "1.2 millisecond"),
        (r"\b797-millisecond\b", "797 millisecond"),
        (r"\b255-millisecond\b", "255 millisecond"),
        (r"\b20-millisecond\b", "20 millisecond"),
        (r"\b3\.71-second\b", "3.71 second"),
        (r"\b50,000-row\b", "50,000 row"),
        (r"\b24-endpoint\b", "24 endpoint"),
        (r"\bthree-tier\b", "three tier"),
        (r"\btwo-mode\b", "two mode"),
        (r"\bone-click\b", "one click"),
        (r"\bbrand-new\b", "brand new"),
        (r"\brow-by-row\b", "row by row"),
        (r"\bconstant-time\b", "constant time"),
        (r"\bcity-and-season\b", "city and season"),
        (r"\btrue-or-false\b", "true or false"),
        (r"\bSnappy-compressed\b", "Snappy compressed"),
        (r"\bpushed-down\b", "pushed down"),
        (r"\bside-by-side\b", "side by side"),
        (r"\bnon-blocking\b", "non blocking"),
        (r"\bpre-calculated\b", "pre calculated"),
        (r"\bpre-ranked\b", "pre ranked"),
        (r"\b3072\b", "3,072"),
        (r"\b47-degree\b", "47 degree"),
        (r"\b29-millisecond\b", "29 millisecond"),
        (r"\b20\.9-second\b", "20.9 second"),
        (r"\b20-second\b", "20 second"),
        (r"\b3\.7-second\b", "3.7 second"),
        (r"\b100-row\b", "100 row"),
        (r"\b768-dimension\b", "768 dimension"),
        (r"\b400-megabyte\b", "400 megabyte"),
        (r"\b301-millisecond\b", "301 millisecond"),
        (r"\b583-millisecond\b", "583 millisecond"),
        (r"\btop-100\b", "top 100"),
        (r"\bthree-way\b", "three way"),
        (r"\bzero-ETL\b", "zero E T L"),
        (r"\bzero-dollar\b", "zero dollar"),
        (r"\bread-only\b", "read only"),
        (r"\bper-cluster\b", "per cluster"),
        (r"\bcross-region\b", "cross region"),
        (r"\bclick-through\b", "click through"),
        (r"\bauto-pauses\b", "auto pauses"),
        (r"\bauto-pausing\b", "auto pausing"),
        (r"\bauto-pause\b", "auto pause"),
        (r"\bwake-up\b", "wake up"),
        (r"\breal-time\b", "real time"),
        (r"\bSingle-method\b", "Single method"),
        (r"\bgluten-free\b", "gluten free"),
        (r"\bpeanut-free\b", "peanut free"),
        (r"\bnut-free\b", "nut free"),
        (r"\bTry-Ons\b", "try ons"),
        (r"\bTry-On\b", "try on"),
        (r"\blowest-cost\b", "lowest cost"),
        (r"\bLangChain\b", "Lang Chain"),
        (r"\bBigLake\b", "BigLake"),
        (r"\bBigQuery\b", "BigQuery"),
        (r"\bDataflow\b", "Dataflow"),
        (r"\bOpenAPI\b", "Open A P I"),
        (r"\b18-item\b", "18 item"),
        (r"\bthree-in-one\b", "three in one"),
        (r"\bsix-second\b", "six second"),
        (r"\bRamesh Gopisetty\b", "Ramesh Gopisetty"),
        (r"\bAarav\b", "Aarav"),
        (r"_", " "),
        (r";\s*", ". "),
    ]
    for pat, rep in subs:
        s = re.sub(pat, rep, s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def split_chunks(text: str, max_words: int = 30) -> list[str]:
    """Split spoken text into natural 1-sentence chunks (<= max_words)."""
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text.strip()) if x.strip()]
    chunks: list[str] = []
    for st in sents:
        words = st.split()
        if len(words) <= max_words:
            if chunks and len(chunks[-1].split()) <= 5 and len(chunks[-1].split()) + len(words) <= 32:
                chunks[-1] = chunks[-1] + " " + st
            else:
                chunks.append(st)
        else:
            # Split cleanly on comma/colon nearest midpoint
            parts = re.split(r"(?<=[,:])\s+", st)
            cur = ""
            for p in parts:
                if cur and len((cur + " " + p).split()) > max_words:
                    chunks.append(cur.rstrip(",:") + ",")
                    cur = p
                else:
                    cur = (cur + " " + p).strip()
            if cur:
                chunks.append(cur)
    # Merge short standalone opening sentence ("Thank you for watching!") with next if compact
    if len(chunks) >= 2 and len(chunks[0].split()) <= 4 and len((chunks[0] + " " + chunks[1]).split()) <= 32:
        chunks[1] = chunks[0] + " " + chunks[1]
        chunks.pop(0)
    if len(chunks) >= 2 and len(chunks[-1].split()) <= 5:
        chunks[-2] = chunks[-2] + " " + chunks[-1]
        chunks.pop()
    return chunks


def trim_silence(x: np.ndarray, sr: int = SR, thresh: float = 0.005, pad_s: float = 0.08) -> np.ndarray:
    if len(x) == 0:
        return x
    # 10ms sliding RMS with gentle threshold so soft trailing s/t/d/f are never clipped!
    win = max(1, int(sr * 0.01))
    sq = np.convolve(x * x, np.ones(win, dtype=np.float32) / win, mode="same")
    rms = np.sqrt(np.maximum(sq, 0.0))
    idx = np.where(rms > thresh)[0]
    if len(idx) == 0:
        return x
    pad_l = int(sr * 0.04)
    pad_r = int(sr * pad_s)
    a = max(0, int(idx[0]) - pad_l)
    b = min(len(x), int(idx[-1]) + pad_r)
    seg = x[a:b].copy()
    f = min(int(sr * 0.012), len(seg) // 4)
    if f > 0:
        seg[:f] *= np.linspace(0.0, 1.0, f, dtype=np.float32)
        seg[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    return seg


def synth_chunk(model, ref_mx: mx.array, chunk_text: str, base_seed: int) -> tuple[np.ndarray, str]:
    n_words = max(1, len(chunk_text.split()))
    # ~12.5 codec tokens/sec; Ramesh averages ~2.2-2.6 wps -> ~5-6 tokens/word.
    max_toks = int(max(95, min(380, n_words * 11 + 40)))
    min_dur = max(0.55, n_words * 0.18)
    max_dur = max(3.5, n_words * 0.72 + 2.2)

    attempts = [
        ("icl", 0.68, 0.94, 1.06, base_seed),
        ("icl", 0.78, 0.95, 1.08, base_seed + 101),
        ("icl", 0.62, 0.90, 1.10, base_seed + 202),
        ("xvec", 0.75, 0.95, 1.05, base_seed + 303),
    ]
    best = None
    best_err = 1e9
    exp_dur = n_words / 2.35

    for mode, temp, top_p, rep_p, seed in attempts:
        mx.random.seed(seed)
        if mode == "icl":
            res = list(model._generate_icl(
                text=chunk_text,
                ref_audio=ref_mx,
                ref_text=REF_8S_TEXT,
                language="english",
                temperature=temp,
                top_k=50,
                top_p=top_p,
                repetition_penalty=rep_p,
                max_tokens=max_toks,
            ))
        else:
            res = list(model.generate(
                text=chunk_text,
                ref_audio=ref_mx,
                ref_text=None,
                lang_code="english",
                temperature=temp,
                top_k=50,
                top_p=top_p,
                repetition_penalty=rep_p,
                max_tokens=max_toks,
            ))
        aud = np.concatenate([np.array(r.audio, dtype=np.float32).reshape(-1) for r in res])
        raw_dur = len(aud) / SR
        hit_cap = raw_dur >= (max_toks / 12.5) - 0.35
        aud_t = trim_silence(aud)
        dur = len(aud_t) / SR
        rms = float(np.sqrt(np.mean(aud_t * aud_t))) if len(aud_t) else 0.0
        peak = float(np.max(np.abs(aud_t))) if len(aud_t) else 0.0

        ok = (not hit_cap) and (min_dur <= dur <= max_dur) and (rms > 0.015) and (peak < 0.998)
        err = abs(dur - exp_dur) + (20.0 if hit_cap else 0.0) + (15.0 if rms <= 0.015 else 0.0)
        if err < best_err:
            best_err = err
            best = (aud_t, mode)
        if ok:
            return aud_t, mode
        print(f"      retry ({mode} seed={seed}: dur={dur:.2f}s raw={raw_dur:.2f}s cap={hit_cap} rms={rms:.3f}) -> {chunk_text[:50]}", flush=True)

    assert best is not None
    return best


def normalize_to_48k_wav(in_wav: Path, out_wav: Path, pause_after: float) -> tuple[float, float]:
    """Broadcast-normalize to -16 LUFS, 48kHz mono PCM, and append `pause_after` silence."""
    # Trim tiny trailing silence too and normalize speech rate consistency
    af = (
        "pan=mono|c0=c0,"
        "highpass=f=80,lowpass=f=11500,"
        "loudnorm=I=-16:TP=-1.5:LRA=8,"
        "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-42dB"
    )
    tmp = out_wav.with_suffix(".norm.wav")
    subprocess.run([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(in_wav), "-af", af, "-ar", "48000", "-ac", "1", str(tmp)
    ], check=True)
    with wave.open(str(tmp), "rb") as wf:
        speech_s = wf.getnframes() / wf.getframerate()
    # Add clean trailing pause
    total_s = speech_s + pause_after
    subprocess.run([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(tmp),
        "-af", f"apad=pad_dur={pause_after:.3f}",
        "-ar", "48000", "-ac", "1", str(out_wav)
    ], check=True)
    tmp.unlink(missing_ok=True)
    with wave.open(str(out_wav), "rb") as wf:
        dur_s = wf.getnframes() / wf.getframerate()
    return speech_s, dur_s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=[], help="Track slugs or slug:scene_id filters")
    ap.add_argument("--force", action="store_true", help="Regenerate cached scene WAVs")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    only_tracks = {x for x in args.only if ":" not in x}
    only_scenes = {x for x in args.only if ":" in x}

    # Check if any generation is actually needed
    ref_np, ref_sr = sf.read(str(REF_8S), dtype="float32")
    assert ref_sr == SR, f"Expected {SR}, got {ref_sr}"
    ref_mx = mx.array(ref_np)

    t_start = time.time()
    print(f"Loading {MODEL_ID}...", flush=True)
    model = load_model(MODEL_ID)
    print(f"Loaded in {time.time() - t_start:.1f}s!", flush=True)

    # Load existing manifest if resuming
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    else:
        manifest = {"engine": "Ramesh Gopisetty Voice (Real AI Search.mp4 + Local MLX Qwen3-TTS-1.7B-Base ICL)", "tracks": {}}
    manifest["engine"] = "Ramesh Gopisetty Voice (Real AI Search.mp4 + Local MLX Qwen3-TTS-1.7B-Base ICL)"

    gap = np.zeros(int(SR * 0.16), dtype=np.float32)

    for ti, tr in enumerate(NARRATED_TRACKS):
        slug = tr["slug"]
        if only_tracks and slug not in only_tracks:
            continue
        if only_scenes and not any(x.startswith(slug + ":") for x in only_scenes):
            continue
        tdir = OUT_DIR / slug
        tdir.mkdir(parents=True, exist_ok=True)
        print(f"\n=== {slug} ===", flush=True)
        sc_entries = []
        tot_dur = 0.0

        for si, sc in enumerate(tr["scenes"]):
            sid = sc["id"]
            key = f"{slug}:{sid}"
            out_wav = tdir / f"{sid}.wav"
            raw_wav = tdir / f"{sid}.raw.wav"
            pause_after = float(sc.get("pause_after", 0.35))
            must_gen = args.force or (not out_wav.exists()) or (key in only_scenes)

            if only_scenes and key not in only_scenes and out_wav.exists():
                must_gen = False

            if sc.get("use_wav"):
                src_w = Path(sc["use_wav"])
                out_wav.write_bytes(src_w.read_bytes())
                with wave.open(str(out_wav), "rb") as wf:
                    dur_s = wf.getnframes() / wf.getframerate()
                speech_s = max(0.1, dur_s - pause_after)
                print(f"  [{sid}] REUSE_WAV ({src_w.name})  total={dur_s:.2f}s", flush=True)
            elif must_gen:
                t0 = time.time()
                if sc.get("use_real_ref"):
                    speech_s, dur_s = normalize_to_48k_wav(REAL_INTRO_WAV, out_wav, pause_after)
                    print(f"  [{sid}] REAL_VERBATIM  speech={speech_s:.2f}s total={dur_s:.2f}s", flush=True)
                else:
                    spoken = to_spoken_text(sc["narration"])
                    chunks = split_chunks(spoken, max_words=28)
                    pieces = []
                    modes = []
                    for ci, ch in enumerate(chunks):
                        seed = 1000 * (ti + 1) + 50 * (si + 1) + ci * 7 + 42
                        aud, mode = synth_chunk(model, ref_mx, ch, seed)
                        pieces.append(aud)
                        modes.append(mode)
                        if ci < len(chunks) - 1:
                            pieces.append(gap)
                    full = np.concatenate(pieces)
                    sf.write(str(raw_wav), full, SR)
                    speech_s, dur_s = normalize_to_48k_wav(raw_wav, out_wav, pause_after)
                    dt = time.time() - t0
                    wc = len(sc["narration"].split())
                    print(
                        f"  [{sid}] {len(chunks)} chunks {set(modes)}  {wc}w  "
                        f"speech={speech_s:.2f}s ({wc/max(speech_s,0.1):.2f}wps)  "
                        f"total={dur_s:.2f}s  gen={dt:.1f}s ({speech_s/max(dt,0.1):.2f}x RT)",
                        flush=True,
                    )
            else:
                with wave.open(str(out_wav), "rb") as wf:
                    dur_s = wf.getnframes() / wf.getframerate()
                speech_s = max(0.1, dur_s - pause_after)
                print(f"  [{sid}] CACHED  total={dur_s:.2f}s", flush=True)

            tot_dur += dur_s
            sc_entries.append({
                "id": sid,
                "wav": str(out_wav),
                "speech_s": round(speech_s, 3),
                "pause_after": pause_after,
                "duration_s": round(dur_s, 3),
                "words": len(sc["narration"].split()),
                "source": "real_recording" if sc.get("use_real_ref") else "qwen3_tts_icl_ramesh",
            })

        m_min, m_sec = divmod(int(round(tot_dur)), 60)
        print(f"  --> {slug} TOTAL: {m_min:02d}:{m_sec:02d} ({tot_dur:.1f}s)", flush=True)
        manifest["tracks"][slug] = {"total_s": round(tot_dur, 2), "scenes": sc_entries}
        # Checkpoint manifest after each track!
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Build quick audition m4a clips (e.g., Cat 1 intro->demo seam, Cat 1 thankyou, Cat 2/3/4 samples!)
    aud_dir = RVOICE / "audition"
    aud_dir.mkdir(exist_ok=True)
    for slug in manifest["tracks"]:
        sdir = OUT_DIR / slug
        # Write quick 30s audition clips for new 04_ and 05_ feature scenes
        for pat, tag in [("03_*.wav", "arch25s"), ("04_*.wav", "feat30s"), ("05_*.wav", "proof30s")]:
            cands = [p for p in sorted(sdir.glob(pat)) if not p.name.endswith(".raw.wav") and p.stem in {s["id"] for s in manifest["tracks"][slug]["scenes"]}]
            if cands:
                subprocess.run([
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(cands[0]), "-t", "30",
                    "-c:a", "aac", "-b:a", "56k", str(aud_dir / f"{slug}_{tag}.m4a")
                ], check=True)

    print(f"\nALL DONE in {time.time() - t_start:.1f}s! Manifest: {MANIFEST_PATH}", flush=True)


if __name__ == "__main__":
    main()
