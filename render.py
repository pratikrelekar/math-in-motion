#!/usr/bin/env python3
"""
Render every scene of a lesson (in the order they appear in the file) and
stitch them into one video with sound.

    python render.py lessons/fourier/fourier_sound.py                  # 480p draft
    python render.py lessons/fourier/fourier_sound.py --quality high   # 1080p
    python render.py lessons/fourier/fourier_sound.py --scenes S3_FrequencyDetector S4_CleaningARecording
    python render.py lessons/fourier/fourier_sound.py --headless       # Linux server without a screen (uses xvfb-run)

Output: media/<lesson>/<quality>/<Scene>.mp4 plus <lesson>_full.mp4
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import wave
from math import gcd
from pathlib import Path

import numpy as np

QUALITY_FLAGS = {"low": ["-l"], "medium": ["-m"], "high": ["--hd"], "4k": ["--uhd"]}
ROOT = Path(__file__).resolve().parent


def scene_names(path: Path) -> list[str]:
    """Scene classes in file order. A class that other scenes inherit from (a shared base) is skipped."""
    pattern = re.compile(r"^class\s+(\w+)\((\w*Scene)\)", re.M)
    found = pattern.findall(path.read_text())
    bases = {base for _, base in found}
    return [name for name, _ in found if name not in bases]


def has_audio(video: Path) -> bool:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "json", str(video)],
        capture_output=True, text=True,
    ).stdout
    return bool(json.loads(out or "{}").get("streams"))


def normalise_audio(video: Path, out: Path):
    """Give every clip the same audio format (adding silence if it has none) so they concat cleanly."""
    if has_audio(video):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
               "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
               "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
               "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------------------
# Final mix: voice on top, music ducked under it
# ---------------------------------------------------------------------------
MIX_SR = 48_000
DUCK_DB = -10.0        # how far music dips while the narrator speaks
MUSIC_TRIM_DB = -3.0   # overall music level relative to the voice


def _read_audio(path):
    with wave.open(str(path)) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch)
    if sr != MIX_SR:
        from scipy.signal import resample_poly
        g = gcd(MIX_SR, sr)
        x = resample_poly(x, MIX_SR // g, sr // g, axis=0)
    return x if ch == 2 else np.repeat(x, 2, axis=1)


def _smooth_env(x, attack, release):
    a, r = np.exp(-1 / (attack * MIX_SR)), np.exp(-1 / (release * MIX_SR))
    # block-wise one-pole follower (fast enough in numpy at 10 ms resolution)
    hop = int(0.01 * MIX_SR)
    frames = np.sqrt(np.mean(x[: len(x) // hop * hop].reshape(-1, hop) ** 2, axis=1))
    env, out = 0.0, np.empty_like(frames)
    ka, kr = a ** hop, r ** hop
    for i, v in enumerate(frames):
        k = ka if v > env else kr
        env = k * env + (1 - k) * v
        out[i] = env
    env = np.repeat(out, hop) if len(out) else np.zeros(0)
    return np.pad(env, (0, max(0, len(x) - len(env))), mode="edge")[: len(x)] if len(env) else np.zeros(len(x))


def final_mix(video: Path):
    """Rebuild the scene's soundtrack from its .audio.json note and put it back into the video."""
    note = Path(str(video) + ".audio.json")
    if not note.exists():
        return
    events = json.loads(note.read_text())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(video)], capture_output=True, text=True).stdout or 0)
    n = int(dur * MIX_SR) + 1
    voice, music = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32)
    for e in events:
        x = _read_audio(e["file"]) * (10 ** ((e.get("gain") or 0) / 20))
        start = int(e["time"] * MIX_SR)
        if start >= n:
            continue
        seg = x[: n - start]
        (voice if e["kind"] == "voice" else music)[start:start + len(seg)] += seg
    if np.any(voice):
        env = _smooth_env(voice.mean(axis=1), attack=0.05, release=0.4)
        talking = np.clip(env / 0.02, 0, 1)                  # 0 = silence, 1 = speaking
        music *= (10 ** ((DUCK_DB * talking + MUSIC_TRIM_DB) / 20))[:, None]
    mix = voice + music
    knee = 0.8                                                # soft limiter above -2 dBFS
    over = np.abs(mix) > knee
    mix[over] = np.sign(mix[over]) * (knee + (1 - knee) * np.tanh((np.abs(mix[over]) - knee) / (1 - knee)))
    wav = video.with_suffix(".mix.wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(MIX_SR)
        w.writeframes(np.int16(np.clip(mix, -1, 1) * 32767).tobytes())
    out = video.with_suffix(".mixed.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
    out.replace(video)
    wav.unlink()
    print(f"  ♪ mixed soundtrack: voice + ducked music ({sum(e['kind'] == 'voice' for e in events)} voice clips)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson", type=Path)
    ap.add_argument("--quality", choices=QUALITY_FLAGS, default="low")
    ap.add_argument("--scenes", nargs="*", help="only these scenes (default: all, in file order)")
    ap.add_argument("--headless", action="store_true", help="wrap manimgl in xvfb-run (Linux without a display)")
    ap.add_argument("--no-concat", action="store_true", help="skip stitching the full video")
    ap.add_argument("--stitch-only", action="store_true", help="don't render, just stitch the existing scene videos")
    ap.add_argument("--no-mix", action="store_true", help="keep ManimGL's own soundtrack (no voice ducking)")
    args = ap.parse_args()

    lesson = args.lesson.resolve()
    names = args.scenes or scene_names(lesson)
    if not names:
        sys.exit(f"No scenes found in {lesson}")
    out_dir = ROOT / "media" / lesson.stem / args.quality
    out_dir.mkdir(parents=True, exist_ok=True)

    prefix = []
    if args.headless:
        if not shutil.which("xvfb-run"):
            sys.exit("--headless needs xvfb-run (apt install xvfb)")
        prefix = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24"]

    for name in ([] if args.stitch_only else names):
        print(f"\n▶ rendering {name} ({args.quality})")
        cmd = prefix + [sys.executable, "-m", "manimlib", str(lesson), name, "-w",
                        *QUALITY_FLAGS[args.quality], "--video_dir", str(out_dir)]
        subprocess.run(cmd, check=True, cwd=ROOT)
        if not args.no_mix:
            final_mix(out_dir / f"{name}.mp4")

    if args.no_concat or len(names) < 2:
        return
    tmp = out_dir / "_concat"
    tmp.mkdir(exist_ok=True)
    listing = tmp / "list.txt"
    with listing.open("w") as f:
        for name in names:
            fixed = tmp / f"{name}.mp4"
            normalise_audio(out_dir / f"{name}.mp4", fixed)
            f.write(f"file '{fixed.as_posix()}'\n")
    full = out_dir / f"{lesson.stem}_full.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-c", "copy", str(full)], check=True)
    shutil.rmtree(tmp)
    print(f"\n✔ full lesson: {full}")


if __name__ == "__main__":
    main()
