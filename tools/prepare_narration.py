#!/usr/bin/env python3
"""
Turn raw voice recordings into cleaned, per-caption clips the lessons can play.

    python tools/prepare_narration.py path/to/recordings/

Expects files named like L1_scene3.m4a (any format ffmpeg reads), described in
tools/narration_map.py. For each recording:

  1. clean up (ffmpeg): rumble high-pass, de-noise using the room tone at the
     start, small mud cut + presence lift, de-esser, gentle compression,
     loudness normalised to -16 LUFS
  2. force-align the cleaned audio to the script (PocketSphinx): a start time
     for every word
  3. cut it into one clip per caption, at the silence just before each
     caption's first words; trim the edges and shorten long pauses
  4. write assets/narration/*.wav and assets/narration/manifest.json, which
     LessonScene reads to play each clip with its caption
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from narration_map import NARRATION  # noqa: E402

OUT = ROOT / "assets" / "narration"
SR = 48_000

# pronunciations the aligner's dictionary lacks (CMU phone set)
EXTRA_WORDS = {
    "maths": "M AE TH S", "eq": "IY K Y UW", "squashes": "S K W AA SH IH Z", "wave's": "W EY V Z",
    "root's": "R UW T S", "mids": "M IH D Z", "fizzy": "F IH Z IY", "kilohertz": "K IH L AH HH ER T S",
    "reshapes": "R IY SH EY P S",
}


# ---------------------------------------------------------------------------
def read_wav(path):
    with wave.open(str(path)) as w:
        sr, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return x, sr


def write_wav(path, x, sr=SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(np.int16(np.clip(x, -1, 1) * 32767).tobytes())


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def clean(src: Path, dst: Path):
    """The voice chain. Noise floor is measured from the first second (room tone)."""
    tmp = dst.with_suffix(".raw.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-ac", "1", "-ar", str(SR), str(tmp)], check=True)
    x, _ = read_wav(tmp)
    # room tone = the quietest moments anywhere in the file (10th percentile of 50 ms frames)
    k = int(0.05 * SR)
    frames = x[: len(x) // k * k].reshape(-1, k)
    fdb = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-9)
    nf = float(np.clip(np.percentile(fdb, 10) + 3, -80, -40))
    gate_thr = 10 ** ((nf + 14) / 20)                     # open a bit above the room tone
    chain = ",".join([
        "highpass=f=80",                                   # rumble, handling noise
        f"afftdn=nr=18:nf={nf:.1f}:tn=1",                  # broadband de-noise, tracking the room tone
        f"agate=threshold={gate_thr:.5f}:range=0.05:ratio=3:attack=5:release=250:detection=rms",  # quiet pauses
        "equalizer=f=300:t=q:w=1:g=-2",                    # a little less boxiness
        "equalizer=f=3500:t=q:w=1.2:g=2",                  # a little more clarity
        "deesser=i=0.35:m=0.5:f=0.5",                      # tame harsh s sounds
        "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2",
    ])
    # two-pass loudness normalisation: measure, then apply ONE fixed gain (no pumping in pauses)
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af",
                            chain + ",loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    meas = json.loads(probe[probe.rindex("{"): probe.rindex("}") + 1])
    ln = ("loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:"
          f"measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
          f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-af", chain + "," + ln,
                    "-ar", str(SR), str(dst)], check=True)
    tmp.unlink()
    return nf


def align(wav48: Path, text: str):
    """Force-align to the script. Returns [(word, start_s, end_s)], silences dropped."""
    from pocketsphinx import Decoder
    x, _ = read_wav(wav48)
    x16 = x[::3]                                          # 48k → 16k (speech band is well below 8 kHz after the chain)
    data = np.int16(np.clip(x16, -1, 1) * 32767).tobytes()
    import re
    plain = re.sub(r"\{([^|}]*)[^}]*\}", r"\1", text)                       # first reading of each {a|b}
    gram = re.sub(r"\{([^}]*)\}", lambda m: "( " + " | ".join(m.group(1).split("|")) + " )", text)

    def run(grammar):
        dec = Decoder(samprate=16000)
        for w, ph in EXTRA_WORDS.items():
            dec.add_word(w, ph, True)
        if grammar:
            # the script as a grammar: every word required, alternatives where numbers can be read differently
            dec.add_jsgf_string("script", f"#JSGF V1.0;\ngrammar n;\npublic <s> = {' '.join(gram.split())};\n")
            dec.activate_search("script")
        else:
            dec.set_align_text(" ".join(plain.split()))
        dec.start_utt()
        dec.process_raw(data, full_utt=True)
        dec.end_utt()
        if dec.hyp() is None:
            return None
        return [(sg.word, sg.start_frame, sg.end_frame) for sg in dec.seg()]   # copy before dec is freed

    has_alternatives = "{" in text
    segs = run(grammar=has_alternatives)              # let the aligner pick how each number was read
    if segs is None and not has_alternatives:
        segs = run(grammar=True)
    if segs is None:
        raise RuntimeError("could not align: the recording differs from the script in narration_map.py")
    out = []
    for word, f0, f1 in segs:
        w = word.split("(")[0]
        if w.startswith("<") or w.startswith("["):
            continue
        out.append((w, f0 / 100, (f1 + 1) / 100))
    return out


def silence_mask(x, frame=0.02):
    n = int(frame * SR)
    fr = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    thr = min(np.percentile(db, 10) + 18, -38)
    return db < thr, n


def find_anchor(words, phrase, start_idx):
    """Exact match of the anchor phrase; failing that, its first word followed by most of the rest."""
    target = phrase.split()
    seq = [w for w, _, _ in words]
    for i in range(start_idx, len(seq) - len(target) + 1):
        if seq[i:i + len(target)] == target:
            return i
    for i in range(start_idx, len(seq)):
        if seq[i] == target[0] and sum(t in seq[i + 1:i + 5] for t in target[1:]) >= len(target[1:]) - 1:
            return i
    raise ValueError(f"anchor not found: {phrase!r}")


def cut_point(anchor_t, sil, n, back=1.2, ahead=1.0):
    """
    Cut in the pause where this sentence starts: the longest silent run near the
    aligned start time (alignment can be off by a word, so look a little ahead
    too). Falls back to just before the aligned time.
    """
    f = int(anchor_t * SR / n)
    lo, hi = max(0, f - int(back * SR / n)), min(len(sil), f + int(ahead * SR / n))
    best, k = None, lo
    while k < hi:
        if sil[k]:
            j = k
            while j < len(sil) and sil[j]:
                j += 1
            a = k
            while a > 0 and sil[a - 1]:
                a -= 1
            if best is None or (j - a) > (best[1] - best[0]):
                best = (a, j)
            k = j
        else:
            k += 1
    if best is None or (best[1] - best[0]) * n / SR < 0.12:
        return max(0.0, anchor_t - 0.08)
    return ((best[0] + best[1]) / 2) * n / SR


def tidy(clip, max_pause=0.75, keep_pause=0.5):
    """Trim the edges and shorten long internal pauses."""
    sil, n = silence_mask(clip)
    voiced = np.where(~sil)[0]
    if len(voiced) == 0:
        return clip
    a = max(0, voiced[0] * n - int(0.06 * SR))
    b = min(len(clip), (voiced[-1] + 1) * n + int(0.15 * SR))
    clip, sil = clip[a:b], sil[voiced[0]: voiced[-1] + 1]
    off = voiced[0] * n - a
    pieces, last, k = [], 0, 0
    while k < len(sil):
        if sil[k]:
            j = k
            while j < len(sil) and sil[j]:
                j += 1
            if (j - k) * n / SR > max_pause:
                s0, s1 = off + k * n, off + j * n
                keep = int(keep_pause * SR)
                pieces.append(clip[last: s0 + keep // 2])
                last = s1 - keep // 2
            k = j
        else:
            k += 1
    pieces.append(clip[last:])
    out = pieces[0]
    xf = int(0.01 * SR)
    for p in pieces[1:]:                                   # short crossfades at the joins
        if len(out) > xf and len(p) > xf:
            ramp = np.linspace(0, 1, xf)
            out = np.concatenate([out[:-xf], out[-xf:] * (1 - ramp) + p[:xf] * ramp, p[xf:]])
        else:
            out = np.concatenate([out, p])
    fade = int(0.01 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def main(rec_dir: Path):
    OUT.mkdir(parents=True, exist_ok=True)
    manifest, report = {}, []
    for key, spec in NARRATION.items():
        src = next((p for p in rec_dir.iterdir() if p.stem == key), None)
        if src is None:
            print(f"  (no recording for {key}, skipped)")
            continue
        cleaned = OUT / f"{key}_clean.wav"
        nf = clean(src, cleaned)
        words = align(cleaned, spec["text"])
        x, _ = read_wav(cleaned)
        sil, n = silence_mask(x)
        idx, starts = 0, []
        for cap, phrase in spec["chunks"]:
            idx = find_anchor(words, phrase, idx)
            starts.append((cap, words[idx][1], idx))
        cuts = [cut_point(t, sil, n) for _, t, _ in starts] + [len(x) / SR]
        entry = {}
        for k, (cap, t, wi) in enumerate(starts):
            a, b = int(cuts[k] * SR), int(cuts[k + 1] * SR)
            clip = tidy(x[a:b])
            path = OUT / f"{key}_{cap}.wav"
            write_wav(path, clip)
            entry[str(cap)] = {"file": str(path), "dur": round(len(clip) / SR, 3)}
            nxt = starts[k + 1][2] if k + 1 < len(starts) else len(words)
            report.append(f"{key} [{cap}] {len(clip)/SR:5.1f}s  @{t:6.2f}s  " + " ".join(w for w, _, _ in words[wi:nxt]))
        manifest[spec["scene"]] = entry
        print(f"✔ {key}: noise floor {nf:.0f} dB, {len(words)} words aligned, {len(starts)} clips")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (OUT / "report.txt").write_text("\n".join(report))
    print(f"\nmanifest: {OUT / 'manifest.json'}\nreport:   {OUT / 'report.txt'}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "recordings"))
