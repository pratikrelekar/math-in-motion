"""
Signal maths shared by the lessons, kept separate from the drawing code so
it can be unit-tested and reused (e.g. for the web version of a lesson).

A signal here is a list of Tone(freq, amp, phase): a sum of cosines.
That is exactly what a Fourier series is, which makes the spectrum of
every signal we draw known *exactly*, with no guesswork.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Iterable

import numpy as np

TAU = 2 * np.pi

# numpy >= 2 renamed trapz -> trapezoid
_trapz = getattr(np, "trapezoid", None) or np.trapz


@dataclass(frozen=True)
class Tone:
    freq: float          # Hz (or "cycles per window" in display units)
    amp: float = 1.0
    phase: float = 0.0   # radians

    def scaled(self, gain: float) -> "Tone":
        return replace(self, amp=self.amp * gain)


def synth(tones: Iterable[Tone], t: np.ndarray) -> np.ndarray:
    """Evaluate a sum of cosines at times t (vectorised)."""
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(t)
    for tone in tones:
        out += tone.amp * np.cos(TAU * tone.freq * t + tone.phase)
    return out


def match_score(signal: np.ndarray, t: np.ndarray, f: float) -> float:
    """
    The heart of the Fourier transform at one frequency f:
    average of signal(t) * e^{-2 pi i f t}, scaled so a pure tone of
    amplitude A scores A.
    """
    T = t[-1] - t[0]
    probe = np.exp(-1j * TAU * f * t)
    return float(2 * np.abs(_trapz(signal * probe, t)) / T)


def score_curve(signal: np.ndarray, t: np.ndarray, freqs: np.ndarray) -> np.ndarray:
    """match_score for many frequencies at once (vectorised)."""
    T = t[-1] - t[0]
    probes = np.exp(-1j * TAU * np.outer(freqs, t))
    return 2 * np.abs(_trapz(signal[None, :] * probes, t, axis=1)) / T


def smoothstep(x, x0, x1):
    """0 below x0, 1 above x1, smooth in between."""
    s = np.clip((np.asarray(x, float) - x0) / (x1 - x0), 0, 1)
    return s * s * (3 - 2 * s)


def band_gain(lo_start: float, lo_end: float, hi_start: float, hi_end: float) -> Callable:
    """An EQ curve: high-pass between lo_start..lo_end, low-pass between hi_start..hi_end."""
    def g(f):
        return smoothstep(f, lo_start, lo_end) * (1 - smoothstep(f, hi_start, hi_end))
    return g
