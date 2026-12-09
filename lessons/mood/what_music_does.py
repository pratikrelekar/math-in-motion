"""
Lesson 4 · What Music Does to Us: brightness, tempo, bass, the brain, and the myths.

  B1  three measurable features: brightness, tempo, bass
  B2  brightness = spectral centroid, the spectrum's balance point; Lesson 2's E5 clean vs distorted
  B3  tempo is a frequency; finding it by autocorrelation; tempo and the heart (Bernardi 2006)
  B4  bass: wavelength = c / f; why low notes carry rhythm (Hove 2014); felt bass at a concert (Cameron 2022)
  B5  the brain: dopamine and musical chills (Salimpoor 2011, Ferreri 2019); metal and anger (Sharman & Dingle 2015)
  B6  myths: 432 Hz, "healing" frequencies, binaural beats, the Mozart effect
  B7  recap

Captions only for now (common/captions.py keeps each one up long enough to read).
Render:  python render.py lessons/mood/what_music_does.py --headless
Maths:   common/mood.py · background reading: lessons/harmony/README.md
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common import audio  # noqa: E402
from common import mood  # noqa: E402
from common.captions import *  # noqa: E402,F403
from common.style import *  # noqa: E402,F403

SR = audio.SAMPLE_RATE
WARM = GOLD_C
LEFT_EAR, RIGHT_EAR = BLUE_C, MAROON_B


def fade(x, a=0.02, r=0.2):
    env = np.ones(len(x))
    na, nr = int(a * SR), int(r * SR)
    env[:na] = np.linspace(0, 1, na)
    env[-nr:] = np.minimum(env[-nr:], np.linspace(1, 0, nr))
    return x * (env[:, None] if x.ndim == 2 else env)


def wav(name, x, **kw):
    return audio.write_wav(f"l4_{name}", fade(np.asarray(x, float)), **kw)


def bar_chart(values, labels, colors, width=6.0, height=2.6, vmax=None, fmt="{:.0f}", value_size=22):
    """Horizontal-baseline bar chart (bars start at zero), values printed above each bar."""
    vmax = vmax or max(values) * 1.15
    n = len(values)
    slot = width / n
    g = VGroup()
    base = Line(ORIGIN, width * RIGHT).set_stroke(MUTED, 2)
    g.add(base)
    for i, (v, lab, col) in enumerate(zip(values, labels, colors)):
        h = height * v / vmax
        r = Rectangle(width=slot * 0.55, height=max(h, 0.01)).set_fill(col, 0.85).set_stroke(width=0)
        r.move_to(base.get_start() + (i + 0.5) * slot * RIGHT, aligned_edge=DOWN)
        val = txt(fmt.format(v), value_size).next_to(r, UP, buff=0.1)
        name = txt(lab, 20, MUTED).next_to(r, DOWN, buff=0.15)
        g.add(VGroup(r, val, name))
    return g


# ---------------------------------------------------------------------------
class B1_Intro(ReadingScene):
    def construct(self):
        self.chapter_card("What Music Does to Us", "Brightness, tempo, bass, the brain, and the myths",
                          kicker="Math in Motion · Lesson 4", hold=1.5)
        self.caption("Lesson 3 explained smooth versus tense. Music also feels energetic, calm or heavy.")
        items = VGroup()
        for name, formula in [("Brightness", r"c = \frac{\sum f\,|X|}{\sum |X|}"),
                              ("Tempo", r"\text{bpm} = \frac{60}{\tau^*}"),
                              ("Bass", r"\lambda = \frac{c}{f}")]:
            items.add(VGroup(txt(name, 32, ACCENT), tex(formula, 40)).arrange(DOWN, buff=0.35))
        items.arrange(RIGHT, buff=1.4).move_to(0.4 * UP)
        self.caption_during("Three things you can measure do a lot of the work: brightness, tempo and bass.",
                            LaggedStartMap(FadeIn, items, shift=0.2 * UP, lag_ratio=0.3), run_time=1.6)
        self.caption("Then: what happens in the brain, and which popular claims don't survive the evidence.")
        self.end_scene(items)


# ---------------------------------------------------------------------------
class B2_Brightness(ReadingScene):
    def construct(self):
        self.chapter_card("Brightness", "The balance point of a spectrum", hold=1.0)

        f0, n = 220.0, 8
        fs = f0 * np.arange(1, n + 1)
        decay = ValueTracker(0.45)
        ax = make_axes([0, 2000, 250], [0, 1.1], 11, 3.0).move_to(0.9 * UP)
        nums = VGroup(*[txt(str(v), 18, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.1) for v in range(0, 2001, 500)])
        xl = txt("frequency (Hz)", 18, MUTED).next_to(ax.x_axis, DOWN, buff=0.4).align_to(ax, RIGHT)
        bars = Bars(ax, fs, decay.get_value() ** np.arange(n), colors=[WARM] * n, bar_width=0.12)
        bars.add_updater(lambda m: m.set_data(decay.get_value() ** np.arange(n), [WARM] * n))
        cen = lambda: mood.centroid_of_partials(fs, decay.get_value() ** np.arange(n))  # noqa: E731
        fulcrum = always_redraw(lambda: Triangle().scale(0.2).set_fill(PROBE_COLOR, 1).set_stroke(width=0)
                                .next_to(ax.c2p(cen(), 0), DOWN, buff=0.0))
        cline = always_redraw(lambda: DashedLine(ax.c2p(cen(), 0), ax.c2p(cen(), 1.05)).set_stroke(PROBE_COLOR, 2))
        readout = always_redraw(lambda: VGroup(txt("centroid", 24, PROBE_COLOR),
                                               DecimalNumber(cen(), num_decimal_places=0, font_size=36).set_color(INK),
                                               txt("Hz", 24, MUTED)).arrange(RIGHT, buff=0.15)
                                .next_to(ax.c2p(cen(), 1.05), UP, buff=0.1))

        self.play(ShowCreation(ax), FadeIn(nums), FadeIn(xl), run_time=0.6)
        self.caption_during("A note's partials, like Lesson 3's stacks. Here the upper ones are faint.",
                            LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), run_time=1.4)
        self.add(bars)
        eq = tex(r"c = \frac{\sum_k f_k\,|X_k|}{\sum_k |X_k|}", 46, t2c={"f_k": WARM, "c": PROBE_COLOR})
        eq.to_corner(DL, buff=0.6).shift(1.0 * UP)
        self.caption_during("Brightness has a number: the spectral centroid, a weighted average of frequency.",
                            Write(eq), run_time=1.4)
        self.caption_during("It is the spectrum's balance point, where the bars would balance on a beam.",
                            FadeIn(fulcrum), ShowCreation(cline), FadeIn(readout), run_time=1.0)
        dull = wav("dull", mood.harmonic_note(f0, n, 0.45, 2.2))
        bright = wav("bright", mood.harmonic_note(f0, n, 0.9, 2.2))
        self.caption(f"Faint upper partials: a dull, soft sound. Centroid about {cen():.0f} Hz.")
        self.play_sound(dull, gain=-9)
        self.wait(2.3)
        self.caption_during("Strengthen the upper partials and the balance point slides up.",
                            decay.animate.set_value(0.9), run_time=2.0)
        self.caption(f"A bright, buzzy sound. Centroid about {cen():.0f} Hz.")
        self.play_sound(bright, gain=-9)
        self.wait(2.3)

        # Lesson 2's E5, clean vs distorted
        from common import amps, guitar as g
        di = g.natural_strum(g.notes(g.E5), 3.0, seed=1)
        di = di / np.max(np.abs(di)) * 0.9
        engl = amps.ENGL_STYLE(di, gate=False)
        c_di = mood.spectral_centroid(di[: int(1.5 * SR)])
        c_en = mood.spectral_centroid(engl[: int(1.5 * SR)])
        for m in (bars, fulcrum, cline, readout):
            m.clear_updaters()
        self.finish_reading()
        self.play(*[FadeOut(m) for m in (ax, nums, xl, bars, fulcrum, cline, readout)], eq.animate.to_corner(UL, buff=0.5),
                  run_time=0.7)
        chart = bar_chart([c_di, c_en], ["clean E5", "ENGL-style E5"], [PROBE_COLOR, BAD_COLOR],
                          width=6, height=3.0, vmax=3500, fmt="{:,.0f} Hz").move_to(0.3 * DOWN)
        title = txt("Lesson 2's power chord: spectral centroid", 24, MUTED).next_to(chart, UP, buff=0.4)
        self.caption_during("Remember Lesson 2's E5? Here is its centroid, clean and through the amp.",
                            FadeIn(title), FadeIn(chart[0]), FadeIn(chart[1]), run_time=1.0)
        self.play_sound(wav("e5_clean", di[: int(2.5 * SR)]), gain=-9)
        self.wait(2.5)
        self.play(FadeIn(chart[2]), run_time=0.5)
        self.play_sound(wav("e5_engl", engl[: int(2.5 * SR)]), gain=-12)
        self.caption(f"Distortion adds upper harmonics and lifts it from about {c_di:,.0f} to {c_en:,.0f} Hz.")
        self.wait(1.0)

        self.finish_reading()
        self.play(FadeOut(VGroup(chart, title)), run_time=0.5)
        card = source_card("Eerola, Ferrer & Alluri 2012 · 110 instrument sounds",
                           "More high-frequency energy went with more 'energy'",
                           "and less pleasantness in listeners' ratings.").move_to(0.9 * UP)
        card2 = source_card("But: filtering sounds to brighten them",
                            "didn't produce the predicted shift.").next_to(card, DOWN, buff=0.6)
        self.caption_during("Does brightness change how music feels? Listeners' ratings say it goes with energy.",
                            FadeIn(card, shift=0.2 * UP), run_time=1.0)
        self.caption_during("But changing brightness alone didn't move ratings. It's a predictor, not a proven cause.",
                            FadeIn(card2, shift=0.2 * UP), run_time=1.0)
        self.end_scene(eq, card, card2)


# ---------------------------------------------------------------------------
class B3_Tempo(ReadingScene):
    def construct(self):
        self.chapter_card("Tempo", "A rhythm is a frequency too", hold=1.0)

        eq0 = tex(r"f_{\text{beat}} = \frac{\text{bpm}}{60} \qquad 120\ \text{bpm} = 2\ \text{beats per second} = 2\ \text{Hz}", 40)
        eq0.move_to(2.9 * UP)
        self.caption_during("Tempo is just a slow frequency: 120 beats a minute is 2 beats a second, 2 Hz.",
                            Write(eq0), run_time=1.4)

        bpm, bars_n = 120, 2
        drums, onsets = mood.drum_pattern(bpm, bars_n)
        dur = 4 * bars_n * 60 / bpm
        rate = 200
        t, o = mood.onset_envelope(onsets, dur + 0.5, rate)
        o = o / o.max()
        ax = make_axes([0, 4.5], [0, 1.1], 11.5, 1.3).move_to(1.25 * UP)
        oc = curve_from_samples(ax, t, o, WARM, 2.2)
        olab = txt("onset strength: kick, snare, hi-hat", 20, MUTED).next_to(ax, UP, buff=0.08).align_to(ax, LEFT)
        tn = VGroup(*[txt(f"{v} s", 16, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.08) for v in range(5)])
        self.play(ShowCreation(ax), FadeIn(olab), FadeIn(tn), run_time=0.6)
        self.caption("Here is a plain rock beat. Mark the moment each drum hits.")
        self.finish_reading()
        play_head = Line(ax.c2p(0, 0), ax.c2p(0, 1.1)).set_stroke(INK, 2)
        self.add(play_head)
        self._sound(wav("drums120", drums), -6, "music")
        self.play(ShowCreation(oc), play_head.animate.move_to(ax.c2p(dur, 0.55)), run_time=dur, rate_func=linear)
        self.remove(play_head)

        # autocorrelation: slide a copy over itself
        r = mood.autocorrelation(o, int(1.3 * rate))
        lags = np.arange(len(r)) / rate
        tau = ValueTracker(0.0)
        shifted = always_redraw(lambda: curve_from_samples(
            ax, np.clip(t + tau.get_value(), 0, 4.5)[t + tau.get_value() <= 4.5],
            o[t + tau.get_value() <= 4.5], PROBE_COLOR, 2).set_stroke(opacity=0.8))
        rax = make_axes([0, 1.3, 0.25], [-0.3, 1.05], 8.2, 2.2, with_ticks=True).move_to(1.35 * DOWN + 2.3 * RIGHT)
        rnums = VGroup(*[txt(f"{v:g} s", 16, MUTED).next_to(rax.c2p(v, -0.3), DOWN, buff=0.08) for v in (0, 0.25, 0.5, 0.75, 1, 1.25)])
        rlab = txt("how well the copy lines up", 18, MUTED).next_to(rax, UP, buff=0.05).align_to(rax, LEFT)
        traced = always_redraw(lambda: curve_from_samples(rax, lags[lags <= tau.get_value()], r[lags <= tau.get_value()], PROBE_COLOR, 3)
                               if tau.get_value() > 0.01 else VMobject())
        eq = tex(r"R(\tau) = \sum_t o(t)\, o(t + \tau)", 40, t2c={r"o(t + \tau)": PROBE_COLOR}).to_edge(LEFT, buff=0.5).shift(1.0 * DOWN)
        eq.scale(0.9)
        self.finish_reading()
        self.play(FadeOut(eq0), run_time=0.4)
        self.caption_during("Now slide a copy of the rhythm over itself, and score how well the two line up.",
                            Write(eq), ShowCreation(rax), FadeIn(rnums), FadeIn(rlab), run_time=1.4)
        eq.generate_target(); eq.target.next_to(rax, LEFT, buff=0.4)
        self.play(MoveToTarget(eq), run_time=0.5)
        self.add(shifted, traced)
        self.caption_during("The score R(τ) is called the autocorrelation.", ApplyMethod(tau.set_value, 0.5, rate_func=linear), run_time=3.5)
        pk = dot(rax.c2p(0.5, float(np.interp(0.5, lags, r))), WARM, 0.09)
        self.caption_during("It peaks when the copy is shifted by exactly one beat: half a second.",
                            ApplyMethod(tau.set_value, 1.3, rate_func=linear), run_time=4.0)
        self.play(FadeIn(pk), run_time=0.3)
        res = tex(r"\text{tempo} = \frac{60}{\tau^*} = \frac{60}{0.5\ \text{s}} = 120\ \text{bpm}", 40, t2c={r"\tau^*": WARM})
        res.move_to(2.95 * UP)
        self.caption_during("So the tempo is 60 over 0.5: 120 beats per minute. Music apps find tempo this way.",
                            Write(res), run_time=1.2)
        tau.clear_updaters(); shifted.clear_updaters(); traced.clear_updaters()
        self.finish_reading()
        self.play(*[FadeOut(m) for m in (ax, oc, olab, tn, shifted, traced, rax, rnums, rlab, eq, pk, res)], run_time=0.6)

        # tempo and the body
        styles = [("raga", 55), ("slow classical", 70), ("dodecaphonic", 76), ("rap", 103), ("techno", 136), ("fast classical", 150)]
        chart = bar_chart([b for _, b in styles], [s for s, _ in styles],
                          [interpolate_color(PROBE_COLOR, BAD_COLOR, (b - 55) / 95) for _, b in styles],
                          width=11, height=2.6, vmax=170, fmt="{:.0f} bpm", value_size=20).move_to(0.4 * DOWN)
        title = txt("Bernardi, Porta & Sleight 2006 · 24 adults · six styles", 22, ACCENT).next_to(chart, UP, buff=0.35)
        self.caption_during("Does tempo reach the body? One study played six styles to 24 adults.",
                            FadeIn(title), FadeIn(chart), run_time=1.2)
        self.caption("Faster tempos raised breathing, heart rate and blood pressure; slower ones did less.")
        self.caption("A two-minute silence between tracks relaxed them most, below their resting level.")
        self.caption("And their favourite style didn't change the pattern. Tempo itself mattered.")
        self.end_scene(chart, title)


# ---------------------------------------------------------------------------
class B4_Bass(ReadingScene):
    def construct(self):
        self.chapter_card("Bass", "Sound you can feel", hold=1.0)

        eq = tex(r"\lambda = \frac{c}{f}, \qquad c \approx 343\ \text{m/s}", 44, t2c={r"\lambda": WARM}).move_to(2.9 * UP)
        self.caption_during("A sound's wavelength is the speed of sound divided by its frequency.", Write(eq), run_time=1.2)

        scale_ax = make_axes([0, 9, 1], [-1, 1], 12, 1.4).move_to(0.9 * UP)
        mnum = VGroup(*[txt(f"{v} m", 16, MUTED).next_to(scale_ax.c2p(v, -1), DOWN, buff=0.08) for v in range(0, 10)])
        xs = np.linspace(0, 9, 2000)
        bass = curve_from_samples(scale_ax, xs, np.sin(TAU * xs / mood.wavelength(40)), WARM, 3)
        high = curve_from_samples(scale_ax, xs, 0.6 * np.sin(TAU * xs / mood.wavelength(4000)), PROBE_COLOR, 1.2)
        person = VGroup(Circle(radius=0.08).set_stroke(INK, 2), Line(ORIGIN, 0.55 * DOWN).set_stroke(INK, 2))
        person.arrange(DOWN, buff=0).set_height(scale_ax.c2p(0, 1.75)[1] - scale_ax.c2p(0, 0)[1])
        lab40 = txt(f"40 Hz: {float(mood.wavelength(40)):.1f} m", 22, WARM).next_to(scale_ax, UP, buff=0.1).align_to(scale_ax, LEFT)
        lab4k = txt(f"4,000 Hz: {100 * float(mood.wavelength(4000)):.0f} cm", 22, PROBE_COLOR).next_to(lab40, RIGHT, buff=0.8)
        self.play(ShowCreation(scale_ax), FadeIn(mnum), run_time=0.5)
        self.caption_during("A 40 Hz bass note is 8.6 metres long: bigger than most rooms.",
                            ShowCreation(bass), FadeIn(lab40), run_time=1.4)
        self.caption_during("A 4,000 Hz cymbal shimmer is about 9 centimetres.", ShowCreation(high), FadeIn(lab4k), run_time=1.0)
        self.caption("Long waves bend round obstacles, pass through walls and shake the body as well as the ears.")
        self.finish_reading()
        self.play(*[FadeOut(m) for m in (scale_ax, mnum, bass, high, lab40, lab4k, eq)], run_time=0.5)

        # Hove 2014: two streams, the low one slips
        rows = VGroup()
        for y, col, name in [(1.2, PROBE_COLOR, "high tone"), (-0.2, WARM, "low tone")]:
            dots = VGroup(*[dot([-5 + 1.2 * k + (-0.35 if (col == WARM and k == 5) else 0), y, 0], col, 0.13) for k in range(9)])
            rows.add(VGroup(txt(name, 20, col).move_to([-6.2, y, 0]), dots))
        early = SurroundingRectangle(rows[1][1][5], buff=0.12).set_stroke(BAD_COLOR, 2)
        self.caption_during("Why does bass carry the beat? One study played high and low tones together.",
                            FadeIn(rows), run_time=1.0)
        self.caption_during("Now and then one tone came a little early.", ShowCreation(early), run_time=0.6)
        card = source_card("Hove et al. 2014", "When the low tone slipped, the brain's timing alarm was bigger,",
                           "and people's finger-taps followed the low tone.").move_to(1.9 * DOWN)
        self.caption_during("When the low one slipped, the brain noticed more, and tapping followed the low tone.",
                            FadeIn(card, shift=0.2 * UP), run_time=1.0)
        self.caption("A model of the inner ear explains it: low tones mask higher ones more than the reverse.")
        self.finish_reading()
        self.play(FadeOut(VGroup(rows, early, card)), run_time=0.5)

        # Cameron 2022: felt bass at a concert
        chart = bar_chart([100, 111.8], ["very low bass off", "very low bass on"], [MUTED, WARM],
                          width=5, height=2.6, vmax=125, fmt="{:.0f}").move_to(0.2 * DOWN)
        ylab = txt("audience movement (off = 100)", 20, MUTED).next_to(chart, UP, buff=0.3)
        title = txt("Cameron et al. 2022 · a live electronic concert", 22, ACCENT).next_to(ylab, UP, buff=0.2)
        self.caption_during("At a live concert, speakers playing 8 to 37 Hz were switched on and off, unannounced.",
                            FadeIn(title), FadeIn(ylab), FadeIn(chart), run_time=1.0)
        self.caption("Audience members moved about 12% more with them on.")
        self.caption("Yet in a separate test, listeners couldn't tell when those speakers were on.")
        self.end_scene(chart, ylab, title)


# ---------------------------------------------------------------------------
class B5_Brain(ReadingScene):
    def construct(self):
        self.chapter_card("The brain", "Pleasure, chemistry and a metal surprise", hold=1.0)

        c1 = source_card("Salimpoor et al. 2011 · brain scans (PET)",
                         "Dopamine was released at the peak moments of people's favourite music.",
                         "One region during anticipation (caudate), another at the peak (nucleus accumbens).",
                         width_size=26).move_to(0.6 * UP)
        self.caption_during("Brain scans found dopamine released at the peak moments of favourite music.",
                            FadeIn(c1, shift=0.2 * UP), run_time=1.0)
        self.caption("Dopamine is the brain's reward chemical, the same system food and money use.")
        self.finish_reading()
        self.play(FadeOut(c1), run_time=0.4)

        chart = bar_chart([57, 100, 165], ["blocker", "placebo", "booster"], [PROBE_COLOR, MUTED, WARM],
                          width=6.5, height=2.6, vmax=190, fmt="{:.0f}%").move_to(0.2 * DOWN)
        ylab = txt("time spent with musical chills (placebo = 100%)", 20, MUTED).next_to(chart, UP, buff=0.3)
        title = txt("Ferreri et al. 2019 · 27 adults · double-blind", 22, ACCENT).next_to(ylab, UP, buff=0.2)
        self.caption_during("But a scan only shows a link. So researchers changed dopamine with drugs.",
                            FadeIn(title), FadeIn(ylab), FadeIn(chart), run_time=1.0)
        self.caption("A dopamine booster raised the time spent in chills by about 65%; a blocker cut it by about 43%.")
        self.caption("Dopamine isn't just along for the ride: it is part of why music feels good.")
        self.finish_reading()
        self.play(FadeOut(VGroup(chart, ylab, title)), run_time=0.4)

        left = VGroup(txt("10 min of their own", 24), txt("extreme music", 24, BAD_COLOR))
        right = VGroup(txt("10 min of", 24), txt("silence", 24, PROBE_COLOR))
        for g_ in (left, right):
            g_.arrange(DOWN, buff=0.1)
        boxes = VGroup(left, right).arrange(RIGHT, buff=2.4).move_to(0.9 * UP)
        frames = VGroup(*[SurroundingRectangle(b, buff=0.3).set_stroke(GRID, 2) for b in boxes])
        head = txt("Sharman & Dingle 2015 · 39 metal fans, made angry first", 22, ACCENT).next_to(frames, UP, buff=0.35)
        result = VGroup(txt("Hostility fell just as much in both groups.", 28),
                        txt("Only the music left them feeling more active and inspired.", 28, GOOD_COLOR)).arrange(DOWN, buff=0.18)
        result.next_to(frames, DOWN, buff=0.6)
        self.caption_during("Does metal make fans angry? 39 fans were made angry, then given music or silence.",
                            FadeIn(head), FadeIn(frames), FadeIn(boxes), run_time=1.0)
        self.caption_during("Hostility fell just as much with the music as with silence.", FadeIn(result[0]), run_time=0.8)
        self.caption_during("And only the music left them feeling more active and inspired.", FadeIn(result[1]), run_time=0.8)
        self.caption("For its fans, heavy music helps work through anger rather than stoke it.")
        self.end_scene(head, frames, boxes, result)


# ---------------------------------------------------------------------------
class B6_Myths(ReadingScene):
    def construct(self):
        self.chapter_card("Myths", "Claims that don't survive the evidence", hold=1.0)

        # 432 Hz
        claim = txt("Claim: music tuned to A = 432 Hz is calmer and healthier than A = 440 Hz", 26, MUTED).to_edge(UP, buff=0.5)
        eq = VGroup(tex(r"1200 \log_2 \left(\frac{440}{432}\right) \approx 32\ \text{cents}", 42),
                   txt("about a third of a semitone", 24, MUTED)).arrange(DOWN, buff=0.2)
        eq.move_to(1.5 * UP)
        t = np.linspace(0, 0.02, 1500)
        ax = make_axes([0, 0.02], [-1.2, 1.2], 10, 1.2).move_to(0.0 * UP)
        w440 = curve_from_samples(ax, t, np.sin(TAU * 440 * t), PROBE_COLOR, 2.4)
        w432 = curve_from_samples(ax, t, np.sin(TAU * 432 * t), WARM, 2.4)
        self.caption_during("Claim one: music tuned to A = 432 Hz is calmer or healthier than the usual 440.",
                            FadeIn(claim), run_time=0.8)
        self.caption_during("The two differ by 32 cents, about a third of a semitone.", Write(eq), ShowCreation(ax),
                            ShowCreation(w440), ShowCreation(w432), run_time=1.4)
        self.play_sound(wav("a440", np.sin(TAU * 440 * np.arange(int(1.2 * SR)) / SR)), gain=-12, after_voice=False)
        self.wait(1.3)
        self.play_sound(wav("a432", np.sin(TAU * 432 * np.arange(int(1.2 * SR)) / SR)), gain=-12, after_voice=False)
        self.wait(1.3)
        card = source_card("Aravena et al. 2020 · randomised, during tooth extraction",
                           "Both tunings lowered anxiety by the same amount compared with no music.").move_to(1.9 * DOWN)
        self.caption_during("In a randomised trial, both tunings lowered anxiety equally compared with no music.",
                            FadeIn(card, shift=0.2 * UP), run_time=1.0)
        self.caption("The music helped. The tuning added nothing.")
        self.finish_reading()
        self.play(FadeOut(VGroup(claim, eq, ax, w440, w432, card)), run_time=0.5)

        # solfeggio
        claim2 = txt("Claim: 'healing' frequencies such as 528 Hz", 26, MUTED).to_edge(UP, buff=0.5)
        card2 = source_card("The most recent trial (2025)",
                            "compared a month of 528 Hz chanting with no listening at all,",
                            "so the frequency itself was never tested.").move_to(0.5 * UP)
        self.caption_during("Claim two: special 'healing' frequencies, like 528 Hz.", FadeIn(claim2), run_time=0.8)
        self.caption_during("The recent trial compared 528 Hz chanting with no listening at all.", FadeIn(card2), run_time=0.8)
        self.caption("Any music might have helped. To test a frequency, you must compare it with another frequency.")
        self.finish_reading()
        self.play(FadeOut(VGroup(claim2, card2)), run_time=0.5)

        # binaural beats
        claim3 = txt("Claim: binaural beats tune your brainwaves", 26, MUTED).to_edge(UP, buff=0.5)
        t = np.linspace(0, 0.1, 2400)
        axL = make_axes([0, 0.1], [-1.2, 1.2], 10, 0.8).move_to(1.6 * UP)
        axR = make_axes([0, 0.1], [-1.2, 1.2], 10, 0.8).move_to(0.6 * UP)
        cL = curve_from_samples(axL, t, np.sin(TAU * 200 * t), LEFT_EAR, 1.6)
        cR = curve_from_samples(axR, t, np.sin(TAU * 210 * t), RIGHT_EAR, 1.6)
        lL = txt("left ear 200 Hz", 20, LEFT_EAR).next_to(axL, LEFT, buff=0.2)
        lR = txt("right ear 210 Hz", 20, RIGHT_EAR).next_to(axR, LEFT, buff=0.2)
        eqb = tex(r"\text{perceived beat} = |f_R - f_L| = 10\ \text{Hz}", 40, t2c={"f_R": RIGHT_EAR, "f_L": LEFT_EAR}).move_to(0.6 * DOWN)
        self.caption_during("Claim three: binaural beats. Each ear gets a slightly different tone.",
                            FadeIn(claim3), ShowCreation(axL), ShowCreation(axR), ShowCreation(cL), ShowCreation(cR),
                            FadeIn(lL), FadeIn(lR), run_time=1.4)
        self.caption_during("The waves never meet in the air. The brain itself reports a 10 Hz beat.", Write(eqb), run_time=1.0)
        self.caption("With headphones, listen: the wobble you hear is made inside your head.")
        self.play_sound(wav("binaural", mood.binaural(200, 10, 3.5)), gain=-12)
        self.wait(3.5)
        cards = VGroup(source_card("Ingendoh et al. 2023 · review of EEG studies",
                                   "5 consistent with brainwave tuning, 8 against, 1 mixed."),
                       source_card("Mallik & Russo 2022 · 163 anxious adults",
                                   "Beats alone did no better than pink noise; the music did the work.")).arrange(DOWN, buff=0.4)
        cards.move_to(2.0 * DOWN).scale(0.9)
        self.finish_reading()
        self.play(FadeOut(eqb), run_time=0.3)
        self.caption_during("Do they tune brainwaves? Of 14 EEG studies: 5 said yes, 8 no, 1 mixed.", FadeIn(cards[0]), run_time=0.8)
        self.caption_during("And for anxiety, beats alone did no better than pink noise.", FadeIn(cards[1]), run_time=0.8)
        self.finish_reading()
        self.play(FadeOut(VGroup(claim3, axL, axR, cL, cR, lL, lR, cards)), run_time=0.5)

        moz = source_card("Pietschnig, Voracek & Formann 2010 · about 40 studies, 3,000 people",
                          "Listening to Mozart gave no special boost to intelligence.").move_to(0.5 * UP)
        self.caption_during("And no: listening to Mozart won't make you smarter. About 40 studies found no special effect.",
                            FadeIn(moz, shift=0.2 * UP), run_time=1.0)
        self.end_scene(moz)


# ---------------------------------------------------------------------------
class B7_Recap(ReadingScene):
    def construct(self):
        rows = VGroup()
        for name, formula, line in [
            ("Brightness", r"c = \frac{\sum f_k |X_k|}{\sum |X_k|}", "goes with energy in ratings; not proven to cause it"),
            ("Tempo", r"\text{bpm} = 60/\tau^*", "faster tempo raises breathing and heart rate"),
            ("Bass", r"\lambda = c/f", "long waves, felt in the body; low tones lead the beat"),
        ]:
            rows.add(VGroup(txt(name, 28, ACCENT), tex(formula, 34), txt(line, 21, MUTED)).arrange(RIGHT, buff=0.5))
        for r_ in rows:
            r_[0].set_width(r_[0].get_width())
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(0.9 * UP)
        brain = txt("The brain: dopamine is part of musical pleasure.  Myths: 432 Hz, 528 Hz, brainwave tuning, Mozart.", 22).next_to(rows, DOWN, buff=0.6)
        self.caption_during("Brightness, tempo and bass are measurable, and each is linked to how music feels.",
                            LaggedStartMap(FadeIn, rows, shift=0.2 * UP, lag_ratio=0.3), run_time=1.8)
        self.caption_during("The brain rewards music with dopamine. Magic frequencies don't hold up.", FadeIn(brain), run_time=0.8)
        self.caption("The maths measures the sound. What it does to you also depends on you.")
        self.end_scene(rows, brain)
