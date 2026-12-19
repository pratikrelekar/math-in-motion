"""
Lesson 11 · Adding Up Infinity: integrals, from areas to the light in a film frame.

  I1  slice the area under a curve into rectangles; thinner slices converge on the integral
  I2  the fundamental theorem: adding up speed rebuilds distance; the slope of the running total is the curve
  I3  energy from power over a day; the rocket equation from adding up tiny speed gains
  I4  probability as area: a month's rainfall as a gamma distribution
  I5  growing degree-days: crops add up warmth
  I6  drift: a tiny accelerometer error integrated twice grows like t squared
  I7  the integral term in a controller removes the steady offset
  I8  the rendering equation and Monte Carlo: noise falls like 1/sqrt(N)
  I9  recap in symbols

Captions only (common/captions.py).
Render:  python render.py lessons/calculus/adding_up_infinity.py --headless
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403
from scipy import stats

from common.captions import *  # noqa: E402,F403
from common.style import *  # noqa: E402,F403


def shifted(ax, dx=0.0, dy=0.0):
    """ManimGL axes misplace ranges that don't start at 0, so every axis here starts at 0 and data is shifted."""
    return lambda x, y: ax.c2p(x + dx, y + dy)


def path(P, xs, ys, color=SIGNAL_COLOR, width=3.0):
    m = VMobject()
    m.set_points_as_corners([P(x, y) for x, y in zip(xs, ys)])
    return m.set_stroke(color, width).set_joint_type("no_joint")


def area(P, xs, ys, color, opacity=0.35, base=0.0):
    pts = [P(xs[0], base)] + [P(x, y) for x, y in zip(xs, ys)] + [P(xs[-1], base)]
    return Polygon(*pts).set_fill(color, opacity).set_stroke(width=0)


def reveal(full, tracker, lo, hi):
    shown = full.copy()
    shown.add_updater(lambda m: m.pointwise_become_partial(full, 0, max(1e-4, (tracker.get_value() - lo) / (hi - lo))))
    return shown


# ===========================================================================
f1 = lambda x: 1.0 + 0.6 * np.sin(1.3 * x) + 0.15 * x ** 2           # noqa: E731
F1 = lambda x: x - 0.6 / 1.3 * np.cos(1.3 * x) + 0.05 * x ** 3       # noqa: E731
EXACT1 = F1(4) - F1(0)


class I1_Slices(ReadingScene):
    def construct(self):
        self.chapter_card("Adding Up Infinity", "Integrals: accumulation and total effect",
                          kicker="Math in Motion · Lesson 11", hold=1.5)
        self.caption("A derivative asks how fast something changes. An integral asks the reverse question: how much has built up in total?")
        ax = make_axes((0, 4), (0, 4.2), 8.0, 4.4).move_to([-1.8, 0.45, 0])
        P = shifted(ax)
        xs = np.linspace(0, 4, 300)
        cur = path(P, xs, f1(xs), SIGNAL_COLOR, 3)
        self.play(FadeIn(ax), ShowCreation(cur), run_time=1.0)

        def rects(n):
            dx = 4 / n
            g = VGroup()
            for i in range(n):
                xm = (i + 0.5) * dx
                r = Rectangle(width=P(dx, 0)[0] - P(0, 0)[0], height=P(0, f1(xm))[1] - P(0, 0)[1])
                r.set_fill(PROBE_COLOR, 0.55).set_stroke(BG_COLOR, 1.5 if n <= 32 else 0.5)
                r.move_to(P(i * dx, 0), aligned_edge=DL)
                g.add(r)
            return g
        nlab = VGroup(txt("slices", 24, MUTED), Integer(4, font_size=34)).arrange(RIGHT, buff=0.2)
        slab = VGroup(txt("total", 24, MUTED), DecimalNumber(0, num_decimal_places=5, font_size=34).set_color(PROBE_COLOR)).arrange(RIGHT, buff=0.2)
        VGroup(nlab, slab).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([4.6, 1.8, 0])
        mid = lambda n: sum(f1((i + 0.5) * 4 / n) * 4 / n for i in range(n))   # noqa: E731
        slab[1].set_value(mid(4))
        R = rects(4)
        self.caption_during("To find the area under a curve, slice it into rectangles and add them up. A rough answer.",
                            FadeIn(R), FadeIn(nlab), FadeIn(slab), run_time=1.0)
        first = True
        for n in (8, 16, 32, 128):
            anims = [Transform(R, rects(n)), ChangeDecimalToValue(nlab[1], n), ChangeDecimalToValue(slab[1], mid(n))]
            if first:
                self.caption_during("Thinner slices hug the curve better, and the total settles towards one number.", *anims, run_time=1.2)
                first = False
            else:
                self.play(*anims, run_time=1.0)
            self.wait(0.3)
        ex = VGroup(txt("limit", 24, MUTED), DecimalNumber(EXACT1, num_decimal_places=5, font_size=34).set_color(SIGNAL_COLOR)).arrange(RIGHT, buff=0.2)
        ex.next_to(slab, DOWN, buff=0.3).align_to(slab, LEFT)
        eq = tex("\\sum_i f(x_i)\\,\\Delta x\\ \\xrightarrow{\\ \\Delta x\\to 0\\ }\\ \\int_a^b f(x)\\,dx", 40).move_to([0, -2.4, 0])
        self.caption_during("That limit is the integral. The ∫ sign is a stretched S, for 'sum'.", FadeIn(ex), Write(eq), run_time=1.2)
        self.caption("Distance from speed, energy from power, probability from a curve, the light in a film frame: all of them are integrals.")
        self.end_scene(ax, cur, R, nlab, slab, ex, eq)


# ===========================================================================
class I2_Fundamental(ReadingScene):
    def construct(self):
        self.chapter_card("The fundamental theorem", "Adding up undoes the slope", hold=1.0)
        top = make_axes((0, 3), (0, 6.5), 6.0, 2.3).move_to([-3.0, 1.9, 0])
        bot = make_axes((0, 3), (0, 9.5), 6.0, 2.3).move_to([-3.0, -1.55, 0])
        Pt, Pb = shifted(top), shifted(bot)
        ts = np.linspace(0, 3, 300)
        vcur = path(Pt, ts, 2 * ts, PROBE_COLOR, 3)
        lt = tex("v(t)=2t\\ \\text{(m/s)}", 30).set_color(PROBE_COLOR).next_to(top, UP, buff=0.05).align_to(top, LEFT)
        self.caption_during("Lesson 9's car had speed 2t metres per second at time t. How far has it gone after 3 seconds?",
                            FadeIn(top), ShowCreation(vcur), FadeIn(lt), run_time=1.2)
        x = ValueTracker(0.001)
        shade = always_redraw(lambda: area(Pt, np.linspace(0, x.get_value(), 40), 2 * np.linspace(0, x.get_value(), 40), PROBE_COLOR, 0.35))
        acc_full = path(Pb, ts, ts ** 2, SIGNAL_COLOR, 3)
        acc = reveal(acc_full, x, 0, 3)
        lb = tex("A(t)=\\int_0^t 2u\\,du", 30).set_color(SIGNAL_COLOR).next_to(bot, UP, buff=0.05).align_to(bot, LEFT)
        dotb = Dot(radius=0.07, color=SIGNAL_COLOR).add_updater(lambda d: d.move_to(Pb(x.get_value(), x.get_value() ** 2)))
        self.add(shade)
        self.caption_during("Distance is speed added up over time: the area under the speed curve. Sweep it out and plot the running total.",
                            FadeIn(bot), FadeIn(lb), FadeIn(acc), FadeIn(dotb), run_time=0.8)
        self.play(x.animate.set_value(3.0), run_time=4.0, rate_func=linear)
        self.caption("The running total traces t², the car's distance from Lesson 9. After 3 seconds the area is 9 metres.")
        ftc = VGroup(tex("\\frac{d}{dx}\\int_a^x f(t)\\,dt=f(x)", 38),
                     tex("\\int_a^b f(x)\\,dx=F(b)-F(a)\\quad\\text{where } F'=f", 34)).arrange(DOWN, buff=0.45).move_to([3.6, 0.9, 0])
        self.caption_during("Here is why. As the sweep moves a little further, the area grows by a thin strip whose height is the curve. So the slope of the running total is the curve itself.",
                            FadeIn(ftc[0]), run_time=1.0)
        ex = tex("\\int_0^3 2t\\,dt=\\big[t^2\\big]_0^3=9", 36).set_color(SIGNAL_COLOR).move_to([3.6, -1.2, 0])
        self.caption_during("That's the fundamental theorem of calculus. To add up f, find a function whose derivative is f, and subtract its two end values.",
                            FadeIn(ftc[1]), FadeIn(ex), run_time=1.0)
        dotb.clear_updaters(); acc.clear_updaters()
        self.end_scene(top, bot, vcur, lt, shade, acc, lb, dotb, ftc, ex)


# ===========================================================================
def day_power(t):
    """A household's power use over a day, in kW (illustrative)."""
    bump = lambda c, w, h: h * np.exp(-0.5 * ((t - c) / w) ** 2)   # noqa: E731
    p = 0.25 + bump(7.4, 0.6, 1.1) + bump(13, 1.2, 0.35) + bump(19.3, 1.4, 1.9) + bump(21.5, 0.8, 0.6)
    p = p + np.where(np.abs(t - 7.1) < 0.05, 2.0, 0.0)               # a 2 kW kettle for 6 minutes
    return p


class I3_Energy(ReadingScene):
    def construct(self):
        self.chapter_card("Energy and work", "Totals from rates", hold=1.0)
        ax = make_axes((0, 24), (0, 3.0), 8.4, 3.4).move_to([-1.6, 1.0, 0])
        P = shifted(ax)
        ts = np.linspace(0, 24, 2400)
        ps = day_power(ts)
        cur = path(P, ts, ps, SIGNAL_COLOR, 2.2)
        xt = VGroup(*[txt(lab, 18, MUTED).next_to(P(v, 0), DOWN, buff=0.1) for v, lab in ((0, "midnight"), (6, "6 am"), (12, "noon"), (18, "6 pm"), (24, "midnight"))])
        yl = txt("power (kW)", 18, MUTED).next_to(ax, UP, buff=0.05).align_to(ax, LEFT)
        self.caption_during("An electricity meter is an integrator. Power is a rate, in kilowatts. Energy is a total, in kilowatt-hours.",
                            FadeIn(ax), ShowCreation(cur), FadeIn(xt), FadeIn(yl), run_time=1.4)
        x = ValueTracker(0.01)
        cum = np.concatenate([[0], np.cumsum(0.5 * (ps[1:] + ps[:-1]) * np.diff(ts))])
        shade = always_redraw(lambda: area(P, ts[: max(2, int(x.get_value() / 24 * 2399))], ps[: max(2, int(x.get_value() / 24 * 2399))], SIGNAL_COLOR, 0.3))
        kw = VGroup(txt("energy so far", 22, MUTED), DecimalNumber(0, num_decimal_places=2, font_size=34).set_color(SIGNAL_COLOR), txt("kWh", 22, MUTED)).arrange(RIGHT, buff=0.18)
        kw.move_to([4.8, 2.2, 0])
        eq = tex("E=\\int_0^{24\\,\\text{h}} P(t)\\,dt", 38).move_to([4.8, 1.2, 0])
        self.caption_during("Over a day the power rises and falls. The energy used is the area underneath.",
                            FadeIn(kw), FadeIn(eq), run_time=0.8)
        self.add(shade)
        kw[1].add_updater(lambda m: m.set_value(cum[min(2399, int(x.get_value() / 24 * 2399))]).set_color(SIGNAL_COLOR))
        self.play(x.animate.set_value(24), run_time=4.0, rate_func=linear)
        ket = txt("kettle: 2 kW × 6 min = 0.2 kWh", 18, INK).next_to(P(7.1, 2.4), RIGHT, buff=0.12)
        self.caption_during("A 2 kW kettle running for six minutes adds a thin spike worth 0.2 kWh. The long evening hump adds far more.",
                            FadeIn(ket), run_time=0.6)
        self.finish_reading()
        self.wait(0.5)
        self.play(*[FadeOut(m) for m in (ax, cur, xt, yl, shade, kw, eq, ket)], run_time=0.6)
        kw[1].clear_updaters()

        r1 = tex("m\\,dv=-v_e\\,dm", 40)
        r2 = tex("\\Delta v=\\int_{m_0}^{m_1}-\\frac{v_e}{m}\\,dm=v_e\\ln\\frac{m_0}{m_1}", 40).set_color(SIGNAL_COLOR)
        VGroup(r1, r2).arrange(DOWN, buff=0.6).move_to([0, 0.8, 0])
        self.caption_during("Rockets need the same idea. Each burst of exhaust, at speed vₑ, gives the rocket a tiny kick; and as fuel burns, the rocket gets lighter.",
                            FadeIn(r1), run_time=0.8)
        self.caption_during("Add up all those kicks as the mass falls from m₀ to m₁ and you get the rocket equation, written down by Tsiolkovsky in 1903.",
                            Write(r2), run_time=1.2)
        self.caption("Because of the logarithm, doubling the speed you need squares the mass ratio. That's why rockets are mostly fuel.")
        self.end_scene(r1, r2)


# ===========================================================================
K_SHAPE, THETA = 2.0, 40.0           # monthly rainfall: gamma with mean 80 mm (illustrative)


class I4_Rain(ReadingScene):
    def construct(self):
        self.chapter_card("Probability is area", "How likely is a wet month?", hold=1.0)
        ax = make_axes((0, 300), (0, 0.011), 8.4, 3.8).move_to([-1.6, 0.6, 0])
        P = shifted(ax)
        xs = np.linspace(0, 300, 600)
        pdf = stats.gamma.pdf(xs, K_SHAPE, scale=THETA)
        cur = path(P, xs, pdf, PROBE_COLOR, 3)
        xt = VGroup(*[txt(f"{v} mm", 18, MUTED).next_to(P(v, 0), DOWN, buff=0.1) for v in (0, 50, 100, 200, 300)])
        xl = txt("rain in the month", 18, MUTED).next_to(xt, DOWN, buff=0.08)
        self.caption("Probability for continuous quantities works the same way. Take the rain that falls on a farm in one month.")
        self.caption_during("Over many years, the monthly totals pile up into a shape: a probability density. Rainfall is often modelled with a gamma curve.",
                            FadeIn(ax), ShowCreation(cur), FadeIn(xt), FadeIn(xl), run_time=1.4)
        card = source_card("Husak, Michaelsen & Funk 2007", "a gamma curve suits monthly rainfall at", "about 98% of locations across Africa",
                           width_size=20).move_to([4.6, 2.3, 0])
        self.play(FadeIn(card), run_time=0.6)
        self.caption("The chance of exactly 73.000 mm is zero: there are infinitely many possible amounts. Only ranges have a probability.")
        lo, hi = 50, 100
        sx = np.linspace(lo, hi, 120)
        sh = area(P, sx, stats.gamma.pdf(sx, K_SHAPE, scale=THETA), SIGNAL_COLOR, 0.5)
        p1 = stats.gamma.cdf(hi, K_SHAPE, scale=THETA) - stats.gamma.cdf(lo, K_SHAPE, scale=THETA)
        eq = tex(f"P(50\\le R\\le 100)=\\int_{{50}}^{{100}} p(r)\\,dr\\approx {p1:.2f}", 34).set_color(SIGNAL_COLOR).move_to([4.2, 0.6, 0])
        self.caption_during(f"The probability of a range is the area under the curve over it. Between 50 and 100 mm: about {round(p1 * 100)}%.",
                            FadeIn(sh), FadeIn(eq), run_time=1.0)
        dx = np.linspace(0, 30, 60)
        sd = area(P, dx, stats.gamma.pdf(dx, K_SHAPE, scale=THETA), BAD_COLOR, 0.55)
        p2 = stats.gamma.cdf(30, K_SHAPE, scale=THETA)
        eq2 = tex(f"P(R<30)\\approx {p2:.2f}", 34).set_color(BAD_COLOR).move_to([4.2, -0.4, 0])
        self.caption_during(f"A dry month, under 30 mm: about {round(p2 * 100)}%. And the whole area is exactly 1, because some amount of rain is certain.",
                            FadeIn(sd), FadeIn(eq2), run_time=1.0)
        self.caption("Seasonal outlooks, like those in Lesson 6, shift this curve a little wetter or drier, and the areas tell a farmer the new odds.")
        self.end_scene(ax, cur, xt, xl, card, sh, eq, sd, eq2)


# ===========================================================================
def season_temps(days):
    mean = 14 + 9 * np.sin((days - 20) / 150 * PI)
    return mean + 6, mean - 6          # daily max and min (illustrative spring-to-autumn season)


class I5_Warmth(ReadingScene):
    def construct(self):
        self.chapter_card("Adding up warmth", "Growing degree-days", hold=1.0)
        ax = make_axes((0, 150), (0, 32), 8.4, 3.8).move_to([-1.6, 0.6, 0])
        P = shifted(ax)
        d = np.linspace(0, 150, 600)
        tmax, tmin = season_temps(d)
        tav = (tmax + tmin) / 2
        band = Polygon(*[P(a, b) for a, b in zip(d, tmax)], *[P(a, b) for a, b in zip(d[::-1], tmin[::-1])]).set_fill(MUTED, 0.18).set_stroke(width=0)
        cur = path(P, d, tav, SIGNAL_COLOR, 3)
        base = DashedLine(P(0, 10), P(150, 10), dash_length=0.08).set_stroke(BAD_COLOR, 2)
        bl = txt("base 10 °C", 18, BAD_COLOR).next_to(P(150, 10), RIGHT, buff=0.1)
        xt = VGroup(*[txt(f"day {v}", 18, MUTED).next_to(P(v, 0), DOWN, buff=0.1) for v in (0, 50, 100, 150)])
        yl = txt("°C", 18, MUTED).next_to(ax, UP, buff=0.05).align_to(ax, LEFT)
        self.caption_during("Farmers integrate too. A crop develops faster in warm weather and barely at all below a base temperature.",
                            FadeIn(ax), FadeIn(band), ShowCreation(cur), FadeIn(xt), FadeIn(yl), run_time=1.4)
        self.play(ShowCreation(base), FadeIn(bl), run_time=0.6)
        x = ValueTracker(0.01)
        gdd = np.concatenate([[0], np.cumsum(np.maximum(0.5 * (tav[1:] + tav[:-1]) - 10, 0) * np.diff(d))])

        def shade():
            k = max(2, int(x.get_value() / 150 * 599))
            top = np.maximum(tav[:k], 10)
            return Polygon(*[P(a, b) for a, b in zip(d[:k], top)], P(d[k - 1], 10), P(0, 10)).set_fill(GOOD_COLOR, 0.45).set_stroke(width=0)
        sh = always_redraw(shade)
        cnt = VGroup(txt("growing degree-days", 22, MUTED), DecimalNumber(0, num_decimal_places=0, font_size=34).set_color(GOOD_COLOR)).arrange(RIGHT, buff=0.2)
        cnt.move_to([4.6, 2.4, 0])
        eq = tex("\\text{GDD}=\\sum_{\\text{days}}\\left(\\frac{T_{\\max}+T_{\\min}}{2}-T_{\\text{base}}\\right)", 30).move_to([4.6, 1.3, 0])
        self.caption_during("So agronomists add up the warmth above the base, day by day: growing degree-days, the area between the curve and the line.",
                            FadeIn(cnt), FadeIn(eq), run_time=0.8)
        self.add(sh)
        cnt[1].add_updater(lambda m: m.set_value(gdd[min(599, int(x.get_value() / 150 * 599))]).set_color(GOOD_COLOR))
        self.play(x.animate.set_value(150), run_time=4.0, rate_func=linear)
        card = source_card("McMaster & Wilhelm 1997", "base 10 °C for maize, 0 °C for wheat;", "used to time crop development",
                           width_size=20).move_to([5.1, -1.25, 0])
        self.caption_during("A crop variety reaches flowering or maturity after a fairly steady number of these, so the running total times sowing, spraying and harvest.",
                            FadeIn(card), run_time=0.8)
        cnt[1].clear_updaters()
        self.end_scene(ax, band, cur, base, bl, xt, yl, sh, cnt, eq, card)


# ===========================================================================
class I6_Drift(ReadingScene):
    def construct(self):
        self.chapter_card("Drift", "Integrating a tiny error, twice", hold=1.0)
        eps = 0.01
        hs = (0.02, 0.8, 22.0)
        axs = [make_axes((0, 60), (0, h), 7.2, 1.5).move_to([-2.4, 2.1 - 2.0 * i, 0]) for i, h in enumerate(hs)]
        t = np.linspace(0, 60, 300)
        ys = [np.full_like(t, eps), eps * t, 0.5 * eps * t ** 2]
        cols = [BAD_COLOR, PROBE_COLOR, SIGNAL_COLOR]
        labs = [tex("\\varepsilon=0.01\\ \\text{m/s}^2", 28), tex("\\int\\varepsilon\\,dt=\\varepsilon t", 28), tex("\\iint\\varepsilon=\\tfrac{1}{2}\\varepsilon t^2", 28)]
        names = ["acceleration error", "speed error (m/s)", "position error (m)"]
        cur, g = [], VGroup()
        for i in range(3):
            c = path(lambda a, b, ax=axs[i]: ax.c2p(a, b), t, ys[i], cols[i], 3)
            cur.append(c)
            labs[i].set_color(cols[i]).next_to(axs[i], RIGHT, buff=0.3)
            g.add(txt(names[i], 18, MUTED).next_to(axs[i], UP, buff=0.04).align_to(axs[i], LEFT))
        xt = VGroup(*[txt(f"{v} s", 16, MUTED).next_to(axs[2].c2p(v, 0), DOWN, buff=0.08) for v in (0, 30, 60)])
        self.caption("Lesson 10 left a phone measuring acceleration. To track position without satellites, it must integrate twice.")
        self.caption_during("Every sensor has a small constant error. Say a thousandth of gravity: 0.01 m/s².",
                            FadeIn(axs[0]), ShowCreation(cur[0]), FadeIn(labs[0]), FadeIn(g[0]), run_time=1.0)
        self.caption_during("Integrate once and the error becomes a speed error that grows steadily: 0.6 m/s after a minute.",
                            FadeIn(axs[1]), ShowCreation(cur[1]), FadeIn(labs[1]), FadeIn(g[1]), run_time=1.2)
        self.caption_during("Integrate again and the position error grows with the square of time: 18 metres after one minute, 1.8 km after ten.",
                            FadeIn(axs[2]), ShowCreation(cur[2]), FadeIn(labs[2]), FadeIn(g[2]), FadeIn(xt), run_time=1.4)
        card = source_card("Woodman 2007", "a simple MEMS navigation system drifted", "over 150 m in 60 s, on average",
                           width_size=20).move_to([4.6, -2.6, 0])
        self.caption_during("In tests of a simple phone-grade navigation system, position drifted over 150 metres in a minute on average.",
                            FadeIn(card), run_time=0.8)
        self.caption("That's why navigation systems keep correcting the drift with other sensors, such as satellites and magnetometers.")
        self.end_scene(*axs, *cur, *labs, g, xt, card)


# ===========================================================================
def room(kp, ki, hours=12, dt=0.01, T0=12.0, target=21.0, out=5.0, k=0.5, umax=30.0):
    n = int(hours / dt)
    T, I = T0, 0.0
    Ts, Is = [T], [0.0]
    for _ in range(n):
        e = target - T
        u = kp * e + ki * I
        if 0 < u < umax or (u <= 0 and e > 0) or (u >= umax and e < 0):
            I += e * dt                          # stop integrating while the heater is pinned (anti-windup)
        u = min(max(u, 0), umax)
        T += dt * (u - k * (T - out))
        Ts.append(T); Is.append(I)
    return np.linspace(0, hours, n + 1), np.array(Ts), np.array(Is)


class I7_Control(ReadingScene):
    def construct(self):
        self.chapter_card("Integral control", "Adding up the error until it's gone", hold=1.0)
        ax = make_axes((0, 12), (0, 12), 8.0, 3.8).move_to([-2.0, 0.75, 0])
        P = shifted(ax, 0, -11)               # temperature 11..23 C
        tl = DashedLine(P(0, 21), P(12, 21), dash_length=0.08).set_stroke(INK, 1.5)
        tlab = txt("target 21 °C", 18, INK).next_to(P(12, 21), RIGHT, buff=0.1)
        xt = VGroup(*[txt(f"{v} h", 16, MUTED).next_to(P(v, 11), DOWN, buff=0.08) for v in (0, 4, 8, 12)])
        yl = txt("room temperature (°C)", 18, MUTED).next_to(ax, UP, buff=0.05).align_to(ax, LEFT)
        self.caption("Integrals also fix errors. A thermostat, a drone or a factory robot keeps comparing where it is with where it should be.")
        t, Tp, _ = room(2.0, 0.0)
        cp = path(P, t, Tp, BAD_COLOR, 3)
        lp = txt("proportional only", 20, BAD_COLOR).next_to(P(12, Tp[-1]), RIGHT, buff=0.1).shift(0.25 * DOWN)
        self.caption_during("Push in proportion to the error and the room gets close, then stalls short of the target.",
                            FadeIn(ax), ShowCreation(tl), FadeIn(tlab), FadeIn(xt), FadeIn(yl), ShowCreation(cp), FadeIn(lp), run_time=1.6)
        off = VGroup(Line(P(10.5, Tp[-1]), P(10.5, 21)).set_stroke(BAD_COLOR, 4),
                     txt("offset", 18, BAD_COLOR).next_to(P(10.5, 0.5 * (Tp[-1] + 21)), LEFT, buff=0.12))
        self.caption_during(f"Near the target the push is too small to beat the steady heat loss through the walls. About {21 - Tp[-1]:.1f} °C of error never goes away.",
                            GrowFromCenter(off), run_time=0.8)
        u = tex("u(t)=K_p\\,e(t)+K_i\\int_0^t e(\\tau)\\,d\\tau", 36).move_to([0, -2.1, 0])
        self.caption_during("Now add a term proportional to the integral of the error: everything that has been wrong so far, added up.",
                            Write(u), run_time=1.0)
        t, Tpi, I = room(2.0, 1.0)
        cpi = path(P, t, Tpi, GOOD_COLOR, 3)
        lpi = txt("with integral", 20, GOOD_COLOR).next_to(P(12, Tpi[-1]), RIGHT, buff=0.1).shift(0.25 * UP)
        self.caption_during("While any error lingers, the integral keeps growing and pushes harder. It stops growing only when the error is exactly zero.",
                            ShowCreation(cpi), FadeIn(lpi), run_time=2.0)
        card = source_card("Åström & Murray, Feedback Systems", "integral action makes the output", "match the target in steady state",
                           width_size=20).move_to([4.9, -0.35, 0])
        u2 = tex("+\\,K_d\\,\\frac{de}{dt}", 36).next_to(u, RIGHT, buff=0.15)
        self.caption_during("Add a derivative term to soften overshoot and you have the PID controller: proportional, integral, derivative.",
                            FadeIn(u2), FadeIn(card), run_time=0.8)
        self.end_scene(ax, tl, tlab, xt, yl, cp, lp, off, u, cpi, lpi, card, u2)


# ===========================================================================
def render_ao(spp, W=240, H=135, seed=0):
    """Ambient occlusion of a sphere on a floor under a uniform sky, by Monte Carlo (cosine-weighted samples)."""
    rng = np.random.default_rng(seed)
    cam = np.array([0.0, 0.95, 2.2]); look = np.array([0.0, 0.42, 0.0])
    fwd = (look - cam) / np.linalg.norm(look - cam)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    js, is_ = np.meshgrid(np.arange(W), np.arange(H))
    u = (js + 0.5) / W * 2 - 1
    v = 1 - (is_ + 0.5) / H * 2
    d = fwd[None, None] + 0.75 * (u[..., None] * right[None, None] + v[..., None] * up[None, None] * H / W)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    C, R = np.array([0.0, 0.55, 0.0]), 0.55
    oc = cam - C
    b = d @ oc
    c = oc @ oc - R * R
    disc = b * b - c
    ts = np.where(disc > 0, -b - np.sqrt(np.maximum(disc, 0)), np.inf)
    tp = np.where(d[..., 1] < -1e-6, -cam[1] / d[..., 1], np.inf)
    hit_s = ts < tp
    t_hit = np.minimum(ts, tp)
    img = np.full((H, W), 0.92)
    hit = np.isfinite(t_hit)
    p = cam + d * t_hit[..., None]
    n = np.where(hit_s[..., None], (p - C) / R, np.array([0.0, 1.0, 0.0]))
    vis = np.zeros((H, W))
    for _ in range(spp):
        r1, r2 = rng.random((H, W)), rng.random((H, W))
        phi, sr = 2 * np.pi * r1, np.sqrt(r2)
        loc = np.stack([sr * np.cos(phi), np.sqrt(1 - r2), sr * np.sin(phi)], -1)          # cosine-weighted, around +y
        a = np.where(np.abs(n[..., 0:1]) > 0.9, np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]))
        t1 = np.cross(a, n); t1 /= np.linalg.norm(t1, axis=-1, keepdims=True)
        t2 = np.cross(n, t1)
        w = loc[..., 0:1] * t1 + loc[..., 1:2] * n + loc[..., 2:3] * t2
        o = p + n * 1e-4
        oc2 = o - C
        b2 = np.sum(w * oc2, -1)
        c2 = np.sum(oc2 * oc2, -1) - R * R
        disc2 = b2 * b2 - c2
        th = -b2 - np.sqrt(np.maximum(disc2, 0))
        blocked_s = (disc2 > 0) & (th > 1e-4) & ~hit_s
        blocked_p = hit_s & (w[..., 1] < 0)
        vis += ~(blocked_s | blocked_p)
    img[hit] = 0.85 * (vis[hit] / spp)
    return img


def ao_png(spp, name):
    from PIL import Image
    d = Path(tempfile.gettempdir()) / "mim_ao"
    d.mkdir(exist_ok=True)
    f = d / f"{name}.png"
    if not f.exists():
        img = render_ao(spp, seed=spp)
        Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((480, 270), Image.NEAREST).save(f)
    return str(f)


class I8_Rendering(ReadingScene):
    def construct(self):
        self.chapter_card("The light in a film frame", "The rendering equation", hold=1.0)
        eq = tex("L_o(\\mathbf{x},\\omega_o)=L_e(\\mathbf{x},\\omega_o)+\\int_{\\Omega} f_r(\\mathbf{x},\\omega_i,\\omega_o)\\,L_i(\\mathbf{x},\\omega_i)\\,\\cos\\theta_i\\,d\\omega_i", 34)
        eq.move_to([0, 2.8, 0])
        self.caption_during("Film effects and modern game engines solve one enormous integral: the rendering equation.", Write(eq), run_time=1.4)
        self.caption("Light leaving a point is the light it gives off, plus the light arriving from every direction, weighted by how the surface reflects it.")
        card = source_card("Kajiya 1986", "the rendering equation, solved with random paths;", "his images used 40 paths per pixel",
                           width_size=20).move_to([0, 1.55, 0])
        self.caption_during("No formula solves it for a real scene. So renderers sample: trace random rays, and average what they bring back.",
                            FadeIn(card), run_time=0.8)
        pics = Group()
        for i, spp in enumerate((1, 4, 16, 256)):
            im = ImageMobject(ao_png(spp, f"ao_{spp}")).set_height(1.75)
            lab = txt(f"{spp} sample" + ("s" if spp > 1 else "") + " per pixel", 18, MUTED).next_to(im, DOWN, buff=0.08)
            pics.add(Group(im, lab))
        pics.arrange(RIGHT, buff=0.22).move_to([0, -0.85, 0])
        self.caption_during("Here a sphere sits on a floor under an even sky. With a few random rays per pixel, the image is grainy.",
                            FadeIn(pics[0]), FadeIn(pics[1]), run_time=1.0)
        self.caption_during("The noise shrinks like one over the square root of the number of samples. Sixteen times the work, a quarter of the noise.",
                            FadeIn(pics[2]), FadeIn(pics[3]), run_time=1.0)
        mc = tex("\\int f\\approx\\frac{1}{N}\\sum_{k=1}^{N}\\frac{f(\\omega_k)}{p(\\omega_k)},\\qquad \\text{error}\\propto\\frac{1}{\\sqrt N}", 30).move_to([0, -2.6, 0])
        self.caption_during("That's why high-quality frames take so long: the integral is estimated one random ray at a time.",
                            FadeIn(mc), run_time=0.8)
        self.end_scene(eq, card, pics, mc)


# ===========================================================================
class I9_Recap(ReadingScene):
    def construct(self):
        self.chapter_card("Integrals in symbols", "", hold=1.0)
        rows = [("\\int_a^b f\\,dx=\\lim\\sum f(x_i)\\,\\Delta x", "a limit of sums"),
                ("\\frac{d}{dx}\\int_a^x f=f(x)", "adding up undoes the slope"),
                ("E=\\int P\\,dt", "energy from power"),
                ("P(a\\le X\\le b)=\\int_a^b p(x)\\,dx", "probability is area"),
                ("\\tfrac{1}{2}\\varepsilon t^2", "a tiny error, integrated twice"),
                ("K_i\\int e\\,d\\tau", "control that removes the offset"),
                ("\\frac{1}{N}\\sum f(\\omega_k)/p(\\omega_k)", "light, estimated at random")]
        g = VGroup()
        for i, (m, w) in enumerate(rows):
            a = tex(m, 30).move_to([-2.6, 2.85 - 0.8 * i, 0])
            b = txt(w, 23, MUTED).move_to([3.2, a.get_center()[1], 0]).align_to([0.9, 0, 0], LEFT)
            g.add(VGroup(a, b))
        self.caption_during("Seven totals, one idea.", LaggedStartMap(FadeIn, g, lag_ratio=0.3), run_time=3.2)
        self.caption("Limits, derivatives and integrals: how close, how fast, how much. Together they are calculus, the language of change.")
        self.end_scene(g)
