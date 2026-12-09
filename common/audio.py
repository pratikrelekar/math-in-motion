"""
Make real, audible .wav files for the lessons. ManimGL's `scene.add_sound`
mixes them into the rendered video, so viewers *hear* what they see.

Only numpy and the standard library are needed.
"""
from __future__ import annotations

import wave
from pathlib import Path
from typing import Callable, Iterable, Sequence

import numpy as np

from common.signals import TAU, Tone

SAMPLE_RATE = 44_100
AUDIO_DIR = Path(__file__).resolve().parent.parent / "assets" / "audio"


def _envelope(n: int, sr: int, attack: float = 0.02, release: float = 0.08) -> np.ndarray:
    env = np.ones(n)
    a, r = int(attack * sr), int(release * sr)
    if a:
        env[:a] = np.linspace(0, 1, a)
    if r:
        env[-r:] = np.minimum(env[-r:], np.linspace(1, 0, r))
    return env


def write_wav(
    name: str,
    samples: np.ndarray,
    sr: int = SAMPLE_RATE,
    peak: float = 0.8,
    reference_max: float | None = None,
) -> Path:
    """
    Write 16-bit mono WAV into assets/audio and return its path.
    By default each clip is normalised to `peak`. Pass the same
    `reference_max` to several clips to keep their loudness comparable
    (e.g. "noisy" vs "cleaned").
    """
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    path = AUDIO_DIR / f"{name}.wav"
    s = np.asarray(samples, dtype=float)          # shape (n,) mono or (n, 2) stereo
    m = reference_max or np.max(np.abs(s)) or 1.0
    pcm = np.int16(np.clip(s / m * peak, -1, 1) * 32767)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1 if s.ndim == 1 else s.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return path


def tones_audio(tones: Iterable[Tone], duration: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    t = np.arange(int(duration * sr)) / sr
    out = np.zeros_like(t)
    for tone in tones:
        out += tone.amp * np.cos(TAU * tone.freq * t + tone.phase)
    return out * _envelope(len(t), sr)


def segments_audio(segments: Sequence[tuple], sr: int = SAMPLE_RATE) -> np.ndarray:
    """
    A single tone whose pitch and loudness glide through segments of
    (duration, f_start, f_end, amp_start, amp_end). Phase is integrated so
    glides are click-free. Lets a scene's animation and its sound share
    one timeline.
    """
    freq_parts, amp_parts = [], []
    for dur, f0, f1, a0, a1 in segments:
        n = int(dur * sr)
        freq_parts.append(np.linspace(f0, f1, n, endpoint=False))
        amp_parts.append(np.linspace(a0, a1, n, endpoint=False))
    freq = np.concatenate(freq_parts)
    amp = np.concatenate(amp_parts)
    phase = np.cumsum(TAU * freq / sr)
    out = amp * np.sin(phase)
    return out * _envelope(len(out), sr, release=0.3)


def band_noise(duration: float, lo: float, hi: float, seed: int = 0, sr: int = SAMPLE_RATE) -> np.ndarray:
    """White noise restricted to [lo, hi] Hz (sounds like hiss)."""
    rng = np.random.default_rng(seed)
    n = int(duration * sr)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / sr)
    spec[(f < lo) | (f > hi)] = 0
    out = np.fft.irfft(spec, n)
    return out / (np.std(out) or 1.0)


def fft_filter(samples: np.ndarray, gain: Callable[[np.ndarray], np.ndarray], sr: int = SAMPLE_RATE) -> np.ndarray:
    """
    The real thing: Fourier transform -> multiply each frequency by gain(f)
    -> inverse Fourier transform. This is what an EQ does.
    """
    spec = np.fft.rfft(samples)
    f = np.fft.rfftfreq(len(samples), 1 / sr)
    return np.fft.irfft(spec * gain(f), len(samples))
