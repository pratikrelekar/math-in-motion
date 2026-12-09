"""
The maths behind Lesson 4 (brightness, tempo, bass and the myths), kept apart from the drawing code.

  spectral centroid    c = sum_k f_k |X_k| / sum_k |X_k|      the spectrum's balance point ("brightness")
  tempo                120 beats per minute = 2 Hz; found by autocorrelating the onset envelope:
                       R(tau) = sum_t o(t) o(t + tau), tempo = 60 / tau*  (tau* = first strong peak)
  wavelength           lambda = c / f, with c = 343 m/s in air: bass waves are metres long
  cents                1200 * log2(f2 / f1): 440 vs 432 Hz is about 32 cents, a third of a semitone
  binaural beats       left ear f, right ear f + d: no beating in the air, the brain reports d Hz
"""
from __future__ import annotations

import numpy as np

TAU = 2 * np.pi
SR = 44_100
SPEED_OF_SOUND = 343.0


# ---------------------------------------------------------------------------
# brightness
# ---------------------------------------------------------------------------
def centroid_of_partials(freqs, amps) -> float:
    freqs, amps = np.asarray(freqs, float), np.abs(np.asarray(amps, float))
    return float((freqs * amps).sum() / amps.sum())


def spectral_centroid(x, sr=SR, f_lo=20.0, f_hi=12_000.0) -> float:
    """Magnitude-weighted mean frequency of a sound (Hann-windowed FFT over the whole clip)."""
    x = np.asarray(x, float)
    if x.ndim == 2:
        x = x.mean(axis=1)
    X = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f = np.fft.rfftfreq(len(x), 1 / sr)
    m = (f >= f_lo) & (f <= f_hi)
    return float((f[m] * X[m]).sum() / X[m].sum())


def harmonic_note(f0, n, decay, dur, sr=SR):
    t = np.arange(int(dur * sr)) / sr
    out = sum(decay ** k * np.sin(TAU * f0 * (k + 1) * t) for k in range(n))
    return out


# ---------------------------------------------------------------------------
# tempo
# ---------------------------------------------------------------------------
def drum_pattern(bpm, bars=2, sr=SR, seed=3):
    """A plain rock beat: kick on 1 and 3, snare on 2 and 4, hi-hat on every eighth note."""
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    n = int(bars * 4 * beat * sr) + sr // 2
    out = np.zeros(n)
    onsets = []                                         # (time, strength)

    def add(sig, t0, gain):
        i = int(t0 * sr)
        j = min(n, i + len(sig))
        out[i:j] += gain * sig[: j - i]

    tk = np.arange(int(0.35 * sr)) / sr
    kick = np.sin(TAU * np.cumsum(50 + 90 * np.exp(-tk * 30)) / sr) * np.exp(-tk * 9)
    ts = np.arange(int(0.22 * sr)) / sr
    snare = (rng.standard_normal(len(ts)) * 0.6 + np.sin(TAU * 190 * ts)) * np.exp(-ts * 18)
    th = np.arange(int(0.05 * sr)) / sr
    noise = rng.standard_normal(len(th))
    hat = np.diff(np.concatenate([[0], noise])) * np.exp(-th * 70)

    for b in range(bars * 4):
        t0 = b * beat
        if b % 2 == 0:
            add(kick, t0, 1.0); onsets.append((t0, 1.0))
        else:
            add(snare, t0, 0.55); onsets.append((t0, 0.8))
        for e in (0, 0.5):
            add(hat, t0 + e * beat, 0.25); onsets.append((t0 + e * beat, 0.3))
    return out, onsets


def onset_envelope(onsets, dur, rate=200):
    """The onset strength as a function of time, sampled at `rate` Hz (short smooth bumps)."""
    t = np.arange(int(dur * rate)) / rate
    o = np.zeros_like(t)
    for t0, s in onsets:
        o += s * np.exp(-0.5 * ((t - t0) / 0.012) ** 2)
    return t, o


def autocorrelation(o, max_lag):
    o = o - o.mean()
    r = np.array([np.dot(o[: len(o) - k], o[k:]) for k in range(max_lag)])
    return r / r[0]


def tempo_from_autocorr(r, rate=200, lo_bpm=40, hi_bpm=200):
    lags = np.arange(len(r)) / rate
    ok = (lags >= 60 / hi_bpm) & (lags <= 60 / lo_bpm)
    k = np.argmax(np.where(ok, r, -np.inf))
    return 60 / lags[k], lags[k]


# ---------------------------------------------------------------------------
# bass, tuning, binaural
# ---------------------------------------------------------------------------
def wavelength(f):
    return SPEED_OF_SOUND / np.asarray(f, float)


def cents(f2, f1):
    return 1200 * np.log2(np.asarray(f2, float) / f1)


def binaural(f, d, dur, sr=SR):
    """Stereo: left ear f, right ear f + d."""
    t = np.arange(int(dur * sr)) / sr
    return np.stack([np.sin(TAU * f * t), np.sin(TAU * (f + d) * t)], axis=1)


if __name__ == "__main__":
    for decay, n in [(0.45, 8), (0.9, 8)]:
        fs = 220 * np.arange(1, n + 1)
        print(f"decay {decay}: centroid {centroid_of_partials(fs, decay ** np.arange(n)):.0f} Hz")
    x, ons = drum_pattern(120)
    t, o = onset_envelope(ons, len(x) / SR)
    r = autocorrelation(o, 300)
    print("tempo estimate", tempo_from_autocorr(r))
    print("wavelengths", {f: round(float(wavelength(f)), 2) for f in (40, 100, 1000, 4000)})
    print("432 vs 440:", float(cents(440, 432)), "cents")
