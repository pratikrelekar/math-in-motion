"""
Valve amp models in the style of three classic high-gain amps.

These are not circuit-exact replicas. They copy each amp's *structure*,
which is what gives it its character:

  * a chain of 12AX7-like gain stages. Each one inverts the signal and clips
    harder on one side (grid current) than the other (cutoff), which adds even
    harmonics; cascading them gives the high-gain saturation
  * coupling capacitors between stages (high-pass filters). Small ones cut the
    lows before the next stage clips, which is where "tightness" comes from
  * Miller-capacitance roll-off in each stage (low-pass), which tames fizz
  * a passive tone stack (the mid scoop is built into the circuit)
  * a push-pull power amp: a symmetric squash with "sag" (compression when
    you hit it hard), and presence/resonance controls in its feedback loop
  * a speaker cabinet with the right speakers, as an impulse response

All the clipping happens at 4x the sample rate (oversampling). Without it,
the harmonics clipping creates above 22 kHz would fold back down as
inharmonic "aliasing" fizz, the classic tell of a cheap amp sim.

Presets:
  JCM800_STYLE   British 80s: three stages, bright cap, mid-forward, boosted by a TS-style pedal
  EVH5150_STYLE  American high gain: four tight stages, tone stack after the gain, thumping low end
  ENGL_STYLE     German modern: very tight, smooth top, scooped mids and big low punch
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.signal import lfilter, resample_poly

from common import guitar as g

SR = g.SR
OS = 4                                   # oversampling factor for the nonlinear parts


# ---------------------------------------------------------------------------
# Filters (causal, like the real circuit): RBJ biquads and 1st-order RC
# ---------------------------------------------------------------------------
def biquad(kind, f0, sr, q=0.707, gain_db=0.0):
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / sr
    cw, sw = np.cos(w0), np.sin(w0)
    alpha = sw / (2 * q)
    sa = 2 * np.sqrt(A) * alpha
    if kind == "lp":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]; a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "hp":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]; a = [1 + alpha, -2 * cw, 1 - alpha]
    elif kind == "peak":
        b = [1 + alpha * A, -2 * cw, 1 - alpha * A]; a = [1 + alpha / A, -2 * cw, 1 - alpha / A]
    elif kind == "lowshelf":
        b = [A * ((A + 1) - (A - 1) * cw + sa), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sa)]
        a = [(A + 1) + (A - 1) * cw + sa, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sa]
    elif kind == "highshelf":
        b = [A * ((A + 1) + (A - 1) * cw + sa), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sa)]
        a = [(A + 1) - (A - 1) * cw + sa, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sa]
    else:
        raise ValueError(kind)
    b, a = np.array(b), np.array(a)
    return b / a[0], a / a[0]


def rc(kind, f0, sr):
    """First-order RC filter (a coupling cap = 'hp', a Miller/treble roll-off = 'lp')."""
    k = np.tan(np.pi * f0 / sr)
    if kind == "hp":
        return np.array([1, -1]) / (1 + k), np.array([1, (k - 1) / (1 + k)])
    return np.array([k, k]) / (1 + k), np.array([1, (k - 1) / (1 + k)])


def run(x, ba):
    return lfilter(ba[0], ba[1], x)


def eq_chain(x, sr, bands):
    """bands: list of (kind, f0, q, gain_db)."""
    for kind, f0, q, gdb in bands:
        x = run(x, biquad(kind, f0, sr, q, gdb))
    return x


# ---------------------------------------------------------------------------
# Nonlinear blocks
# ---------------------------------------------------------------------------
def triode(x, drive, bias=0.0):
    """
    One 12AX7-like gain stage. Going positive the grid starts conducting and
    clips hard; going negative the valve cuts off more gently. Inverts phase.
    """
    v = drive * x + bias
    y = np.where(v > 0, np.tanh(v), 1.6 * np.tanh(v / 1.6))
    return -y


def diode_clip(x):
    """Soft symmetric clipping, like the diode pair in an overdrive pedal."""
    return x / (1 + np.abs(x) ** 2.5) ** (1 / 2.5)


@dataclass
class Stage:
    drive: float                 # how hard this stage is hit
    hp: float = 20.0             # coupling-cap high-pass in front of it (Hz)
    lp: float = 12000.0          # Miller roll-off after it (Hz)
    bias: float = 0.15           # operating point (asymmetry)
    pre_eq: list = field(default_factory=list)   # e.g. bright cap, cathode bypass shelf


@dataclass
class Boost:
    """Tube-Screamer-style pedal used as a boost: bass cut into the clipper, mid hump, gentle clip."""
    drive: float = 0.15
    level: float = 1.8
    tone_hz: float = 2200.0

    def __call__(self, x, sr):
        shaped = run(x, rc("hp", 720, sr))                    # the famous 720 Hz bass cut
        y = run(x, rc("hp", 100, sr)) * 0.35 + diode_clip((1 + 60 * self.drive) * shaped) * 0.5
        y = run(y, rc("lp", self.tone_hz, sr))
        return self.level * y


@dataclass
class AmpModel:
    name: str
    stages: list
    tone_stack: list             # biquad bands after the preamp
    input_gain: float = 1.0
    boost: Boost | None = None
    power_drive: float = 1.6
    sag: float = 0.3
    presence_db: float = 3.0     # power amp feedback: treble lift around 3.5 kHz
    resonance_db: float = 2.0    # power amp feedback: low thump around 90 Hz
    cab: callable = None
    tight_hz: float = 0.0        # optional input high-pass (some players' secret weapon)

    def preamp(self, di: np.ndarray, sr=SR) -> np.ndarray:
        """Everything before the speaker, oversampled. Returns a signal at `sr`."""
        x = di / (np.max(np.abs(di)) or 1)
        hs = sr * OS
        x = resample_poly(x, OS, 1)
        if self.tight_hz:
            x = run(x, biquad("hp", self.tight_hz, hs))
        if self.boost is not None:
            x = self.boost(x, hs)
        x = x * self.input_gain
        for st in self.stages:
            x = run(x, rc("hp", st.hp, hs))
            if st.pre_eq:
                x = eq_chain(x, hs, st.pre_eq)
            x = triode(x, st.drive, st.bias)
            x = run(x, rc("lp", st.lp, hs))
        x = eq_chain(x, hs, self.tone_stack)
        x = self._power_amp(x, hs)
        return resample_poly(x, 1, OS)

    def _power_amp(self, x, sr):
        x = x / (np.max(np.abs(x)) or 1)
        x = eq_chain(x, sr, [("highshelf", 3500, 0.7, self.presence_db), ("peak", 90, 1.0, self.resonance_db)])
        # sag: a slow envelope of how hard the amp is being driven reduces its drive
        a = np.exp(-1 / (0.03 * sr))
        env = lfilter([1 - a], [1, -a], np.abs(x))
        d = self.power_drive / (1 + self.sag * env)
        return np.tanh(d * x + 0.02) - np.tanh(0.02)

    def __call__(self, di: np.ndarray, use_cab=True, gate=True, post_eq=None, sr=SR) -> np.ndarray:
        y = self.preamp(di, sr)
        if gate:
            y = y * g.noise_gate(di, threshold=0.002, release=0.04, sr=sr)
        if use_cab:
            y = g.convolve(y, g.cab_ir(response=self.cab, sr=sr))
        if post_eq is not None:
            y = g.filt(y, post_eq, sr)
        return y / (np.max(np.abs(y)) or 1)


# ---------------------------------------------------------------------------
# Speaker cabinets (close-miked 4x12s), as magnitude responses
# ---------------------------------------------------------------------------
def cab_1960_g12t75(f):
    """British 4x12 with G12T-75-type speakers: scooped-ish, bright upper mids."""
    return (g.highpass(f, 70, 2) * g.bell(f, 100, 3, 0.5) * g.bell(f, 600, -2, 0.8)
            * g.bell(f, 2200, 5, 0.6) * g.bell(f, 3900, -3, 0.25) * g.lowpass(f, 5500, 4))


def cab_v30(f):
    """4x12 with Vintage-30-type speakers: the aggressive 2-3 kHz 'bark'."""
    return (g.highpass(f, 75, 2) * g.bell(f, 110, 4, 0.5) * g.bell(f, 450, -3, 0.7)
            * g.bell(f, 2600, 6, 0.5) * g.bell(f, 4300, -4, 0.25) * g.lowpass(f, 6000, 4))


def cab_v30_tight(f):
    """V30 4x12 in a deep, stiff cabinet: more low punch, slightly darker top."""
    return (g.highpass(f, 70, 2) * g.bell(f, 90, 5, 0.6) * g.bell(f, 500, -3.5, 0.7)
            * g.bell(f, 2500, 4, 0.6) * g.lowpass(f, 5500, 5))


# ---------------------------------------------------------------------------
# Presets
# ---------------------------------------------------------------------------
JCM800_STYLE = AmpModel(
    # Less preamp gain than the others: the crunch comes partly from the power amp,
    # the mids stay forward (shallow tone-stack dip) and the TS-style boost adds a 1 kHz push.
    name="JCM800-style (boosted)",
    boost=Boost(drive=0.2, level=2.4, tone_hz=2500),
    input_gain=1.6,
    stages=[
        Stage(drive=2.5, hp=20, lp=12000, bias=0.2, pre_eq=[("lowshelf", 120, 0.7, 2)]),   # partly bypassed cathode
        Stage(drive=5.0, hp=80, lp=9000, bias=0.2, pre_eq=[("highshelf", 1500, 0.7, 6)]),  # gain knob + bright cap
        Stage(drive=2.5, hp=40, lp=7000, bias=0.15),
    ],
    tone_stack=[("peak", 650, 0.6, -3), ("peak", 1100, 0.9, 3), ("lowshelf", 120, 0.7, -1), ("highshelf", 2500, 0.7, 1)],
    power_drive=2.4, sag=0.45, presence_db=2, resonance_db=0,
    cab=cab_1960_g12t75,
)

EVH5150_STYLE = AmpModel(
    # Four cascaded stages with small coupling caps: lots of gain, tight lows.
    # Tone stack after the gain with a deep low-mid dip, plus strong presence and resonance.
    name="5150-style",
    boost=Boost(drive=0.1, level=1.8, tone_hz=3000),
    input_gain=1.8,
    stages=[
        Stage(drive=3.0, hp=20, lp=15000, bias=0.2, pre_eq=[("lowshelf", 250, 0.7, 4)]),
        Stage(drive=9.0, hp=250, lp=10000, bias=0.2),
        Stage(drive=7.0, hp=300, lp=9000, bias=0.15),
        Stage(drive=5.0, hp=150, lp=8000, bias=0.25),
    ],
    tone_stack=[("peak", 500, 0.6, -7), ("lowshelf", 110, 0.7, 4), ("highshelf", 3500, 0.7, 3)],
    power_drive=2.0, sag=0.2, presence_db=5, resonance_db=4,
    cab=cab_v30,
)

ENGL_STYLE = AmpModel(
    # Very tight (big low cut between stages) but with a huge low end restored after,
    # a deep scoop around 750 Hz and heavy Miller roll-off for a smooth, non-fizzy top.
    name="ENGL-style",
    boost=None,
    input_gain=2.2,
    stages=[
        Stage(drive=3.0, hp=25, lp=14000, bias=0.15),
        Stage(drive=9.0, hp=350, lp=6000, bias=0.15),
        Stage(drive=7.0, hp=300, lp=5500, bias=0.2),
        Stage(drive=3.0, hp=120, lp=5000, bias=0.1),
    ],
    tone_stack=[("peak", 750, 0.7, -8), ("lowshelf", 90, 0.7, 6), ("highshelf", 2800, 0.7, 0)],
    power_drive=1.8, sag=0.15, presence_db=1, resonance_db=5,
    cab=cab_v30_tight,
)

PRESETS = {"jcm800": JCM800_STYLE, "5150": EVH5150_STYLE, "engl": ENGL_STYLE}
