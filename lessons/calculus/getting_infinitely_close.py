"""
Lesson 9 · Getting Infinitely Close: limits, the idea underneath derivatives and integrals.

  L1  halfway to the wall: infinitely many steps, a finite total
  L2  sin(x)/x at 0 is 0/0, yet its values close in on 1; the epsilon-delta definition
  L3  from average speed to the speed at an instant: (s(1+h) - s(1))/h = 2 + h -> 2
  L4  how a computer finds sqrt 2: Newton's method, digits doubling, 16 digits and stop
  L5  how a maths library finds e^x: a series cut off below the last digit
  L6  limits at infinity: n^2 against n log n, Big-O
  L7  the long run: vibrations that die away, settle, or grow; the Millennium Bridge
  L8  recap in symbols

Captions only (common/captions.py).
Render:  python render.py lessons/calculus/getting_infinitely_close.py --headless
"""
import sys
from decimal import Decimal, getcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common.captions import *  # noqa: E402,F403
from common.style import *  # noqa: E402,F403


def shifted(ax, dx=0.0, dy=0.0):
    """ManimGL axes misplace ranges that don't start at 0, so every axis here starts at 0 and data is shifted."""
    return lambda x, y: ax.c2p(x + dx, y + dy)


def path(P, xs, ys, color=SIGNAL_COLOR, width=3.0):
    m = VMobject()
    m.set_points_as_corners([P(x, y) for x, y in zip(xs, ys)])
    return m.set_stroke(color, width).set_joint_type("no_joint")


# ===========================================================================
class L1_Halfway(ReadingScene):
    def construct(self):
        self.chapter_card("Getting Infinitely Close", "Limits: taming the infinite",
                          kicker="Math in Motion · Lesson 9", hold=1.5)
        X0, L, Y = -5.5, 11.0, 0.9
        track = Line([X0, Y, 0], [X0 + L, Y, 0]).set_stroke(GRID, 8)
        wall = Rectangle(width=0.2, height=1.5).set_fill(MUTED, 1).set_stroke(width=0)
        wall.move_to([X0 + L + 0.1, Y + 0.45, 0])
        lab_s = txt("start", 20, MUTED).move_to([X0, Y - 0.45, 0])
        lab_w = txt("wall", 20, MUTED).move_to([X0 + L + 0.1, Y - 0.45, 0])
        frac = ValueTracker(0.0)
        walker = Dot(radius=0.13, color=SIGNAL_COLOR).add_updater(lambda d: d.move_to([X0 + L * frac.get_value(), Y, 0]))
        self.caption_during("Walk halfway to a wall. Then half of what's left. Then half again.",
                            ShowCreation(track), FadeIn(wall), FadeIn(lab_s), FadeIn(lab_w), FadeIn(walker), run_time=1.2)

        cov = DecimalNumber(0, num_decimal_places=6, font_size=34).set_color(INK)
        cov_l = txt("distance covered:", 26, MUTED)
        row = VGroup(cov_l, cov).arrange(RIGHT, buff=0.25).move_to([0, -0.6, 0])
        cov.add_updater(lambda m: m.set_value(frac.get_value()))
        sums = ["\\frac{1}{2}", "+\\frac{1}{4}", "+\\frac{1}{8}", "+\\frac{1}{16}", "+\\frac{1}{32}", "+\\cdots"]
        series = VGroup(*[tex(s, 40) for s in sums]).arrange(RIGHT, buff=0.12).move_to([0, 2.7, 0])
        self.add(row)
        segs = VGroup()
        cols = [BLUE_C, TEAL_C]
        for k in range(1, 6):
            a, b = 1 - 2.0 ** (1 - k), 1 - 2.0 ** (-k)
            seg = Line([X0 + L * a, Y, 0], [X0 + L * b, Y, 0]).set_stroke(cols[k % 2], 8)
            segs.add(seg)
            anims = [frac.animate.set_value(b), ShowCreation(seg), FadeIn(series[k - 1])]
            if k == 1:
                self.caption_during("Each step halves the gap that's left, so you never quite arrive.", *anims, run_time=1.0)
            else:
                self.play(*anims, run_time=0.8 - 0.1 * k)
        self.play(FadeIn(series[5]), frac.animate.set_value(1 - 2.0 ** -20), run_time=1.5, rate_func=linear)
        eq = tex("=1", 40).next_to(series, RIGHT, buff=0.15)
        self.caption_during("But the distance covered heads to exactly one wall-length. That target is called the limit.",
                            Write(eq), run_time=1.0)
        lim = tex("\\lim_{n\\to\\infty}\\left(1-\\frac{1}{2^n}\\right)=1", 44).move_to([0, -2.0, 0])
        self.caption_during("A limit is the value a process is heading towards, whether or not it ever gets there.",
                            Write(lim), run_time=1.2)
        self.caption("This one idea makes derivatives and integrals precise.")
        self.caption("It is also how computers, programmers and engineers tame the infinite. Here are five ways.")
        walker.clear_updaters(); cov.clear_updaters()
        self.end_scene(track, wall, lab_s, lab_w, walker, row, series, eq, lim, segs)


# ===========================================================================
class L2_ZeroOverZero(ReadingScene):
    def construct(self):
        self.chapter_card("Zero over zero", "Closing in without landing", hold=1.0)
        ax = make_axes((0, 18), (0, 1.7), 8.4, 4.2).move_to([-2.4, 0.55, 0])
        P = shifted(ax, 9, 0.45)
        f = lambda x: np.sin(x) / x   # noqa: E731
        xl, xr = np.linspace(-9, -0.03, 400), np.linspace(0.03, 9, 400)
        curve = VGroup(path(P, xl, f(xl)), path(P, xr, f(xr)))
        hole = Circle(radius=0.08).set_stroke(SIGNAL_COLOR, 3).set_fill(BG_COLOR, 1).move_to(P(0, 1))
        yaxis = Line(P(0, -0.42), P(0, 1.2)).set_stroke(GRID, 1.5)
        ticks = VGroup(txt("0", 18, MUTED).next_to(P(0, -0.42), DOWN, buff=0.1),
                       txt("1", 18, MUTED).next_to(P(-9, 1), LEFT, buff=0.1),
                       DashedLine(P(-9, 1), P(9, 1), dash_length=0.06).set_stroke(GRID, 1.2))
        ftex = tex("f(x)=\\frac{\\sin x}{x}", 40).move_to([4.6, 2.6, 0])
        self.caption_during("Here is sin(x) divided by x. At x = 0 it reads 0 divided by 0, which has no value at all.",
                            ShowCreation(curve), FadeIn(yaxis), FadeIn(ticks), FadeIn(ftex), run_time=1.6)
        self.play(FadeIn(hole), run_time=0.4)
        zz = tex("f(0)=\\frac{0}{0}", 40).next_to(ftex, DOWN, buff=0.35)
        self.play(FadeIn(zz), run_time=0.5)

        xs = [1.0, 0.5, 0.1, 0.01, 0.001]
        rows = VGroup(*[VGroup(txt(f"x = {x:g}", 24, MUTED), txt(f"{np.sin(x) / x:.10f}", 24, INK)).arrange(RIGHT, buff=0.35)
                        for x in xs]).arrange(DOWN, buff=0.16, aligned_edge=RIGHT).next_to(zz, DOWN, buff=0.4)
        rows.shift((4.6 - rows.get_center()[0]) * RIGHT)
        xt = ValueTracker(1.0)
        probe = Dot(radius=0.09, color=PROBE_COLOR).add_updater(lambda d: d.move_to(P(xt.get_value(), f(xt.get_value()))))
        probe2 = Dot(radius=0.09, color=PROBE_COLOR).add_updater(lambda d: d.move_to(P(-xt.get_value(), f(xt.get_value()))))
        self.add(probe, probe2)
        self.caption_during("Yet as x closes in on 0, from either side, the values close in on 1.",
                            FadeIn(rows[0]), run_time=0.8)
        for k, x in enumerate(xs[1:], start=1):
            self.play(xt.animate.set_value(max(x, 0.04)), FadeIn(rows[k]), run_time=0.9)
        lim = tex("\\lim_{x\\to 0}\\frac{\\sin x}{x}=1", 44).set_color(SIGNAL_COLOR).next_to(rows, DOWN, buff=0.45)
        self.caption_during("We write it like this. The limit is 1, even though f(0) itself doesn't exist.", Write(lim), run_time=1.0)
        self.play(FadeOut(rows), FadeOut(zz), FadeOut(probe), FadeOut(probe2), lim.animate.move_to([4.6, 1.45, 0]), run_time=0.7)
        probe.clear_updaters(); probe2.clear_updaters()

        def delta(e):
            g = np.linspace(1e-4, 3.0, 30001)
            return g[np.argmax(f(g) < 1 - e)]
        eps = ValueTracker(0.35)
        x_left, x_right = P(-9, 0)[0], P(9, 0)[0]
        band = always_redraw(lambda: Rectangle(width=x_right - x_left, height=P(0, 1 + eps.get_value())[1] - P(0, 1 - eps.get_value())[1])
                             .set_fill(SIGNAL_COLOR, 0.16).set_stroke(SIGNAL_COLOR, 1, 0.6).move_to(P(0, 1)))
        win = always_redraw(lambda: Rectangle(width=P(delta(eps.get_value()), 0)[0] - P(-delta(eps.get_value()), 0)[0],
                                              height=P(0, 1.2)[1] - P(0, -0.42)[1])
                            .set_fill(PROBE_COLOR, 0.16).set_stroke(PROBE_COLOR, 1, 0.6).move_to(P(0, 0.39)))
        def readout(sym, col, fn, y):
            lab = tex(sym + "=", 32).set_color(col)
            num = DecimalNumber(fn(), num_decimal_places=2, font_size=32).set_color(col)
            g = VGroup(lab, num).arrange(RIGHT, buff=0.15).move_to([4.6, y, 0])
            num.add_updater(lambda m: m.set_value(fn()).next_to(lab, RIGHT, buff=0.15))
            return g
        el = readout("\\varepsilon", SIGNAL_COLOR, eps.get_value, 0.3)
        dl = readout("\\delta", PROBE_COLOR, lambda: delta(eps.get_value()), -0.3)
        self.caption_during("What 'closes in' means exactly: pick any tolerance ε around 1, however thin.",
                            FadeIn(band), FadeIn(el), run_time=1.0)
        self.caption_during("There is always a window around 0 where the curve stays inside that band.",
                            FadeIn(win), FadeIn(dl), run_time=1.0)
        self.caption_during("Shrink ε and the window shrinks too, but it never disappears.",
                            eps.animate.set_value(0.02), run_time=3.0)
        defn = tex("\\text{for every } \\varepsilon>0 \\text{ there is a } \\delta>0:\\quad 0<|x-a|<\\delta \\Rightarrow |f(x)-L|<\\varepsilon",
                   28).move_to([0, -2.25, 0])
        self.caption_during("That's the definition, made precise in the 1800s. No infinity is ever reached: only 'as close as you like'.",
                            FadeIn(defn), run_time=1.0)
        self.end_scene(ax, curve, hole, yaxis, ticks, ftex, lim, band, win, el, dl, defn)


# ===========================================================================
class L3_Instant(ReadingScene):
    def construct(self):
        self.chapter_card("Speed at an instant", "From averages to a snapshot", hold=1.0)
        ax = make_axes((0, 2.2), (0, 4.8), 5.6, 4.6, ).move_to([-3.6, 0.45, 0])
        P = shifted(ax)
        ts = np.linspace(0, 2.2, 200)
        curve = path(P, ts, ts ** 2, SIGNAL_COLOR, 3)
        xl = txt("time t (s)", 20, MUTED).next_to(ax, DOWN, buff=0.15)
        yl = txt("distance (m)", 20, MUTED).rotate(PI / 2).next_to(ax, LEFT, buff=0.15)
        stex = tex("s(t)=t^2", 40).set_color(SIGNAL_COLOR).move_to(P(1.55, 4.3))
        self.caption_during("A car pulls away from a stop. After t seconds it has gone t² metres.",
                            ShowCreation(curve), FadeIn(xl), FadeIn(yl), FadeIn(stex), run_time=1.4)
        p1 = Dot(P(1, 1), radius=0.08, color=INK)
        self.caption_during("How fast is it going at exactly t = 1? Speed is distance over time, and in one instant both are zero.",
                            FadeIn(p1), run_time=0.8)
        h = ValueTracker(1.0)

        def secant():
            hv = h.get_value()
            m = 2 + hv
            a, b = 0.15, 2.15
            return Line(P(a, 1 + m * (a - 1)), P(b, min(4.8, 1 + m * (b - 1)))).set_stroke(PROBE_COLOR, 2.5)
        sec = always_redraw(secant)
        q = always_redraw(lambda: Dot(P(1 + h.get_value(), (1 + h.get_value()) ** 2), radius=0.07, color=PROBE_COLOR))
        hl, hn = tex("h=", 34), DecimalNumber(1.0, num_decimal_places=3, font_size=34)
        al, an = txt("average speed =", 28, PROBE_COLOR), DecimalNumber(3.0, num_decimal_places=3, font_size=34).set_color(PROBE_COLOR)
        hr = VGroup(VGroup(hl, hn).arrange(RIGHT, buff=0.15), VGroup(al, an).arrange(RIGHT, buff=0.15))
        hr.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([3.3, 2.4, 0])
        hn.add_updater(lambda m: m.set_value(h.get_value()).next_to(hl, RIGHT, buff=0.15))
        an.add_updater(lambda m: m.set_value(2 + h.get_value()).next_to(al, RIGHT, buff=0.15))
        self.caption_during("So take a short window of h seconds. The average speed over it is the slope of this line.",
                            ShowCreation(sec), FadeIn(q), FadeIn(hr), run_time=1.0)
        alg = VGroup(tex("\\frac{s(1+h)-s(1)}{h}=\\frac{(1+h)^2-1}{h}", 34),
                     tex("=\\frac{2h+h^2}{h}=2+h", 34)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([3.3, 0.6, 0])
        self.play(FadeIn(alg), run_time=0.8)
        self.caption_during("Shrink the window: one second, half a second, a hundredth. The average is 2 + h, and it closes in on 2.",
                            h.animate.set_value(0.5), run_time=1.2)
        self.play(h.animate.set_value(0.1), run_time=1.2)
        self.play(h.animate.set_value(0.001), run_time=1.6)
        lim = tex("\\lim_{h\\to 0}\\frac{s(1+h)-s(1)}{h}=2\\ \\text{m/s}", 38).set_color(SIGNAL_COLOR).move_to([3.3, -1.25, 0])
        self.caption_during("The limit, 2 metres per second, is the speed at that instant: what a speedometer shows.",
                            Write(lim), run_time=1.0)
        self.caption("Each window divides a small distance by a small time. The limit handles the 0/0 that a single instant would give.")
        self.caption("Lesson 10 builds the derivative on exactly this step.")
        self.end_scene(ax, curve, xl, yl, stex, p1, sec, q, hr, alg, lim)


# ===========================================================================
SQRT2 = "1.414213562373095"      # the true value, rounded to the 16 significant digits a double shows


def correct_digits(s, true=SQRT2):
    k = 0
    while k < min(len(s), len(true)) and s[k] == true[k]:
        k += 1
    return k


class L4_Newton(ReadingScene):
    def construct(self):
        self.chapter_card("How a computer finds √2", "A limit, stopped at 16 digits", hold=1.0)
        self.caption("A calculator can't run forever, yet it gives √2 or e^0.3 to about 16 digits. How?")
        rule = tex("x_{n+1}=\\frac{1}{2}\\left(x_n+\\frac{2}{x_n}\\right)", 46).move_to([0, 2.7, 0])
        self.caption_during("For √2 there's a recipe nearly two thousand years old: guess, then average the guess with 2 divided by it. Repeat.",
                            Write(rule), run_time=1.2)
        x, vals = 1.0, [1.0]
        for _ in range(5):
            x = 0.5 * (x + 2 / x)
            vals.append(x)
        rows = VGroup()
        for n, v in enumerate(vals):
            s = f"{v:.16g}"
            k = correct_digits(s)
            good, bad = s[:k], s[k:]
            num = VGroup(*[m for m in (txt(good, 30, GOOD_COLOR) if good else None, txt(bad, 30, MUTED) if bad else None) if m is not None])
            num.arrange(RIGHT, buff=0.02, aligned_edge=DOWN)
            nd = len(good.replace(".", ""))
            y = 1.75 - 0.56 * n
            lab = f"{nd} correct digit" + ("s" if nd != 1 else "")
            row = VGroup(tex(f"x_{n}", 32).set_color(MUTED).move_to([-4.3, y, 0]),
                         num.move_to([-3.6, y, 0], aligned_edge=LEFT),
                         txt(lab, 22, MUTED).move_to([2.4, y, 0], aligned_edge=LEFT))
            rows.add(row)
        self.play(FadeIn(rows[0]), run_time=0.5)
        self.caption_during("The exact answer is the limit of this process. Green digits are already correct.",
                            FadeIn(rows[1]), run_time=0.8)
        for r in rows[2:]:
            self.play(FadeIn(r, shift=0.1 * DOWN), run_time=0.7)
        self.caption("The count of correct digits roughly doubles every step: 1, 3, 6, 12, then all 16.")
        card = source_card("Goldberg 1991", "A double holds 53 binary digits: about 16 decimal digits",
                           width_size=22).move_to([0, -2.45, 0])
        self.caption_during("A computer stores about 16 significant digits. After five steps all of them are correct, so it stops.",
                            FadeIn(card), run_time=0.8)
        self.caption("That is a limit reached to machine precision: close enough that one more step changes nothing.")
        self.end_scene(rule, rows, card)


class L5_Series(ReadingScene):
    def construct(self):
        self.chapter_card("How a maths library finds e^x", "An infinite sum, cut off in time", hold=1.0)
        ser = tex("e^{x}=1+x+\\frac{x^2}{2!}+\\frac{x^3}{3!}+\\frac{x^4}{4!}+\\cdots", 44).move_to([0, 2.75, 0])
        self.caption_during("e^x is an infinite sum. No computer can add all of it, but it doesn't need to.",
                            Write(ser), run_time=1.2)
        getcontext().prec = 50
        X = Decimal("0.3")
        true = X.exp()
        partial, term, errs = Decimal(0), Decimal(1), []
        for n in range(1, 15):
            partial += term
            errs.append(float(abs(true - partial)))
            term = term * X / n
        ax = make_axes((0, 15), (0, 17), 7.4, 3.9).move_to([-2.5, 0.0, 0])
        P = shifted(ax, 0, 17)                       # y is log10(error), from -17 up to 0
        eps_line = DashedLine(P(0, np.log10(2.2e-16)), P(15, np.log10(2.2e-16)), dash_length=0.08).set_stroke(BAD_COLOR, 2)
        eps_lab = VGroup(txt("the last digit", 19, BAD_COLOR), txt("a double can hold", 19, BAD_COLOR)).arrange(DOWN, buff=0.06, aligned_edge=LEFT)
        eps_lab.next_to(eps_line, RIGHT, buff=0.15)
        ylab = VGroup(*[txt(lab, 18, MUTED).next_to(P(0, v), LEFT, buff=0.12) for v, lab in ((0, "1"), (-8, "10⁻⁸"), (-16, "10⁻¹⁶"))])
        xlab = txt("terms added", 20, MUTED).next_to(ax, DOWN, buff=0.35)
        bars = VGroup()
        for n, e in enumerate(errs, start=1):
            top = max(np.log10(e), -17)
            b = Rectangle(width=0.42, height=max(0.02, P(0, top)[1] - P(0, -17)[1]))
            b.set_fill(GOOD_COLOR if e < 2.2e-16 else PROBE_COLOR, 0.9).set_stroke(width=0)
            b.move_to(P(n, -17), aligned_edge=DOWN)
            bars.add(b)
        nl = VGroup(*[txt(str(n), 16, MUTED).next_to(P(n, -17), DOWN, buff=0.08) for n in range(1, 15)])
        self.caption_during("Here x = 0.3. Each bar is the error after adding that many terms, on a scale of powers of ten.",
                            FadeIn(ax), FadeIn(ylab), FadeIn(xlab), FadeIn(nl), FadeIn(eps_line), FadeIn(eps_lab), run_time=1.0)
        self.play(LaggedStartMap(GrowFromEdge, bars, edge=DOWN, lag_ratio=0.25), run_time=3.0)
        self.caption("By 13 terms the error is below the last digit a double can store. Any more terms would change nothing.")
        card = source_card("fdlibm, Sun Microsystems", "e^x: shrink x first,", "then a fitted polynomial", "of degree 5; error under",
                           "one unit in the last digit", width_size=21).move_to([4.75, 1.0, 0])
        self.caption_during("Real maths libraries are cleverer: they shrink x first, then use a short, carefully fitted polynomial.",
                            FadeIn(card), run_time=0.8)
        self.caption("Either way it's a limit, cut off at the exact point where more work can't show up in the answer.")
        self.end_scene(ser, ax, eps_line, eps_lab, ylab, xlab, bars, nl, card)


# ===========================================================================
class L6_BigO(ReadingScene):
    def construct(self):
        self.chapter_card("Limits at infinity", "How programs scale", hold=1.0)
        ax = make_axes((0, 8), (0, 18), 7.6, 4.0).move_to([-2.1, 0.75, 0])
        P = shifted(ax, -1, 8)                        # x: log10 n from 1 to 9; y: log10 seconds from -8 to 10
        Ls = np.linspace(1, 9, 200)
        sq = path(P, Ls, 2 * Ls - 9, BAD_COLOR, 3)
        nl = path(P, Ls, Ls + np.log10(Ls * np.log2(10)) - 9, GOOD_COLOR, 3)
        refs = VGroup()
        for v, lab in ((0, "1 second"), (np.log10(3600), "1 hour"), (np.log10(3.156e7), "1 year")):
            refs.add(VGroup(DashedLine(P(1, v), P(9, v), dash_length=0.06).set_stroke(GRID, 1.2),
                            txt(lab, 18, MUTED).next_to(P(1, v), LEFT, buff=0.1)))
        xt = VGroup(*[txt(lab, 18, MUTED).next_to(P(v, -8), DOWN, buff=0.1)
                      for v, lab in ((1, "10"), (3, "1,000"), (6, "1 million"), (9, "1 billion"))])
        xlab = txt("items to sort, n", 20, MUTED).next_to(xt, DOWN, buff=0.12)
        self.caption_during("Programmers ask a limit question too: what happens as the input grows without bound?",
                            FadeIn(ax), FadeIn(refs), FadeIn(xt), FadeIn(xlab), run_time=1.0)
        l1 = tex("n^2", 36).set_color(BAD_COLOR).next_to(P(9, 9), LEFT, buff=0.2).shift(0.25 * UP)
        l2 = tex("n\\log_2 n", 36).set_color(GOOD_COLOR).next_to(P(9, np.log10(9 * np.log2(10)) + 0), DOWN, buff=0.2).shift(0.4 * LEFT)
        self.caption_during("Simple ways of sorting a list take about n² steps. Good ones take about n log n.",
                            ShowCreation(sq), ShowCreation(nl), FadeIn(l1), FadeIn(l2), run_time=1.6)
        d1, d2 = Dot(P(9, 9), color=BAD_COLOR), Dot(P(9, np.log10(9e9 * np.log2(10)) - 9), color=GOOD_COLOR)
        info = VGroup(txt("a billion items,", 24, INK), txt("a billion steps a second:", 24, INK),
                      VGroup(tex("n^2", 30).set_color(BAD_COLOR), txt("32 years", 26, BAD_COLOR)).arrange(RIGHT, buff=0.2),
                      VGroup(tex("n\\log_2 n", 30).set_color(GOOD_COLOR), txt("30 seconds", 26, GOOD_COLOR)).arrange(RIGHT, buff=0.2))
        info.arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([4.6, 1.3, 0])
        self.caption_during("For a thousand items both are instant. For a billion, one takes 30 seconds and the other 32 years.",
                            FadeIn(d1), FadeIn(d2), FadeIn(info), run_time=1.0)
        lim = tex("\\lim_{n\\to\\infty}\\frac{n\\log_2 n}{n^2}=\\lim_{n\\to\\infty}\\frac{\\log_2 n}{n}=0", 32).move_to([4.0, -0.8, 0])
        self.caption_during("The ratio of the two heads to zero as n grows: the n log n method wins by more and more.",
                            Write(lim), run_time=1.2)
        bo = tex("f(n)=O(g(n))\\ \\text{ when }\\ \\limsup_{n\\to\\infty}\\frac{f(n)}{g(n)}<\\infty", 30).move_to([0, -2.6, 0])
        self.caption_during("Big-O notation keeps only what matters in that limit: f is O(g) when f/g stays bounded as n grows.",
                            FadeIn(bo), run_time=1.0)
        self.caption("That's why engineers judge an algorithm by the shape of its growth, not by the constant in front.")
        self.end_scene(ax, sq, nl, refs, xt, xlab, l1, l2, d1, d2, info, lim, bo)


# ===========================================================================
M_BRIDGE, C0, OMEGA = 113_000.0, 29_251.0, 6.503     # Belykh et al. 2021, Table 3 (simulation defaults)
SIG = -C0 / 165                                      # toy: each walker's share, set so the threshold is ~165 people


class L7_LongRun(ReadingScene):
    def construct(self):
        self.chapter_card("The long run", "Does it settle, or does it grow?", hold=1.0)
        self.caption("Engineers ask a third kind of limit question: if we wait long enough, where does this end up?")
        t = np.linspace(0, 20, 600)
        specs = [(np.exp(-0.25 * t) * np.cos(2 * t), "x(t)\\to 0", "dies away", GOOD_COLOR, (-1.2, 1.2)),
                 (1 - np.exp(-0.4 * t), "x(t)\\to K", "settles", PROBE_COLOR, (-0.2, 1.2)),
                 (0.1 * np.exp(0.12 * t) * np.cos(2 * t), "|x(t)|\\to\\infty", "grows", BAD_COLOR, (-1.2, 1.2))]
        panels = VGroup()
        for i, (y, lt, lab, col, (lo, hi)) in enumerate(specs):
            ax = make_axes((0, 20), (0, hi - lo), 3.7, 2.2).move_to([-4.4 + 4.4 * i, 0.9, 0])
            P = shifted(ax, 0, -lo)
            g = VGroup(ax, path(P, t, y, col, 2.5), tex(lt, 30).set_color(col).next_to(ax, UP, buff=0.15),
                       txt(lab, 22, col).next_to(ax, DOWN, buff=0.15))
            panels.add(g)
        self.caption_during("A bridge after a gust, a struck guitar string: the vibration should die away. Its limit as time goes on is zero.",
                            FadeIn(panels[0]), run_time=1.0)
        self.caption_during("A reaction heading for equilibrium, or a population settling at what its habitat can feed, approaches a steady value.",
                            FadeIn(panels[1]), run_time=1.0)
        self.caption_during("But if the limit is infinite, the motion keeps growing until something gives.",
                            FadeIn(panels[2]), run_time=1.0)
        self.finish_reading()
        self.wait(0.6)
        self.play(FadeOut(panels), run_time=0.6)

        ax = make_axes((0, 20), (0, 3.0), 8.0, 3.0).move_to([-2.2, 0.9, 0])
        P = shifted(ax, 0, 1.5)
        N, c0 = ValueTracker(0.0), ValueTracker(C0)
        tt = np.linspace(0, 20, 1600)
        rate = lambda: (c0.get_value() + N.get_value() * SIG) / (2 * M_BRIDGE)   # noqa: E731

        def sway():
            r = rate()
            col = GOOD_COLOR if r > 0 else BAD_COLOR
            return path(P, tt, np.clip(0.3 * np.exp(-r * tt) * np.cos(OMEGA * tt), -1.5, 1.5), col, 2.0)
        sw = always_redraw(sway)
        tl = txt("time (s)", 18, MUTED).next_to(ax, DOWN, buff=0.12)
        sl = txt("sideways sway", 18, MUTED).rotate(PI / 2).next_to(ax, LEFT, buff=0.12)
        eq = VGroup(tex("c_T=c_0+N\\bar{\\sigma}", 40), tex("\\bar{\\sigma}<0", 32).set_color(BAD_COLOR)).arrange(DOWN, buff=0.25)
        eq.move_to([4.6, 2.0, 0])
        nl_, nn = txt("walkers N =", 24, INK), DecimalNumber(0, num_decimal_places=0, font_size=30)
        dl_, dn = txt("total damping =", 22, INK), DecimalNumber(C0, num_decimal_places=0, font_size=28)
        du = txt("N·s/m", 20, MUTED)
        good_v, bad_v = txt("sway dies away", 26, GOOD_COLOR), txt("sway grows", 26, BAD_COLOR)
        r1, r2 = VGroup(nl_, nn).arrange(RIGHT, buff=0.15), VGroup(dl_, dn, du).arrange(RIGHT, buff=0.15)
        rd = VGroup(r1, r2, good_v).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([4.5, 0.1, 0])
        bad_v.move_to(good_v, aligned_edge=LEFT)
        nn.add_updater(lambda m: m.set_value(N.get_value()).next_to(nl_, RIGHT, buff=0.15))
        dn.add_updater(lambda m: m.set_value(c0.get_value() + N.get_value() * SIG).next_to(dl_, RIGHT, buff=0.15)
                       .set_color(GOOD_COLOR if rate() > 0 else BAD_COLOR))
        du.add_updater(lambda m: m.next_to(dn, RIGHT, buff=0.12))
        good_v.add_updater(lambda m: m.set_opacity(1 if rate() > 0 else 0))
        bad_v.add_updater(lambda m: m.set_opacity(0 if rate() > 0 else 1))
        rd.add(bad_v)
        self.caption_during("London's Millennium Bridge opened in 2000. With a big crowd on it, it swayed from side to side.",
                            FadeIn(ax), FadeIn(sw), FadeIn(tl), FadeIn(sl), run_time=1.0)
        self.caption_during("Each walker, adjusting their balance, adds a little negative damping. Total damping is the bridge's own plus N walkers' share.",
                            FadeIn(eq), FadeIn(rd), run_time=1.0)
        card = source_card("Belykh et al. 2017; 2021", "past about 165 walkers, total damping turns negative",
                           width_size=22).move_to([0, -2.3, 0])
        self.caption_during("Past a critical crowd, about 165 people, the total turns negative. The sway's long-run limit is no longer zero.",
                            N.animate.set_value(250), FadeIn(card), run_time=4.0)
        self.caption_during("The fix was extra dampers, raising the bridge's own damping until the total stayed positive even with a crowd.",
                            c0.animate.set_value(80_000), run_time=3.0)
        self.end_scene(ax, sw, tl, sl, eq, rd, card)


# ===========================================================================
class L8_Recap(ReadingScene):
    def construct(self):
        self.chapter_card("Limits in symbols", "", hold=1.0)
        rows = [("\\lim_{n\\to\\infty}\\left(1-\\frac{1}{2^n}\\right)=1", "where a process is heading"),
                ("\\lim_{x\\to 0}\\frac{\\sin x}{x}=1", "0/0 made meaningful"),
                ("\\lim_{h\\to 0}\\frac{s(t+h)-s(t)}{h}", "speed at an instant (Lesson 10)"),
                ("x_{n+1}=\\frac{1}{2}\\left(x_n+\\frac{2}{x_n}\\right)", "computers stop at 16 digits"),
                ("\\frac{n\\log_2 n}{n^2}\\to 0", "growth at infinity: Big-O"),
                ("c_0+N\\bar{\\sigma}<0", "a long-run limit that isn't zero")]
        g = VGroup()
        for i, (m, w) in enumerate(rows):
            a = tex(m, 32)
            b = txt(w, 24, MUTED)
            a.move_to([-2.6, 2.75 - 0.92 * i, 0]); b.move_to([3.2, a.get_center()[1], 0]).align_to([0.9, 0, 0], LEFT)
            g.add(VGroup(a, b))
        self.caption_during("One idea, six places.", LaggedStartMap(FadeIn, g, lag_ratio=0.3), run_time=3.0)
        self.caption("Next, the derivative: the limit from step three, turned into a tool for anything that changes.")
        self.end_scene(g)
