"""
Lesson 2 · The Maths of Metal (Fourier, with distorted guitars)
==============================================================

Every sound here is synthesised in common/guitar.py: a modelled string,
a high-gain amp and a speaker cabinet. What viewers see in each spectrum is
computed from the very audio they hear.

  M1_CleanVsDistorted   hook: one E5 power chord, clean vs through a high-gain amp
  M2_FourierOfTheChord  the Fourier transform, live: finding the notes inside the clean E5
  M2b_LiveSpectrum      what a live spectrum computes: the short-time transform, the Hann window, leakage
  M3_ClippingHarmonics  squashing a wave creates harmonics (odd, then even)
  M3b_WhyOdd            the proof: symmetry, a power series, the square wave; bias; aliasing and oversampling
  M4_PowerChords        why fifths survive distortion and thirds turn to mud
  M4b_WhereTonesLand    intermodulation m f1 + n f2; 3:2 keeps every tone on one family; what listeners report
  M5_ScoopedMids        the classic metal EQ, as a curve on the spectrum
  M6_CabSim             a speaker cab = an impulse response = a spectrum to multiply
  M6b_Biquads           inside the tone knobs: the biquad filter and the peaking-EQ formula
  M6c_InSymbols         the lesson in five equations
  M7_Recap

    manimgl lessons/metal/maths_of_metal.py M4_PowerChords -w
    python render.py lessons/metal/maths_of_metal.py --quality high
"""
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common.style import *  # noqa: E402,F403
from common import audio  # noqa: E402
from common import guitar as gtr  # noqa: E402
from common import amps  # noqa: E402
from common.captions import ReadingScene, tex, source_card  # noqa: E402

# The amp every distorted sound in this lesson goes through (see common/amps.py:
# amps.EVH5150_STYLE, amps.JCM800_STYLE, amps.ENGL_STYLE).
gtr.DEFAULT_AMP = amps.ENGL_STYLE

CAP = 0.6
SR = gtr.SR
DIST_COLOR = RED_C
CLEAN_COLOR = BLUE_C
ODD_COLOR = RED_C
EVEN_COLOR = TEAL_C


# ---------------------------------------------------------------------------
# Sounds (cached: several scenes share them)
# ---------------------------------------------------------------------------
def _metal(use_cab=True, scooped=False):
    post = scoop_gain if scooped else None
    return lambda di: gtr.metal_rig(di, use_cab=use_cab, post_eq=post, gate=False)


@lru_cache(None)
def e5_clean():
    """One E5 strum on clean guitars (stereo: two takes, left and right)."""
    return gtr.strum_stereo(gtr.E5, process=gtr.clean_rig)


@lru_cache(None)
def e5_metal(use_cab=True, scooped=False):
    """The same E5 strum through the high-gain amp (stereo)."""
    return gtr.strum_stereo(gtr.E5, process=_metal(use_cab, scooped))


@lru_cache(None)
def e5_mono(use_cab=True, scooped=False):
    """One take, mono: what the spectra are computed from."""
    return _metal(use_cab, scooped)(gtr.natural_strum(gtr.notes(gtr.E5), 5.0, seed=1))


def scoop_gain(f):
    """Bass up, mids down, treble up: the 'scooped' metal EQ."""
    return gtr.bell(f, 100, 5, 1.2) * gtr.bell(f, 750, -9, 1.3) * gtr.bell(f, 3000, 4, 1.0)


def chord_audio(names, distorted=True, dur=3.0):
    return gtr.strum_stereo(names, process=_metal() if distorted else gtr.clean_rig, dur=dur)


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def poly_curve(points, color, width=3):
    c = VMobject()
    c.set_points_as_corners(points)
    c.set_stroke(color, width)
    c.set_joint_type("no_joint")
    return c


def waveform(axes, samples, color, n_bins=480, t0=0.0):
    """Min/max envelope of a long recording, drawn as one filled shape."""
    x = samples / (np.max(np.abs(samples)) or 1)
    edges = np.linspace(0, len(x), n_bins + 1).astype(int)
    mx = np.array([x[a:b].max() for a, b in zip(edges[:-1], edges[1:])])
    mn = np.array([x[a:b].min() for a, b in zip(edges[:-1], edges[1:])])
    ts = t0 + (edges[:-1] + edges[1:]) / 2 / SR
    pts = np.vstack([axes.c2p(ts, mx), axes.c2p(ts[::-1], mn[::-1])])
    shape = Polygon(*pts)
    shape.set_fill(color, 0.85).set_stroke(color, 0.5)
    return shape



def log_axes(f_lo, f_hi, y_lo, y_hi, width, height):
    """Axes with a log-frequency x axis that starts at 0 (x = log10(f / f_lo))."""
    ax = make_axes((0, np.log10(f_hi / f_lo)), (y_lo, y_hi), width, height)
    ax.f_lo = f_lo
    ax.fx = lambda f: np.log10(np.asarray(f, float) / f_lo)
    return ax


def cookbook(kind, f0, q, gain_db, f, sr=48000):
    """|H| of an Audio-EQ-Cookbook biquad (Bristow-Johnson), evaluated at frequencies f."""
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / sr
    cw, sw = np.cos(w0), np.sin(w0)
    if kind == "peaking":
        al = sw / (2 * q)
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    elif kind == "lowshelf":                                  # shelf slope S = 1, as Web Audio uses
        al = sw / 2 * np.sqrt(2)
        sA = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) - (A - 1) * cw + sA), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sA)]
        a = [(A + 1) + (A - 1) * cw + sA, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sA]
    else:
        raise ValueError(kind)
    z = np.exp(-2j * np.pi * np.asarray(f, float) / sr)
    return np.abs((b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z))


def spectrum_db(x, sr, nfft=None, window=True):
    n = len(x)
    w = np.sin(np.pi * np.arange(n) / n) ** 2 if window else np.ones(n)
    X = np.abs(np.fft.rfft(x * w, nfft or n))
    return np.fft.rfftfreq(nfft or n, 1 / sr), 20 * np.log10(X / X.max() + 1e-9)


class SpecAxes:
    """
    Log-frequency × dB axes. Internally the axes run from 0 so they sit
    flush bottom-left; p(f, dB) converts real units to screen points.
    """
    TICKS = [50, 100, 200, 500, 1000, 2000, 5000, 10000]
    LABELS = ["50", "100", "200", "500", "1k", "2k", "5k", "10k"]

    def __init__(self, width, height, db_lo, db_hi, f_lo=40, f_hi=12000):
        self.lo, self.db_lo, self.db_hi = np.log10(f_lo), db_lo, db_hi
        self.f_lo, self.f_hi = f_lo, f_hi
        self.axes = make_axes((0, np.log10(f_hi) - self.lo), (0, db_hi - db_lo), width, height)

    def p(self, f, d):
        return self.axes.c2p(np.log10(f) - self.lo, np.asarray(d, float) - self.db_lo)

    def curve(self, f, d, color, width=3):
        d = np.clip(d, self.db_lo, self.db_hi)
        return poly_curve(self.p(f, d), color, width)

    def area(self, f, d, color, opacity=0.35):
        d = np.clip(d, self.db_lo, self.db_hi)
        top = self.p(f, d)
        base = self.p(np.array([f[-1], f[0]]), np.array([self.db_lo, self.db_lo]))
        shape = Polygon(*np.vstack([top, base]))
        shape.set_fill(color, opacity).set_stroke(color, 2.5)
        return shape

    def tick_labels(self, size=16, unit=True):
        g = VGroup()
        for v, s in zip(self.TICKS, self.LABELS):
            if self.f_lo <= v <= self.f_hi:
                g.add(txt(s, size=size, color=MUTED).next_to(self.p(v, self.db_lo), DOWN, buff=0.1))
        if unit:
            g.add(txt("Hz", size=size, color=MUTED).next_to(g[-1], RIGHT, buff=0.15))
        return g


def run_timeline(scene, timeline, trackers):
    """
    Each step: optional caption (CAP s), optional glide of trackers
    ('to': {name: value}, 'dur': s), optional hold (s). Linear glides, so a
    soundtrack planned from the same list stays in sync.
    """
    for step in timeline:
        if step.get("caption"):
            scene.caption(step["caption"], run_time=CAP)
        if step.get("to"):
            scene.play(*[trackers[k].animate.set_value(v) for k, v in step["to"].items()],
                       run_time=step["dur"], rate_func=linear)
        if step.get("hold"):
            scene.wait(step["hold"])


def plan_params(timeline, start: dict, sr=SR):
    """Per-sample parameter arrays matching run_timeline's timing."""
    vals = dict(start)
    pieces = {k: [] for k in vals}

    def hold(d):
        for k in vals:
            pieces[k].append(np.full(int(d * sr), vals[k]))

    for step in timeline:
        if step.get("caption"):
            hold(CAP)
        if step.get("to"):
            n = int(step["dur"] * sr)
            for k in vals:
                end = step["to"].get(k, vals[k])
                pieces[k].append(np.linspace(vals[k], end, n, endpoint=False))
                vals[k] = end
        if step.get("hold"):
            hold(step["hold"])
    return {k: np.concatenate(v) for k, v in pieces.items()}


# ===========================================================================
# M1 · Hook: one E5 chord, clean vs distorted
# ===========================================================================
class M1_CleanVsDistorted(LessonScene):
    def construct(self):
        self.chapter_card("The Maths of Metal",
                          "Distortion, power chords and cab sims, explained with Fourier",
                          kicker="Math in Motion · Lesson 2")

        clean, metal = e5_clean(), e5_metal()
        dur = min(len(clean), len(metal)) / SR
        clean_m, metal_m = clean.mean(axis=1), metal.mean(axis=1)       # mono, for drawing
        top = make_axes((0, dur), (-1.1, 1.1), width=12.4, height=2.2).move_to([0, 2.2, 0])
        bot = make_axes((0, dur), (-1.1, 1.1), width=12.4, height=2.2).move_to([0, -0.9, 0])
        w_clean = waveform(top, clean_m[: int(dur * SR)], CLEAN_COLOR)
        w_metal = waveform(bot, metal_m[: int(dur * SR)], DIST_COLOR)
        l_clean = txt("E5 power chord, clean", size=22, color=CLEAN_COLOR).next_to(top, UP, buff=0.08).align_to(top, LEFT)
        l_metal = txt("the same chord through a high-gain amp", size=22, color=DIST_COLOR).next_to(bot, UP, buff=0.08).align_to(bot, LEFT)

        head = ValueTracker(0.0)

        def playhead(ax):
            return always_redraw(lambda: Line(ax.c2p(head.get_value(), -1.1), ax.c2p(head.get_value(), 1.1))
                                 .set_stroke(INK, 2))

        self.caption("Here's the classic metal chord, an E5 power chord, on a clean electric guitar.")
        self.play(FadeIn(top), FadeIn(l_clean), FadeIn(w_clean, lag_ratio=0.02), run_time=1.0)
        ph = playhead(top)
        self.add(ph)
        self.play_sound(audio.write_wav("m1_clean", clean), gain=-5)
        self.play(head.animate.set_value(dur), run_time=dur, rate_func=linear)
        self.remove(ph)

        self.caption("Now the same chord through a high-gain amp.")
        self.play(FadeIn(bot), FadeIn(l_metal), FadeIn(w_metal, lag_ratio=0.02), run_time=1.0)
        head.set_value(0)
        ph = playhead(bot)
        self.add(ph)
        self.play_sound(audio.write_wav("m1_metal", metal), gain=-6)
        self.play(head.animate.set_value(dur), run_time=dur, rate_func=linear)
        self.remove(ph)
        self.caption("The fading ring became a thick wall that sustains. Where does that crunch come from?", wait=2.5)

        # -- zoom: one ringing E5 chord, clean vs inside the amp (before the speaker) --
        di = gtr.natural_strum(gtr.notes(gtr.E5), 1.5, seed=1)
        inside = gtr.DEFAULT_AMP.preamp(di)                    # inside the amp, before the speaker
        i0, i1 = int(0.6 * SR), int(0.625 * SR)
        z_top = make_axes((0, 25), (-1.1, 1.1), width=5.6, height=2.2).move_to([3.3, 2.2, 0])
        z_bot = make_axes((0, 25), (-1.1, 1.1), width=5.6, height=2.2).move_to([3.3, -0.9, 0])
        ms = np.linspace(0, 25, i1 - i0)
        zc = curve_from_samples(z_top, ms, di[i0:i1] / np.max(np.abs(di[i0:i1])), CLEAN_COLOR, 3)
        zm = curve_from_samples(z_bot, ms, inside[i0:i1] / np.max(np.abs(inside[i0:i1])), DIST_COLOR, 3)
        zl1 = txt("zoomed in: 25 ms of the clean chord", size=18, color=MUTED).next_to(z_top, UP, buff=0.08).align_to(z_top, LEFT)
        zl2 = txt("the same chord inside the amp", size=18, color=MUTED).next_to(z_bot, UP, buff=0.08).align_to(z_bot, LEFT)

        self.caption("Zoom in on one chord: the amp squashes the wave's peaks flat.")
        self.play(
            VGroup(top, w_clean).animate.stretch_to_fit_width(5.6).move_to([-3.3, 2.2, 0]),
            VGroup(bot, w_metal).animate.stretch_to_fit_width(5.6).move_to([-3.3, -0.9, 0]),
            l_clean.animate.next_to([-6.1, 3.3, 0], RIGHT, buff=0),
            l_metal.animate.next_to([-6.1, 0.2, 0], RIGHT, buff=0),
            run_time=1.2,
        )
        self.play(FadeIn(z_top), FadeIn(z_bot), FadeIn(zl1), FadeIn(zl2), ShowCreation(zc), ShowCreation(zm), run_time=1.5)
        self.wait(2.5)
        self.caption("A squashed wave means new frequencies. To see them, we need one tool: the Fourier transform.", wait=2.5)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# M2 · How the Fourier transform hears the chord
# ===========================================================================
class M2_FourierOfTheChord(LessonScene):
    def construct(self):
        # a 100 ms slice of the clean E5, faded in and out at the edges (a "window"),
        # which stops the abrupt cut-off from creating false peaks
        di = gtr.natural_strum(gtr.notes(gtr.E5), 1.0, seed=1)
        T, t0 = 0.1, 0.25
        N = int(T * SR)
        sl = di[int(t0 * SR): int(t0 * SR) + N] * np.hanning(N)
        sl = sl / np.max(np.abs(sl))
        t = np.arange(N) / SR
        ms = t * 1000
        F = np.linspace(0, 400, 1601)
        S = np.abs(np.exp(-2j * np.pi * np.outer(F, t)) @ sl)
        S = S / S.max()
        f = ValueTracker(30.0)
        f_start = 20.0

        W, H, X = 6.2, 1.3, -3.55
        sig_ax = make_axes((0, 100), (-1.15, 1.15), W, H).move_to([X, 2.5, 0])
        probe_ax = make_axes((0, 100), (-1.15, 1.15), W, H).move_to([X, 0.5, 0])
        prod_ax = make_axes((0, 100), (-1.15, 1.15), W, H).move_to([X, -1.5, 0])
        sig_curve = curve_from_samples(sig_ax, ms, sl, CLEAN_COLOR, 2)
        sig_label = txt("100 ms of the clean E5 (faded at the edges)", size=20, color=MUTED)
        sig_label.next_to(sig_ax, UP, buff=0.05).align_to(sig_ax, LEFT)

        tt = np.linspace(0, T, 2400)
        probe_curve = always_redraw(lambda: curve_from_samples(
            probe_ax, tt * 1000, np.cos(2 * np.pi * f.get_value() * tt), PROBE_COLOR, 2))
        probe_num = DecimalNumber(30, num_decimal_places=0, font_size=22, color=PROBE_COLOR)
        probe_num.add_updater(lambda m: m.set_value(round(f.get_value())))
        probe_label = VGroup(txt("test wave at", size=20, color=MUTED), probe_num, txt("Hz", size=20, color=MUTED))
        probe_label.arrange(RIGHT, buff=0.1).next_to(probe_ax, UP, buff=0.05).align_to(probe_ax, LEFT)
        probe_label.add_updater(lambda m: m.arrange(RIGHT, buff=0.1).next_to(probe_ax, UP, buff=0.05).align_to(probe_ax, LEFT))

        prod_label = txt("slice × test wave", size=20, color=MUTED).next_to(prod_ax, UP, buff=0.05).align_to(prod_ax, LEFT)
        n_bars = 200
        centers = (np.arange(n_bars) + 0.5) / n_bars * T
        sl_c = np.interp(centers, t, sl)

        def prod_vals():
            return sl_c * np.cos(2 * np.pi * f.get_value() * centers)

        def upd(m):
            v = prod_vals()
            m.set_data(v, colors=[GOOD_COLOR if x >= 0 else BAD_COLOR for x in v])
        bars = Bars(prod_ax, centers * 1000, prod_vals(), bar_width=W / n_bars * 0.85, opacity=0.8)
        upd(bars)
        bars.add_updater(upd)
        avg_line = always_redraw(lambda: DashedLine(
            prod_ax.c2p(0, 6 * np.mean(sl * np.cos(2 * np.pi * f.get_value() * t))),
            prod_ax.c2p(100, 6 * np.mean(sl * np.cos(2 * np.pi * f.get_value() * t))), dash_length=0.1
        ).set_stroke(INK, 2.5))
        avg_label = txt("average (×6)", size=16, color=INK)
        avg_label.add_updater(lambda m: m.next_to(avg_line, RIGHT, buff=0.1))

        spec_ax = make_axes((0, 400, 50), (0, 1.15, 0.5), width=5.6, height=2.8, with_ticks=True).move_to([3.6, 0.0, 0])
        spec_ticks = axis_labels_for(spec_ax, range(0, 401, 100), [str(v) for v in range(0, 401, 100)])
        spec_x = txt("test frequency (Hz)", size=20, color=MUTED).next_to(spec_ticks, DOWN, buff=0.12)
        spec_y = txt("match score", size=20, color=MUTED).next_to(spec_ax, UP, buff=0.1).align_to(spec_ax, LEFT)

        def trace():
            m = (F >= f_start) & (F <= f.get_value() + 1e-9)
            return curve_from_samples(spec_ax, F[m], S[m], ACCENT, 3) if m.sum() > 1 else VMobject()
        traced = always_redraw(trace)
        dot_mob = always_redraw(lambda: dot(spec_ax.c2p(f.get_value(), np.interp(f.get_value(), F, S)), PROBE_COLOR))

        played = [(gtr.hz(gtr.midi(n)), n[:-1]) for n in gtr.E5]       # 82.4, 123.5, 164.8 Hz
        harmonics = [3 * gtr.hz(40), 4 * gtr.hz(40), 3 * gtr.hz(47)]     # 247, 330, 370 Hz
        peak_labels = VGroup()
        for fq, name in played:
            y = np.interp(fq, F, S)
            peak_labels.add(txt(f"{name} {round(fq)}", size=18, color=SIGNAL_COLOR).next_to(spec_ax.c2p(fq, y), UP, buff=0.08))
        for fq in harmonics:
            y = np.interp(fq, F, S)
            peak_labels.add(txt(f"{round(fq)}", size=18, color=EVEN_COLOR).next_to(spec_ax.c2p(fq, y), UP, buff=0.08))
        legend = VGroup(txt("notes you played", size=18, color=SIGNAL_COLOR), txt("harmonics", size=18, color=EVEN_COLOR))
        legend.arrange(RIGHT, buff=0.4).next_to(spec_x, DOWN, buff=0.25)

        formula = Tex(R"\hat{s}(f) = \int s(t)\, e^{-2\pi i f t}\, dt",
                      t2c={R"\hat{s}(f)": ACCENT, "s(t)": CLEAN_COLOR, R"e^{-2\pi i f t}": PROBE_COLOR}, font_size=42)
        formula.move_to([3.6, 2.85, 0])
        gloss = txt("multiply by a test wave, then add up", size=18, color=MUTED).next_to(formula, DOWN, buff=0.12)

        # -- story -----------------------------------------------------------------
        self.caption("First: how does a computer know which notes are in a sound? The Fourier transform.")
        self.play_sound(audio.write_wav("m2_clean", e5_clean()), gain=-6)
        self.play(FadeIn(sig_ax), FadeIn(sig_label), ShowCreation(sig_curve), run_time=1.5)
        self.wait(1.5)
        self.caption("Take a slice of the clean E5 and a pure 'test wave' at one frequency.")
        self.play(FadeIn(probe_ax), FadeIn(probe_label), FadeIn(probe_curve), run_time=1.0)
        self.wait(1.5)
        self.caption("Multiply them point by point, then average. Here they cancel out: the score is about 0.")
        self.play(FadeIn(prod_ax), FadeIn(prod_label), FadeIn(bars), FadeIn(avg_line), FadeIn(avg_label), run_time=1.2)
        self.wait(2.5)
        self.caption("Now sweep the test frequency and write down every score...")
        self.play(*map(FadeIn, [spec_ax, spec_ticks, spec_x, spec_y, traced, dot_mob]))
        self.play(f.animate.set_value(75), run_time=3, rate_func=linear)
        self.play(f.animate.set_value(82.4), run_time=1.5)
        self.caption("At 82 Hz the test wave lines up with the low E string: mostly green, so the score spikes.")
        self.play(Flash(dot_mob.get_center(), color=ACCENT, flash_radius=0.35))
        self.wait(2.5)
        self.caption("Keep sweeping: every frequency hiding in the chord lights up.")
        self.play(f.animate.set_value(395), run_time=8, rate_func=linear)
        self.caption("The notes you played (E and B, and the higher E), plus harmonics at whole-number multiples.")
        self.play(FadeIn(peak_labels, lag_ratio=0.15), FadeIn(legend))
        self.wait(3)
        self.caption("330 Hz is the loudest: both E strings put a harmonic there.", wait=2.5)
        self.caption("That recipe, multiply by a test wave and then average, is the Fourier transform.")
        self.play(FadeOut(spec_y), Write(formula), run_time=1.5)
        self.play(FadeIn(gloss, shift=0.1 * UP))
        self.wait(2)
        self.caption("Every spectrum in the rest of this video is made exactly this way.", wait=2.5)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# M3 · Clipping creates harmonics
# ===========================================================================

# ===========================================================================
# M2b · What a live spectrum computes
# ===========================================================================
class M2b_LiveSpectrum(ReadingScene):
    def construct(self):
        self.chapter_card("What the live spectrum computes", "The short-time Fourier transform", hold=1.0)
        ts = np.linspace(0, 1, 1200)
        sig = np.exp(-2.2 * ts) * (np.sin(TAU * 18 * ts) + 0.5 * np.sin(TAU * 27 * ts) + 0.25 * np.sin(TAU * 36 * ts + 1))
        ax = make_axes((0, 1), (-1.9, 1.9), 11.5, 2.2).move_to(1.9 * UP)
        wave = curve_from_samples(ax, ts, sig, CLEAN_COLOR, 2)
        pos = ValueTracker(0.1)
        W = 0.16
        def win():
            c = pos.get_value()
            xs = np.linspace(c - W / 2, c + W / 2, 80)
            return curve_from_samples(ax, xs, 1.8 * np.sin(np.pi * (xs - c + W / 2) / W) ** 2, SIGNAL_COLOR, 3)
        wm = always_redraw(win)
        self.caption_during("A note changes as it rings, so a live display doesn't transform the whole recording.",
                            ShowCreation(ax), ShowCreation(wave), run_time=1.2)
        self.caption_during("It takes a short slice, tapers its ends with a window, and transforms that, sliding along.",
                            FadeIn(wm), ApplyMethod(pos.set_value, 0.9, rate_func=linear), run_time=4.0)
        stft = tex(r"X_m[k] = \sum_{n=0}^{N-1} x[n + mH]\, w[n]\, e^{-2\pi i k n/N}, \qquad w[n] = \sin^2\left(\frac{\pi n}{N}\right)", 34).move_to(0.15 * DOWN)
        self.caption_during("Slice m starts at sample mH; w is the taper, a Hann window.", Write(stft), run_time=1.4)
        self.finish_reading()
        wm.clear_updaters()
        self.play(FadeOut(VGroup(ax, wave, wm)), stft.animate.move_to(2.6 * UP), run_time=0.6)

        sr, n = 8000, 512
        x = np.sin(TAU * 1003.7 * np.arange(n) / sr)          # a tone that falls between two bins
        f1, d_rect = spectrum_db(x, sr, 8192, window=False)
        _, d_hann = spectrum_db(x, sr, 8192, window=True)
        keep = (f1 > 500) & (f1 < 1500)
        sx = make_axes((0, 1000), (-90, 5), 10.5, 3.0).move_to(0.35 * DOWN)
        cr = curve_from_samples(sx, f1[keep] - 500, np.maximum(d_rect[keep], -90), DIST_COLOR, 2.2)
        ch = curve_from_samples(sx, f1[keep] - 500, np.maximum(d_hann[keep], -90), PROBE_COLOR, 2.6)
        lr = txt("cut off abruptly", 20, DIST_COLOR).next_to(sx.c2p(120, -18), UP, buff=0.05)
        lh = txt("tapered (Hann)", 20, PROBE_COLOR).next_to(sx.c2p(120, -62), UP, buff=0.05)
        ticks = VGroup(*[txt(lab, 18, MUTED).next_to(sx.c2p(v, -90), DOWN, buff=0.1) for v, lab in ((0, "500 Hz"), (500, "1 kHz"), (1000, "1.5 kHz"))])
        dbl = VGroup(*[txt(f"{v} dB", 16, MUTED).next_to(sx.c2p(0, v), LEFT, buff=0.1) for v in (0, -40, -80)])
        self.caption_during("Why taper? One pure tone, sliced two ways. Cut off abruptly, its energy smears everywhere.",
                            ShowCreation(sx), FadeIn(ticks), FadeIn(dbl), ShowCreation(cr), FadeIn(lr), run_time=1.6)
        self.caption_during("Tapered, the smear ('leakage') falls away fast, at the cost of a slightly wider peak.",
                            ShowCreation(ch), FadeIn(lh), run_time=1.4)
        self.caption("The panels in this lesson use slices of 4,096 samples: about 90 ms, with bins about 11 Hz apart.")
        self.end_scene(stft, sx, cr, ch, lr, lh, ticks, dbl)



class M3_ClippingHarmonics(LessonScene):
    def construct(self):
        F0 = gtr.hz(gtr.midi("E2"))          # 82.4 Hz, the low E string
        gain, bias = ValueTracker(1.0), ValueTracker(0.0)
        trackers = dict(gain=gain, bias=bias)

        # transfer curve ("how the amp squashes")
        tc_ax = make_axes((-1, 1), (-1.1, 1.1), 2.6, 2.6).move_to([-4.7, 1.85, 0])
        xin = np.linspace(-1, 1, 300)
        identity = DashedLine(tc_ax.c2p(-1, -1), tc_ax.c2p(1, 1), dash_length=0.08).set_stroke(MUTED, 1.5)
        tc = always_redraw(lambda: curve_from_samples(
            tc_ax, xin, gtr.clip(xin, gain.get_value(), bias.get_value()), DIST_COLOR, 4))
        tc_title = txt("the amp's squash curve", size=20, color=MUTED).next_to(tc_ax, UP, buff=0.1)
        tc_in = txt("in", size=16, color=MUTED).next_to(tc_ax.c2p(1, 0), DOWN, buff=0.1)
        tc_out = txt("out", size=16, color=MUTED).next_to(tc_ax.c2p(0, 1.1), LEFT, buff=0.1)

        # the wave
        w_ax = make_axes((0, 3), (-1.2, 1.2), 7.8, 2.6).move_to([2.6, 1.85, 0])
        ph = np.linspace(0, 3, 900)
        sine = np.sin(TAU * ph)
        w_in = curve_from_samples(w_ax, ph, sine, GREY_B, 2).set_stroke(opacity=0.5)
        w_out = always_redraw(lambda: curve_from_samples(
            w_ax, ph, gtr.clip(sine, gain.get_value(), bias.get_value()), SIGNAL_COLOR, 4))
        w_title = txt("3 cycles of a pure 82 Hz tone (low E), after the amp", size=20, color=MUTED)
        w_title.next_to(w_ax, UP, buff=0.1).align_to(w_ax, LEFT)

        # harmonic spectrum
        K = 15
        sp_ax = make_axes((0, K + 1, 1), (0, 1.4), 12.4, 2.1, with_ticks=True).move_to([0, -1.65, 0])
        ks = np.arange(1, K + 1)
        one = np.linspace(0, 1, 1024, endpoint=False)

        def harmonics():
            y = gtr.clip(np.sin(TAU * one), gain.get_value(), bias.get_value())
            return 2 * np.abs(np.fft.rfft(y)[1:K + 1]) / len(one)
        colors = [SIGNAL_COLOR] + [ODD_COLOR if k % 2 else EVEN_COLOR for k in ks[1:]]
        bars = Bars(sp_ax, ks, harmonics(), colors=colors, bar_width=0.32)
        bars.add_updater(lambda m: m.set_data(harmonics(), colors=colors))
        k_labels = axis_labels_for(sp_ax, ks, [f"{k}×" for k in ks])
        sp_title = txt("Fourier transform: multiples of the note (1× = 82 Hz, 2× = 165 Hz, ...)", size=20, color=MUTED)
        sp_title.next_to(sp_ax, UP, buff=0.08).align_to(sp_ax, LEFT)
        legend = VGroup(
            VGroup(Square(0.18).set_fill(ODD_COLOR, 1).set_stroke(width=0), txt("odd", size=18, color=ODD_COLOR)).arrange(RIGHT, buff=0.1),
            VGroup(Square(0.18).set_fill(EVEN_COLOR, 1).set_stroke(width=0), txt("even", size=18, color=EVEN_COLOR)).arrange(RIGHT, buff=0.1),
        ).arrange(RIGHT, buff=0.4).next_to(sp_ax, UP, buff=0.08).align_to(sp_ax, RIGHT)

        g_num = DecimalNumber(1, num_decimal_places=0, font_size=26, color=DIST_COLOR)
        g_num.add_updater(lambda m: m.set_value(round(gain.get_value())))
        g_row = VGroup(txt("gain", size=22, color=MUTED), g_num).arrange(RIGHT, buff=0.12)
        g_row.next_to(tc_ax, DOWN, buff=0.15)
        g_row.add_updater(lambda m: m.arrange(RIGHT, buff=0.12).next_to(tc_ax, DOWN, buff=0.15))

        timeline = [
            dict(caption="Feed one pure tone into an amp. Its Fourier transform is a single bar.", hold=3.0),
            dict(caption="Turn up the gain: the curve bends and the wave's peaks get squashed...", to=dict(gain=6.0), dur=3.0, hold=0.5),
            dict(caption="...and new bars appear at 3×, 5×, 7× the note. These are harmonics.", to=dict(gain=25.0), dur=3.0, hold=2.5),
            dict(caption="A perfectly symmetric squash makes only odd harmonics: buzzy, square-wave-like.", hold=3.0),
            dict(caption="Valves are biased off-centre, so one side clips sooner. That adds even harmonics: warmer.",
                 to=dict(bias=0.3), dur=2.5, hold=3.0),
            dict(caption="So distortion isn't random noise: it stacks new notes exactly on top of yours.", hold=3.5),
        ]
        fit_timeline(timeline, [self.voice_duration(i) for i in range(6)], cap_time=CAP)
        params = plan_params(timeline, dict(gain=1.0, bias=0.0))
        n = len(params["gain"])
        t = np.arange(n) / SR
        tone = gtr.clip(0.95 * np.sin(TAU * F0 * t), params["gain"], params["bias"])
        tone *= np.minimum(1, np.minimum(t / 0.05, (t[-1] - t) / 0.3))

        self.play(*map(FadeIn, [tc_ax, identity, tc, tc_title, tc_in, tc_out, g_row,
                                w_ax, w_in, w_out, w_title, sp_ax, k_labels, sp_title, bars]), run_time=1.2)
        self.play_sound(audio.write_wav("m2_gain_sweep", tone), gain=-14, after_voice=False)
        run_timeline(self, timeline[:4], trackers)
        self.add(legend)
        run_timeline(self, timeline[4:], trackers)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


def axis_labels_for(axes, xs, labels, size=16):
    g = VGroup()
    for x, s in zip(xs, labels):
        g.add(txt(s, size=size, color=MUTED).next_to(axes.c2p(x, 0), DOWN, buff=0.12))
    return g


# ===========================================================================
# M4 · Power chords vs thirds (intermodulation)
# ===========================================================================

# ===========================================================================
# M3b · Why an even squash makes only odd harmonics; bias; aliasing
# ===========================================================================
class M3b_WhyOdd(ReadingScene):
    def construct(self):
        self.chapter_card("Why only odd harmonics?", "Symmetry, a power series and a square wave", hold=1.0)
        curve_eq = tex(r"y = \frac{\tanh\left(g\,(x + b)\right)}{\tanh\left(g\,(1 + |b|)\right)}", 40).move_to(2.5 * UP + 3.3 * RIGHT)
        cax = make_axes((-1, 1), (-1.1, 1.1), 3.6, 3.6).move_to(0.6 * UP + 3.6 * LEFT)
        xs = np.linspace(-1, 1, 200)
        curves = VGroup(*[curve_from_samples(cax, xs, np.tanh(g * xs) / np.tanh(g), c, 2.6)
                          for g, c in ((1, GREY_B), (3, CLEAN_COLOR), (12, DIST_COLOR))])
        gl = VGroup(*[txt(f"g = {g}", 18, c) for g, c in ((1, GREY_B), (3, CLEAN_COLOR), (12, DIST_COLOR))]).arrange(DOWN, buff=0.08, aligned_edge=LEFT).next_to(cax, RIGHT, buff=0.15).align_to(cax, DOWN)
        self.caption_during("The squash curve in this lesson is a scaled tanh, with gain g and bias b.",
                            ShowCreation(cax), LaggedStartMap(ShowCreation, curves, lag_ratio=0.3), FadeIn(gl), Write(curve_eq), run_time=1.8)
        self.caption("Low gain barely bends the wave. High gain flattens it towards a square.")
        sym = tex(r"F(-x) = -F(x) \;\Longrightarrow\; y(\theta + \pi) = -\,y(\theta)", 36).move_to(1.1 * UP + 3.3 * RIGHT)
        self.caption_during("With no bias the curve is odd, so half a cycle later the output exactly flips.", Write(sym), run_time=1.2)
        even = tex(r"\sin 2(\theta + \pi) = +\sin 2\theta", 34).next_to(sym, DOWN, buff=0.4)
        self.caption_during("An even harmonic repeats every half cycle instead of flipping, so it can't be in there.", Write(even), run_time=1.2)
        self.finish_reading()
        self.play(FadeOut(VGroup(cax, curves, gl, sym, even)), curve_eq.animate.scale(0.8).move_to(2.85 * UP), run_time=0.5)

        ser = tex(r"\tanh u = u - \frac{u^3}{3} + \frac{2u^5}{15} - \cdots", 38).move_to(1.65 * UP + 3.2 * LEFT)
        tri = tex(r"\sin^3\theta = \frac{3\sin\theta - \sin 3\theta}{4}", 38).move_to(1.65 * UP + 3.2 * RIGHT)
        self.caption_during("Where do the odd ones come from? Expand the curve as a power series...", Write(ser), run_time=1.2)
        self.caption_during("...and the cubic term turns a note into itself plus a new tone at 3f. The u⁵ term adds 5f.", Write(tri), run_time=1.2)
        sq_ax = make_axes((0, TAU * 2), (-1.4, 1.4), 10.5, 2.0).move_to(0.65 * DOWN)
        th = np.linspace(0, TAU * 2, 900)
        nterms = ValueTracker(1)
        def partial():
            k = int(round(nterms.get_value()))
            y = sum(np.sin((2 * j + 1) * th) / (2 * j + 1) for j in range(k)) * 4 / np.pi
            return curve_from_samples(sq_ax, th, y, DIST_COLOR, 2.6)
        pm = always_redraw(partial)
        sqf = tex(r"\text{sq}(\theta) = \frac{4}{\pi}\left(\sin\theta + \frac{\sin 3\theta}{3} + \frac{\sin 5\theta}{5} + \cdots\right)", 34).move_to(2.55 * DOWN)
        nl = always_redraw(lambda: txt(f"odd harmonics: {int(round(nterms.get_value()))}", 20, MUTED).move_to(sq_ax.get_corner(UR) + 0.25 * UP + 1.0 * LEFT))
        self.caption_during("Turn the gain right up and you approach a square wave: every odd harmonic, fading as 1/n.",
                            ShowCreation(sq_ax), FadeIn(pm), FadeIn(nl), Write(sqf), run_time=1.4)
        self.play(ApplyMethod(nterms.set_value, 12, rate_func=linear), run_time=3.0)
        pm.clear_updaters(); nl.clear_updaters()
        bias = tex(r"\text{with bias: } x^2 \text{ term}, \quad \sin^2\theta = \frac{1 - \cos 2\theta}{2}", 36).move_to(2.55 * DOWN)
        self.caption_during("Add a bias and the series gains an x² term, which puts energy at 2f: even harmonics.",
                            ReplacementTransform(sqf, bias), run_time=1.2)
        card = source_card("Pakarinen & Yeh 2009", "Symmetric clipping: odd harmonics. Asymmetric: even and odd.").move_to(1.55 * DOWN)
        self.play(FadeOut(VGroup(sq_ax, pm, nl)), FadeIn(card), run_time=0.6)
        self.finish_reading()
        self.play(FadeOut(VGroup(ser, tri, bias, card, curve_eq)), run_time=0.5)

        # aliasing in a digital amp: hard-squash a high note at 44.1 kHz, with and without oversampling
        from scipy.signal import resample_poly
        f0, sr, dur = 1244.5, 44100, 1.2                      # D#6
        n = np.arange(int(sr * dur))
        naive = np.tanh(12 * np.sin(TAU * f0 * n / sr))
        n8 = np.arange(int(sr * 8 * dur))
        over = resample_poly(np.tanh(12 * np.sin(TAU * f0 * n8 / (sr * 8))), 1, 8)
        fr, dn = spectrum_db(naive[:16384], sr)
        _, do = spectrum_db(over[:16384], sr)
        keep = fr <= 22050
        axs = [make_axes((0, 22050), (-100, 5), 5.4, 2.6).move_to(c) for c in (3.2 * LEFT + 0.35 * UP, 3.2 * RIGHT + 0.35 * UP)]
        harm = [VGroup(*[DashedLine(a.c2p(k * f0, -100), a.c2p(k * f0, 5), dash_length=0.05).set_stroke(ACCENT, 1, 0.45)
                         for k in range(1, 18, 2)]) for a in axs]
        sp = [curve_from_samples(a, fr[keep], np.maximum(d[keep], -100), c, 1.4) for a, d, c in ((axs[0], dn, DIST_COLOR), (axs[1], do, CLEAN_COLOR))]
        heads = [txt(s, 22, c).next_to(a, UP, buff=0.15) for a, s, c in ((axs[0], "squashed at 44.1 kHz", DIST_COLOR), (axs[1], "squashed at 8 × 44.1 kHz, then filtered", CLEAN_COLOR))]
        tk = VGroup(*[txt(s, 16, MUTED).next_to(a.c2p(v, -100), DOWN, buff=0.08) for a in axs for v, s in ((0, "0"), (11025, "11 kHz"), (22050, "22 kHz"))])
        self.caption_during("One catch for digital amps: squashing creates harmonics with no upper limit.",
                            *[ShowCreation(a) for a in axs], FadeIn(tk), run_time=1.0)
        self.caption_during("Above half the sample rate they fold back down, landing between the real harmonics (dashed).",
                            ShowCreation(sp[0]), FadeIn(harm[0]), FadeIn(heads[0]), run_time=1.4)
        y = np.r_[naive / np.abs(naive).max() * 0.5, np.zeros(int(0.4 * sr))]
        self.play_sound(audio.write_wav("m3b_aliased", y, sr), gain=-14, after_voice=False)
        self.wait(1.2)
        self.caption_during("The fix is oversampling: squash at a higher rate, filter, then come back down.",
                            ShowCreation(sp[1]), FadeIn(harm[1]), FadeIn(heads[1]), run_time=1.4)
        self.play_sound(audio.write_wav("m3b_oversampled", over / np.abs(over).max() * 0.5, sr), gain=-14, after_voice=False)
        self.wait(1.2)
        card2 = source_card("Pakarinen & Yeh 2009", "One early commercial modeller squashed at 249.6 kHz, eight times its normal rate.").move_to(2.35 * DOWN)
        self.play(FadeIn(card2), run_time=0.5)
        self.finish_reading()
        self.wait(1.5)
        self.end_scene(*axs, *harm, *sp, *heads, tk, card2)



class M4_PowerChords(LessonScene):
    def construct(self):
        root = gtr.hz(gtr.midi("E2"))           # 82.4 Hz
        fifth = gtr.hz(gtr.midi("E2") + 7)      # 123.5 Hz (B)
        third = gtr.hz(gtr.midi("E2") + 4)      # 103.8 Hz (G#)
        F_MAX = 700

        def spectrum(f2):
            t = np.arange(SR) / SR
            y = gtr.clip(0.5 * np.cos(TAU * root * t) + 0.5 * np.cos(TAU * f2 * t), 8)
            Y = 4 * np.abs(np.fft.rfft(y * np.hanning(SR))) / SR
            f = np.fft.rfftfreq(SR, 1 / SR)
            m = (f >= 15) & (f <= F_MAX)
            return f[m], Y[m]

        f5, s5 = spectrum(fifth)
        f3, s3 = spectrum(third)
        ax = make_axes((0, F_MAX, 100), (0, 1.0), 12.4, 3.2, with_ticks=True).move_to([0, 0.35, 0])
        ticks = axis_labels_for(ax, range(0, F_MAX + 1, 100), [str(v) for v in range(0, F_MAX + 1, 100)])
        unit = txt("Hz", size=16, color=MUTED).next_to(ticks[-1], RIGHT, buff=0.15)
        note = txt("two pure tones through the amp (so you can see every line)", size=18, color=MUTED)
        note.next_to(ax, UP, buff=0.1).align_to(ax, RIGHT)

        clean_bars = Bars(ax, [root, fifth], [0.5, 0.5], colors=[SIGNAL_COLOR, CLEAN_COLOR], bar_width=0.07)
        lab_root = txt("E · 82 Hz", size=20, color=SIGNAL_COLOR).next_to(ax.c2p(root, 0.93), LEFT, buff=0.08)
        lab_fifth = txt("B · 123 Hz", size=20, color=CLEAN_COLOR).next_to(ax.c2p(fifth, 0.93), RIGHT, buff=0.08)
        lab_third = txt("G# · 104 Hz", size=20, color=PURPLE_B).next_to(ax.c2p(third, 0.93), RIGHT, buff=0.08)

        spec5 = curve_from_samples(ax, f5, s5, DIST_COLOR, 2.5)
        spec3 = curve_from_samples(ax, f3, s3, DIST_COLOR, 2.5)

        grid = VGroup(*[DashedLine(ax.c2p(k * root / 2, 0), ax.c2p(k * root / 2, 1.0), dash_length=0.06)
                        .set_stroke(ACCENT, 1.5, opacity=0.45) for k in range(1, int(F_MAX / (root / 2)) + 1)])
        grid_label = txt("lines: every multiple of 41 Hz (the root's family)", size=18, color=ACCENT)
        grid_label.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)

        def peak_callout(f_peak, text, color, peak_h):
            # text sits in the empty upper-right; the arrow reaches down to the peak
            lab = txt(text, size=20, color=color).next_to(ax.c2p(0.33 * F_MAX, 0.72), RIGHT, buff=0)
            arrow = Arrow(lab.get_corner(DL) + 0.05 * DOWN, ax.c2p(f_peak, peak_h + 0.03), buff=0.08)
            arrow.set_color(color)
            return VGroup(arrow, lab)

        diff5 = peak_callout(fifth - root, "123 − 82 = 41 Hz: a deep note an octave below the root", GOOD_COLOR,
                             float(np.interp(fifth - root, f5, s5)))
        diff3 = peak_callout(third - root, "104 − 82 = 21 Hz: not in the family", DIST_COLOR,
                             float(np.interp(third - root, f3, s3)))

        clip = {k: audio.write_wav(f"m3_{k}", v) for k, v in dict(
            power_clean=chord_audio(gtr.E5, distorted=False),
            power_dist=chord_audio(gtr.E5),
            major_dist=chord_audio(gtr.E_MAJOR),
        ).items()}

        self.caption("An E5 power chord is really two notes: E (82 Hz) and the fifth above it, B (123 Hz).")
        self.play_sound(clip["power_clean"], gain=-4)
        self.play(FadeIn(ax), FadeIn(ticks), FadeIn(unit), FadeIn(clean_bars), FadeIn(lab_root), FadeIn(lab_fifth))
        self.wait(2)

        self.caption("Distortion doesn't only add harmonics. It mixes notes, creating sum and difference tones.")
        self.play_sound(clip["power_dist"], gain=-9)
        self.play(FadeIn(note), clean_bars.animate.set_opacity(0.0), ShowCreation(spec5), run_time=2)
        self.wait(1.5)

        self.caption("Now draw a line at every multiple of 41 Hz (half the root): the root's harmonic family.")
        self.play(LaggedStartMap(ShowCreation, grid, lag_ratio=0.05), FadeOut(note), FadeIn(grid_label), run_time=2)
        self.wait(1)
        self.caption("Every new tone lands on a line, even the difference tone below the root.")
        self.play(FadeIn(diff5, shift=0.1 * LEFT))
        self.wait(3)
        self.caption("So the whole chord fuses into one huge, heavy note.", wait=2)

        self.caption("Now swap the B for G# (104 Hz): the major third that gives a normal E major chord its sound.")
        self.play_sound(clip["major_dist"], gain=-9)
        self.play(FadeOut(diff5), FadeOut(lab_fifth), FadeIn(lab_third),
                  Transform(spec5, spec3), run_time=2)
        self.wait(1)
        self.caption("New tones now land between the lines. They clash and beat against each other: mud.")
        self.play(FadeIn(diff3, shift=0.1 * LEFT))
        self.wait(3.5)

        self.caption("That's why metal lives on power chords: under heavy gain, fifths stay clean.")
        self.play_sound(clip["power_dist"], gain=-9)
        self.play(FadeOut(diff3), FadeOut(lab_third), FadeIn(lab_fifth),
                  Transform(spec5, curve_from_samples(ax, f5, s5, DIST_COLOR, 2.5)), run_time=2)
        self.wait(2)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# M5 · Scooped mids: EQ as a curve on the spectrum
# ===========================================================================

# ===========================================================================
# M4b · Where the new tones land
# ===========================================================================
class M4b_WhereTonesLand(ReadingScene):
    def construct(self):
        self.chapter_card("Where the new tones land", "Intermodulation, in one line of algebra", hold=1.0)
        e1 = tex(r"x = a\cos(2\pi f_1 t) + b\cos(2\pi f_2 t), \qquad y = c_1 x + c_2 x^2 + c_3 x^3 + \cdots", 34).move_to(2.6 * UP)
        self.caption_during("Feed two notes through the squash and expand it as a power series.", Write(e1), run_time=1.4)
        e2 = tex(r"\text{every new tone sits at } m f_1 + n f_2 \qquad (m, n \text{ integers})", 36).move_to(1.75 * UP)
        self.caption_during("Multiplying cosines makes sums and differences of their frequencies, at every order.", Write(e2), run_time=1.2)
        self.finish_reading()
        E, B, Gs = 82.41, 123.47, 103.83
        g = E / 2
        def products(f1, f2):
            out = set()
            for m in range(-3, 4):
                for nn in range(-3, 4):
                    if abs(m) + abs(nn) <= 3 and (m, nn) != (0, 0):
                        f = m * f1 + nn * f2
                        if 5 < f < 400:
                            out.add(round(f, 2))
            return sorted(out)
        rows = []
        for k, (f2, name, col) in enumerate(((B, "E + B, the fifth", CLEAN_COLOR), (Gs, "E + G♯, the major third", DIST_COLOR))):
            a = make_axes((0, 400), (0, 1), 12.0, 1.0).move_to((0.15 - 1.75 * k) * UP)
            fam = VGroup(*[Line(a.c2p(j * g, 0), a.c2p(j * g, 1)).set_stroke(ACCENT, 1.4, 0.45) for j in range(1, int(400 / g) + 1)])
            dots = VGroup(*[Dot(a.c2p(f, 0.5), radius=0.065).set_color(col) for f in products(E, f2)])
            lab = txt(name, 22, col).next_to(a, UP, buff=0.08).align_to(a, LEFT)
            rows.append(VGroup(a, fam, dots, lab))
        tk = VGroup(*[txt(f"{v} Hz", 16, MUTED).next_to(rows[1][0].c2p(v, 0), DOWN, buff=0.08) for v in (0, 100, 200, 300, 400)])
        famlab = txt("teal lines: the harmonic family of 41.2 Hz, an octave below the low E", 20, ACCENT).move_to(2.75 * DOWN)
        self.caption_during("For E and B the ratio is 3:2. Every product is (2m + 3n) × 41.2 Hz: all on one family.",
                            FadeIn(rows[0][0]), FadeIn(rows[0][1]), FadeIn(rows[0][3]), LaggedStartMap(FadeIn, rows[0][2], lag_ratio=0.05), FadeIn(famlab), run_time=2.0)
        self.caption_during("For E and G♯, many of the products fall between those lines.",
                            FadeIn(rows[1][0]), FadeIn(rows[1][1]), FadeIn(rows[1][3]), LaggedStartMap(FadeIn, rows[1][2], lag_ratio=0.05), FadeIn(tk), run_time=2.0)
        self.finish_reading()
        self.play(FadeOut(VGroup(*rows, tk, famlab, e2)), run_time=0.5)
        et = VGroup(
            VGroup(tex(r"\text{fifth: } 2^{7/12} \approx 1.4983", 36), txt("0.1% flat of 3/2: products within 0.3 Hz of the family; beats slower than once in 3 s", 22)),
            VGroup(tex(r"\text{major third: } 2^{4/12} \approx 1.2599", 36), txt("0.8% sharp of 5/4: products miss even a finer family by 0.8 to 1.6 Hz; beats once or twice a second", 22)),
        )
        for r in et:
            r.arrange(DOWN, buff=0.15)
        et.arrange(DOWN, buff=0.55).move_to(0.5 * UP)
        self.caption_during("Guitars use equal temperament, so the ratios are not exact. The fifth barely notices.",
                            FadeIn(et[0], shift=0.2 * UP), run_time=1.2)
        self.caption_during("The third does: its new tones beat against each other.", FadeIn(et[1], shift=0.2 * UP), run_time=1.2)
        self.finish_reading()
        self.play(FadeOut(et), FadeOut(e1), run_time=0.5)
        card = source_card("Herbst 2019, Music Perception", "171 listeners rated real guitar chords through valve amps (out of 10)")
        card.move_to(2.4 * UP)
        tab = VGroup(
            VGroup(txt("", 24), txt("power chord", 24, CLEAN_COLOR), txt("major chord", 24, DIST_COLOR)),
            VGroup(txt("clean", 24, MUTED), txt("7.40", 30), txt("7.52", 30)),
            VGroup(txt("heavy distortion", 24, MUTED), txt("6.06", 30), txt("5.61", 30)),
        )
        for r in tab:
            for j, c in enumerate(r):
                c.move_to([(-3.2, 0.6, 3.2)[j], 0, 0])
        tab.arrange(DOWN, buff=0.45).move_to(0.35 * UP)
        self.caption_during("What do listeners hear? Clean, major chords edged power chords slightly.", FadeIn(card), FadeIn(tab[:2]), run_time=1.2)
        self.caption_during("With heavy distortion power chords came out ahead, and the gap grew with distortion.", FadeIn(tab[2]), run_time=1.0)
        self.caption("A real preference, but modest next to how much listeners disagreed: the maths explains a habit, not a law.")
        self.end_scene(card, tab)



class M5_ScoopedMids(LessonScene):
    def construct(self):
        flat = e5_metal()
        scooped = e5_metal(scooped=True)
        f, d = gtr.avg_spectrum_db(e5_mono())
        d = d - d.max()
        eq_db = gtr.db(scoop_gain(f))
        eq = ValueTracker(0.0)

        spec = SpecAxes(12.4, 3.0, -55, 5)
        spec.axes.move_to([0, 1.55, 0])
        eqax = SpecAxes(12.4, 1.5, -12, 12)
        eqax.axes.move_to([0, -1.55, 0])
        ticks = eqax.tick_labels()
        s_title = txt("average spectrum of the distorted E5 (how loud each band is)", size=20, color=MUTED)
        s_title.next_to(spec.axes, UP, buff=0.08).align_to(spec.axes, LEFT)
        e_title = txt("EQ curve", size=20, color=MUTED).next_to(eqax.axes, UP, buff=0.08).align_to(eqax.axes, LEFT)
        zero = DashedLine(eqax.p(40, 0), eqax.p(12000, 0), dash_length=0.08).set_stroke(MUTED, 1.5)
        zero_l = txt("0 dB", size=16, color=MUTED).next_to(zero, LEFT, buff=0.1)

        ghost = spec.curve(f, d, GREY_B, 2).set_stroke(opacity=0.6)
        live = always_redraw(lambda: spec.area(f, d + eq.get_value() * eq_db, DIST_COLOR, 0.35))
        eq_curve = always_redraw(lambda: eqax.curve(f, eq.get_value() * eq_db, INK, 3))
        bands = VGroup(*[txt(s, size=20, color=MUTED).move_to(spec.p(fc, -48)) for s, fc in
                         (("bass", 90), ("mids", 750), ("treble", 4000))])

        self.caption("Here's the Fourier transform of our distorted E5, averaged: how loud each frequency band is.")
        self.play_sound(audio.write_wav("m4_flat", flat), gain=-6)
        self.play(FadeIn(spec.axes), FadeIn(s_title), FadeIn(live), FadeIn(ticks), run_time=1.2)
        self.wait(2.5)
        self.caption("Bass on the left, treble on the right. Each step along the axis doubles the frequency.")
        self.play(FadeIn(bands, lag_ratio=0.3))
        self.wait(2.5)

        self.caption("The famous 'scooped mids' tone is just an EQ curve: boost bass and treble, cut the middle.")
        self.add(ghost)
        self.play(FadeIn(eqax.axes), FadeIn(e_title), FadeIn(zero), FadeIn(zero_l), FadeIn(eq_curve))
        self.play(eq.animate.set_value(1.0), run_time=3)
        self.play_sound(audio.write_wav("m4_scooped", scooped), gain=-6)
        self.wait(4.0)   # let the chord ring out
        self.caption("Same Fourier trick that removes hum, used for style. (Scoop too far and the guitar vanishes in a band mix.)", wait=3.5)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# M6 · Cab sims: impulse responses and the convolution theorem
# ===========================================================================
class M6_CabSim(LessonScene):
    def construct(self):
        raw = e5_metal(use_cab=False)
        cabbed = e5_metal()
        f, d_raw = gtr.avg_spectrum_db(e5_mono(use_cab=False))
        d_raw = d_raw - d_raw.max()
        ir = gtr.cab_ir(response=gtr.DEFAULT_AMP.cab)
        H = np.abs(np.fft.rfft(ir, 1 << 15))
        fH = np.fft.rfftfreq(1 << 15, 1 / SR)
        h_db = gtr.db(np.interp(f, fH, H))
        h_db = h_db - h_db.max() + 4            # display: peak bump of about +4 dB
        mix = ValueTracker(0.0)

        # impulse response (time)
        shown = ir[: int(0.008 * SR)]                    # the action is all in the first few ms
        ir_ax = make_axes((0, 8), (-1.1, 1.1), 4.6, 2.0).move_to([-4.0, 2.25, 0])
        ir_ms = np.arange(len(shown)) / SR * 1000
        ir_curve = curve_from_samples(ir_ax, ir_ms, shown, CLEAN_COLOR, 2)
        ir_title = txt("cab's impulse response (first 8 ms)", size=18, color=MUTED).next_to(ir_ax, UP, buff=0.08).align_to(ir_ax, LEFT)
        # its frequency response
        hax = SpecAxes(6.6, 2.0, -40, 8)
        hax.axes.move_to([2.9, 2.25, 0])
        h_curve = hax.curve(f, h_db, CLEAN_COLOR, 3)
        h_title = txt("its Fourier transform: what the cab does to each frequency", size=18, color=MUTED)
        h_title.next_to(hax.axes, UP, buff=0.08).align_to(hax.axes, LEFT)
        h_ticks = hax.tick_labels(size=14, unit=False)
        arrow = Arrow(ir_ax.get_right(), hax.axes.get_left(), buff=0.15, stroke_width=3).set_color(MUTED)
        ft = txt("Fourier", size=16, color=MUTED).next_to(arrow, UP, buff=0.05)

        # main spectrum
        spec = SpecAxes(12.4, 2.5, -70, 8)
        spec.axes.move_to([0, -1.25, 0])
        s_ticks = spec.tick_labels()
        s_title = txt("E5 spectrum, straight out of the amp", size=20, color=MUTED)
        s_title.next_to(spec.axes, UP, buff=0.08).align_to(spec.axes, LEFT)
        live = always_redraw(lambda: spec.area(f, d_raw + mix.get_value() * h_db, DIST_COLOR, 0.35))
        fizz = Rectangle(width=spec.p(12000, 0)[0] - spec.p(5000, 0)[0], height=2.5)
        fizz.move_to(spec.p(np.sqrt(5000 * 12000), -31)).set_fill(DIST_COLOR, 0.12).set_stroke(width=0)
        fizz_l = txt("fizz", size=22, color=DIST_COLOR).move_to(fizz).shift(0.6 * UP)
        s_title2 = txt("E5 spectrum × cab response (with the cab)", size=20, color=MUTED).move_to(s_title, aligned_edge=LEFT)

        self.caption("Straight out of the amp, distortion is fizzy: look at all that energy above 5 kHz.")
        self.play_sound(audio.write_wav("m5_nocab", raw), gain=-8)
        self.play(FadeIn(spec.axes), FadeIn(s_ticks), FadeIn(s_title), FadeIn(live), run_time=1.2)
        self.play(FadeIn(fizz), FadeIn(fizz_l))
        self.wait(2.5)

        self.caption("A speaker cabinet acts like a filter. Record one click through it: its impulse response.")
        self.play(FadeIn(ir_ax), FadeIn(ir_title), ShowCreation(ir_curve), run_time=1.5)
        self.wait(2)
        self.caption("Its Fourier transform shows what the cab does to every frequency, cutting the fizz.")
        self.play(GrowArrow(arrow), FadeIn(ft), FadeIn(hax.axes), FadeIn(h_title), FadeIn(h_ticks),
                  TransformFromCopy(ir_curve, h_curve), run_time=1.8)
        self.wait(2.5)

        self.caption("Playing through the cab (convolution) = multiplying the two spectra.")
        self.play(mix.animate.set_value(1.0), FadeTransform(s_title, s_title2),
                  FadeOut(fizz), FadeOut(fizz_l), run_time=3)
        self.play_sound(audio.write_wav("m5_cab", cabbed), gain=-6)
        self.wait(4.0)   # let the chord ring out
        self.caption("That's how every amp-sim plugin and IR loader works: transform, multiply, transform back.", wait=3.5)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# M7 · Recap
# ===========================================================================

# ===========================================================================
# M6b · Inside the tone knobs: biquads
# ===========================================================================
class M6b_Biquads(ReadingScene):
    def construct(self):
        self.chapter_card("Inside the tone knobs", "The biquad filter", hold=1.0)
        de = tex(r"y[n] = \frac{b_0 x[n] + b_1 x[n-1] + b_2 x[n-2] - a_1 y[n-1] - a_2 y[n-2]}{a_0}", 36).move_to(2.6 * UP)
        self.caption_during("Most EQ knobs are biquads: each output sample mixes the last three inputs and the last two outputs.",
                            Write(de), run_time=1.4)
        hz = tex(r"H(z) = \frac{b_0 + b_1 z^{-1} + b_2 z^{-2}}{a_0 + a_1 z^{-1} + a_2 z^{-2}}, \qquad z = e^{2\pi i f / f_s}", 36).move_to(1.5 * UP)
        self.caption_during("Its transfer function is the EQ curve: set z to a frequency and read off the gain.", Write(hz), run_time=1.4)
        pk = VGroup(tex(r"A = 10^{G/40}, \quad \omega_0 = \frac{2\pi f_0}{f_s}, \quad \alpha = \frac{\sin\omega_0}{2Q}", 32),
                    tex(r"b_0 = 1 + \alpha A, \ b_1 = -2\cos\omega_0, \ b_2 = 1 - \alpha A, \quad a_0 = 1 + \frac{\alpha}{A}, \ a_1 = -2\cos\omega_0, \ a_2 = 1 - \frac{\alpha}{A}", 28)).arrange(DOWN, buff=0.25).move_to(0.05 * DOWN)
        self.caption_during("A 'mids' knob is a peaking filter, with these coefficients from the Audio EQ Cookbook.", Write(pk), run_time=1.6)
        self.caption("At the centre frequency the gain is exactly A², which is G decibels. Far away it returns to 1.")
        card = source_card("Bristow-Johnson, Audio EQ Cookbook", "W3C Working Group Note; the formulas web browsers use").move_to(1.75 * DOWN)
        self.play(FadeIn(card), run_time=0.5)
        self.finish_reading()
        self.play(FadeOut(VGroup(de, hz, pk, card)), run_time=0.5)

        ax = log_axes(40, 12000, -14, 10, 11.0, 4.0).move_to(0.35 * UP)
        f = np.geomspace(40, 12000, 300)
        X = ax.fx(f)
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(ax.fx(12000), 0), dash_length=0.08).set_stroke(GREY_B, 1)
        tk = VGroup(*[txt(s, 18, MUTED).next_to(ax.c2p(ax.fx(v), -14), DOWN, buff=0.1) for v, s in ((100, "100 Hz"), (1000, "1 kHz"), (10000, "10 kHz"))])
        dbl = VGroup(*[txt(f"{v:+d} dB", 16, MUTED).next_to(ax.c2p(0, v), LEFT, buff=0.1) for v in (-10, 0, 10)])
        G = ValueTracker(0.0)
        parts = [("lowshelf", 90, 0.7, lambda: 5.0, GREY_B), ("peaking", 750, 0.8, lambda: G.get_value(), PROBE_COLOR), ("peaking", 3000, 0.9, lambda: 3.0, GREY_B)]
        each = [always_redraw(lambda k=k, c=c, f0=f0, q=q, gfn=gfn: curve_from_samples(ax, X, 20 * np.log10(cookbook(k, f0, q, gfn(), f)), c, 1.8))
                for k, f0, q, gfn, c in parts]
        total = always_redraw(lambda: curve_from_samples(ax, X, sum(20 * np.log10(cookbook(k, f0, q, gfn(), f)) for k, f0, q, gfn, _ in parts), SIGNAL_COLOR, 3.5))
        lab = always_redraw(lambda: VGroup(txt("mids at 750 Hz:", 22, PROBE_COLOR), DecimalNumber(G.get_value(), num_decimal_places=1, font_size=28).set_color(INK),
                                           txt("dB", 22, MUTED)).arrange(RIGHT, buff=0.12).next_to(ax, UP, buff=0.25))
        self.caption_during("A metal tone stack: a bass shelf, the mids, and a presence peak. Grey: each filter alone.",
                            ShowCreation(ax), FadeIn(zero), FadeIn(tk), FadeIn(dbl), *[FadeIn(e) for e in each], FadeIn(lab), run_time=1.4)
        self.caption_during("Filters in a row multiply, so in decibels their curves add: the yellow total.", FadeIn(total), run_time=1.0)
        self.caption_during("Now scoop the mids.", ApplyMethod(G.set_value, -9.0, rate_func=smooth), run_time=3.0)
        prod = tex(r"H_{\text{rig}}(f) = \prod_i H_i(f)", 38).move_to(2.55 * DOWN)
        self.caption_during("A speaker-cabinet model is the same idea with more filters, or one measured impulse response.", Write(prod), run_time=1.2)
        for m in (*each, total, lab):
            m.clear_updaters()
        self.end_scene(ax, zero, tk, dbl, *each, total, lab, prod)


class M6c_InSymbols(ReadingScene):
    def construct(self):
        lines = VGroup(
            VGroup(txt("An even squash keeps odd harmonics", 24, ACCENT), tex(r"F(-x) = -F(x) \Rightarrow y(\theta + \pi) = -y(\theta)", 32)),
            VGroup(txt("A bias adds even ones", 24, ACCENT), tex(r"\sin^2\theta = \frac{1 - \cos 2\theta}{2}", 32)),
            VGroup(txt("Two notes make new tones", 24, ACCENT), tex(r"m f_1 + n f_2", 32)),
            VGroup(txt("A 3:2 fifth keeps them on one family", 24, ACCENT), tex(r"(2m + 3n)\, g, \quad g = f_1 / 2", 32)),
            VGroup(txt("Every tone stage multiplies", 24, ACCENT), tex(r"H_{\text{rig}}(f) = \prod_i H_i(f)", 32)),
        )
        for k, row in enumerate(lines):
            y = 2.3 - 1.05 * k
            row[0].move_to([-6.3, y, 0], aligned_edge=LEFT)
            row[1].move_to([0.3, y, 0], aligned_edge=LEFT)
        self.caption_during("The whole lesson in five lines.", LaggedStartMap(FadeIn, lines, shift=0.2 * UP, lag_ratio=0.25), run_time=2.4)
        self.wait(3.0)
        self.end_scene(lines)



class M7_Recap(LessonScene):
    def construct(self):
        def card(title, body, graphic):
            box = RoundedRectangle(width=4.0, height=4.6, corner_radius=0.2)
            box.set_fill(GREY_E, 0.5).set_stroke(GREY_B, 1.5)
            content = VGroup(txt(title, size=28, color=ACCENT), graphic,
                             txt(body, size=20, color=INK, alignment="CENTER")).arrange(DOWN, buff=0.35)
            content.set_max_width(3.6).move_to(box)
            return VGroup(box, content)

        ax1 = make_axes((0, 10), (0, 1.1), 3.0, 1.6)
        h = [1.0, 0.12, 0.45, 0.1, 0.3, 0.08, 0.2, 0.06, 0.14]
        c1 = [SIGNAL_COLOR] + [ODD_COLOR if k % 2 else EVEN_COLOR for k in range(2, 10)]
        g1 = VGroup(ax1, Bars(ax1, np.arange(1, 10), h, colors=c1, bar_width=0.2))

        ax2 = make_axes((0, 10), (0, 1.1), 3.0, 1.6)
        g2 = VGroup(ax2, *[DashedLine(ax2.c2p(k, 0), ax2.c2p(k, 1.1), dash_length=0.05).set_stroke(ACCENT, 1, 0.5)
                           for k in range(1, 10)],
                    Bars(ax2, [1, 2, 3, 4, 5, 6, 8], [0.4, 0.9, 0.85, 0.3, 0.35, 0.25, 0.2], colors=[DIST_COLOR] * 7, bar_width=0.12))

        sa = SpecAxes(3.0, 1.6, -40, 8)
        ff = np.geomspace(40, 12000, 200)
        g3 = VGroup(sa.axes, sa.curve(ff, gtr.db(gtr.DEFAULT_AMP.cab(ff)) + 4, CLEAN_COLOR, 3))

        cards = VGroup(
            card("Distortion", "Squashing a wave adds\nharmonics: new notes\nstacked on yours", g1),
            card("Power chords", "A fifth's new tones fit the\nroot's family. A third's\ndon't: mud", g2),
            card("Tone = Fourier", "EQ, scooped mids and cab\nsims all reshape the\nspectrum", g3),
        ).arrange(RIGHT, buff=0.45).shift(0.35 * UP)

        self.caption("Three things your amp is secretly calculating.")
        self.play(LaggedStartMap(FadeIn, cards, shift=0.3 * UP, lag_ratio=0.3), run_time=2.5)
        self.wait(4)
        self.caption("Every knob on your rig is a hand on the spectrum. Now you know what it's grabbing.", wait=3)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)
