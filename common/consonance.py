"""
The maths of smooth and tense note combinations (Lesson 3), kept apart from the drawing code.

Three ideas:

1. Beats. Two pure tones a little apart add up to one tone at their average pitch whose
   loudness swells and fades |f1 - f2| times a second:
       sin(2*pi*f1*t) + sin(2*pi*f2*t) = 2*cos(pi*(f1 - f2)*t) * sin(pi*(f1 + f2)*t)

2. Roughness. When the beating is fast (roughly 15 to 100 Hz near A4) the ear hears it as
   roughness. Plomp & Levelt (1965) measured how unpleasant pairs of pure tones sound;
   Sethares (1993) fitted their curve with a difference of two exponentials:
       d(x) = a1 * a2 * (exp(-b1 * s * x) - exp(-b2 * s * x)),   s = D_STAR / (S1 * f_min + S2)
   where x = |f2 - f1|. The s factor widens the curve for higher notes, the way the ear's
   critical bands widen.

3. Harmonicity. Real notes have partials at f, 2f, 3f, ... Add up d(.) over every pair of
   partials of two notes and you get a dissonance curve whose dips sit at simple ratios
   (6/5, 5/4, 4/3, 3/2, 5/3, 2/1). Two notes in ratio p/q (lowest terms) share the
   common period q / f_low: the combined wave repeats at gcd(f1, f2).
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

TAU = 2 * np.pi

# Sethares (1993) constants for the Plomp-Levelt curve
B1, B2 = 3.5, 5.75
D_STAR = 0.24
S1, S2 = 0.021, 19.0


def scale(f_min):
    """The s factor: how wide the roughness hump is for a pair whose lower tone is f_min."""
    return D_STAR / (S1 * np.asarray(f_min, float) + S2)


def roughness(f1, f2, a1=1.0, a2=1.0):
    """Sethares' roughness of two pure tones (vectorised)."""
    f1, f2 = np.asarray(f1, float), np.asarray(f2, float)
    x = np.abs(f2 - f1)
    s = scale(np.minimum(f1, f2))
    return a1 * a2 * (np.exp(-B1 * s * x) - np.exp(-B2 * s * x))


def peak_gap(f_min) -> float:
    """Frequency gap (Hz) at which two pure tones sound roughest: where d'(x) = 0."""
    return float(np.log(B2 / B1) / ((B2 - B1) * scale(f_min)))


def critical_band(f):
    """Zwicker & Terhardt (1980) critical bandwidth in Hz, the band Plomp & Levelt compared to."""
    f = np.asarray(f, float)
    return 25 + 75 * (1 + 1.4 * (f / 1000) ** 2) ** 0.69


def partials(f0: float, n: int = 6, decay: float = 0.88):
    """A harmonic note: frequencies f0, 2f0, ... and gently falling amplitudes."""
    k = np.arange(1, n + 1)
    return f0 * k, decay ** (k - 1)


def dissonance_curve(f0: float, ratios, n: int = 6, decay: float = 0.88):
    """
    Total roughness between a harmonic note at f0 and another at r*f0, for each r.
    D(r) = sum_i sum_j a_i a_j d(f_i, r f_j)   (the roughness inside each note is constant, so left out)
    """
    fa, aa = partials(f0, n, decay)
    r = np.asarray(ratios, float)
    fb = r[:, None] * fa[None, :]                               # (R, n)
    d = roughness(fa[None, :, None], fb[:, None, :], aa[None, :, None], aa[None, None, :])
    return d.sum(axis=(1, 2))


def local_minima(xs, ys):
    i = np.where((ys[1:-1] < ys[:-2]) & (ys[1:-1] < ys[2:]))[0] + 1
    return xs[i], ys[i]


def common_period(f1: float, f2: float, max_den: int = 64):
    """For two frequencies in a simple ratio p/q: (p, q, shared fundamental, shared period in seconds)."""
    fr = Fraction(f2 / f1).limit_denominator(max_den)
    f_common = f1 / fr.denominator
    return fr.numerator, fr.denominator, f_common, 1 / f_common


INTERVALS = [  # name, just ratio, equal-tempered semitones
    ("unison", Fraction(1, 1), 0),
    ("minor second", Fraction(16, 15), 1),
    ("major second", Fraction(9, 8), 2),
    ("minor third", Fraction(6, 5), 3),
    ("major third", Fraction(5, 4), 4),
    ("perfect fourth", Fraction(4, 3), 5),
    ("tritone", Fraction(45, 32), 6),
    ("perfect fifth", Fraction(3, 2), 7),
    ("minor sixth", Fraction(8, 5), 8),
    ("major sixth", Fraction(5, 3), 9),
    ("minor seventh", Fraction(9, 5), 10),
    ("major seventh", Fraction(15, 8), 11),
    ("octave", Fraction(2, 1), 12),
]


def cents(ratio: float) -> float:
    return 1200 * np.log2(ratio)


# ---------------------------------------------------------------------------
# audio
# ---------------------------------------------------------------------------
def harmonic_tone(freq, dur, sr=44_100, n=6, decay=0.88, freq_end=None):
    """A note with harmonics; if freq_end is given the pitch glides (phase integrated, click-free)."""
    t_n = int(dur * sr)
    f = np.linspace(freq, freq if freq_end is None else freq_end, t_n)
    phase = np.cumsum(TAU * f / sr)
    out = np.zeros(t_n)
    for k in range(1, n + 1):
        out += decay ** (k - 1) * np.sin(k * phase)
    return out


def pure_glide(freq, dur, sr=44_100, freq_end=None):
    t_n = int(dur * sr)
    f = np.linspace(freq, freq if freq_end is None else freq_end, t_n)
    return np.sin(np.cumsum(TAU * f / sr))


def fade(x, sr=44_100, a=0.03, r=0.25):
    env = np.ones(len(x))
    na, nr = int(a * sr), int(r * sr)
    env[:na] = np.linspace(0, 1, na)
    env[-nr:] = np.minimum(env[-nr:], np.linspace(1, 0, nr))
    return x * env


if __name__ == "__main__":
    for f in (220, 440, 880):
        print(f"f={f}: roughest gap {peak_gap(f):.1f} Hz, critical band {critical_band(f):.0f} Hz, "
              f"ratio {peak_gap(f) / critical_band(f):.2f}")
    r = np.linspace(1, 2.05, 4000)
    D = dissonance_curve(220, r)
    mx, my = local_minima(r, D)
    for x, y in zip(mx, my):
        fr = Fraction(x).limit_denominator(16)
        print(f"  dip at {x:.4f} ≈ {fr} (D={y:.3f})")
    for f1, f2 in [(220, 330), (220, 220 * 16 / 15), (220, 220 * 45 / 32), (200, 300)]:
        print(common_period(f1, f2))
    print("ET fifth", 2 ** (7 / 12), cents(1.5) - 700)
