"""
A synthetic electric guitar, amp and speaker cabinet, in numpy only.

  pluck()      Karplus-Strong string model: a noise burst bouncing around a
               delay line one period long, losing a little treble each trip.
               That alone sounds remarkably like a plucked string.
  riff()       sequences power chords / palm mutes into a riff, double-tracked.
  amp()        tighten lows → boost mids → high-gain clipping (tanh). This is
               where new harmonics are born.
  cab_ir()     a 4x12-style cabinet as an impulse response, built from its
               frequency response with a minimum-phase transform.
  convolve()   apply the cab (FFT convolution).

All the tone shaping is done as gain curves in the frequency domain, which
is the point of the lesson: every guitar effect is a Fourier operation.
"""
from __future__ import annotations

import numpy as np

SR = 44_100


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------
NOTE_INDEX = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5,
              "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(name: str) -> int:
    """'E2' -> 40 (equal temperament, A4 = 440 Hz = 69)."""
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE_INDEX[pitch]


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def power_chord(root: str) -> list[float]:
    """Root, fifth, octave: the classic two-finger metal shape."""
    m = midi(root)
    return [hz(m), hz(m + 7), hz(m + 12)]


def major_chord(root: str) -> list[float]:
    """Root, major third, fifth, octave."""
    m = midi(root)
    return [hz(m), hz(m + 4), hz(m + 7), hz(m + 12)]


# ---------------------------------------------------------------------------
# Frequency-domain gain curves (magnitude only)
# ---------------------------------------------------------------------------
def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def from_db(d):
    return 10 ** (np.asarray(d, float) / 20)


def highpass(f, fc, order=2):
    r = (np.asarray(f, float) / fc) ** order
    return r / np.sqrt(1 + r ** 2)


def lowpass(f, fc, order=2):
    return 1 / np.sqrt(1 + (np.asarray(f, float) / fc) ** (2 * order))


def bell(f, f0, gain_db, width_oct=1.0):
    """Peaking EQ: a bump (or dip) of gain_db centred on f0, width in octaves."""
    x = np.log2(np.maximum(np.asarray(f, float), 1.0) / f0) / width_oct
    return from_db(gain_db * np.exp(-0.5 * x ** 2))


def filt(x, gain_fn, sr=SR, pad: float = 0.1):
    """
    Zero-phase filtering: FFT → multiply by gain(f) → inverse FFT.
    Padding keeps the FFT's wrap-around from smearing the end into the start.
    """
    p = int(pad * sr)
    xp = np.pad(x, (p, p))
    spec = np.fft.rfft(xp)
    f = np.fft.rfftfreq(len(xp), 1 / sr)
    return np.fft.irfft(spec * gain_fn(f), len(xp))[p:p + len(x)]


def noise_gate(control: np.ndarray, threshold: float = 0.02, release: float = 0.03, sr=SR) -> np.ndarray:
    """
    Gain curve that shuts when the (clean) control signal goes quiet. Metal
    players put one before/after the amp so palm-mutes stop dead.
    """
    c = np.abs(control) / (np.max(np.abs(control)) or 1)
    k = max(1, int(release * sr))
    env = np.convolve(c, np.ones(k) / k, mode="same")
    return np.clip((env - threshold) / threshold, 0, 1) ** 2


# ---------------------------------------------------------------------------
# The string
# ---------------------------------------------------------------------------
def pluck(freq: float, dur: float, t60: float = 3.0, brightness: float = 0.7,
          seed: int | None = None, sr: int = SR, pick_pos: float = 0.13,
          pickup_pos: float | None = 0.08) -> np.ndarray:
    """
    Karplus-Strong plucked string.
    t60: seconds for the note to fall by 60 dB. brightness 0..1 = pick attack.
    pick_pos / pickup_pos: where along the string (0 = bridge, 1 = nut) it is
    picked and heard. Both act as comb filters: harmonics with a node at that
    point are missing, which is a big part of why a bridge pickup sounds the
    way it does. Vectorised one period at a time, so it is fast.
    """
    rng = np.random.default_rng(seed)
    N = max(2, int(round(sr / freq - 0.5)))       # averaging filter adds half a sample
    n = int(dur * sr)
    exc = rng.uniform(-1, 1, N)
    a = 1 - brightness                             # darker pick = smoother burst
    for _ in range(2):                             # two passes: a rounder, less clicky pick
        for i in range(1, N):
            exc[i] = (1 - a) * exc[i] + a * exc[i - 1]
    exc -= exc.mean()
    if pick_pos:
        exc = exc - np.roll(exc, max(1, int(round(pick_pos * N))))
    rho = 10 ** (-3 / (t60 * freq))                # loss per round trip
    y = np.zeros(n + N + 1)
    y[:N] = exc
    for start in range(N, len(y), N):
        idx = np.arange(start, min(start + N, len(y)))
        y[idx] = 0.5 * rho * (y[idx - N] + y[idx - N - 1])
    y = y[:n]
    if pickup_pos:
        d = max(1, int(round(pickup_pos * N)))
        y = y - np.concatenate([np.zeros(d), y[:-d]])
    return y


def strum(freqs, dur, mute=False, seed=0, spread=0.006, detune_cents=0.0, sr=SR):
    """Several strings, down-strummed `spread` seconds apart."""
    out = np.zeros(int(dur * sr))
    for i, f in enumerate(freqs):
        f = f * 2 ** (detune_cents / 1200)
        if mute:   # palm mute: short, dark, punchy
            s = pluck(f, dur, t60=0.18, brightness=0.45, seed=seed * 31 + i, sr=sr)
        else:
            s = pluck(f, dur, t60=3.0, brightness=0.75, seed=seed * 31 + i, sr=sr)
        d = int(i * spread * sr)
        out[d:] += s[: len(out) - d]
    return out


# ---------------------------------------------------------------------------
# The amp
# ---------------------------------------------------------------------------
def amp(x: np.ndarray, gain: float = 28.0, bias: float = 0.03, tight_hz: float = 90.0,
        mid_hz: float = 900.0, mid_db: float = 7.0, sr: int = SR) -> np.ndarray:
    """
    A classic two-stage high-gain amp:
      1. tighten the lows and push the mids (like a boost pedal in front)
      2. preamp: hard clipping (tanh). A small bias makes it slightly
         asymmetric, like a valve, adding some even harmonics.
      3. smooth the fizz a little between stages
      4. power amp: a second, gentler squash that rounds everything off
    """
    x = x / (np.max(np.abs(x)) or 1)
    pre = filt(x, lambda f: highpass(f, tight_hz, 1) * bell(f, mid_hz, mid_db, 1.3), sr)
    stage1 = np.tanh(gain * (pre + bias)) - np.tanh(gain * bias)
    stage1 = filt(stage1, lambda f: lowpass(f, 7000, 1) * highpass(f, 60, 1), sr)
    return np.tanh(1.8 * stage1) / np.tanh(1.8)


def clip(x, gain, bias=0.0):
    """
    The bare clipping curve. `bias` shifts the operating point (an input
    offset), like a valve biased off-centre: the wave then clips sooner on
    one side, its high and low parts get unequal widths, and that is what
    creates even harmonics. Normalised so the larger extreme is exactly 1.
    """
    norm = np.maximum(np.abs(np.tanh(gain * (1 + bias))), np.abs(np.tanh(gain * (-1 + bias))))
    return np.tanh(gain * (x + bias)) / norm


# ---------------------------------------------------------------------------
# The speaker cabinet
# ---------------------------------------------------------------------------
def cab_response(f):
    """Magnitude response of a closed-back 4x12 style cab (illustrative)."""
    return (highpass(f, 75, 2) * bell(f, 110, 4, 0.5) * bell(f, 450, -4, 0.7)
            * bell(f, 2500, 4, 0.6) * lowpass(f, 4500, 4))


def cab_ir(length: float = 0.03, sr: int = SR, response=None) -> np.ndarray:
    """
    Turn the cab's frequency response into an impulse response (what you'd
    record by "clapping" into the speaker). Minimum-phase via the real
    cepstrum, so the IR is causal and front-loaded like a real cab.
    """
    n = 8192
    f = np.fft.rfftfreq(n, 1 / sr)
    log_mag = np.log(np.maximum((response or cab_response)(f), 1e-6))
    cep = np.fft.irfft(log_mag, n)
    fold = np.zeros(n)
    fold[0] = cep[0]
    fold[1:n // 2] = 2 * cep[1:n // 2]
    fold[n // 2] = cep[n // 2]
    ir = np.fft.irfft(np.exp(np.fft.rfft(fold)), n)
    ir = ir[: int(length * sr)]
    ir *= np.hanning(2 * len(ir))[len(ir):]         # fade the tail
    return ir / np.max(np.abs(ir))


def convolve(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Convolution done the fast way: multiply spectra (convolution theorem)."""
    n = len(x) + len(h) - 1
    nfft = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(h, nfft), nfft)[:n]
    return y[: len(x)]


# ---------------------------------------------------------------------------
# Full rigs
# ---------------------------------------------------------------------------
def double_tracked(render, takes=(0, 1), offsets=(0.0, 0.007), detunes=(-4.0, 4.0), sr=SR):
    """Two performances, slightly apart in time and tuning: the 'wall of guitars' trick."""
    parts = []
    for take, off, det in zip(takes, offsets, detunes):
        y = render(take, det)
        y = np.concatenate([np.zeros(int(off * sr)), y])
        parts.append(y)
    n = max(len(p) for p in parts)
    return sum(np.pad(p, (0, n - len(p))) for p in parts)


DEFAULT_AMP = None   # set to an AmpModel (see common/amps.py) to change every metal sound at once


def metal_rig(di: np.ndarray, gain=28.0, use_cab=True, post_eq=None, gate=True, sr=SR, amp_model=None) -> np.ndarray:
    model = amp_model or DEFAULT_AMP
    if model is not None:
        return model(di, use_cab=use_cab, gate=gate, post_eq=post_eq, sr=sr)
    y = amp(di, gain=gain, sr=sr)
    if gate:
        y = y * noise_gate(di, threshold=0.002, release=0.04, sr=sr)
    if use_cab:
        y = convolve(y, cab_ir(sr=sr))
    if post_eq is not None:
        y = filt(y, post_eq, sr)
    return y


def clean_rig(di: np.ndarray, sr=SR) -> np.ndarray:
    return convolve(di / (np.max(np.abs(di)) or 1), cab_ir(sr=sr))


def avg_spectrum_db(x: np.ndarray, sr: int = SR, nfft: int = 4096, smooth_oct: float = 1 / 6):
    """Average spectrum (Welch) in dB, smoothed over 1/6 octave, as (freqs, dB)."""
    win = np.hanning(nfft)
    frames = [x[i:i + nfft] * win for i in range(0, len(x) - nfft, nfft // 2)]
    mag = np.mean([np.abs(np.fft.rfft(fr)) for fr in frames], axis=0)
    f = np.fft.rfftfreq(nfft, 1 / sr)
    centers = np.geomspace(40, 12000, 240)
    sm = []
    for c in centers:
        lo, hi = c * 2 ** (-smooth_oct / 2), c * 2 ** (smooth_oct / 2)
        band = mag[(f >= lo) & (f <= hi)]
        sm.append(np.sqrt(np.mean(band ** 2)) if len(band) else np.nan)
    sm = np.array(sm)
    good = ~np.isnan(sm)
    return centers[good], db(sm[good])


# ---------------------------------------------------------------------------
# A natural-sounding single strum (no sequencing, no rhythm to sound robotic)
# ---------------------------------------------------------------------------
E5 = ["E2", "B2", "E3"]
E_MAJOR = ["E2", "G#2", "B2", "E3"]


def notes(names):
    return [hz(midi(n)) for n in names]


def natural_strum(freqs, dur: float = 5.0, seed: int = 0, detune_cents: float = 0.0, sr: int = SR) -> np.ndarray:
    """
    One downstroke, let ring. What makes it sound played rather than programmed:
      * strings land 12–22 ms apart, unevenly, and get quieter across the strum
      * each string is a couple of cents out (real tuning is never perfect)
      * each has its own decay, pick position and brightness
      * a slow, tiny pitch drift per string, so the chord "breathes" (gentle beating)
      * a short pick click on every string
    """
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    onset = 0.0
    for i, f in enumerate(freqs):
        cents = detune_cents + rng.normal(0, 2.0)
        s = pluck(f * 2 ** (cents / 1200), dur, t60=rng.uniform(7.0, 9.0),
                  brightness=rng.uniform(0.35, 0.45), seed=seed * 101 + i,
                  pick_pos=rng.uniform(0.11, 0.16), sr=sr)
        drift = 0.00025 * np.sin(2 * np.pi * rng.uniform(0.3, 0.8) * t + rng.uniform(0, 2 * np.pi))
        s = np.interp(t + drift, t, s)
        vel = 1.0 - 0.07 * i + rng.normal(0, 0.03)
        d = int(onset * sr)
        click = rng.standard_normal(int(0.003 * sr)) * np.exp(-np.arange(int(0.003 * sr)) / (0.0008 * sr))
        s[: len(click)] += 0.15 * filt(click, lambda fr: highpass(fr, 2500, 2), pad=0.005)
        out[d:] += vel * s[: n - d]
        onset += rng.uniform(0.012, 0.022)
    fade = int(0.8 * sr)
    out[-fade:] *= np.linspace(1, 0, fade) ** 2
    # pickup tone: a resonant bump around 3.5 kHz, then a roll-off
    return filt(out, lambda fr: bell(fr, 3500, 4, 0.6) * lowpass(fr, 6000, 2), sr)


def pan(x, p):
    """Constant-power pan, p from -1 (left) to +1 (right) → (n, 2)."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1)


def room_ir(length=0.8, seed=3, sr=SR):
    t = np.arange(int(length * sr)) / sr
    rng = np.random.default_rng(seed)
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t / 0.18)[:, None]
    ir[: int(0.012 * sr)] = 0                                    # 12 ms pre-delay
    for c in range(2):
        ir[:, c] = filt(ir[:, c], lambda fr: lowpass(fr, 5000, 1) * highpass(fr, 200, 1), sr, pad=0.01)
    return ir


def add_room(stereo, amount=0.15):
    """Add a small room: `amount` is the reverb's loudness (RMS) relative to the dry sound."""
    ir = room_ir()
    wet = np.stack([convolve(stereo[:, c], ir[:, c]) for c in range(2)], axis=1)
    rms = lambda x: np.sqrt(np.mean(x ** 2)) or 1.0  # noqa: E731
    return stereo + amount * wet * (rms(stereo) / rms(wet))


def strum_stereo(names=E5, process=None, dur=5.0, room=0.15):
    # (no noise gate needed: a single ringing chord should be allowed to fade naturally)
    """Two takes of the strum, panned left/right, each through `process` (DI → sound)."""
    process = process or (lambda di: di)
    takes = [process(natural_strum(notes(names), dur, seed=s, detune_cents=c)) for s, c in ((1, -2.0), (2, 2.0))]
    n = min(len(x) for x in takes)
    takes = [x[:n] / (np.max(np.abs(x[:n])) or 1) for x in takes]
    late = int(0.012 * SR)                                       # the second take lands a hair later
    right = np.concatenate([np.zeros(late), takes[1][:-late]])
    st = pan(takes[0], -0.8) + pan(right, 0.8)
    if room:
        st = add_room(st, room)
    fade = int(0.5 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return st / np.max(np.abs(st))
