"""Synthesize crisp, studio-normalized (48kHz stereo, -16 LUFS) narration WAVs for all
4 category presentations defined in scripts/_narrated_specs.py.

Voice engine strategy (highest natural clarity first, automatic zero-fail fallback):
  1. Check if Google Cloud Text-to-Speech (Chirp3-HD / Neural2) is already enabled on
     the active gcloud ADC project (read-only synthesize test — never enables APIs).
  2. Otherwise use macOS `say` (default: `Rishi` en_IN male — crisp & authentic for
     Ramesh Gopisetty & Aarav Sharma, configurable via --voice / --rate).

Outputs:
  <WORK>/audio/<slug>/<scene_id>.wav
  <WORK>/audio/audio_manifest.json  (exact durations, engine used, total runtime check)
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import imageio_ffmpeg

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _narrated_specs import NARRATED_TRACKS  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
WORK = Path(
    "/Users/ramgopisetty/.gemini/antigravity/brain/"
    "d5aa399a-9cb2-4d67-8427-1e8361488e42/scratch/narrated_cat_videos"
)
AUDIO_ROOT = WORK / "audio"


def probe_audio(path: Path) -> tuple[float, float]:
    """Return (duration_sec, max_volume_db)."""
    r = subprocess.run(
        [FFMPEG, "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    dur = 0.0
    dm = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", r.stderr)
    if dm:
        dur = int(dm.group(1)) * 3600 + int(dm.group(2)) * 60 + float(dm.group(3))
    mv = -91.0
    mm = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", r.stderr)
    if mm:
        mv = float(mm.group(1))
    return dur, mv


def try_gcp_tts_config() -> tuple[str, str, str, str] | None:
    """Return (token, project, lang, voice_name) if Cloud TTS is already enabled & usable."""
    try:
        tok = subprocess.run(
            ["gcloud", "auth", "application-default", "print-access-token"],
            capture_output=True, text=True, timeout=6,
        )
        if tok.returncode != 0 or not tok.stdout.strip():
            tok = subprocess.run(
                ["gcloud", "auth", "print-access-token"],
                capture_output=True, text=True, timeout=6,
            )
        token = tok.stdout.strip()
        if not token:
            return None
        proj_r = subprocess.run(
            ["gcloud", "config", "get-value", "project"],
            capture_output=True, text=True, timeout=5,
        )
        project = proj_r.stdout.strip() or "pso-query-benchmark"
        # Try crisp, natural Chirp3-HD or Neural2 male voices
        candidates = [
            ("en-IN", "en-IN-Chirp3-HD-Orus"),
            ("en-US", "en-US-Chirp3-HD-Charon"),
            ("en-IN", "en-IN-Neural2-B"),
            ("en-US", "en-US-Neural2-D"),
        ]
        url = "https://texttospeech.googleapis.com/v1/text:synthesize"
        for lang, vname in candidates:
            body = {
                "input": {"text": "Hello, I am Ramesh Gopisetty."},
                "voice": {"languageCode": lang, "name": vname},
                "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 48000},
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {token}",
                    "x-goog-user-project": project,
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=8) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode("utf-8"))
                        if data.get("audioContent"):
                            print(f"[TTS] Using Google Cloud TTS: {vname} (project={project})")
                            return (token, project, lang, vname)
            except urllib.error.HTTPError as he:
                if he.code in (401, 403):
                    print(f"[TTS] Cloud TTS not enabled/authorized ({he.code}) — falling back to macOS say.")
                    return None
                continue
    except Exception as ex:
        print(f"[TTS] Cloud TTS probe skipped ({type(ex).__name__}) — falling back to macOS say.")
    return None


def tts_clean(text: str) -> str:
    """Make technical terms & underscores sound warm, crisp, and natural in speech."""
    reps = [
        (" — ", ", "), ("—", ", "), ("~20", "about 20"), ("3072d", "3072-dimension"),
        ("768-dim", "768-dimension"), ("50K", "50 thousand"), ("400 MB", "400 megabytes"),
        ("PG 18.4", "PostgreSQL 18.4"), ("1-vCPU", "one virtual CPU"), ("1 vCPU", "one virtual CPU"),
        ("mTLS", "mutual T L S"), ("UBLA", "U B L A"), ("GCS", "G C S"), ("SQL", "S Q L"),
        ("OLTP", "O L T P"), ("ETL", "E T L"), ("LLM", "L L M"), ("API", "A P I"),
        ("URI", "U R I"), ("IAM", "I A M"), ("JSON", "jay-son"), ("CTR", "C T R"),
        ("CDC", "C D C"), ("A/B", "A B"), ("F5/F6", "F 5 and F 6"), ("F4/F8", "F 4 and F 8"),
        ("PostGIS", "Post G I S"), ("ScaNN", "scan"), ("Parquet", "par-kay"),
        ("alloydb_scann", "AlloyDB scan"), ("pg_textsearch", "P G text search"),
        ("to_bm25query", "to B M 25 query"), ("google_ml_integration", "Google M L integration"),
        ("enable_ai_function_acceleration", "enable A I function acceleration"),
        ("enable_iceberg_predicate_pushdown", "enable iceberg predicate pushdown"),
        ("enable_iceberg_reads", "enable iceberg reads"),
        ("google_columnar_engine_add", "Google columnar engine add"),
        ("FRICTION_LOG dot md", "friction log dot M D"),
        ("AuraRec", "Aura-Reck"),
    ]
    out = text
    for old, new in reps:
        out = out.replace(old, new)
    out = re.sub(r"\bDB\b", "database", out)
    out = re.sub(r"\bkm\b", "kilometers", out)
    out = re.sub(r"\bHA\b", "high-availability", out)
    out = re.sub(r"\bSA\b", "service account", out)
    out = re.sub(r"\bGA\b", "generally available", out)
    out = re.sub(r"\bMRL\b", "Matryoshka", out)
    out = re.sub(r"\bSKU\b", "S K U", out)
    out = re.sub(r"\bF(\d+)\b", r"F \1", out)
    out = out.replace("_", " ")
    return re.sub(r"\s+", " ", out).strip()


def synth_gcp_tts(text: str, raw_wav: Path, cfg: tuple[str, str, str, str], speaking_rate: float = 1.02) -> None:
    text = tts_clean(text)
    token, project, lang, vname = cfg
    audio_cfg: dict = {"audioEncoding": "LINEAR16", "sampleRateHertz": 48000}
    if "Chirp3-HD" not in vname:
        audio_cfg["speakingRate"] = speaking_rate
    body = {
        "input": {"text": text},
        "voice": {"languageCode": lang, "name": vname},
        "audioConfig": audio_cfg,
    }
    req = urllib.request.Request(
        "https://texttospeech.googleapis.com/v1/text:synthesize",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "x-goog-user-project": project,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    raw_wav.write_bytes(base64.b64decode(data["audioContent"]))


def synth_macos_say(text: str, raw_aiff: Path, voice: str, rate: int) -> None:
    cleaned = tts_clean(text)
    subprocess.run(
        ["say", "-v", voice, "-r", str(rate), "-o", str(raw_aiff), cleaned],
        check=True, timeout=60,
    )


def normalize_wav(src: Path, dst: Path, lead_s: float = 0.20, trail_s: float = 0.45, atempo: float = 1.0) -> tuple[float, float]:
    """Trim dead edges, apply optional subtle atempo, normalize to -16 LUFS, pad cleanly."""
    filters = [
        "silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB",
        "areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,areverse",
    ]
    if abs(atempo - 1.0) > 0.005:
        filters.append(f"atempo={atempo:.4f}")
    filters.extend([
        "highpass=f=70",
        "loudnorm=I=-16:TP=-1.5:LRA=11",
        f"adelay={int(lead_s*1000)}|{int(lead_s*1000)}",
        f"apad=pad_dur={trail_s:.3f}",
    ])
    subprocess.run(
        [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src),
            "-af", ",".join(filters),
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
            str(dst),
        ],
        check=True,
    )
    return probe_audio(dst)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="Rishi", help="macOS say voice fallback (default: Rishi en_IN)")
    ap.add_argument("--rate", type=int, default=168, help="macOS say words/min (default: 168)")
    ap.add_argument("--skip-gcp", action="store_true", help="Skip Cloud TTS probe and use macOS say")
    ap.add_argument("--only", nargs="*", default=[], help="Optional track slug filter")
    args = ap.parse_args()

    AUDIO_ROOT.mkdir(parents=True, exist_ok=True)
    gcp_cfg = None if args.skip_gcp else try_gcp_tts_config()
    engine_label = f"gcp_tts:{gcp_cfg[3]}" if gcp_cfg else f"macos_say:{args.voice}@{args.rate}"

    # Verify macOS say produces real audio if using fallback
    if not gcp_cfg:
        probe_aiff = AUDIO_ROOT / "_probe.aiff"
        synth_macos_say("Testing audio.", probe_aiff, args.voice, args.rate)
        d, mv = probe_audio(probe_aiff)
        probe_aiff.unlink(missing_ok=True)
        if d < 0.2 or mv < -50.0:
            raise RuntimeError(
                f"macOS say produced empty/silent audio (dur={d:.2f}s, max_vol={mv:.1f} dB). "
                "SpeechSynthesisServer XPC requires running outside the sandbox."
            )
        print(f"[TTS] Verified macOS say: voice={args.voice} rate={args.rate} (probe {d:.2f}s, {mv:.1f} dB)")

    manifest_path = AUDIO_ROOT / "audio_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"tracks": {}}
    manifest["engine"] = engine_label

    only = set(args.only)
    for tr in NARRATED_TRACKS:
        slug = tr["slug"]
        if only and slug not in only:
            continue
        tdir = AUDIO_ROOT / slug
        tdir.mkdir(parents=True, exist_ok=True)
        print(f"\n=== Synthesizing {slug} ({len(tr['scenes'])} scenes) ===")
        scene_items = []
        raw_paths = []
        for sc in tr["scenes"]:
            sid = sc["id"]
            text = sc["narration"]
            wc = len(text.split())
            if gcp_cfg:
                raw = tdir / f"{sid}_raw.wav"
                synth_gcp_tts(text, raw, gcp_cfg)
            else:
                raw = tdir / f"{sid}_raw.aiff"
                synth_macos_say(text, raw, args.voice, args.rate)
            out_wav = tdir / f"{sid}.wav"
            dur, mv = normalize_wav(raw, out_wav, lead_s=0.22, trail_s=float(sc.get("pause_after", 0.45)))
            if dur < 1.0 or mv < -40.0:
                raise RuntimeError(f"Scene {slug}/{sid} produced bad audio: dur={dur}, mv={mv}")
            raw_paths.append((raw, out_wav, sc))
            scene_items.append({
                "id": sid, "part": sc["part"], "words": wc,
                "wav": str(out_wav), "duration_s": round(dur, 3), "max_db": round(mv, 1),
            })
            print(f"  [WAV] {sid:28s}  {wc:3d}w  {dur:5.2f}s  max={mv:5.1f} dB")

        total_s = sum(x["duration_s"] for x in scene_items)
        # Keep every narrated presentation squarely inside 3:10 – 3:56 (190s – 236s)
        if total_s > 236.0:
            factor = min(1.18, total_s / 228.0)
            print(f"  [PACE] Total {total_s:.1f}s > 236s -> applying gentle atempo={factor:.3f} to land ~3:48")
            for i, (raw, out_wav, sc) in enumerate(raw_paths):
                dur, mv = normalize_wav(raw, out_wav, lead_s=0.18, trail_s=float(sc.get("pause_after", 0.40)), atempo=factor)
                scene_items[i]["duration_s"] = round(dur, 3)
                scene_items[i]["max_db"] = round(mv, 1)
            total_s = sum(x["duration_s"] for x in scene_items)
        elif total_s < 188.0:
            factor = max(0.88, total_s / 196.0)
            print(f"  [PACE] Total {total_s:.1f}s < 188s -> applying gentle atempo={factor:.3f} to land ~3:16")
            for i, (raw, out_wav, sc) in enumerate(raw_paths):
                dur, mv = normalize_wav(raw, out_wav, lead_s=0.25, trail_s=float(sc.get("pause_after", 0.50)), atempo=factor)
                scene_items[i]["duration_s"] = round(dur, 3)
                scene_items[i]["max_db"] = round(mv, 1)
            total_s = sum(x["duration_s"] for x in scene_items)

        # Clean raw intermediates
        for raw, _, _ in raw_paths:
            raw.unlink(missing_ok=True)

        m, s = divmod(int(round(total_s)), 60)
        print(f"  [TOTAL] {slug}: {m:02d}:{s:02d} ({total_s:.2f}s) · {sum(x['words'] for x in scene_items)} words")
        manifest["tracks"][slug] = {
            "total_s": round(total_s, 3),
            "duration": f"{m:02d}:{s:02d}",
            "total_words": sum(x["words"] for x in scene_items),
            "scenes": scene_items,
        }

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\n[MANIFEST OK] {manifest_path} (engine={engine_label})")


if __name__ == "__main__":
    main()
