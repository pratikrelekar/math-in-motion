"""
Lesson 3 · Why Some Notes Clash: the maths of smooth and tense sounds.

  H1  two intervals, one smooth and one tense: what is different?
  H2  beats: sin a + sin b = 2 cos(...) sin(...), beat rate |f1 - f2|
  H3  roughness: fast beats, the Plomp-Levelt curve as Sethares' difference of exponentials
  H4  real notes have partials: total dissonance D(r) dips at simple ratios
  H5  harmonicity: ratio p:q shares the period q/f1 = 1/gcd; equal temperament's fifth
  H6  recap

Captions only for now: each caption stays up long enough to read (READ_CPS below). If narration
is added later (tools/prepare_narration.py), the voice clips take over the timing as in Lessons 1-2.

Render:  python render.py lessons/harmony/why_notes_clash.py --headless
Maths:   common/consonance.py
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common import audio  # noqa: E402
from common import consonance as cs  # noqa: E402
from common.style import *  # noqa: E402,F403

SR = audio.SAMPLE_RATE
READ_CPS = 15.0             # caption reading speed, characters per second
MIN_READ = 2.2

A3, E4_JUST, BB3 = 220.0, 330.0, 220.0 * 16 / 15
WARM = GOLD_C               # sum / result
TONE1, TONE2 = BLUE_C, MAROON_B


class HarmonyScene(LessonScene):
    """Captions that stay up long enough to read, even with no narration."""

    def setup(self):
        super().setup()
        self._read_until = 0.0

    def finish_reading(self):
        left = self._read_until - self.get_time()
        if left > 0.02:
            self.wait(left)

    def caption(self, text, wait=0.0, run_time=0.6, **kw):
        self.finish_reading()
        mob = super().caption(text, wait=0.0, run_time=run_time, **kw)
        self._read_until = self.get_time() + (0 if self.narration else max(MIN_READ, len(text) / READ_CPS) - run_time)
        if wait:
            self.wait(wait)
        return mob

    def caption_during(self, text, *anims, run_time=1.0, **play_kw):
        """Show a caption while other animations run (sound keeps flowing)."""
        self.finish_reading()
        self._speak(self._cap_i)
        self._cap_i += 1
        new = txt(text, size=CAPTION_SIZE)
        if new.get_width() > FRAME_WIDTH - 1.0:
            new.set_width(FRAME_WIDTH - 1.0)
        new.to_edge(DOWN, buff=0.35)
        frac = min(1.0, 0.6 / run_time)
        quick = lambda a: smooth(min(1.0, a / frac))          # noqa: E731
        cap = [FadeIn(new, shift=0.15 * UP, rate_func=quick)]
        if self.caption_mob is not None:
            cap.append(FadeOut(self.caption_mob, shift=0.15 * UP, rate_func=quick))
        self.play(*cap, *anims, run_time=run_time, **play_kw)
        self.caption_mob = new
        self._read_until = self.get_time() + max(MIN_READ, len(text) / READ_CPS) - run_time

    def end_scene(self, *mobs):
        self.finish_reading()
        self.wait_for_voice()
        self.play(*[FadeOut(m) for m in mobs], *([FadeOut(self.caption_mob)] if self.caption_mob else []), run_time=0.8)
        self.caption_mob = None


def read_time(text):
    return max(MIN_READ, len(text) / READ_CPS)


def fit_plan(plan):
    """Stretch each planned glide so its caption can be read before the next one appears."""
    return [(cap, max(dur, read_time(cap)) if cap else dur, end) for cap, dur, end in plan]


def wav(name, x, **kw):
    return audio.write_wav(f"l3_{name}", cs.fade(x), **kw)


def tex(s, size=40, t2c=None, color=INK):
    m = Tex(s, font_size=size, t2c=t2c or {})
    if not t2c:
        m.set_color(color)
    return m


def label_box(mob, color=ACCENT, buff=0.2):
    return SurroundingRectangle(mob, buff=buff).set_stroke(color, 2)


# ---------------------------------------------------------------------------
class H1_SmoothOrTense(HarmonyScene):
    def construct(self):
        self.chapter_card("Why Some Notes Clash", "The maths of smooth and tense sounds",
                          kicker="Math in Motion · Lesson 3", hold=1.5)

        # two intervals side by side: their combined waves over 30 ms (real frequencies)
        t = np.linspace(0, 0.03, 1500)
        panels = VGroup()
        specs = [("A + E", "a perfect fifth, 3:2", E4_JUST, GOOD_COLOR),
                 ("A + B♭", "a minor second, 16:15", BB3, BAD_COLOR)]
        for name, sub, f2, col in specs:
            ax = make_axes([0, 0.03], [-2.2, 2.2], 5.6, 1.9)
            y = np.sin(TAU * A3 * t) + np.sin(TAU * f2 * t)
            curve = curve_from_samples(ax, t, y, WARM, 2.5)
            head = VGroup(txt(name, 34), txt(sub, 22, MUTED)).arrange(DOWN, buff=0.12)
            head.next_to(ax, UP, buff=0.3)
            frame = SurroundingRectangle(VGroup(ax, head), buff=0.3).set_stroke(GRID, 2)
            panels.add(VGroup(frame, ax, curve, head))
        panels.arrange(RIGHT, buff=0.7).shift(0.5 * UP)
        tlabel = txt("30 milliseconds of the combined sound wave", 20, MUTED).next_to(panels, DOWN, buff=0.25)

        smooth = wav("fifth", cs.harmonic_tone(A3, 2.6) + cs.harmonic_tone(E4_JUST, 2.6))
        tense = wav("minor2", cs.harmonic_tone(A3, 2.6) + cs.harmonic_tone(BB3, 2.6))

        self.play(LaggedStartMap(FadeIn, panels, lag_ratio=0.3), FadeIn(tlabel), run_time=1.4)
        self.caption("Two notes played together: some pairs sound smooth, others tense.")
        self.caption("This pair sounds smooth: A and E, a perfect fifth.")
        dims = [p_[0].copy().set_fill(BG_COLOR, 0.78).set_stroke(width=0) for p_ in panels]
        self.play(FadeIn(dims[1]), run_time=0.4)
        self.play_sound(smooth, gain=-8, after_voice=False)
        self.wait(2.8)
        self.caption("This pair sounds tense: A and B-flat, a minor second.")
        self.play(FadeOut(dims[1]), FadeIn(dims[0]), run_time=0.4)
        self.play_sound(tense, gain=-8, after_voice=False)
        self.wait(2.8)
        self.play(FadeOut(dims[0]), run_time=0.4)
        self.caption("Notice the fifth's wave repeats neatly. The second's doesn't.")
        self.caption("That difference is in the waves, and we can calculate it.")

        ideas = VGroup(*[VGroup(txt(n, 24, ACCENT), txt(t_, 34)).arrange(DOWN, buff=0.15)
                         for n, t_ in [("Idea 1", "Beats"), ("Idea 2", "Roughness"), ("Idea 3", "Harmonicity")]])
        ideas.arrange(RIGHT, buff=1.6).move_to(0.3 * UP)
        self.play(FadeOut(panels), FadeOut(tlabel), run_time=0.6)
        self.caption_during("Three ideas explain it: beats, roughness and harmonicity.",
                            LaggedStartMap(FadeIn, ideas, shift=0.2 * UP, lag_ratio=0.3), run_time=1.5)
        self.end_scene(ideas)


# ---------------------------------------------------------------------------
class H2_Beats(HarmonyScene):
    def construct(self):
        self.chapter_card("Idea 1: Beats", "What happens when two close notes add up", hold=1.0)

        # drawn in "cycles per window" so individual waves are visible; heard at 440 and 443 Hz
        f1, f2 = 20.0, 22.0
        t = np.linspace(0, 1, 2400)
        y1, y2 = np.sin(TAU * f1 * t), np.sin(TAU * f2 * t)
        ax1 = make_axes([0, 1], [-1.3, 1.3], 11, 0.9).move_to(2.55 * UP)
        ax2 = make_axes([0, 1], [-1.3, 1.3], 11, 0.9).move_to(1.35 * UP)
        ax3 = make_axes([0, 1], [-2.4, 2.4], 11, 2.0).move_to(0.95 * DOWN)
        c1 = curve_from_samples(ax1, t, y1, TONE1, 2.5)
        c2 = curve_from_samples(ax2, t, y2, TONE2, 2.5)
        c3 = curve_from_samples(ax3, t, y1 + y2, WARM, 3)
        l1 = tex(r"f_1", 34, color=TONE1).next_to(ax1, LEFT, buff=0.3)
        l2 = tex(r"f_2", 34, color=TONE2).next_to(ax2, LEFT, buff=0.3)
        l3 = txt("sum", 26, WARM).next_to(ax3, LEFT, buff=0.3)

        a440 = cs.pure_glide(440, 4.0)
        a443 = cs.pure_glide(443, 4.0)
        self.play(ShowCreation(ax1), ShowCreation(ax2), FadeIn(l1), FadeIn(l2), run_time=0.6)
        self.caption_during("Take two pure tones a little apart: 440 and 443 vibrations a second.",
                            ShowCreation(c1), ShowCreation(c2), run_time=1.6)
        self.play(ShowCreation(ax3), FadeIn(l3), run_time=0.5)
        self.caption_during("Add them up, moment by moment.", ShowCreation(c3), run_time=2.5)

        # where they line up and where they cancel
        line_up = [0.0, 0.5, 1.0]
        cancel = [0.25, 0.75]
        marks = VGroup()
        for x in line_up:
            marks.add(Rectangle(width=0.55, height=2.0).move_to(ax3.c2p(x, 0)).set_stroke(GOOD_COLOR, 2))
        for x in cancel:
            marks.add(Rectangle(width=0.55, height=2.0).move_to(ax3.c2p(x, 0)).set_stroke(BAD_COLOR, 2))
        self.caption_during("Where their peaks line up they reinforce; where they oppose, they cancel.",
                            LaggedStartMap(ShowCreation, marks, lag_ratio=0.2), run_time=1.5)
        env = 2 * np.abs(np.cos(np.pi * (f2 - f1) * t))
        env_up = curve_from_samples(ax3, t, env, PROBE_COLOR, 3)
        env_dn = curve_from_samples(ax3, t, -env, PROBE_COLOR, 3)
        self.caption_during("So the sum swells and fades. That slow wobble is called beating.",
                            FadeOut(marks), ShowCreation(env_up), ShowCreation(env_dn), run_time=1.5)
        self.play_sound(wav("beats_440_443", a440 + a443), gain=-8)
        self.wait(4.0)

        # the identity
        plots = VGroup(ax1, ax2, ax3, c1, c2, c3, l1, l2, l3, env_up, env_dn)
        self.play(plots.animate.scale(0.55).to_edge(UP, buff=0.3), run_time=0.9)
        eq1 = tex(r"\sin(2\pi f_1 t) + \sin(2\pi f_2 t)", 44, t2c={"f_1": TONE1, "f_2": TONE2})
        cos_part = tex(r"2\cos\left(2\pi\,\frac{f_1 - f_2}{2}\,t\right)", 44)
        sin_part = tex(r"\sin\left(2\pi\,\frac{f_1 + f_2}{2}\,t\right)", 44)
        eq2 = VGroup(tex("=", 44), cos_part, sin_part).arrange(RIGHT, buff=0.18)
        eqs = VGroup(eq1, eq2).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(0.6 * DOWN)
        self.caption_during("A trig identity, sum-to-product, turns the sum into a product.",
                            Write(eq1), run_time=1.2)
        self.play(Write(eq2), run_time=1.6)
        box_fast = label_box(sin_part, WARM, 0.08)
        box_slow = label_box(cos_part, PROBE_COLOR, 0.08)
        self.caption_during("The sine is one fast tone at the average pitch: 441.5 Hz.",
                            ShowCreation(box_fast), run_time=0.8)
        self.caption_during("The cosine is a slow volume knob, turning at half the difference.",
                            ReplacementTransform(box_fast, box_slow), run_time=0.8)
        self.caption("Loudness ignores the sign, so the swell comes twice per turn of the knob.")
        rate = tex(r"\text{beat rate} = |f_1 - f_2|", 50, t2c={"f_1": TONE1, "f_2": TONE2})
        rate.next_to(eqs, DOWN, buff=0.55)
        rbox = label_box(rate, ACCENT)
        self.caption_during("So the beat rate is simply the difference of the two frequencies.",
                            FadeIn(rate, shift=0.2 * UP), ShowCreation(rbox), run_time=1.0)

        # count along: 3 beats per second for 4 seconds
        self.caption("443 minus 440: three beats a second. Listen and count.")
        self.finish_reading()
        counter = VGroup(*[Dot(radius=0.08).set_color(GRID) for _ in range(12)]).arrange(RIGHT, buff=0.2)
        counter.next_to(rbox, RIGHT, buff=0.45)
        self.play(VGroup(rate, rbox).animate.shift(2.2 * LEFT), FadeIn(counter.shift(2.2 * LEFT)), run_time=0.4)
        self._sound(wav("beats_count", a440 + a443), -8, "music")
        for i in range(12):                       # loudness peaks at t = 0, 1/3, 2/3, ...
            self.play(counter[i].animate.set_color(WARM).scale(1.25), run_time=0.12)
            self.wait(1 / 3 - 0.12)
        self.end_scene(plots, eqs, box_slow, rate, rbox, counter)


# ---------------------------------------------------------------------------
class H3_Roughness(HarmonyScene):
    def construct(self):
        self.chapter_card("Idea 2: Roughness", "When beating gets too fast to count", hold=1.0)

        base = 440.0
        df = ValueTracker(1.0)
        # live combined wave over 0.25 s at true frequencies
        t = np.linspace(0, 0.25, 2600)
        wave_ax = make_axes([0, 0.25], [-2.3, 2.3], 11.5, 2.2).move_to(1.7 * UP)
        wave = always_redraw(lambda: curve_from_samples(
            wave_ax, t, np.sin(TAU * base * t) + np.sin(TAU * (base + df.get_value()) * t), WARM, 1.6))
        wlabel = txt("a quarter of a second of 440 Hz plus a second tone", 20, MUTED).next_to(wave_ax, UP, buff=0.15)

        # zone bar for the gap in Hz (approximate, near A4)
        bar_ax = NumberLine(x_range=[0, 150, 25], width=11.5, include_numbers=False, include_tip=False).set_stroke(MUTED, 2)
        bar_ax.move_to(0.9 * DOWN)
        nums = VGroup(*[txt(str(v), 20, MUTED).next_to(bar_ax.n2p(v), DOWN, buff=0.15) for v in range(0, 151, 25)])
        zones = [(0, 12, "slow wobble", PROBE_COLOR), (12, 75, "rough", BAD_COLOR), (110, 150, "two clear notes", GOOD_COLOR)]
        zone_mobs = VGroup()
        for lo, hi, name, col in zones:
            r = Rectangle(width=bar_ax.n2p(hi)[0] - bar_ax.n2p(lo)[0], height=0.32)
            r.move_to((bar_ax.n2p(lo) + bar_ax.n2p(hi)) / 2 + 0.3 * UP).set_fill(col, 0.35).set_stroke(width=0)
            zone_mobs.add(VGroup(r, txt(name, 20, col).next_to(r, UP, buff=0.1)))
        pointer = always_redraw(lambda: Triangle().scale(0.12).rotate(PI).set_fill(INK, 1).set_stroke(width=0)
                                .move_to(bar_ax.n2p(min(df.get_value(), 150)) + 0.62 * UP))
        readout = always_redraw(lambda: VGroup(
            txt("gap", 24, MUTED), DecimalNumber(df.get_value(), num_decimal_places=0, font_size=40).set_color(INK),
            txt("Hz  =  beats per second", 24, MUTED)).arrange(RIGHT, buff=0.2).next_to(bar_ax, DOWN, buff=0.75))
        axis_name = txt("gap between the two tones (Hz)", 20, MUTED).next_to(nums, DOWN, buff=0.12).align_to(bar_ax, RIGHT)

        # one timeline drives both the picture and the sound
        plan = [  # (caption or None, duration, gap at end)
            ("Start the second tone just above 440 Hz, and slide it upward.", 3.6, 3.0),
            ("A few beats per second: a gentle, slow wobble.", 3.4, 8.0),
            ("Twenty or thirty a second: too fast to count. We hear roughness.", 4.6, 30.0),
            (None, 2.4, 60.0),
            ("Past about 100 Hz apart, the ear hears two separate notes.", 4.2, 120.0),
            ("The roughness fades away.", 3.0, 150.0),
        ]
        plan = fit_plan(plan)
        total = sum(p[1] for p in plan)
        n = int(total * SR)
        gaps = np.concatenate([np.linspace(a, b, int(d * SR), endpoint=False)
                               for (_, d, b), a in zip(plan, [1.0] + [p[2] for p in plan[:-1]])])
        gaps = np.pad(gaps, (0, max(0, n - len(gaps))), mode="edge")[:n]
        tt = np.arange(n) / SR
        sound = np.sin(TAU * base * tt) + np.sin(np.cumsum(TAU * (base + gaps) / SR))

        self.play(ShowCreation(wave_ax), FadeIn(wlabel), ShowCreation(bar_ax), FadeIn(nums), FadeIn(axis_name),
                  FadeIn(zone_mobs), run_time=0.8)
        self.add(wave, pointer, readout)
        self.finish_reading()
        self._sound(wav("rough_glide", sound), -10, "music")
        for cap, dur, end in plan:
            if cap:
                self.caption_during(cap, ApplyMethod(df.set_value, end, rate_func=linear), run_time=dur)
            else:
                self.play(df.animate.set_value(end), run_time=dur, rate_func=linear)
        self.finish_reading()
        wave.clear_updaters(); pointer.clear_updaters(); readout.clear_updaters()
        self.play(*[FadeOut(m) for m in (wave_ax, wave, wlabel, bar_ax, nums, zone_mobs, pointer, readout, axis_name)],
                  run_time=0.7)

        # the curve, built from two exponentials
        ax = make_axes([0, 150, 25], [0, 1.0, 0.25], 8.6, 3.7, with_ticks=True).move_to(0.75 * DOWN + 1.6 * RIGHT)
        xl = txt("gap (Hz)", 20, MUTED).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        xnums = VGroup(*[txt(str(v), 18, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.12) for v in range(0, 151, 25)])
        title = txt("Plomp & Levelt (1965): how rough do two pure tones sound?", 24, MUTED).to_edge(UP, buff=0.4)
        self.play(FadeIn(title), ShowCreation(ax), FadeIn(xl), FadeIn(xnums), run_time=0.8)
        self.caption("Plomp and Levelt asked listeners to rate pairs of pure tones just like these.")
        self.caption("Sethares later captured their results with two exponential curves.")

        s = cs.scale(base)
        xs = np.linspace(0, 150, 600)
        e1 = np.exp(-cs.B1 * s * xs)
        e2 = np.exp(-cs.B2 * s * xs)
        d = e1 - e2
        k = 1 / d.max()                       # draw the difference scaled to fill the plot
        c_e1 = curve_from_samples(ax, xs, e1, TONE1, 3)
        c_e2 = curve_from_samples(ax, xs, e2, TONE2, 3)
        eq = tex(r"d(\Delta f) = e^{-b_1 s\,\Delta f} - e^{-b_2 s\,\Delta f}", 42,
                 t2c={r"e^{-b_1 s\,\Delta f}": TONE1, r"e^{-b_2 s\,\Delta f}": TONE2})
        eq.to_edge(LEFT, buff=0.5).shift(2.35 * UP)
        self.play(Write(eq), run_time=1.4)
        self.caption_during("The blue one fades slowly; the green one fades faster.",
                            ShowCreation(c_e1), ShowCreation(c_e2), run_time=1.6)
        c_d = curve_from_samples(ax, xs, d * k, WARM, 4)
        self.caption_during("Subtract them: the difference rises, peaks, then dies away.",
                            ShowCreation(c_d), c_e1.animate.set_stroke(opacity=0.35),
                            c_e2.animate.set_stroke(opacity=0.35), run_time=1.6)
        pk = cs.peak_gap(base)
        pk_dot = dot(ax.c2p(pk, 1.0), WARM, 0.1)
        pk_lab = txt(f"roughest: {pk:.0f} Hz apart", 22, WARM).next_to(pk_dot, UR, buff=0.12)
        cb = float(cs.critical_band(base))
        self.caption_during(f"Roughest about {pk:.0f} Hz apart near A4: a quarter of the ear's critical band.",
                            FadeIn(pk_dot), FadeIn(pk_lab), run_time=0.8)
        cb_line = DashedLine(ax.c2p(cb, 0), ax.c2p(cb, 0.95)).set_stroke(GOOD_COLOR, 2)
        cb_lab = txt(f"critical band ≈ {cb:.0f} Hz", 20, GOOD_COLOR).next_to(cb_line, UP, buff=0.08)
        self.caption_during("A critical band is the stretch of pitch one spot of the inner ear responds to.",
                            ShowCreation(cb_line), FadeIn(cb_lab), run_time=0.8)

        eq_s = tex(r"s = \frac{d^*}{s_1 f_{\min} + s_2}", 40, t2c={r"f_{\min}": WARM}).next_to(eq, DOWN, buff=0.4, aligned_edge=LEFT)
        consts = VGroup(txt("b₁ = 3.5,  b₂ = 5.75,  d* = 0.24", 18, MUTED),
                        txt("s₁ = 0.021,  s₂ = 19", 18, MUTED)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        consts.next_to(eq_s, DOWN, buff=0.25, aligned_edge=LEFT)
        self.caption_during("The scale s depends on the lower note's pitch.", Write(eq_s), FadeIn(consts), run_time=1.2)

        # higher notes: wider bands, the hump stretches
        others = VGroup()
        for f, col in [(220, BLUE_B), (880, PURPLE_B)]:
            ss = cs.scale(f)
            dd = (np.exp(-cs.B1 * ss * xs) - np.exp(-cs.B2 * ss * xs)) * k
            c = curve_from_samples(ax, xs, dd, col, 3)
            lab = txt(f"{f} Hz", 18, col).next_to(ax.c2p(150, dd[-1]), RIGHT, buff=0.1)
            others.add(VGroup(c, lab))
        base_lab = txt("440 Hz", 18, WARM).next_to(ax.c2p(150, float(d[-1] * k)), RIGHT, buff=0.1)
        self.caption_during("Lower note at 220, 440 and 880 Hz: higher notes have wider bands, so the hump stretches.",
                            FadeOut(c_e1), FadeOut(c_e2), FadeIn(base_lab),
                            LaggedStartMap(ShowCreation, others, lag_ratio=0.4), run_time=1.8)
        self.caption("The same gap in hertz can be smooth up high and rough down low.")
        self.end_scene(title, ax, xl, xnums, eq, eq_s, consts, c_d, pk_dot, pk_lab, cb_line, cb_lab, others, base_lab)


# ---------------------------------------------------------------------------
class H4_AddingUpPartials(HarmonyScene):
    def construct(self):
        self.chapter_card("Putting it together", "Real notes are stacks of partials", hold=1.0)

        f0 = A3
        fa, aa = cs.partials(f0)
        r = ValueTracker(1.0)

        sp = make_axes([0, 2900, 500], [0, 1.15], 12, 1.6).move_to(2.15 * UP)
        sp_lab = txt("frequency (Hz)", 18, MUTED).next_to(sp.x_axis, DOWN, buff=0.12).align_to(sp, RIGHT)
        sp_nums = VGroup(*[txt(str(v), 16, MUTED).next_to(sp.c2p(v, 0), DOWN, buff=0.08) for v in range(0, 2901, 500)])
        bars_a = Bars(sp, fa, aa, colors=[TONE1] * 6, bar_width=0.07)
        bars_b = Bars(sp, fa, aa * 0.92, colors=[TONE2] * 6, bar_width=0.07)

        def move_b(m):                      # Bars is updated in place (always_redraw can't rebuild it)
            m.xs = fa * r.get_value()
            m.set_data(aa * 0.92, [TONE2] * 6)
        bars_b.add_updater(move_b)
        la = txt("note 1: A (220 Hz) and its partials", 20, TONE1).next_to(sp, UP, buff=0.05).align_to(sp, LEFT)
        lb = txt("note 2: r × 220 Hz", 20, TONE2).next_to(la, RIGHT, buff=0.6)

        def rub_lines():
            g = VGroup()
            fb = fa * r.get_value()
            for i in range(6):
                for j in range(6):
                    dij = float(cs.roughness(fa[i], fb[j], aa[i], aa[j]))
                    if dij > 0.04:
                        x0, x1 = sorted((fa[i], fb[j]))
                        p0, p1 = sp.c2p(x0, 0), sp.c2p(x1, 1.12)
                        w = max(p1[0] - p0[0], 0.04) + 0.06
                        g.add(Rectangle(width=w, height=p1[1] - p0[1]).move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
                              .set_fill(BAD_COLOR, min(0.55, 2.5 * dij)).set_stroke(width=0))
            return g
        rubs = always_redraw(rub_lines)

        ratios = np.linspace(1.0, 2.05, 1200)
        D = cs.dissonance_curve(f0, ratios)
        Dn = D / D.max()
        dax = make_axes([0, 1.05, 0.25], [0, 1.05, 0.5], 10.5, 2.6, with_ticks=True).move_to(1.25 * DOWN + 0.4 * RIGHT)
        rp = lambda x, y: dax.c2p(np.asarray(x) - 1.0, y)        # noqa: E731  (ratio r on the axis)
        dnums = VGroup(*[txt(f"{v:g}", 18, MUTED).next_to(rp(v, 0), DOWN, buff=0.1) for v in (1, 1.25, 1.5, 1.75, 2)])
        dlab = txt("ratio r", 18, MUTED).next_to(dax.x_axis, RIGHT, buff=0.15)
        ylab = txt("total roughness", 18, MUTED).rotate(PI / 2).next_to(dax.y_axis, LEFT, buff=0.15)
        traced = always_redraw(lambda: curve_from_samples(
            dax, ratios[ratios <= r.get_value()] - 1.0, Dn[ratios <= r.get_value()], WARM, 3)
            if r.get_value() > 1.001 else VMobject())
        cursor = always_redraw(lambda: dot(rp(r.get_value(), float(np.interp(r.get_value(), ratios, Dn))), WARM, 0.07))

        self.play(ShowCreation(sp), FadeIn(sp_lab), FadeIn(sp_nums), run_time=0.6)
        self.caption_during("A real note isn't one frequency. It's a stack: f, 2f, 3f and so on.",
                            LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars_a], lag_ratio=0.15), FadeIn(la), run_time=1.5)
        self.add(bars_b)
        self.caption_during("A second note brings its own stack, at r times the first note's pitch.", FadeIn(lb), run_time=0.8)
        eq = tex(r"D(r) = \sum_i \sum_j a_i\, a_j\; d\left(f_i,\; r f_j\right)", 40,
                 t2c={"f_i": TONE1, "r f_j": TONE2, "D(r)": WARM}).move_to(1.0 * DOWN)
        self.caption("Every partial of one note can rub against every partial of the other.")
        self.add(rubs)
        self.caption_during("Add up all of those roughness scores, and you get one number per interval.",
                            Write(eq), run_time=1.4)
        self.play(eq.animate.scale(0.75).move_to([3.3, 0.62, 0]), run_time=0.7)
        self.play(ShowCreation(dax), FadeIn(dnums), FadeIn(dlab), FadeIn(ylab), run_time=0.7)
        self.add(traced, cursor)

        plan = [("Now slide the second note from unison up to an octave.", 4.0, 1.12),
                ("Most positions are rough: partials land close, but not together.", 5.0, 1.42),
                ("But at certain ratios the roughness suddenly collapses.", 5.0, 1.78),
                (None, 4.0, 2.05)]
        plan = fit_plan(plan)
        total = sum(p[1] for p in plan)
        n = int(total * SR)
        rs = np.concatenate([np.linspace(a, b, int(d_ * SR), endpoint=False)
                             for (_, d_, b), a in zip(plan, [1.0] + [p[2] for p in plan[:-1]])])
        rs = np.pad(rs, (0, max(0, n - len(rs))), mode="edge")[:n]
        phase = np.cumsum(TAU * f0 * rs / SR)
        note2 = sum(aa[k_] * np.sin((k_ + 1) * phase) for k_ in range(6))
        self.finish_reading()
        self._sound(wav("ratio_glide", cs.harmonic_tone(f0, total) + note2), -10, "music")
        for cap, dur, end in plan:
            if cap:
                self.caption_during(cap, ApplyMethod(r.set_value, end, rate_func=linear), run_time=dur)
            else:
                self.play(r.animate.set_value(end), run_time=dur, rate_func=linear)
        traced.clear_updaters()
        full = curve_from_samples(dax, ratios - 1.0, Dn, WARM, 3)
        self.remove(traced); self.add(full)

        # name the dips
        names = {Fraction(6, 5): "minor 3rd", Fraction(5, 4): "major 3rd", Fraction(4, 3): "4th",
                 Fraction(3, 2): "5th", Fraction(5, 3): "major 6th", Fraction(2, 1): "octave"}
        tags = VGroup()
        for k_, (fr, nm) in enumerate(names.items()):
            x = float(fr)
            y = float(np.interp(x, ratios, Dn))
            tag = VGroup(txt(f"{fr.numerator}/{fr.denominator}", 18, INK), txt(nm, 15, MUTED)).arrange(DOWN, buff=0.04)
            tag.next_to(rp(x, y), UP if fr in (Fraction(5, 4), Fraction(2, 1)) else DOWN, buff=0.1)
            tags.add(VGroup(dot(rp(x, y), GOOD_COLOR, 0.06), tag))
        self.caption_during("The dips land exactly on the intervals musicians call consonant.",
                            LaggedStartMap(FadeIn, tags, lag_ratio=0.15), run_time=1.6)

        # fifth vs minor second
        self.caption_during("At 3:2 the partials either coincide exactly or sit far apart.",
                            r.animate.set_value(1.5), run_time=1.2)
        coincide = VGroup(*[label_box(VMobject().set_points_as_corners([sp.c2p(f, 0), sp.c2p(f, 1.0)]), GOOD_COLOR, 0.06)
                            for f in (660, 1320)])
        self.play(ShowCreation(coincide), run_time=0.5)
        self.play_sound(wav("fifth_h", cs.harmonic_tone(A3, 2.4) + cs.harmonic_tone(330, 2.4)), gain=-8)
        self.wait(2.4)
        self.play(FadeOut(coincide), run_time=0.3)
        self.caption_during("At 16:15, nearly every partial lands close enough to rub.",
                            r.animate.set_value(16 / 15), run_time=1.2)
        self.play_sound(wav("minor2_h", cs.harmonic_tone(A3, 2.4) + cs.harmonic_tone(BB3, 2.4)), gain=-8)
        self.wait(2.4)
        self.finish_reading()
        bars_b.clear_updaters(); rubs.clear_updaters(); cursor.clear_updaters()
        self.end_scene(sp, sp_lab, sp_nums, bars_a, bars_b, rubs, la, lb, eq, dax, dnums, dlab, ylab, full, cursor, tags)


# ---------------------------------------------------------------------------
class H5_Harmonicity(HarmonyScene):
    def construct(self):
        self.chapter_card("Idea 3: Harmonicity", "Waves that repeat together", hold=1.0)

        T = 0.03
        t = np.linspace(0, T, 2400)
        ax1 = make_axes([0, T], [-1.3, 1.3], 11.5, 0.75).move_to(2.6 * UP)
        ax2 = make_axes([0, T], [-1.3, 1.3], 11.5, 0.75).move_to(1.6 * UP)
        ax3 = make_axes([0, T], [-2.4, 2.4], 11.5, 1.6).move_to(0.05 * DOWN)
        c1 = curve_from_samples(ax1, t, np.sin(TAU * A3 * t), TONE1, 2.2)
        c2 = curve_from_samples(ax2, t, np.sin(TAU * E4_JUST * t), TONE2, 2.2)
        y = np.sin(TAU * A3 * t) + np.sin(TAU * E4_JUST * t)
        c3 = curve_from_samples(ax3, t, y, WARM, 2.6)
        labs = VGroup(txt("A 220", 20, TONE1).next_to(ax1, LEFT, buff=0.2),
                      txt("E 330", 20, TONE2).next_to(ax2, LEFT, buff=0.2),
                      txt("sum", 20, WARM).next_to(ax3, LEFT, buff=0.2))
        tl = txt("30 milliseconds", 18, MUTED).next_to(ax3, DOWN, buff=0.15).align_to(ax3, RIGHT)
        self.play(*[ShowCreation(m) for m in (ax1, ax2, ax3)], FadeIn(labs), FadeIn(tl), run_time=0.6)
        self.caption_during("Here is a fifth again: A at 220 Hz and E at 330 Hz.",
                            ShowCreation(c1), ShowCreation(c2), run_time=1.4)
        self.play(ShowCreation(c3), run_time=1.6)

        period = 1 / 110
        blocks = VGroup()
        for k in range(int(T / period) + 1):
            a, b = k * period, min((k + 1) * period, T)
            if b - a < 1e-4:
                continue
            rct = Rectangle(width=ax3.c2p(b, 0)[0] - ax3.c2p(a, 0)[0], height=3.9)
            rct.move_to([(ax3.c2p(a, 0)[0] + ax3.c2p(b, 0)[0]) / 2, 1.3, 0])
            rct.set_fill([PROBE_COLOR, BLUE_E][k % 2], 0.13).set_stroke(PROBE_COLOR, 1, 0.5)
            blocks.add(rct)
        self.caption_during("The combined wave repeats exactly every 9.1 milliseconds.",
                            FadeIn(blocks), run_time=1.0)
        self.caption("Each repeat holds two cycles of A and three of E: the ratio 3:2.")

        eq1 = tex(r"\frac{f_2}{f_1} = \frac{p}{q}\ \text{(lowest terms)} \quad\Longrightarrow\quad "
                  r"T = \frac{q}{f_1} = \frac{1}{\gcd(f_1,\, f_2)}", 40,
                  t2c={"f_1": TONE1, "f_2": TONE2, "T": PROBE_COLOR})
        eq1.move_to(2.05 * DOWN)
        self.caption_during("In general, a ratio p:q shares a period of q over f₁.", Write(eq1), run_time=1.6)
        self.caption("That is one over the greatest common divisor of the two frequencies: 110 Hz here.")
        self.caption("The brain tends to hear that shared repetition as a low pitch of its own.")

        # minor second over a longer window
        T2 = 0.08
        t2 = np.linspace(0, T2, 4000)
        y2 = np.sin(TAU * A3 * t2) + np.sin(TAU * BB3 * t2)
        ax4 = make_axes([0, T2], [-2.4, 2.4], 11.5, 1.6).move_to(ax3)
        c4 = curve_from_samples(ax4, t2, y2, WARM, 1.8)
        p2 = 15 / A3
        blk2 = Rectangle(width=ax4.c2p(p2, 0)[0] - ax4.c2p(0, 0)[0], height=1.8)
        blk2.move_to([(ax4.c2p(0, 0)[0] + ax4.c2p(p2, 0)[0]) / 2, ax4.get_center()[1], 0])
        blk2.set_fill(BAD_COLOR, 0.12).set_stroke(BAD_COLOR, 1.5)
        tl2 = txt("80 milliseconds", 18, MUTED).move_to(tl)
        self.play(FadeOut(VGroup(ax1, ax2, c1, c2, blocks, labs[0], labs[1])), FadeOut(c3), FadeOut(ax3),
                  FadeIn(ax4), Transform(tl, tl2), run_time=0.7)
        lab4 = txt("A + B♭", 20, WARM).next_to(ax4, LEFT, buff=0.2)
        self.remove(labs[2])
        self.caption_during("A minor second is 16:15. Its shared period: 15 cycles of A.",
                            ShowCreation(c4), FadeIn(lab4), run_time=1.6)
        self.caption_during("That's 68 milliseconds: too long to hear as one repeating pattern.",
                            FadeIn(blk2), run_time=0.8)

        # table of shared periods at A3
        self.play(FadeOut(VGroup(ax4, c4, blk2, lab4, tl)), eq1.animate.scale(0.8).to_edge(UP, buff=0.4), run_time=0.7)
        rows = [("octave", Fraction(2, 1)), ("perfect fifth", Fraction(3, 2)), ("perfect fourth", Fraction(4, 3)),
                ("major third", Fraction(5, 4)), ("minor third", Fraction(6, 5)),
                ("minor second", Fraction(16, 15)), ("tritone", Fraction(45, 32))]
        table = VGroup()
        head = VGroup(txt("interval", 22, MUTED), txt("ratio", 22, MUTED), txt("repeats every", 22, MUTED))
        table.add(head)
        for nm, fr in rows:
            ms = 1000 * fr.denominator / A3
            col = GOOD_COLOR if ms < 25 else BAD_COLOR
            table.add(VGroup(txt(nm, 24), txt(f"{fr.numerator}:{fr.denominator}", 24),
                             txt(f"{ms:.1f} ms", 24, col)))
        for row in table:
            for i, cell in enumerate(row):
                cell.move_to([[-3.6, 0.0, 3.4][i], 0, 0])
        table.arrange(DOWN, buff=0.22).move_to(0.35 * DOWN)
        for row in table:
            for i, cell in enumerate(row):
                cell.set_x([-3.6, 0.0, 3.4][i])
        self.caption_during("Simple ratios repeat quickly. Complex ones barely repeat at all.",
                            LaggedStartMap(FadeIn, table, lag_ratio=0.12), run_time=1.8)
        self.caption("Measured from A at 220 Hz. Green: under 25 ms. Red: much longer.")

        # equal temperament
        self.play(FadeOut(table), run_time=0.5)
        et = tex(r"2^{7/12} = 1.4983 \quad\text{vs}\quad \tfrac{3}{2} = 1.5", 46).move_to(0.9 * UP)
        et2 = tex(r"3 \times 220 = 660\ \text{Hz} \qquad 2 \times 329.63 = 659.26\ \text{Hz}", 40,
                  t2c={"660": TONE1, "659.26": TONE2}).next_to(et, DOWN, buff=0.5)
        et3 = txt("they beat about 0.7 times a second: a slow, gentle shimmer", 26, MUTED).next_to(et2, DOWN, buff=0.4)
        self.caption_during("A modern piano tunes the fifth a hair flat: 2 to the 7/12, not exactly 3/2.",
                            Write(et), run_time=1.2)
        self.caption_during("So A's third partial and E's second sit 0.7 Hz apart.", FadeIn(et2), run_time=0.8)
        self.caption_during("Close enough that the ear still groups them as a fifth.", FadeIn(et3), run_time=0.8)

        # evidence and the cultural caveat
        self.play(FadeOut(VGroup(et, et2, et3)), run_time=0.5)
        ev = VGroup(
            VGroup(txt("McDermott et al. 2010 · 250+ Western listeners", 22, ACCENT),
                   txt("Liking harmonic sounds predicted liking consonant chords.", 28)).arrange(DOWN, buff=0.15),
            VGroup(txt("McDermott et al. 2016 · the Tsimane' of Bolivia", 22, ACCENT),
                   txt("Little exposure to Western music: consonant and dissonant", 28),
                   txt("chords rated equally pleasant, though roughness was disliked.", 28)).arrange(DOWN, buff=0.12),
        ).arrange(DOWN, buff=0.6).move_to(0.4 * DOWN)
        self.caption_during("Does harmonicity explain what we like? Partly.", FadeIn(ev[0], shift=0.2 * UP), run_time=1.0)
        self.caption_during("But in a culture with little Western harmony, consonance wasn't preferred.",
                            FadeIn(ev[1], shift=0.2 * UP), run_time=1.0)
        self.caption("The physics is universal. How pleasant it feels is partly learned.")
        self.end_scene(eq1, ev)


# ---------------------------------------------------------------------------
class H6_Recap(HarmonyScene):
    def construct(self):
        cards = VGroup()
        items = [
            ("Beats", r"\sin a + \sin b = 2\cos\tfrac{a-b}{2}\,\sin\tfrac{a+b}{2}",
             "two close tones wobble |f₁ − f₂| times a second"),
            ("Roughness", r"d = e^{-b_1 s\,\Delta f} - e^{-b_2 s\,\Delta f}",
             "fast beating sounds rough; worst near a quarter critical band"),
            ("Harmonicity", r"T = \frac{1}{\gcd(f_1, f_2)}",
             "simple ratios line up partials and repeat quickly"),
        ]
        for name, formula, line in items:
            card = VGroup(txt(name, 30, ACCENT), tex(formula, 36), txt(line, 22, MUTED)).arrange(DOWN, buff=0.25)
            cards.add(card)
        cards.arrange(DOWN, buff=0.55).move_to(0.35 * UP)
        self.caption_during("Three ideas, one story.", LaggedStartMap(FadeIn, cards, shift=0.2 * UP, lag_ratio=0.35),
                            run_time=2.0)
        self.caption("Beats from adding waves. Roughness when they beat fast. Harmonicity when they line up.")
        self.caption("Next lesson: brightness, tempo, bass and what music does to the brain.")
        self.end_scene(cards)
