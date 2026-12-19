"""
Lesson 6 · Why Forecasts Run Out: chaos, the butterfly effect and the limits of weather prediction.

  W1  farm decisions sit at different distances ahead; day-by-day forecasts reach only ~2 weeks; why?
  W2  a forecast model is a dynamical system: a state, a rule dx/dt = f(x), and steps forward in time
  W3  Lorenz's three equations and the attractor they trace
  W4  the butterfly effect: two runs a millionth apart; the gap grows like e^(lambda t)
  W5  the forecast horizon T = (1/lambda) ln(tolerance / error); what that means for real weather (~2 weeks)
  W6  ensembles: many runs from nudged starts turn into probabilities, which fade to climatology
  W7  climate: the path is unpredictable, the statistics are not
  W8  chaos in one line: May's logistic map, period doubling and the bifurcation diagram
  W9  recap in symbols

Captions only (common/captions.py). Maths: common/chaos.py.
Render:  python render.py lessons/chaos/why_forecasts_run_out.py --headless
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common import audio  # noqa: E402
from common import chaos as ch  # noqa: E402
from common.captions import *  # noqa: E402,F403
from common.style import *  # noqa: E402,F403

RUN_A, RUN_B = BLUE_C, GOLD_C
LAM = 0.906          # Lorenz-63's largest Lyapunov exponent (common/chaos.py measures 0.90 to 0.91)
DT = 0.005
S0 = ch.on_attractor()


def att_axes(width=6.0, height=6.0):
    """Axes for the (x, z) view of the attractor. x is shifted by +22 so the axis starts at 0."""
    return make_axes((0, 44), (0, 52), width, height)


def xz(ax, pts):
    pts = np.atleast_2d(pts)
    return np.array([ax.c2p(p[0] + 22, p[2]) for p in pts])


def trace(ax, pts, color, width=1.6, opacity=1.0):
    m = VMobject()
    if len(pts) >= 2:
        m.set_points_as_corners(xz(ax, pts))
    return m.set_stroke(color, width, opacity)


# ===========================================================================
class W1_Forecasts(ReadingScene):
    def construct(self):
        self.chapter_card("Why Forecasts Run Out", "Chaos and the limits of prediction", hold=1.2)
        W, X0 = 11.6, -6.3
        D_MAX = 120.0
        X = lambda d: X0 + W * np.log10(1 + d) / np.log10(1 + D_MAX)     # noqa: E731  (log-like "days ahead" axis)
        Y_AX = -0.35
        axis = Arrow([X0, Y_AX, 0], [X0 + W + 0.25, Y_AX, 0], buff=0, stroke_width=3).set_color(GRID)
        ticks = VGroup()
        for d, lab in ((1, "1 day"), (3, "3 days"), (7, "1 week"), (14, "2 weeks"), (30, "1 month"), (90, "3 months")):
            ticks.add(VGroup(Line([X(d), Y_AX - 0.08, 0], [X(d), Y_AX + 0.08, 0]).set_stroke(GRID, 2),
                             txt(lab, 16, MUTED).move_to([X(d), Y_AX - 0.32, 0])))
        al = txt("how far ahead", 18, MUTED).next_to(axis, RIGHT, buff=0.1).shift(0.3 * DOWN)
        decisions = VGroup()
        for d, top, sub, y in ((0.4, "today", "spray or wait?", 1.95), (4, "this week", "irrigate? harvest?", 1.0),
                               (21, "in a few weeks", "when to sow?", 1.95), (90, "this season", "which crop?", 1.0)):
            stem = DashedLine([X(d), Y_AX + 0.1, 0], [X(d), y - 0.35, 0], dash_length=0.06).set_stroke(GREY_B, 1.2)
            lab = VGroup(txt(top, 22, INK), txt(sub, 20, SIGNAL_COLOR)).arrange(DOWN, buff=0.06).move_to([X(d), y, 0])
            decisions.add(VGroup(stem, lab))
        self.caption_during("Farmers everywhere plan around the weather, and their decisions sit at different distances.",
                            GrowArrow(axis), FadeIn(ticks), FadeIn(al), run_time=1.2)
        self.caption_during("Spray or wait is about today. Irrigate or harvest, this week. When to sow, weeks ahead. Which crop, a season.",
                            LaggedStartMap(FadeIn, decisions, shift=0.15 * DOWN, lag_ratio=0.5), run_time=3.0)
        Y_B = -1.35
        band = Rectangle(width=X(10) - X0, height=0.42).set_fill(BLUE_C, 0.75).set_stroke(width=0).move_to([X0, Y_B, 0], aligned_edge=LEFT)
        fade = Rectangle(width=X(14) - X(10), height=0.42).set_stroke(width=0).move_to([X(10), Y_B, 0], aligned_edge=LEFT)
        fade.set_fill(color=[BLUE_C, BG_COLOR], opacity=0.75)
        bl = txt("day-by-day forecast", 18, INK).move_to([(X0 + X(10)) / 2, Y_B, 0])
        self.caption_during("Day-by-day forecasts help with the first of these. Today they stay useful for about ten days.",
                            GrowFromEdge(band, LEFT), FadeIn(fade), FadeIn(bl), run_time=1.4)
        wall = Line([X(14), Y_B - 0.45, 0], [X(14), Y_AX + 0.1, 0]).set_stroke(BAD_COLOR, 4)
        wl = txt("about 2 weeks: the ceiling", 18, BAD_COLOR).next_to([X(14), Y_B, 0], RIGHT, buff=0.15)
        self.caption_during("Beyond about two weeks, no forecast can say what a particular day will bring.",
                            ShowCreation(wall), FadeIn(wl), run_time=1.0)
        self.caption("That isn't for lack of data or computing power. The atmosphere itself is chaotic.")
        self.caption("Tiny uncertainties in today's weather grow until they swamp the forecast. This lesson shows how fast, and why.")
        odds = Rectangle(width=X(D_MAX) - X(10), height=0.42).set_stroke(SIGNAL_COLOR, 2).set_fill(SIGNAL_COLOR, 0.12)
        odds.move_to([X(10), Y_B - 0.75, 0], aligned_edge=LEFT)
        ol = txt("odds, not dates: probabilities and seasonal outlooks", 18, SIGNAL_COLOR).move_to(odds)
        self.caption_during("It also shows what forecasters still offer past the ceiling: odds for the weeks and the season ahead.",
                            FadeIn(odds), FadeIn(ol), run_time=1.2)
        self.end_scene(axis, ticks, al, decisions, band, fade, bl, wall, wl, odds, ol)


# ===========================================================================
class W2_Stepping(ReadingScene):
    def construct(self):
        self.chapter_card("A forecast is a dynamical system", "A state, a rule, and small steps", hold=1.0)
        st = tex(r"\mathbf{x} = (\text{temperature}, \text{wind}, \text{humidity}, \dots) \text{ at every grid point}", 34).move_to(2.6 * UP)
        self.caption_during("A weather model's state is a long list of numbers: the air at every point of a grid.", Write(st), run_time=1.4)
        card = source_card("Bauer, Thorpe & Brunet 2015", "Today's global models solve their equations at about half a billion points per step").move_to(1.5 * UP)
        self.play(FadeIn(card), run_time=0.5)
        rule = tex(r"\frac{d\mathbf{x}}{dt} = f(\mathbf{x})", 54).move_to(0.1 * DOWN + 3.6 * LEFT)
        self.caption_during("Physics supplies a rule f: how fast each number is changing, given all the others.", Write(rule), run_time=1.2)
        step = tex(r"\mathbf{x}(t + \Delta t) \approx \mathbf{x}(t) + \Delta t\, f\big(\mathbf{x}(t)\big)", 40).move_to(1.4 * DOWN + 3.6 * LEFT)
        self.caption_during("The computer takes a small step in that direction, then asks again. Repeat, and you have a forecast.", Write(step), run_time=1.4)
        # a toy two-variable flow with arrows, and a point stepping along it
        ax = make_axes((0, 4), (0, 4), 4.2, 4.2).move_to(3.4 * RIGHT + 0.9 * DOWN)
        f = lambda p: np.array([-(p[1] - 2) - 0.25 * (p[0] - 2), (p[0] - 2) - 0.25 * (p[1] - 2)])   # noqa: E731
        arrows = VGroup()
        for i in np.linspace(0.4, 3.6, 7):
            for j in np.linspace(0.4, 3.6, 7):
                v = f(np.array([i, j]))
                n = np.linalg.norm(v) + 1e-9
                a = Arrow(ax.c2p(i, j), ax.c2p(i + 0.32 * v[0] / n, j + 0.32 * v[1] / n), buff=0, stroke_width=2, max_tip_length_to_length_ratio=0.35)
                arrows.add(a.set_color(GRID))
        self.play(FadeOut(card), ShowCreation(ax), LaggedStartMap(FadeIn, arrows, lag_ratio=0.01), run_time=1.0)
        p = np.array([3.5, 2.0])
        path = [p.copy()]
        for _ in range(60):
            p = p + 0.12 * f(p)
            path.append(p.copy())
        dots = VGroup(*[Dot(ax.c2p(*q), radius=0.04).set_color(SIGNAL_COLOR) for q in path])
        line = VMobject().set_points_as_corners([ax.c2p(*q) for q in path]).set_stroke(SIGNAL_COLOR, 2)
        self.caption_during("Each step follows the arrows from wherever it is now.", LaggedStartMap(FadeIn, dots, lag_ratio=0.05), ShowCreation(line), run_time=3.0)
        self.caption("The real atmosphere's rule is nonlinear: the arrows depend on the state in complicated ways.")
        self.end_scene(st, rule, step, ax, arrows, dots, line)


# ===========================================================================
class W3_Lorenz(ReadingScene):
    def construct(self):
        self.chapter_card("Three equations", "Edward Lorenz, 1963", hold=1.0)
        eqs = VGroup(tex(r"\frac{dx}{dt} = \sigma\,(y - x)", 40), tex(r"\frac{dy}{dt} = x\,(\rho - z) - y", 40),
                     tex(r"\frac{dz}{dt} = x\,y - \beta\, z", 40)).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(3.6 * LEFT + 1.55 * UP)
        par = tex(r"\sigma = 10,\quad \rho = 28,\quad \beta = 8/3", 34).next_to(eqs, DOWN, buff=0.35)
        self.caption_during("In 1963 Edward Lorenz boiled a convecting fluid down to three numbers and three rules.", Write(eqs), Write(par), run_time=1.8)
        mean = VGroup(txt("x: how fast the convection rolls turn", 20, MUTED), txt("y, z: how the temperature is out of balance", 20, MUTED)).arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(par, DOWN, buff=0.3)
        self.caption_during("x is the strength of the rolling motion; y and z describe the temperature differences.", FadeIn(mean), run_time=1.0)
        card = source_card("Lorenz 1963", "No randomness: each step", "is fixed by the one before", width_size=22).next_to(mean, DOWN, buff=0.3)
        self.play(FadeIn(card), run_time=0.5)
        ax = att_axes(5.6, 5.6).move_to(3.4 * RIGHT + 0.1 * DOWN)
        xl = txt("x", 20, MUTED).next_to(ax, DOWN, buff=0.1)
        zl = txt("z", 20, MUTED).next_to(ax, LEFT, buff=0.1)
        tr = ch.trajectory(S0, 40.0, DT)
        k = ValueTracker(2)
        path = always_redraw(lambda: trace(ax, tr[: int(k.get_value())], RUN_A, 1.4))
        head = always_redraw(lambda: Dot(xz(ax, tr[int(k.get_value()) - 1])[0], radius=0.07).set_color(INK))
        self.add(ax, xl, zl, path, head)
        self.caption_during("Follow one solution. It loops around one centre, then the other, unpredictably...",
                            ApplyMethod(k.set_value, len(tr) * 0.45, rate_func=linear), run_time=6.0)
        self.caption_during("...forever, never repeating, yet never leaving this butterfly-shaped set: the Lorenz attractor.",
                            ApplyMethod(k.set_value, len(tr) - 1, rate_func=linear), run_time=6.0)
        path.clear_updaters(); head.clear_updaters()
        self.caption("Deterministic, but not periodic. That combination is what we call chaos.")
        self.end_scene(eqs, par, mean, card, ax, xl, zl, path, head)


# ===========================================================================
class W4_Butterfly(ReadingScene):
    def construct(self):
        self.chapter_card("The butterfly effect", "Two forecasts a millionth apart", hold=1.0)
        ts, d, tr = ch.separation(S0, 1e-6, 24.0, DT)
        ax = att_axes(4.6, 4.6).move_to(4.3 * LEFT + 0.75 * UP)
        tax = make_axes((0, 24), (-22, 22), 7.4, 2.2).move_to(2.55 * RIGHT + 1.55 * UP)
        tl = txt("x over time", 18, MUTED).next_to(tax, UP, buff=0.08).align_to(tax, LEFT)
        k = ValueTracker(2)
        pa = always_redraw(lambda: trace(ax, tr[max(0, int(k.get_value()) - 600): int(k.get_value()), 0], RUN_A, 1.8))
        pb = always_redraw(lambda: trace(ax, tr[max(0, int(k.get_value()) - 600): int(k.get_value()), 1], RUN_B, 1.8, 0.9))
        def series(j, c):
            n = int(k.get_value())
            if n < 2:
                return VMobject()
            idx = np.arange(0, n, 4)
            return VMobject().set_points_as_corners([tax.c2p(ts[i], tr[i, j, 0]) for i in idx]).set_stroke(c, 2)
        sa, sb = always_redraw(lambda: series(0, RUN_A)), always_redraw(lambda: series(1, RUN_B))
        leg = VGroup(txt("run A", 20, RUN_A), txt("run B: x nudged by 0.000001", 20, RUN_B)).arrange(RIGHT, buff=0.5).next_to(ax, DOWN, buff=0.25)
        self.add(ax, tax, tl, pa, pb, sa, sb)
        self.caption_during("Run the model twice. The second start differs from the first in the sixth decimal place.",
                            FadeIn(leg), run_time=1.0)
        self.caption_during("For a while the two forecasts are indistinguishable...",
                            ApplyMethod(k.set_value, int(13 / DT), rate_func=linear), run_time=5.0)
        self.caption_during("...then the tiny difference explodes, and they end up in different places.",
                            ApplyMethod(k.set_value, len(ts) - 1, rate_func=linear), run_time=4.0)
        for m in (pa, pb, sa, sb):
            m.clear_updaters()
        self.finish_reading()
        lax = make_axes((0, 24), (-7, 2), 7.4, 2.4).move_to(2.55 * RIGHT + 1.45 * DOWN)
        ll = txt("log₁₀ of the gap between the runs", 18, MUTED).next_to(lax, UP, buff=0.08).align_to(lax, LEFT)
        yt = VGroup(*[txt(lab, 16, MUTED).next_to(lax.c2p(0, v), LEFT, buff=0.08) for v, lab in ((-6, "10⁻⁶"), (-3, "10⁻³"), (0, "1"))])
        idx = np.arange(0, len(ts), 8)
        lg = VMobject().set_points_as_corners([lax.c2p(ts[i], np.log10(d[i])) for i in idx]).set_stroke(SIGNAL_COLOR, 2)
        slope = DashedLine(lax.c2p(0, -6), lax.c2p((7.3) / (LAM / np.log(10)) * 1.0, 1.3), dash_length=0.08).set_stroke(ACCENT, 2.5)
        self.caption_during("Plot the gap on a log scale. Apart from wobbles, it climbs along a straight line...",
                            ShowCreation(lax), FadeIn(ll), FadeIn(yt), ShowCreation(lg), run_time=2.0)
        law = tex(r"|\delta(t)| \approx |\delta_0|\, e^{\lambda t}, \qquad \lambda \approx 0.9", 40).move_to(3.0 * LEFT + 2.75 * DOWN)
        self.caption_during("...which means exponential growth. λ, the Lyapunov exponent, is about 0.9 for Lorenz's system.",
                            ShowCreation(slope), Write(law), run_time=1.6)
        self.caption("The gap doubles every ln 2 / λ ≈ 0.77 time units, no matter how small it started.")
        self.end_scene(ax, tax, tl, pa, pb, sa, sb, leg, lax, ll, yt, lg, slope, law)


# ===========================================================================
class W5_Horizon(ReadingScene):
    def construct(self):
        self.chapter_card("The forecast horizon", "How far ahead can we see?", hold=1.0)
        hz = tex(r"T = \frac{1}{\lambda}\,\ln\left(\frac{\text{tolerance}}{\text{initial error}}\right)", 46).move_to(2.5 * UP)
        self.caption_during("Set a tolerance: the error at which a forecast stops being useful. Solve for the time it takes to get there.",
                            Write(hz), run_time=1.4)
        errs = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6]
        T = [ch.horizon(e, 10.0, LAM) for e in errs]
        ax = make_axes((0, 7), (0, 22), 8.4, 3.0).move_to(0.15 * DOWN)
        bars = VGroup(*[Rectangle(width=0.8, height=(ax.c2p(0, t)[1] - ax.c2p(0, 0)[1])).set_fill(BLUE_C, 0.75).set_stroke(width=0)
                        .move_to(ax.c2p(k + 1, 0), aligned_edge=DOWN) for k, t in enumerate(T)])
        lab = VGroup(*[txt(f"{e:g}", 18, MUTED).next_to(ax.c2p(k + 1, 0), DOWN, buff=0.1) for k, e in enumerate(errs)])
        val = VGroup(*[txt(f"{t:.1f}", 18).next_to(b, UP, buff=0.06) for b, t in zip(bars, T)])
        xl = txt("initial error (each step is 10 times smaller)", 20, MUTED).next_to(lab, DOWN, buff=0.15)
        self.caption_during("Shrink the starting error ten times, again and again. The horizon grows only a little each time.",
                            ShowCreation(ax), LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.2), FadeIn(lab), FadeIn(val), FadeIn(xl), run_time=2.4)
        gain = tex(r"\Delta T = \frac{\ln 10}{\lambda} \approx 2.6", 40).move_to(2.65 * DOWN)
        self.caption_during("Every tenfold improvement buys the same fixed extra time: ln 10 / λ. Logarithms are unforgiving.", Write(gain), run_time=1.2)
        self.finish_reading()
        self.play(FadeOut(VGroup(ax, bars, lab, val, xl, gain)), run_time=0.5)
        card = source_card("Zhang et al. 2019, J. Atmos. Sci.", "Global models at 9 km and 3 km; runs nudged by realistic and by tenfold-smaller errors").move_to(1.3 * UP)
        facts = VGroup(
            VGroup(txt("about 10 days", 30, SIGNAL_COLOR), txt("today's useful limit for day-to-day midlatitude weather", 22, MUTED)),
            VGroup(txt("about 2 weeks", 30, SIGNAL_COLOR), txt("the limit even with a near-perfect model and near-perfect data", 22, MUTED)),
            VGroup(txt("3 to 5 days", 30, SIGNAL_COLOR), txt("what a tenfold cut in starting error would add", 22, MUTED)),
        )
        for r in facts:
            r.arrange(RIGHT, buff=0.4)
        facts.arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to(0.65 * DOWN)
        self.caption_during("The real atmosphere obeys the same logic. A 2019 study measured it with state-of-the-art models.", FadeIn(card), run_time=1.0)
        self.caption_during("Today's forecasts stay useful for about ten days; even perfect ones would fade by about two weeks.",
                            FadeIn(facts[0], shift=0.2 * UP), FadeIn(facts[1], shift=0.2 * UP), run_time=1.2)
        self.caption_during("A tenfold better start would add only a few days.", FadeIn(facts[2], shift=0.2 * UP), run_time=1.0)
        self.caption("Small things fail first: thunderstorm-sized errors saturate within about three days, then spread to larger scales.")
        self.end_scene(hz, card, facts)


# ===========================================================================
class W6_Ensembles(ReadingScene):
    def construct(self):
        self.chapter_card("Ensembles", "Turning chaos into probabilities", hold=1.0)
        M = 40
        ens = ch.ensemble(S0, 1e-3, M, 20.0, DT, seed=3)          # (steps, M, 3)
        ts = np.arange(ens.shape[0]) * DT
        ax = make_axes((0, 20), (-22, 22), 11.0, 2.8).move_to(1.25 * UP)
        lab = VGroup(txt("left lobe", 18, MUTED).next_to(ax.c2p(0, -14), LEFT, buff=0.1),
                     txt("right lobe", 18, MUTED).next_to(ax.c2p(0, 14), LEFT, buff=0.1))
        toy = txt("a toy stand-in: call the right lobe \"rain\"", 18, SIGNAL_COLOR).next_to(ax, UP, buff=0.1).align_to(ax, RIGHT)
        mid = DashedLine(ax.c2p(0, 0), ax.c2p(20, 0), dash_length=0.08).set_stroke(GREY_B, 1)
        idx = np.arange(0, ens.shape[0], 5)
        T_END = ts[idx[-1]]
        # build every curve once at full length; the animation only reveals a growing fraction of each
        fulls = [VMobject().set_points_as_corners([ax.c2p(ts[i], ens[i, m, 0]) for i in idx]).set_stroke(BLUE_C, 1.1, 0.55) for m in range(M)]
        p_right = (ens[:, :, 0] > 0).mean(axis=1)
        pax = make_axes((0, 20), (0, 1), 11.0, 1.7).move_to(1.85 * DOWN)
        pfull = VMobject().set_points_as_corners([pax.c2p(ts[i], p_right[i]) for i in idx]).set_stroke(SIGNAL_COLOR, 3)
        shows = VGroup(*[m.copy() for m in fulls])
        pshow = pfull.copy()
        k = ValueTracker(0.0)          # how far along, in model time
        def reveal(_):
            a = float(np.clip(k.get_value() / T_END, 0, 1))
            for s, full in zip(shows, fulls):
                s.pointwise_become_partial(full, 0, a)
            pshow.pointwise_become_partial(pfull, 0, a)
        shows.add_updater(reveal)
        sp, pcm = shows, pshow
        pl = txt("share of runs in the right lobe (\"chance of rain\")", 18, SIGNAL_COLOR).next_to(pax, UP, buff=0.08).align_to(pax, LEFT)
        pt = VGroup(*[txt(s, 16, MUTED).next_to(pax.c2p(0, v), LEFT, buff=0.08) for v, s in ((0, "0%"), (0.5, "50%"), (1, "100%"))])
        half = DashedLine(pax.c2p(0, 0.5), pax.c2p(20, 0.5), dash_length=0.08).set_stroke(GREY_B, 1)
        self.add(ax, lab, mid, sp, pax, pl, pt, half, pcm)
        self.caption_during("We can't know the starting state exactly. So start 40 runs, each nudged within the measurement error.",
                            ApplyMethod(k.set_value, 4.0, rate_func=linear), run_time=2.0)
        self.caption_during("At first they agree: the forecast is nearly certain.",
                            ApplyMethod(k.set_value, 9.0, rate_func=linear), run_time=3.0)
        self.caption_during("Then they fan out. The share of runs on each side becomes a probability...",
                            ApplyMethod(k.set_value, 14.0, rate_func=linear), run_time=3.0)
        self.caption_during("...which drifts towards the long-run average. Beyond that point the forecast knows nothing extra.",
                            ApplyMethod(k.set_value, 20.0, rate_func=linear), run_time=3.0)
        sp.clear_updaters()
        card = source_card("Bauer, Thorpe & Brunet 2015", "ECMWF runs a 50-member ensemble out to 15 days and beyond").move_to(3.3 * UP)
        self.play(FadeIn(card), run_time=0.5)
        self.caption_during("Lorenz's model has no rain, so treat the right lobe as a stand-in for it.", FadeIn(toy), run_time=0.8)
        self.caption("A real ensemble works the same way: '70% chance of rain on day 4' means 35 of 50 runs brought rain.")
        self.caption("For an advisory, a probability is what matters: spray today if rain is unlikely, wait if it is.")
        self.end_scene(ax, lab, toy, mid, sp, pax, pl, pt, half, pcm, card)


# ===========================================================================
class W7_Climate(ReadingScene):
    def construct(self):
        self.chapter_card("Weather versus climate", "The path is lost; the statistics are not", hold=1.0)
        starts = [np.array([1.0, 1.0, 1.0]), np.array([-8.0, 7.0, 30.0])]
        cols = [RUN_A, RUN_B]
        trs = [ch.trajectory(s, 300.0, 0.01)[2000:] for s in starts]
        axs = [att_axes(3.6, 3.6).move_to(c) for c in (4.6 * LEFT + 0.8 * UP, 0.6 * LEFT + 0.8 * UP)]
        paths = [trace(a, t[::2], c, 0.8, 0.7) for a, t, c in zip(axs, trs, cols)]
        heads = [txt(s, 20, c).next_to(a, UP, buff=0.1) for a, s, c in zip(axs, ("start A", "start B, far away"), cols)]
        self.caption_during("Two runs from completely different starts trace completely different histories...",
                            *[ShowCreation(a) for a in axs], *[ShowCreation(p) for p in paths], *[FadeIn(h) for h in heads], run_time=2.5)
        hax = make_axes((0, 50), (0, 0.06), 4.4, 3.2).move_to(4.4 * RIGHT + 0.6 * UP)
        bins = np.linspace(0, 50, 26)
        curves = []
        for t, c, w, op in zip(trs, cols, (7, 2.5), (0.55, 1.0)):
            h, _ = np.histogram(t[:, 2], bins=bins, density=True)
            curves.append(VMobject().set_points_as_corners([hax.c2p(x, y) for x, y in zip(0.5 * (bins[1:] + bins[:-1]), h)]).set_stroke(c, w, op))
        hl = txt("how often z takes each value", 18, MUTED).next_to(hax, UP, buff=0.1)
        self.caption_during("...but the share of time they spend at each value comes out the same.",
                            ShowCreation(hax), FadeIn(hl), *[ShowCreation(c) for c in curves], run_time=1.6)
        frac = [float((t[:, 0] > 0).mean()) for t in trs]
        ft = txt(f"time in the right lobe: {100 * frac[0]:.0f}% and {100 * frac[1]:.0f}%", 24, INK).move_to(1.5 * DOWN)
        self.caption_during("That's climate: the statistics of weather, set by the attractor, not by where you started.", FadeIn(ft), run_time=1.0)
        card = source_card("Bauer, Thorpe & Brunet 2015", "Slow parts of the system, like tropical sea temperatures in El Niño, are predictable 3–4 months ahead").move_to(2.3 * DOWN)
        self.play(FadeIn(card), run_time=0.5)
        self.caption("Seasonal outlooks lean on slow parts like ocean temperatures. They give odds for a growing season, not dates.")
        self.caption("So a farmer can have dates for the next week or so, and odds beyond. Chaos draws the line between them.")
        self.end_scene(*axs, *paths, *heads, hax, hl, *curves, ft, card)


# ===========================================================================
class W8_Logistic(ReadingScene):
    def construct(self):
        self.chapter_card("Chaos in one line", "Robert May's insect populations, 1976", hold=1.0)
        eq = tex(r"x_{n+1} = r\, x_n\,(1 - x_n)", 52).move_to(2.6 * UP)
        self.caption_during("Chaos doesn't need a supercomputer. This is next year's insect population, as a share of the maximum.", Write(eq), run_time=1.4)
        self.caption("r is how fast they breed; the (1 − x) factor is crowding.")
        self.caption("May used it for insects whose generations don't overlap, crop pests among them.")
        cases = [(2.8, "settles"), (3.2, "flips between 2 values"), (3.5, "cycles through 4"), (3.9, "never settles: chaos")]
        boxes = VGroup()
        for k, (r, what) in enumerate(cases):
            a = make_axes((0, 40), (0, 1), 2.8, 1.4).move_to([(-4.9, -1.65, 1.65, 4.9)[k], 0.55, 0])
            x = ch.logistic_orbit(r, 0.2, 41)
            pts = [a.c2p(i, v) for i, v in enumerate(x)]
            line = VMobject().set_points_as_corners(pts).set_stroke(SERIES_COLORS[k], 2)
            dots = VGroup(*[Dot(p, radius=0.025).set_color(SERIES_COLORS[k]) for p in pts])
            lab = VGroup(txt(f"r = {r}", 20, SERIES_COLORS[k]), txt(what, 18, MUTED)).arrange(DOWN, buff=0.05).next_to(a, DOWN, buff=0.12)
            boxes.add(VGroup(a, line, dots, lab))
        self.caption_during("Turn up r and watch the yearly numbers.", LaggedStartMap(FadeIn, boxes, lag_ratio=0.35), run_time=2.6)
        self.caption("At 2.8 it settles. At 3.2 it flips between two values, at 3.5 it cycles through four...")
        self.caption("...and at 3.9 it never settles at all, though nothing random has been added.")
        self.finish_reading()
        self.play(FadeOut(boxes), run_time=0.5)
        rv = np.linspace(2.5, 4.0, 900)
        R, X = ch.bifurcation(rv, keep=120)
        bax = make_axes((0, 1.5), (0, 1), 10.5, 3.4).move_to(0.05 * DOWN)
        cloud = DotCloud([bax.c2p(r - 2.5, x) for r, x in zip(R, X)], radius=0.014).set_color(BLUE_C).set_opacity(0.7)
        tk = VGroup(*[txt(f"{v:g}", 16, MUTED).next_to(bax.c2p(v - 2.5, 0), DOWN, buff=0.08) for v in (2.5, 3.0, 3.5, 4.0)])
        rl = txt("r", 20, MUTED).next_to(bax.c2p(1.5, 0), RIGHT, buff=0.1)
        self.caption_during("Plot where the population ends up for every r: one value, then 2, 4, 8... then a cloud.",
                            ShowCreation(bax), FadeIn(tk), FadeIn(rl), FadeIn(cloud), run_time=2.2)
        mark = DashedLine(bax.c2p(3.5699 - 2.5, 0), bax.c2p(3.5699 - 2.5, 1), dash_length=0.06).set_stroke(SIGNAL_COLOR, 2)
        ml = txt("3.5699...", 18, SIGNAL_COLOR).next_to(mark, UP, buff=0.05)
        self.caption_during("The doublings pile up at r = 3.5699... Beyond it the map is chaotic, with narrow windows of order.",
                            ShowCreation(mark), FadeIn(ml), run_time=1.2)
        ly = tex(r"\lambda = \lim_{n\to\infty} \frac{1}{n}\sum_{k} \ln\left|\,r\,(1 - 2x_k)\right| > 0 \text{ means chaos}", 34).move_to(2.55 * DOWN)
        self.caption_during("The same Lyapunov exponent decides it: here λ is the average log of how much each step stretches.", Write(ly), run_time=1.4)
        card = source_card("May 1976, Nature", "Fitted to life tables of 28 insect populations: most wild ones were stable; lab ones swung more").move_to(2.6 * UP)
        self.play(FadeOut(eq), FadeIn(card), run_time=0.6)
        self.caption("Real pests are usually calmer than the model at its wildest, but the lesson stands: simple rules can be unpredictable.")
        self.end_scene(bax, cloud, tk, rl, mark, ml, ly, card)


# ===========================================================================
class W9_Recap(ReadingScene):
    def construct(self):
        lines = VGroup(
            VGroup(txt("A forecast steps a rule forward", 24, ACCENT), tex(r"\mathbf{x}(t+\Delta t) \approx \mathbf{x}(t) + \Delta t\, f(\mathbf{x})", 32)),
            VGroup(txt("Chaos: errors grow exponentially", 24, ACCENT), tex(r"|\delta(t)| \approx |\delta_0|\, e^{\lambda t}", 32)),
            VGroup(txt("So the horizon grows only slowly", 24, ACCENT), tex(r"T = \frac{1}{\lambda} \ln\frac{\text{tolerance}}{\delta_0}", 32)),
            VGroup(txt("Ensembles give probabilities", 24, ACCENT), tex(r"P(\text{rain}) \approx \frac{\#\text{ runs with rain}}{\#\text{ runs}}", 32)),
            VGroup(txt("Chaos needs no complexity", 24, ACCENT), tex(r"x_{n+1} = r\,x_n (1 - x_n)\text{: chaos for } r > 3.5699\ldots", 30)),
        )
        for k, row in enumerate(lines):
            y = 2.35 - 1.1 * k
            row[0].move_to([-6.4, y, 0], aligned_edge=LEFT)
            row[1].move_to([-0.2, y, 0], aligned_edge=LEFT)
        self.caption_during("The lesson in five lines.", LaggedStartMap(FadeIn, lines, shift=0.2 * UP, lag_ratio=0.25), run_time=2.4)
        self.wait(2.0)
        self.caption("Next: the same mathematics, applied to how epidemics rise and fall.")
        self.end_scene(lines)
