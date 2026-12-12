"""
Lesson 1 · The Fourier Transform → Sound Engineering
====================================================

Story arc (one scene per "section", like an MLU-Explain article):

  S1_WhatIsSound          sound = air pressure wave; frequency & amplitude
  S2_ChordIsASum          a chord is just pure waves added together
  S3_FrequencyDetector    the Fourier transform as "multiply & average"
  S3b_EulerAndShift       why e and i: one symbol, two test waves; a delay can't change the spectrum
  S3c_Sampling            samples, the DFT, Shannon's sampling theorem, aliasing (with real aliased sound)
  S3d_FFTAndResolution    the FFT's even/odd split (N log N), and why sharp pitch costs listening time
  S4_CleaningARecording   APPLICATION 1: EQ / noise removal (hum + hiss)
  S4b_Convolution         filtering = multiplying spectra = adding delayed copies (convolution theorem)
  S5_Compression          APPLICATION 2: keep the big frequencies (MP3 idea)
  S5b_InSymbols           Parseval's theorem, then the whole lesson in five equations
  S6_Recap                three take-aways

Render one scene (from the repo root):
    manimgl lessons/fourier/fourier_sound.py S3_FrequencyDetector -w
Preview interactively (opens a window):
    manimgl lessons/fourier/fourier_sound.py S3_FrequencyDetector
Render everything and stitch one video:
    python render.py lessons/fourier/fourier_sound.py --quality high
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # make `common` importable

import numpy as np
from manimlib import *  # noqa: E402,F403

from common.style import *  # noqa: E402,F403
from common.signals import Tone, synth, score_curve, band_gain  # noqa: E402
from common import audio  # noqa: E402
from common.captions import ReadingScene, tex, source_card  # noqa: E402


# ---------------------------------------------------------------------------
# Shared data for the lesson
# ---------------------------------------------------------------------------
# A C-major chord. Its notes are in the ratio 4 : 5 : 6, so in a window of
# 1/65.4 s (≈15 ms) they complete exactly 4, 5 and 6 cycles. The drawings are
# therefore true to scale in time, not just "illustrative".
HZ_PER_CYCLE = 65.4
WINDOW_MS = 1000 / HZ_PER_CYCLE
CHORD = [Tone(4, 1.0), Tone(5, 0.8), Tone(6, 0.6)]           # display units
CHORD_NAMES = ["C", "E", "G"]
CHORD_HZ = [round(t.freq * HZ_PER_CYCLE) for t in CHORD]     # 262, 327, 392
CHORD_AUDIO = [Tone(t.freq * HZ_PER_CYCLE, t.amp) for t in CHORD]

CAP = 0.6  # seconds a caption change takes


def place_axes_at(axes: Axes, x_left: float, y_center: float):
    """Shift axes so that data x == screen x (handy for physical pictures)."""
    dx = x_left - axes.c2p(axes.x_range[0], 0)[0]
    axes.shift(dx * RIGHT + (y_center - axes.get_center()[1]) * UP)
    return axes


def axis_tick_labels(axes: Axes, values, labels, size=18, buff=0.15):
    group = VGroup()
    for v, s in zip(values, labels):
        lab = txt(s, size=size, color=MUTED)
        lab.next_to(axes.c2p(v, axes.y_range[0]), DOWN, buff=buff)
        group.add(lab)
    return group


# ===========================================================================
# S1 · What is sound?
# ===========================================================================
class S1_WhatIsSound(LessonScene):
    def construct(self):
        self.chapter_card(
            "The Fourier Transform",
            "How a computer hears the notes hiding inside a sound",
            kicker="Math in Motion · Lesson 1",
        )

        BASE = 220.0                 # Hz we actually hear
        to_display = 0.7 / BASE      # ...drawn as 0.7 wiggles per second
        speed = 2.2                  # on-screen wave speed (units / s)
        x_left, x_right = -5.3, 6.6

        f_hz = ValueTracker(BASE)
        amp = ValueTracker(0.5)
        reveal = ValueTracker(0.0)
        phase = ValueTracker(0.0)
        phase.add_updater(lambda m, dt: m.increment_value(TAU * f_hz.get_value() * to_display * dt))
        self.add(phase)

        def theta(x):
            k = TAU * f_hz.get_value() * to_display / speed
            return k * (x - x_left) - phase.get_value()

        def displacement(x):
            return 0.45 * amp.get_value() * np.sin(theta(x))

        # -- air molecules -----------------------------------------------------
        rng = np.random.default_rng(1)
        xs = np.linspace(x_left + 0.35, x_right, 40)
        ys = np.linspace(0.55, 2.45, 7)
        base = np.array([[x, y, 0.0] for y in ys for x in xs])
        base[:, :2] += rng.uniform(-0.05, 0.05, (len(base), 2))
        air = DotCloud(base, radius=0.045, color=GREY_B)

        def move_air(m):
            pts = base.copy()
            pts[:, 0] += displacement(base[:, 0])
            m.set_points(pts)
        air.add_updater(move_air)

        # -- loudspeaker -----------------------------------------------------------
        box = Rectangle(width=0.8, height=2.4).set_fill(GREY_E, 1).set_stroke(GREY_B, 2)
        box.move_to([x_left - 0.75, 1.5, 0])

        def speaker_cone():
            x = x_left - 0.05 + displacement(np.array([x_left]))[0]
            membrane = Line([x, 0.55, 0], [x, 2.45, 0]).set_stroke(INK, 6)
            top = Line(box.get_corner(UR) + 0.5 * DOWN, membrane.get_start() + 1.9 * UP)
            bottom = Line(box.get_corner(DR) + 0.5 * UP, membrane.get_start())
            return VGroup(membrane, top.set_stroke(GREY_B, 2), bottom.set_stroke(GREY_B, 2))
        cone = always_redraw(speaker_cone)
        speaker_label = txt("speaker", size=20, color=MUTED).next_to(box, DOWN, buff=0.15)

        # -- pressure graph ----------------------------------------------------------
        # axes run 0..W so the y-axis sits at the left edge; data x = screen x - x_left
        p_axes = make_axes((0, x_right - x_left), (-1.2, 1.2), width=x_right - x_left, height=2.2)
        place_axes_at(p_axes, x_left, -1.45)
        p_label = txt("air pressure", size=20, color=MUTED).next_to(p_axes, UP, buff=0.05).align_to(p_axes, LEFT)
        hi_lo = VGroup(
            txt("squeezed", size=18, color=MUTED).next_to(p_axes.c2p(0, 1.0), LEFT, buff=0.15),
            txt("stretched", size=18, color=MUTED).next_to(p_axes.c2p(0, -1.0), LEFT, buff=0.15),
        )

        def pressure_curve():
            x1 = x_left + 1e-3 + reveal.get_value() * (x_right - x_left)
            xs_ = np.linspace(x_left, x1, 400)
            # Air bunches up where displacement decreases → pressure ∝ -cos(θ)
            return curve_from_samples(p_axes, xs_ - x_left, -amp.get_value() * np.cos(theta(xs_)), SIGNAL_COLOR, 4)
        p_curve = always_redraw(pressure_curve)

        # -- live readouts -----------------------------------------------------------
        f_num = DecimalNumber(BASE, num_decimal_places=0, font_size=36, color=SIGNAL_COLOR)
        f_num.add_updater(lambda m: m.set_value(round(f_hz.get_value())))
        f_row = VGroup(txt("frequency", size=24, color=MUTED), f_num, txt("Hz", size=24, color=MUTED))
        f_row.arrange(RIGHT, buff=0.15)
        f_row.add_updater(lambda m: m.arrange(RIGHT, buff=0.15).to_corner(UR, buff=0.4))
        f_row.to_corner(UR, buff=0.4)

        self.play(FadeIn(box), FadeIn(cone), FadeIn(speaker_label), FadeIn(air), FadeIn(f_row), run_time=1.2)

        # -- one timeline drives BOTH the animation and the audio track --------------
        timeline = [
            dict(caption="Sound is air being pushed and pulled by something vibrating.", hold=4.0),
            dict(caption="Plot the air pressure along the way and you get a wave.", hold=4.0, reveal=True),
            dict(caption="Vibrate faster → higher pitch. How fast = the frequency, in hertz (Hz).",
                 glide=(2.5, 2 * BASE, None), hold=3.0),
            dict(glide=(2.0, BASE, None), hold=0.5),
            dict(caption="Vibrate harder → louder. How big = the amplitude.", glide=(2.0, None, 1.0), hold=2.5),
            dict(glide=(1.5, None, 0.5), hold=0.5),
            dict(caption="One steady wave like this is one pure note.", hold=3.0),
        ]

        # make each caption last at least as long as its narration (before planning the tone)
        fit_timeline(timeline, [self.voice_duration(i) for i in range(5)], cap_time=CAP)

        segs, f, a = [], BASE, 0.5
        for step in timeline:
            if step.get("caption"):
                segs.append((CAP, f, f, a, a))
            if "glide" in step:
                d, f1, a1 = step["glide"]
                f1 = f if f1 is None else f1
                a1 = a if a1 is None else a1
                segs.append((d, f, f1, a, a1))
                f, a = f1, a1
            if step.get("hold"):
                segs.append((step["hold"], f, f, a, a))
        self.play_sound(audio.write_wav("s1_tone", audio.segments_audio(segs)), gain=-10, after_voice=False)

        for step in timeline:
            if step.get("caption"):
                self.caption(step["caption"], run_time=CAP)
                if step.get("reveal"):
                    self.add(p_axes, p_label, hi_lo, p_curve)
            if "glide" in step:
                d, f1, a1 = step["glide"]
                anims = []
                if f1 is not None:
                    anims.append(f_hz.animate.set_value(f1))
                if a1 is not None:
                    anims.append(amp.animate.set_value(a1))
                self.play(*anims, run_time=d, rate_func=linear)
            if step.get("reveal"):
                self.play(reveal.animate.set_value(1.0), run_time=step["hold"], rate_func=linear)
            elif step.get("hold"):
                self.wait(step["hold"])

        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# S2 · A chord is a sum of pure waves
# ===========================================================================
class S2_ChordIsASum(LessonScene):
    def construct(self):
        t = np.linspace(0, 1, 800)
        small_axes, curves, labels = VGroup(), VGroup(), VGroup()
        for i, (tone, name, hz) in enumerate(zip(CHORD, CHORD_NAMES, CHORD_HZ)):
            ax = make_axes((0, 1), (-1.1, 1.1), width=8.5, height=0.9)
            ax.move_to([0.9, 2.85 - 1.1 * i, 0])
            color = SERIES_COLORS[i]
            curve = curve_from_samples(ax, t, synth([tone], t), color, 3)
            label = VGroup(
                dot(ORIGIN, color, 0.08),
                txt(name, size=32, color=color),
                txt(f"{hz} Hz", size=22, color=MUTED),
            ).arrange(RIGHT, buff=0.18)
            label.next_to(ax, LEFT, buff=0.5)
            small_axes.add(ax)
            curves.add(curve)
            labels.add(label)

        sum_axes = make_axes((0, 1), (-2.6, 2.6), width=8.5, height=2.0).move_to([0.9, -1.45, 0])
        sum_curve = curve_from_samples(sum_axes, t, synth(CHORD, t), SIGNAL_COLOR, 4)
        sum_label = VGroup(txt("all three", size=28, color=SIGNAL_COLOR),
                           txt("together", size=28, color=SIGNAL_COLOR)).arrange(DOWN, buff=0.1)
        sum_label.next_to(sum_axes, LEFT, buff=0.5)
        time_label = txt(f"time → (one slice of about {WINDOW_MS:.0f} milliseconds)", size=18, color=MUTED)
        time_label.next_to(sum_axes, DOWN, buff=0.1)
        equals = Tex("=", font_size=60, color=MUTED).next_to(sum_axes, UP, buff=0.15)

        self.caption("Here are three pure notes: C, E and G.")
        for i in range(3):
            clip = audio.write_wav(f"s2_note_{CHORD_NAMES[i]}", audio.tones_audio([CHORD_AUDIO[i]], 1.4))
            self.play_sound(clip, after_voice=False)       # the notes appear as they are named
            self.play(FadeIn(small_axes[i]), FadeIn(labels[i], shift=0.2 * RIGHT), ShowCreation(curves[i]), run_time=1.2)
            self.wait(0.3)

        self.caption("Play them at the same moment and you get a chord.")
        self.play_sound(audio.write_wav("s2_chord", audio.tones_audio(CHORD_AUDIO, 3.0)))
        copies = VGroup(*[c.copy() for c in curves])
        self.play(
            FadeIn(sum_axes), FadeIn(equals), FadeIn(sum_label), FadeIn(time_label),
            LaggedStart(*[Transform(cp, sum_curve) for cp in copies], lag_ratio=0.2),
            run_time=2.2,
        )
        self.remove(copies)
        self.add(sum_curve)
        self.wait(0.8)

        self.caption("At every instant the three heights simply add up.")
        # show the addition at one instant, with a sliding marker
        x_tr = ValueTracker(0.08)

        def marker():
            x = x_tr.get_value()
            g = VGroup()
            for i, ax in enumerate(small_axes):
                y = synth([CHORD[i]], np.array([x]))[0]
                g.add(dot(ax.c2p(x, y), SERIES_COLORS[i], 0.07))
            y = synth(CHORD, np.array([x]))[0]
            g.add(dot(sum_axes.c2p(x, y), SIGNAL_COLOR, 0.09))
            g.add(DashedLine(small_axes[0].c2p(x, 1.1), sum_axes.c2p(x, -2.6)).set_stroke(MUTED, 1.5))
            return g
        mk = always_redraw(marker)
        self.play(FadeIn(mk))
        self.play(x_tr.animate.set_value(0.92), run_time=4, rate_func=smooth)
        self.play(FadeOut(mk))

        self.caption("A microphone records only this single squiggle. The notes are blended together.")
        self.play(VGroup(small_axes, curves, labels).animate.set_opacity(0.2), run_time=1.0)
        self.play(sum_curve.animate.set_stroke(width=6), rate_func=there_and_back, run_time=1.2)
        self.wait(1.5)

        self.caption("Pulling the notes back out of the squiggle is the Fourier transform's job.", wait=2.5)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# S3 · The Fourier transform as a frequency detector
# ===========================================================================
class S3_FrequencyDetector(LessonScene):
    def construct(self):
        t = np.linspace(0, 1, 1201)
        sig = synth(CHORD, t)
        F = np.linspace(0, 8, 1601)
        S = score_curve(sig, t, F)                 # the true spectrum, precomputed
        f = ValueTracker(1.0)                      # test frequency in display units
        f_start = 1.0

        def hz(v):
            return v * HZ_PER_CYCLE

        # -- left column: signal, test wave, product ------------------------------
        W, H, X = 6.2, 1.3, -3.55
        sig_ax = make_axes((0, 1), (-2.6, 2.6), W, H).move_to([X, 2.5, 0])
        probe_ax = make_axes((0, 1), (-1.3, 1.3), W, H).move_to([X, 0.5, 0])
        prod_ax = make_axes((0, 1), (-2.6, 2.6), W, H).move_to([X, -1.5, 0])

        sig_curve = curve_from_samples(sig_ax, t, sig, SIGNAL_COLOR, 3)
        sig_label = txt("the squiggle (our chord)", size=20, color=MUTED)
        sig_label.next_to(sig_ax, UP, buff=0.05).align_to(sig_ax, LEFT)

        probe_curve = always_redraw(
            lambda: curve_from_samples(probe_ax, t, np.cos(TAU * f.get_value() * t), PROBE_COLOR, 3)
        )
        probe_num = DecimalNumber(hz(f.get_value()), num_decimal_places=0, font_size=22, color=PROBE_COLOR)
        probe_num.add_updater(lambda m: m.set_value(round(hz(f.get_value()))))  # DecimalNumber truncates
        probe_label = VGroup(txt("test wave at", size=20, color=MUTED), probe_num, txt("Hz", size=20, color=MUTED))
        probe_label.arrange(RIGHT, buff=0.1)
        probe_label.next_to(probe_ax, UP, buff=0.05).align_to(probe_ax, LEFT)
        probe_label.add_updater(lambda m: m.arrange(RIGHT, buff=0.1).next_to(probe_ax, UP, buff=0.05).align_to(probe_ax, LEFT))

        prod_label = txt("squiggle × test wave", size=20, color=MUTED)
        prod_label.next_to(prod_ax, UP, buff=0.05).align_to(prod_ax, LEFT)

        n_bars = 90
        centers = (np.arange(n_bars) + 0.5) / n_bars
        bar_w = prod_ax.x_axis.get_unit_size() / n_bars

        def product_values():
            return synth(CHORD, centers) * np.cos(TAU * f.get_value() * centers)

        def update_bars(m):
            v = product_values()
            m.set_data(v, colors=[GOOD_COLOR if x >= 0 else BAD_COLOR for x in v])
        bars = Bars(prod_ax, centers, product_values(), bar_width=bar_w * 0.9, opacity=0.75)
        update_bars(bars)
        bars.add_updater(update_bars)

        def mean_line():
            m = np.mean(sig * np.cos(TAU * f.get_value() * t))
            return DashedLine(prod_ax.c2p(0, m), prod_ax.c2p(1, m), dash_length=0.1).set_stroke(INK, 2.5)
        avg_line = always_redraw(mean_line)
        avg_label = txt("average", size=18, color=INK)
        avg_label.add_updater(lambda m: m.next_to(avg_line, RIGHT, buff=0.1))
        avg = VGroup(avg_line, avg_label)

        # -- right column: the spectrum being traced --------------------------------
        spec_ax = make_axes((0, 8, 1), (0, 1.2, 0.5), width=5.6, height=2.8, with_ticks=True)
        spec_ax.move_to([3.6, 0.0, 0])
        tick_vals = [2, 4, 6, 8]
        spec_ticks = axis_tick_labels(spec_ax, tick_vals, [f"{round(hz(v))}" for v in tick_vals])
        spec_xlabel = txt("test frequency (Hz)", size=20, color=MUTED).next_to(spec_ticks, DOWN, buff=0.12)
        spec_ylabel = txt("match score", size=20, color=MUTED).next_to(spec_ax, UP, buff=0.1).align_to(spec_ax, LEFT)

        def trace():
            mask = (F >= f_start) & (F <= f.get_value() + 1e-9)
            if mask.sum() < 2:
                return VMobject()
            return curve_from_samples(spec_ax, F[mask], S[mask], ACCENT, 4)
        traced = always_redraw(trace)
        dot_mob = always_redraw(lambda: dot(spec_ax.c2p(f.get_value(), np.interp(f.get_value(), F, S)), PROBE_COLOR))
        vline = always_redraw(lambda: DashedLine(
            spec_ax.c2p(f.get_value(), 0), spec_ax.c2p(f.get_value(), 1.2), dash_length=0.06
        ).set_stroke(PROBE_COLOR, 1.5, opacity=0.6))

        score_num = DecimalNumber(0, num_decimal_places=2, font_size=26, color=ACCENT)
        score_num.add_updater(lambda m: m.set_value(np.interp(f.get_value(), F, S)))
        score_row = VGroup(txt("match score:", size=22, color=MUTED), score_num).arrange(RIGHT, buff=0.12)
        score_row.next_to(spec_xlabel, DOWN, buff=0.3)
        score_row.add_updater(lambda m: m.arrange(RIGHT, buff=0.12).next_to(spec_xlabel, DOWN, buff=0.3))

        # -- the story ---------------------------------------------------------------
        self.caption("To un-mix the chord, test it against one pure 'test wave' at a time.")
        self.play(FadeIn(sig_ax), FadeIn(sig_label), ShowCreation(sig_curve), run_time=1.5)
        self.play(FadeIn(probe_ax), FadeIn(probe_label), FadeIn(probe_curve), run_time=1.2)
        self.wait(1.5)

        self.caption("Multiply the two together, point by point.")
        self.play(FadeIn(prod_ax), FadeIn(prod_label), FadeIn(bars), run_time=1.5)
        self.wait(1.5)

        self.caption("Green bits add, red bits subtract. Here they cancel out: the average is about 0.")
        self.play(FadeIn(avg))
        self.wait(3)

        self.caption("Write that average down as a 'match score'... then turn the dial to the next frequency.")
        self.play(*map(FadeIn, [spec_ax, spec_ticks, spec_xlabel, spec_ylabel, traced, dot_mob, vline, score_row]))
        self.play(f.animate.set_value(3.6), run_time=5, rate_func=linear)
        self.play(f.animate.set_value(4.0), run_time=2.0)

        self.caption(f"At {CHORD_HZ[0]} Hz the test wave lines up with the C note: almost all green → big score!")
        self.play(Flash(dot_mob.get_center(), color=ACCENT, flash_radius=0.4))
        self.wait(3)

        self.caption("Slightly off the note, the ups and downs cancel again.")
        self.play(f.animate.set_value(4.5), run_time=2.0)
        self.wait(1.5)

        self.caption("Keep sweeping: every note in the chord lights up as its own spike.")
        self.play(f.animate.set_value(8.0), run_time=7, rate_func=linear)
        self.wait(0.5)

        peak_labels = VGroup()
        for i, tone in enumerate(CHORD):
            lab = txt(CHORD_NAMES[i], size=28, color=SERIES_COLORS[i])
            lab.next_to(spec_ax.c2p(tone.freq, np.interp(tone.freq, F, S)), UP, buff=0.12)
            peak_labels.add(lab)
        self.caption("The spike heights even tell you how loud each note is. This chart is the spectrum.")
        self.play(LaggedStartMap(FadeIn, peak_labels, shift=0.2 * DOWN, lag_ratio=0.3))
        self.wait(2.5)

        # -- the formula, colour-coded to the pictures ------------------------------
        formula = Tex(
            R"\hat{s}(f) = \int s(t)\, e^{-2\pi i f t}\, dt",
            t2c={R"\hat{s}(f)": ACCENT, "s(t)": SIGNAL_COLOR, R"e^{-2\pi i f t}": PROBE_COLOR},
            font_size=44,
        )
        formula.move_to([3.6, 2.85, 0])
        gloss = txt("score = add up (squiggle × test wave) over time", size=18, color=MUTED)
        gloss.next_to(formula, DOWN, buff=0.15)
        self.caption("Written as maths, this 'multiply, then average' recipe is the Fourier transform.")
        self.play(FadeOut(spec_ylabel), Write(formula), run_time=2)
        self.play(FadeIn(gloss, shift=0.1 * UP))
        self.wait(2.5)
        self.caption(
            "(The e^(−2πift) part bundles a cosine and a sine test wave, so it finds a note however it is shifted in time.)",
            size=24, wait=4,
        )
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# S3b · Why e and i?
# ===========================================================================
class S3b_EulerAndShift(ReadingScene):
    def construct(self):
        self.chapter_card("Why e and i?", "One symbol, two test waves", hold=1.0)
        R = 1.5
        c0 = 3.6 * LEFT + 0.4 * UP
        circ = Circle(radius=R).move_to(c0).set_stroke(GRID, 2)
        axes = VGroup(Line(c0 + 1.9 * LEFT, c0 + 1.9 * RIGHT), Line(c0 + 1.9 * DOWN, c0 + 1.9 * UP)).set_stroke(GRID, 1.5)
        th = ValueTracker(0.6)
        pt = lambda: c0 + R * np.array([np.cos(th.get_value()), -np.sin(th.get_value()), 0])   # e^{-i theta}   # noqa: E731
        arrow = always_redraw(lambda: Arrow(c0, pt(), buff=0).set_color(PROBE_COLOR))
        cosl = always_redraw(lambda: Line(c0, [pt()[0], c0[1], 0]).set_stroke(SIGNAL_COLOR, 5))
        sinl = always_redraw(lambda: Line([pt()[0], c0[1], 0], pt()).set_stroke(MAROON_B, 5))
        lab_c = txt("cos θ", 22, SIGNAL_COLOR).next_to(circ, DOWN, buff=0.35).shift(0.8 * LEFT)
        lab_s = txt("−sin θ", 22, MAROON_B).next_to(circ, DOWN, buff=0.35).shift(0.8 * RIGHT)
        euler = tex(r"e^{-i\theta} = \cos\theta - i \sin\theta", 46).move_to(3.0 * RIGHT + 2.2 * UP)
        self.caption_during("Euler's formula packs a cosine and a sine into one spinning arrow.",
                            ShowCreation(circ), FadeIn(axes), FadeIn(arrow), FadeIn(cosl), FadeIn(sinl),
                            FadeIn(lab_c), FadeIn(lab_s), Write(euler), run_time=1.6)
        self.caption_during("Its shadow on the flat axis is the cosine; its height is the sine.",
                            ApplyMethod(th.set_value, 0.6 + TAU, rate_func=linear), run_time=4.0)
        split = tex(r"\hat{s}(f) = \underbrace{\int s(t)\cos(2\pi f t)\,dt}_{C(f)} - i\underbrace{\int s(t)\sin(2\pi f t)\,dt}_{S(f)}", 34)
        split.move_to(3.0 * RIGHT + 0.6 * UP)
        mag = tex(r"|\hat{s}(f)| = \sqrt{C(f)^2 + S(f)^2}", 38).next_to(split, DOWN, buff=0.45)
        self.caption_during("So the transform runs two tests at once: a cosine test and a sine test.", Write(split), run_time=1.4)
        self.caption_during("Its size combines them, so it doesn't matter where in its cycle a note starts.", Write(mag), run_time=1.2)
        self.finish_reading()

        # the shift theorem: delaying a note rotates (C, S) round a circle; the size stays put
        for m in (arrow, cosl, sinl):
            m.clear_updaters()
        self.play(FadeOut(VGroup(circ, axes, arrow, cosl, sinl, lab_c, lab_s, euler, split)), mag.animate.move_to(3.0 * RIGHT + 2.4 * UP), run_time=0.6)
        tau = ValueTracker(0.0)
        wax = make_axes((0, 3), (-1.2, 1.2), 5.6, 1.6).move_to(3.2 * LEFT + 1.6 * UP)
        ts = np.linspace(0, 3, 300)
        wave = always_redraw(lambda: curve_from_samples(wax, ts, np.cos(TAU * (ts - tau.get_value())), SIGNAL_COLOR, 3))
        cs = make_axes((-1.3, 1.3), (-1.3, 1.3), 3.2, 3.2).move_to(3.2 * LEFT + 1.55 * DOWN)
        ring = Circle(radius=cs.c2p(1, 0)[0] - cs.c2p(0, 0)[0]).move_to(cs.c2p(0, 0)).set_stroke(GRID, 2)
        p = lambda: cs.c2p(np.cos(TAU * tau.get_value()), np.sin(TAU * tau.get_value()))   # noqa: E731
        pd = always_redraw(lambda: Dot(p(), radius=0.09).set_color(PROBE_COLOR))
        pr = always_redraw(lambda: Line(cs.c2p(0, 0), p()).set_stroke(PROBE_COLOR, 3))
        cl = txt("C", 20, MUTED).next_to(cs.c2p(1.3, 0), RIGHT, buff=0.1)
        sl = txt("S", 20, MUTED).next_to(cs.c2p(0, 1.3), UP, buff=0.1)
        shift = tex(r"s(t-\tau) \longmapsto e^{-2\pi i f\tau}\,\hat{s}(f)", 40).move_to(3.0 * RIGHT + 0.6 * UP)
        one = tex(r"\left|e^{-2\pi i f\tau}\right| = 1", 40).next_to(shift, DOWN, buff=0.45)
        self.caption_during("Now delay a note by τ seconds and watch its cosine and sine scores.",
                            ShowCreation(wax), FadeIn(wave), ShowCreation(cs), ShowCreation(ring), FadeIn(pd), FadeIn(pr), FadeIn(cl), FadeIn(sl), run_time=1.2)
        self.caption_during("C and S trade places, but the point never leaves its circle: the size is unchanged.",
                            ApplyMethod(tau.set_value, 1.0, rate_func=linear), run_time=4.0)
        self.caption_during("In symbols, a delay only multiplies the transform by a number of size one.", Write(shift), Write(one), run_time=1.4)
        for m in (wave, pd, pr):
            m.clear_updaters()
        self.end_scene(mag, wax, wave, cs, ring, pd, pr, cl, sl, shift, one)


# ===========================================================================
# S3c · From an integral to a computer
# ===========================================================================
class S3c_Sampling(ReadingScene):
    def construct(self):
        self.chapter_card("From an integral to a computer", "Samples, the DFT and aliasing", hold=1.0)
        ax = make_axes((0, 2), (-1.25, 1.25), 11.5, 2.6).move_to(1.35 * UP)
        ms = np.linspace(0, 2, 900)
        f = ValueTracker(1.0)          # kHz
        FS = 8.0                       # kHz
        alias = lambda fk: abs(fk - FS * round(fk / FS))    # noqa: E731

        def tone():
            return curve_from_samples(ax, ms, np.sin(TAU * f.get_value() * ms), GREY_B, 1.6)

        def dots():
            n = np.arange(0, int(2 * FS) + 1)
            return VGroup(*[Dot(ax.c2p(k / FS, np.sin(TAU * f.get_value() * k / FS)), radius=0.06).set_color(PROBE_COLOR) for k in n])

        def low():
            fk = f.get_value()
            sign = -1 if FS * round(fk / FS) > fk else 1
            return curve_from_samples(ax, ms, sign * np.sin(TAU * alias(fk) * ms), SIGNAL_COLOR, 3)
        tw, dd = always_redraw(tone), always_redraw(dots)
        lab = txt("2 milliseconds", 18, MUTED).next_to(ax, DOWN, buff=0.1).align_to(ax, RIGHT)
        self.caption_during("A computer never sees the smooth wave, only samples of it: 44,100 a second for a CD.",
                            ShowCreation(ax), FadeIn(tw), FadeIn(dd), FadeIn(lab), run_time=1.4)
        dft = tex(r"X_k = \sum_{n=0}^{N-1} x_n\, e^{-2\pi i k n/N}", 44).move_to(1.6 * DOWN + 3.2 * LEFT)
        bins = tex(r"f_k = \frac{k\, f_s}{N}, \qquad \text{spacing } \frac{f_s}{N} = \frac{1}{T}", 34).move_to(1.6 * DOWN + 3.4 * RIGHT)
        self.caption_during("The integral becomes a sum over the samples: the discrete Fourier transform.", Write(dft), run_time=1.2)
        self.caption_during("Bin k is the test wave with exactly k cycles in the clip.", Write(bins), run_time=1.0)
        self.finish_reading()
        sh = tex(r"f_s \ge 2W", 50).move_to(1.6 * DOWN)
        card = source_card("Shannon 1949, Theorem 1", "No frequencies above W? Samples 1/(2W) seconds apart lose nothing.").next_to(sh, DOWN, buff=0.35)
        self.play(FadeOut(dft), FadeOut(bins), run_time=0.4)
        self.caption_during("What happens between samples? Shannon's sampling theorem says: nothing is lost...",
                            Write(sh), FadeIn(card), run_time=1.2)
        self.caption("...as long as you sample at least twice as fast as the highest frequency. Hearing stops near 20 kHz.")
        self.finish_reading()
        self.play(FadeOut(sh), FadeOut(card), run_time=0.4)

        # aliasing: sweep a tone from 1 to 7 kHz, sampled at 8 kHz; the audio is the real sampled sweep
        lw = always_redraw(low)
        rd = always_redraw(lambda: VGroup(txt("tone", 24, GREY_B), DecimalNumber(f.get_value(), num_decimal_places=1, font_size=30).set_color(INK),
                                          txt("kHz   heard as", 24, MUTED), DecimalNumber(alias(f.get_value()), num_decimal_places=1, font_size=30).set_color(SIGNAL_COLOR),
                                          txt("kHz", 24, MUTED)).arrange(RIGHT, buff=0.15).move_to(1.3 * DOWN))
        fsl = txt("sample rate 8 kHz, so f_s/2 = 4 kHz", 22, PROBE_COLOR).move_to(2.0 * DOWN)
        self.caption_during("Break the rule and a high tone comes back disguised as a lower one. Sample at 8 kHz:",
                            FadeIn(lw), FadeIn(rd), FadeIn(fsl), run_time=1.0)
        self.finish_reading()
        SWEEP = 7.0
        sr_hi, n8 = audio.SAMPLE_RATE, int(SWEEP * 8000)
        tt = np.arange(n8) / 8000
        fr = 1000 + 6000 * tt / SWEEP
        x8 = np.sin(TAU * np.cumsum(fr) / 8000)
        from scipy.signal import resample_poly
        y = resample_poly(x8, 441, 80)                       # 8 kHz -> 44.1 kHz with a proper low-pass: real aliasing
        y *= np.minimum(1, np.minimum(np.arange(len(y)) / 2000, (len(y) - np.arange(len(y))) / 4000))
        self.play_sound(audio.write_wav("s3c_alias_sweep", y), gain=-16, after_voice=False)
        self.caption_during("The tone keeps rising. Past 4 kHz, what you hear turns round and falls.",
                            ApplyMethod(f.set_value, 7.0, rate_func=linear), run_time=SWEEP)
        why = tex(r"\cos\left(2\pi \frac{(f_s - f)\,n}{f_s}\right) = \cos\left(2\pi n - 2\pi\frac{f n}{f_s}\right) = \cos\left(2\pi \frac{f n}{f_s}\right)", 32).move_to(2.75 * DOWN)
        self.play(FadeOut(fsl), FadeOut(rd), run_time=0.3)
        rd.clear_updaters()
        self.caption_during("Why: a tone at f_s − f gives exactly the same samples as a tone at f.", Write(why), run_time=1.4)
        self.caption("Studios filter out everything above f_s/2 before sampling, so this never reaches your ears.")
        for m in (tw, dd, lw):
            m.clear_updaters()
        self.end_scene(ax, tw, dd, lw, lab, why)


# ===========================================================================
# S3d · The fast Fourier transform, and why sharp pitch costs time
# ===========================================================================
class S3d_FFTAndResolution(ReadingScene):
    def construct(self):
        self.chapter_card("The fast Fourier transform", "And why sharp pitch costs time", hold=1.0)
        naive = tex(r"N^2 \text{ multiplications}", 40).move_to(2.4 * UP)
        self.caption_during("Straight from the formula, N bins times N samples is N² multiplications.", Write(naive), run_time=1.0)
        boxes = VGroup(*[VGroup(Square(0.62).set_stroke(GRID, 2), tex(f"x_{k}", 30)) for k in range(8)]).arrange(RIGHT, buff=0.12).move_to(1.25 * UP)
        self.caption_during("Cooley and Tukey's trick: split the samples into even and odd positions.",
                            LaggedStartMap(FadeIn, boxes, lag_ratio=0.08), run_time=1.2)
        ev = VGroup(*[boxes[k].copy() for k in (0, 2, 4, 6)]).arrange(RIGHT, buff=0.12).move_to(0.1 * DOWN + 3.2 * LEFT)
        od = VGroup(*[boxes[k].copy() for k in (1, 3, 5, 7)]).arrange(RIGHT, buff=0.12).move_to(0.1 * DOWN + 3.2 * RIGHT)
        for g, c in ((ev, SIGNAL_COLOR), (od, PROBE_COLOR)):
            for b in g:
                b[0].set_stroke(c, 2.5)
        el = txt("even: a transform of length N/2 gives E_k", 20, SIGNAL_COLOR).next_to(ev, DOWN, buff=0.2)
        ol = txt("odd: another of length N/2 gives O_k", 20, PROBE_COLOR).next_to(od, DOWN, buff=0.2)
        self.caption_during("Each half is a Fourier transform of half the length.",
                            TransformFromCopy(VGroup(*[boxes[k] for k in (0, 2, 4, 6)]), ev),
                            TransformFromCopy(VGroup(*[boxes[k] for k in (1, 3, 5, 7)]), od), FadeIn(el), FadeIn(ol), run_time=1.4)
        comb = tex(r"X_k = E_k + W^{k} O_k, \qquad X_{k+N/2} = E_k - W^{k} O_k, \qquad W = e^{-2\pi i/N}", 34).move_to(1.6 * DOWN)
        self.caption_during("And the two halves combine into all N answers, the second half for free.", Write(comb), run_time=1.4)
        rec = tex(r"C(N) = 2\,C(N/2) + N \;\Longrightarrow\; C(N) = N \log_2 N", 38).move_to(2.6 * DOWN)
        self.caption_during("Repeat the split all the way down and the cost becomes N log₂ N.", Write(rec), run_time=1.2)
        self.finish_reading()
        self.play(FadeOut(VGroup(naive, boxes, ev, od, el, ol, comb, rec)), run_time=0.5)
        ax = make_axes((0, 1), (0, 1), 9.0, 3.4).move_to(0.55 * UP)
        b1 = Rectangle(width=1.6, height=3.4).set_fill(BAD_COLOR, 0.8).set_stroke(width=0).move_to(ax.c2p(0.3, 0), aligned_edge=DOWN)
        b2 = Rectangle(width=1.6, height=max(0.03, 3.4 * 49152 / 16777216)).set_fill(GOOD_COLOR, 0.9).set_stroke(width=0).move_to(ax.c2p(0.7, 0), aligned_edge=DOWN)
        l1 = VGroup(txt("straight from the formula", 20, MUTED), txt("16,777,216", 28)).arrange(DOWN, buff=0.08).next_to(b1, UP, buff=0.12)
        l2 = VGroup(txt("FFT", 20, MUTED), txt("49,152", 28)).arrange(DOWN, buff=0.08).next_to(b2, UP, buff=0.12)
        self.caption_during("For a clip of 4,096 samples: about 340 times less work. It's why spectra can update live.",
                            GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN), FadeIn(l1), FadeIn(l2), run_time=1.4)
        card = source_card("Cooley & Tukey 1965", "An algorithm for the machine calculation of complex Fourier series").move_to(2.45 * DOWN)
        self.play(FadeIn(card), run_time=0.5)
        self.finish_reading()
        self.play(FadeOut(VGroup(b1, b2, l1, l2, card)), run_time=0.5)

        # resolution: E (82.4 Hz) and F (87.3 Hz) heard for T seconds. The two notes are independent, so their
        # spectra add in power (no accidental cancellation from a particular phase); the window is the plain clip.
        fa, fb = 82.41, 87.31
        F = np.linspace(70, 100, 500)
        def spec(T):
            n = np.arange(int(T * 2000)) / 2000
            A = np.abs(np.exp(-2j * np.pi * np.outer(F - fa, n)).sum(1))
            B = np.abs(np.exp(-2j * np.pi * np.outer(F - fb, n)).sum(1))
            S = np.sqrt(A ** 2 + B ** 2)
            return S / S.max()
        Tv = ValueTracker(0.05)
        sax = make_axes((0, 30), (0, 1.1), 9.0, 2.9).move_to(0.55 * UP)        # x = frequency - 70 Hz
        ticks = VGroup(*[txt(f"{v} Hz", 18, MUTED).next_to(sax.c2p(v - 70, 0), DOWN, buff=0.1) for v in (70, 80, 90, 100)])
        marks = VGroup(*[DashedLine(sax.c2p(v - 70, 0), sax.c2p(v - 70, 1.1), dash_length=0.06).set_stroke(GREY_B, 1.2) for v in (fa, fb)])
        nm = VGroup(txt("E", 20, MUTED).next_to(marks[0], UP, buff=0.05), txt("F", 20, MUTED).next_to(marks[1], UP, buff=0.05))
        curve = always_redraw(lambda: curve_from_samples(sax, F - 70, spec(Tv.get_value()), ACCENT, 3))
        tl = always_redraw(lambda: VGroup(txt("listening for", 22, MUTED), DecimalNumber(Tv.get_value(), num_decimal_places=2, font_size=30).set_color(INK),
                                          txt("seconds", 22, MUTED)).arrange(RIGHT, buff=0.12).next_to(sax, UP, buff=0.55))
        self.caption_during("Two notes, E and F, are only 4.9 Hz apart. Listen for a twentieth of a second...",
                            ShowCreation(sax), FadeIn(ticks), FadeIn(marks), FadeIn(nm), FadeIn(curve), FadeIn(tl), run_time=1.2)
        self.caption("...and the spectrum shows one blurred bump.")
        self.caption_during("Listen longer and they pull apart: from about 1 ÷ 4.9 Hz ≈ 0.2 s, clearly by 0.4 s.",
                            ApplyMethod(Tv.set_value, 0.4, rate_func=smooth), run_time=4.0)
        unc = tex(r"\sigma_t\, \sigma_f \ge \frac{1}{4\pi}", 46).move_to(2.3 * DOWN)
        self.caption_during("It's an uncertainty principle: a short sound can't have a sharp pitch.", Write(unc), run_time=1.2)
        for m in (curve, tl):
            m.clear_updaters()
        self.end_scene(sax, ticks, marks, nm, curve, tl, unc)


# ===========================================================================
# S4 · APPLICATION 1: cleaning a recording with an EQ
# ===========================================================================
class S4_CleaningARecording(LessonScene):
    def construct(self):
        self.chapter_card("Application 1", "Removing hum and hiss from a recording", kicker="Fourier in the real world", hold=1.0)

        # -- the ingredients (real frequencies in Hz) ------------------------------
        note = [Tone(250, 1.0, 0.0), Tone(500, 0.55, 0.6), Tone(750, 0.35, 1.3), Tone(1000, 0.2, 2.0)]
        hum = [Tone(50, 1.1, 0.0), Tone(150, 0.35, 0.8)]
        rng = np.random.default_rng(7)
        hiss_f = np.arange(2000, 5001, 25)
        hiss = [Tone(fq, a, p) for fq, a, p in zip(
            hiss_f, rng.uniform(0.03, 0.09, len(hiss_f)), rng.uniform(0, TAU, len(hiss_f)))]
        tones = note + hum + hiss
        kind = np.array([0] * len(note) + [1] * len(hum) + [2] * len(hiss))   # 0 note, 1 hum, 2 hiss
        freqs = np.array([tn.freq for tn in tones])
        amps = np.array([tn.amp for tn in tones])
        kind_color = {0: SIGNAL_COLOR, 1: BAD_COLOR, 2: PURPLE_B}
        eq_curve_fn = band_gain(170, 230, 1300, 1800)   # cut < ~200 Hz and > ~1.5 kHz

        hum_mix, hiss_mix, eq, grow = (ValueTracker(v) for v in (0.0, 0.0, 0.0, 0.0))

        def gains():
            g = np.ones(len(tones))
            g[kind == 1] *= hum_mix.get_value()
            g[kind == 2] *= hiss_mix.get_value()
            eqv = eq.get_value()
            return g * (1 - eqv * (1 - eq_curve_fn(freqs)))

        # -- time domain -----------------------------------------------------------
        ms = np.linspace(0, 40, 4001)
        basis = np.array([np.cos(TAU * tn.freq * ms / 1000 + tn.phase) for tn in tones])  # (n_tones, n_samples)
        t_ax = make_axes((0, 40), (-3.2, 3.2), width=12.4, height=2.3).move_to([0, 2.3, 0])
        t_label = txt("microphone signal (40 milliseconds)", size=20, color=MUTED)
        t_label.next_to(t_ax, UP, buff=0.05).align_to(t_ax, LEFT)
        wave = always_redraw(lambda: curve_from_samples(t_ax, ms, (amps * gains()) @ basis, SIGNAL_COLOR, 2))

        # -- frequency domain --------------------------------------------------------
        f_ax = make_axes((0, 5000, 1000), (0, 1.4), width=12.4, height=2.2, with_ticks=True).move_to([0, -1.0, 0])
        f_ticks = axis_tick_labels(f_ax, [0, 1000, 2000, 3000, 4000, 5000],
                                   ["0", "1 kHz", "2 kHz", "3 kHz", "4 kHz", "5 kHz"])
        f_label = txt("spectrum: how much of each frequency", size=20, color=MUTED)
        f_label.next_to(f_ax, UP, buff=0.05).align_to(f_ax, LEFT)
        bar_colors = [kind_color[k] for k in kind]
        bars = Bars(f_ax, freqs, np.zeros(len(freqs)), colors=bar_colors, bar_width=0.05)
        bars.add_updater(lambda m: m.set_data(amps * gains() * grow.get_value(), colors=bar_colors))
        tags = VGroup(
            txt("hum", size=20, color=BAD_COLOR).next_to(f_ax.c2p(100, 1.15), UP, buff=0.05),
            txt("the note", size=20, color=SIGNAL_COLOR).next_to(f_ax.c2p(625, 1.0), UP, buff=0.05),
            txt("hiss", size=20, color=PURPLE_B).next_to(f_ax.c2p(3500, 0.12), UP, buff=0.1),
        )
        eq_line = always_redraw(lambda: curve_from_samples(
            f_ax, np.linspace(0, 5000, 600),
            1 - eq.get_value() * (1 - eq_curve_fn(np.linspace(0, 5000, 600))), INK, 3,
        ))
        eq_tag = txt("EQ curve", size=18, color=INK).next_to(f_ax.c2p(5000, 1.0), UP, buff=0.08).shift(0.4 * LEFT)

        # -- audio clips: same ingredients, real FFT filtering -------------------------
        sr, dur = audio.SAMPLE_RATE, 3.0
        clean_a = audio.tones_audio(note, dur)
        hum_a = audio.tones_audio(hum, dur)
        hiss_a = audio.band_noise(dur, 2000, 5000, seed=3) * 0.45 * audio._envelope(int(dur * sr), sr)
        noisy_a = clean_a + hum_a + hiss_a
        cleaned_a = audio.fft_filter(noisy_a, eq_curve_fn)
        ref = np.max(np.abs(noisy_a))
        clip = {name: audio.write_wav(f"s4_{name}", s, reference_max=ref) for name, s in
                dict(clean=clean_a, hum=clean_a + hum_a, noisy=noisy_a, cleaned=cleaned_a).items()}

        # -- story -----------------------------------------------------------------------
        self.caption("Here's a recording of one sung note: a neat, repeating shape.")
        self.play_sound(clip["clean"])
        self.play(FadeIn(t_ax), FadeIn(t_label), FadeIn(wave), run_time=1.2)
        self.wait(1.5)

        self.caption("Mains electricity adds a 50 Hz hum: the whole wave rolls up and down.")
        self.play_sound(clip["hum"])
        self.play(hum_mix.animate.set_value(1), run_time=1.5)
        self.wait(1.2)

        self.caption("The electronics add hiss: that's the fuzz.")
        self.play_sound(clip["noisy"])
        self.play(hiss_mix.animate.set_value(1), run_time=1.5)
        self.wait(1.2)

        self.caption("In time, the note and the noise are tangled together. Hard to fix directly.", wait=2.5)

        self.caption("Take the Fourier transform: now each sound sits in its own place.")
        self.play(FadeIn(f_ax), FadeIn(f_ticks), FadeIn(f_label), run_time=0.8)
        self.add(bars)
        self.play(grow.animate.set_value(1), run_time=1.5)
        self.play(LaggedStartMap(FadeIn, tags, shift=0.1 * DOWN, lag_ratio=0.3))
        self.wait(2)

        self.caption("Draw an EQ curve: turn down the hum (low end) and hiss (high end), keep the note.")
        self.play(ShowCreation(eq_line), FadeIn(eq_tag), run_time=1.2)
        self.play(eq.animate.set_value(1), run_time=3.5)
        self.wait(1)

        ghost = curve_from_samples(t_ax, ms, synth(note, ms / 1000), GOOD_COLOR, 9).set_stroke(opacity=0.35)
        self.caption("Inverse Fourier transform: back to sound, with the hum and hiss gone.")
        self.play_sound(clip["cleaned"])
        self.play(FadeIn(ghost))
        self.bring_to_front(wave)
        ghost_tag = txt("original clean note", size=18, color=GOOD_COLOR).next_to(t_ax, UP, buff=0.05).align_to(t_ax, RIGHT)
        self.play(FadeIn(ghost_tag))
        self.wait(2.5)

        self.caption("That's what the EQ and noise-reduction tools in studios, phone calls and podcast apps do.", wait=3)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# S4b · Filtering is multiplying: the convolution theorem
# ===========================================================================
class S4b_Convolution(ReadingScene):
    def construct(self):
        self.chapter_card("Filtering is multiplying", "The convolution theorem", hold=1.0)
        eq = tex(r"\hat{y}(f) = H(f)\,\hat{s}(f)", 46).move_to(2.6 * UP)
        self.caption_during("An EQ multiplies the spectrum by a curve H(f). What does that do to the sound itself?", Write(eq), run_time=1.2)
        ts = np.linspace(0, 6, 600)
        pulse = lambda t0: np.exp(-((ts - t0) ** 2) / 0.08) * np.sin(TAU * 2.2 * (ts - t0))   # noqa: E731
        ax = make_axes((0, 6), (-1.6, 1.6), 10.5, 1.7).move_to(0.9 * UP)
        taus, ws = [1.0, 1.9, 3.1], [1.0, 0.6, 0.35]
        h_ax = make_axes((0, 6), (0, 1.1), 10.5, 0.9).move_to(0.65 * DOWN)
        stems = VGroup(*[Line(h_ax.c2p(a, 0), h_ax.c2p(a, w)).set_stroke(PROBE_COLOR, 4) for a, w in zip(taus, ws)])
        hl = txt("h(τ): the filter's response to a single click", 20, PROBE_COLOR).next_to(h_ax, DOWN, buff=0.12)
        self.caption_during("Every filter has an impulse response h: what it outputs when you feed it one click.",
                            ShowCreation(h_ax), LaggedStartMap(ShowCreation, stems, lag_ratio=0.3), FadeIn(hl), run_time=1.4)
        copies = VGroup(*[curve_from_samples(ax, ts, w * pulse(a), GREY_B, 2) for a, w in zip(taus, ws)])
        total = curve_from_samples(ax, ts, sum(w * pulse(a) for a, w in zip(taus, ws)), SIGNAL_COLOR, 3.5)
        self.caption_during("The output is a delayed copy of the input for each spike, weighted by its height...",
                            ShowCreation(ax), LaggedStartMap(ShowCreation, copies, lag_ratio=0.4), run_time=2.0)
        self.caption_during("...all added up. That sum is called a convolution.", TransformFromCopy(copies, total), run_time=1.4)
        conv = tex(r"y(t) = (h * s)(t) = \int h(\tau)\, s(t-\tau)\, d\tau", 40).move_to(2.4 * DOWN)
        self.caption_during("Transform it, and each delay τ becomes the factor e^(−2πifτ) from before.", Write(conv), run_time=1.2)
        prf = tex(r"\hat{y}(f) = \int h(\tau)\, e^{-2\pi i f\tau}\, d\tau \cdot \hat{s}(f) = \hat{h}(f)\, \hat{s}(f)", 36).move_to(2.4 * DOWN)
        self.caption_during("So convolving sounds is the same as multiplying spectra, and H is just the transform of h.",
                            ReplacementTransform(conv, prf), run_time=1.4)
        self.caption("The next lesson's amp and speaker-cabinet models run on exactly this identity.")
        self.end_scene(eq, ax, h_ax, stems, hl, copies, total, prf)


# ===========================================================================
# S5 · APPLICATION 2: compression (the idea behind MP3)
# ===========================================================================
class S5_Compression(LessonScene):
    def construct(self):
        self.chapter_card("Application 2", "Shrinking music files", kicker="Fourier in the real world", hold=1.0)

        rng = np.random.default_rng(11)
        harmonics = [Tone(200 * k, (1 / k ** 0.9) * rng.uniform(0.8, 1.0), rng.uniform(0, TAU)) for k in range(1, 13)]
        grid = np.array([fq for fq in range(50, 5001, 50) if fq % 200 != 0])
        detail_f = np.sort(rng.choice(grid, size=min(138, len(grid)), replace=False))
        details = [Tone(fq, float(np.clip(rng.exponential(0.012) + 0.004, 0, 0.045)), rng.uniform(0, TAU))
                   for fq in detail_f]
        tones = harmonics + details
        freqs = np.array([tn.freq for tn in tones])
        amps = np.array([tn.amp for tn in tones])
        N = len(tones)
        sweet = 0.06
        kept_at_sweet = int((amps >= sweet).sum())

        th = ValueTracker(0.0)

        # -- time domain -----------------------------------------------------------
        ms = np.linspace(0, 20, 3001)
        basis = np.array([np.cos(TAU * tn.freq * ms / 1000 + tn.phase) for tn in tones])
        original = amps @ basis
        t_ax = make_axes((0, 20), (-3.6, 3.6), width=12.4, height=2.3).move_to([0, 2.3, 0])
        t_label = txt("the sound wave (20 milliseconds)", size=20, color=MUTED)
        t_label.next_to(t_ax, UP, buff=0.05).align_to(t_ax, LEFT)
        ghost = curve_from_samples(t_ax, ms, original, GREY_B, 8).set_stroke(opacity=0.3)

        def kept_mask():
            return amps >= th.get_value() - 1e-9
        rebuilt = always_redraw(lambda: curve_from_samples(t_ax, ms, (amps * kept_mask()) @ basis, SIGNAL_COLOR, 2.5))

        # -- spectrum --------------------------------------------------------------
        f_ax = make_axes((0, 5000, 1000), (0, 1.1), width=12.4, height=2.2, with_ticks=True).move_to([0, -1.0, 0])
        f_ticks = axis_tick_labels(f_ax, [0, 1000, 2000, 3000, 4000, 5000],
                                   ["0", "1 kHz", "2 kHz", "3 kHz", "4 kHz", "5 kHz"])
        f_label = txt("spectrum", size=20, color=MUTED).next_to(f_ax, UP, buff=0.05).align_to(f_ax, LEFT)

        shown_heights = np.maximum(amps, 0.012)   # make the tiniest bars visible

        def update_bars(m):
            keep = kept_mask()
            m.set_data(
                shown_heights,
                colors=[SIGNAL_COLOR if k else GREY_B for k in keep],
                opacities=[0.9 if k else 0.45 for k in keep],
            )
        bars = Bars(f_ax, freqs, shown_heights, bar_width=0.06)
        update_bars(bars)
        bars.add_updater(update_bars)

        th_line = always_redraw(lambda: DashedLine(
            f_ax.c2p(0, th.get_value()), f_ax.c2p(5000, th.get_value()), dash_length=0.1
        ).set_stroke(ACCENT, 2.5))
        th_label = txt("keep bars above this line", size=18, color=ACCENT)
        th_label.add_updater(lambda m: m.next_to(th_line.get_end(), UP, buff=0.08).shift(1.6 * LEFT))
        threshold = VGroup(th_line, th_label)

        kept_num = DecimalNumber(N, num_decimal_places=0, font_size=28, color=ACCENT)
        kept_num.add_updater(lambda m: m.set_value(int(kept_mask().sum())))
        counter = VGroup(txt("numbers stored:", size=22, color=MUTED), kept_num, txt(f"of {N}", size=22, color=MUTED))
        counter.arrange(RIGHT, buff=0.12).to_corner(UR, buff=0.35)
        counter.add_updater(lambda m: m.arrange(RIGHT, buff=0.12).to_corner(UR, buff=0.35))

        # -- audio -----------------------------------------------------------------
        dur = 2.5
        audio_tones = lambda keep: [tn for tn, k in zip(tones, keep) if k]  # noqa: E731
        orig_a = audio.tones_audio(tones, dur)
        ref = np.max(np.abs(orig_a))
        clip_orig = audio.write_wav("s5_original", orig_a, reference_max=ref)
        clip_sweet = audio.write_wav("s5_compressed", audio.tones_audio(audio_tones(amps >= sweet), dur), reference_max=ref)
        clip_over = audio.write_wav("s5_overcompressed", audio.tones_audio(audio_tones(amps >= 0.3), dur), reference_max=ref)

        # -- story -----------------------------------------------------------------------
        self.caption("A sound file has to store every wiggle: 44,100 numbers per second, per speaker.")
        self.play_sound(clip_orig)
        self.play(FadeIn(t_ax), FadeIn(t_label), FadeIn(rebuilt), run_time=1.2)
        self.wait(2)

        self.caption("Its spectrum shows the wave is mostly a few strong frequencies...")
        self.play(FadeIn(f_ax), FadeIn(f_ticks), FadeIn(f_label), FadeIn(bars), run_time=1.2)
        self.wait(2)
        self.caption("...plus lots of tiny ones that barely change what you hear.", wait=2.5)

        self.caption("Compression idea: store only the big bars.")
        self.add(ghost)
        self.bring_to_front(rebuilt)
        self.play(FadeIn(threshold), FadeIn(counter))
        self.play(th.animate.set_value(sweet), run_time=3)
        self.wait(0.5)

        self.caption(f"{kept_at_sweet} numbers instead of {N}, and the wave (grey = original) barely changes.")
        self.play_sound(clip_sweet)
        self.wait(3)

        self.caption("Push it too far and the sound changes. You can hear the difference.")
        self.play(th.animate.set_value(0.3), run_time=2)
        self.play_sound(clip_over)
        self.wait(2.8)
        self.play(th.animate.set_value(sweet), run_time=1.5)

        self.caption("Real formats (MP3, AAC) use a cousin of the Fourier transform on tiny slices of a song...", wait=3)
        self.caption("...plus a model of what ears can't notice, making files about 10× smaller than a CD.", wait=3.5)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)


# ===========================================================================
# S5b · Parseval, then the lesson in five equations
# ===========================================================================
class S5b_InSymbols(ReadingScene):
    def construct(self):
        self.chapter_card("How much did we lose?", "Parseval's theorem", hold=1.0)
        rng = np.random.default_rng(11)                    # the same bars as S5_Compression
        harmonics = [Tone(200 * k, (1 / k ** 0.9) * rng.uniform(0.8, 1.0), rng.uniform(0, TAU)) for k in range(1, 13)]
        grid = np.array([fq for fq in range(50, 5001, 50) if fq % 200 != 0])
        detail_f = np.sort(rng.choice(grid, size=min(138, len(grid)), replace=False))
        details = [Tone(fq, float(np.clip(rng.exponential(0.012) + 0.004, 0, 0.045)), rng.uniform(0, TAU)) for fq in detail_f]
        amps = np.array([tn.amp for tn in harmonics + details])
        par = tex(r"\overline{s(t)^2} = \sum_k \frac{A_k^2}{2}", 50).move_to(2.3 * UP)
        self.caption_during("A sound's power is the same added up over time or over frequency.", Write(par), run_time=1.2)
        self.caption("So dropping a bar removes exactly its A²/2 of power, and the error has exactly that power.")
        keep = amps >= 0.06
        share = (amps[keep] ** 2).sum() / (amps ** 2).sum()
        bar = Rectangle(width=9, height=0.5).set_stroke(GRID, 2).move_to(0.4 * UP)
        fill = Rectangle(width=9 * share, height=0.5).set_fill(GOOD_COLOR, 0.85).set_stroke(width=0).align_to(bar, LEFT).move_to(bar, coor_mask=np.array([0, 1, 0]))
        lab = txt(f"keeping {keep.sum()} of {len(amps)} bars keeps {100 * share:.1f}% of the power", 26).next_to(bar, DOWN, buff=0.3)
        self.caption_during("Small bars cost almost nothing. That is why compression works.", ShowCreation(bar), GrowFromEdge(fill, LEFT), FadeIn(lab), run_time=1.4)
        self.finish_reading()
        self.play(FadeOut(VGroup(par, bar, fill, lab)), run_time=0.5)
        lines = VGroup(
            VGroup(txt("A sound is a sum", 24, ACCENT), tex(r"s(t) = \sum_k A_k \sin(2\pi f_k t + \varphi_k)", 34)),
            VGroup(txt("The transform finds the pieces", 24, ACCENT), tex(r"\hat{s}(f) = \int s(t)\, e^{-2\pi i f t}\, dt", 34)),
            VGroup(txt("Samples lose nothing", 24, ACCENT), tex(r"f_s \ge 2W", 34)),
            VGroup(txt("The FFT is fast", 24, ACCENT), tex(r"N \log_2 N \text{ instead of } N^2", 34)),
            VGroup(txt("Filtering is multiplying", 24, ACCENT), tex(r"\hat{y}(f) = H(f)\,\hat{s}(f)", 34)),
        )
        for k, row in enumerate(lines):
            y = 2.3 - 1.05 * k
            row[0].move_to([-6.2, y, 0], aligned_edge=LEFT)
            row[1].move_to([-1.2, y, 0], aligned_edge=LEFT)
        self.caption_during("The whole lesson in five lines.", LaggedStartMap(FadeIn, lines, shift=0.2 * UP, lag_ratio=0.25), run_time=2.4)
        self.wait(3.0)
        self.end_scene(lines)


# ===========================================================================
# S6 · Recap
# ===========================================================================
class S6_Recap(LessonScene):
    def construct(self):
        def card(title, body, graphic):
            box = RoundedRectangle(width=4.0, height=4.6, corner_radius=0.2)
            box.set_fill(GREY_E, 0.5).set_stroke(GREY_B, 1.5)
            head = txt(title, size=30, color=ACCENT)
            text = txt(body, size=20, color=INK, alignment="CENTER")
            content = VGroup(head, graphic, text).arrange(DOWN, buff=0.35)
            content.set_max_width(3.6).move_to(box)
            return VGroup(box, content)

        t = np.linspace(0, 1, 400)
        # 1: sum of waves
        g1 = VGroup(*[curve_from_samples(make_axes((0, 1), (-1, 1), 3.0, 0.45), t, synth([c], t), SERIES_COLORS[i], 2.5)
                      for i, c in enumerate(CHORD)]).arrange(DOWN, buff=0.08)
        g1.add(curve_from_samples(make_axes((0, 1), (-2.4, 2.4), 3.0, 0.9), t, synth(CHORD, t), SIGNAL_COLOR, 3)
               .next_to(g1, DOWN, buff=0.15))
        # 2: spectrum
        F = np.linspace(0, 8, 400)
        ax2 = make_axes((0, 8), (0, 1.1), 3.0, 1.6)
        g2 = VGroup(ax2, curve_from_samples(ax2, F, score_curve(synth(CHORD, t), t, F), ACCENT, 3))
        # 3: EQ bars
        ax3 = make_axes((0, 10), (0, 1.1), 3.0, 1.6)
        hs = [0.9, 0.2, 0.75, 0.6, 0.45, 0.3, 0.12, 0.1, 0.08]
        cols = [BAD_COLOR] + [SIGNAL_COLOR] * 5 + [PURPLE_B] * 3
        g3 = VGroup(ax3, spectrum_bars(ax3, np.arange(1, 10), hs, colors=cols, bar_width=0.18))

        cards = VGroup(
            card("Sounds add", "Any sound is a sum\nof pure waves", g1),
            card("Fourier un-mixes", "Multiply by a test wave and\naverage → how much of\nthat frequency is there", g2),
            card("Edit frequencies", "EQ, noise removal, MP3,\nShazam, MRI scans, Wi-Fi\nall work this way", g3),
        ).arrange(RIGHT, buff=0.45).shift(0.35 * UP)

        self.caption("Three ideas to take away.")
        self.play(LaggedStartMap(FadeIn, cards, shift=0.3 * UP, lag_ratio=0.3), run_time=2.5)
        self.wait(4)
        self.caption("Once a sound is split into frequencies, fixing it is as easy as moving a slider.", wait=3)
        self.wait_for_voice()
        self.play(*map(FadeOut, self.mobjects), run_time=1.0)
