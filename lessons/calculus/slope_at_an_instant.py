"""
Lesson 10 · The Slope at an Instant: derivatives, from a tangent line to training neural networks.

  D1  slide along a curve: the slope at each point traces a new curve, the derivative
  D2  the definition, the power rule from first principles, and the chain rule as rates that multiply
  D3  motion: height, velocity, acceleration; what a phone's IMU measures
  D4  marginal revenue and marginal cost: profit peaks where MR = MC
  D5  edges in images: brightness jumps become derivative spikes (coins from Pompeii)
  D6  gradients and gradient descent on a two-weight error landscape
  D7  backpropagation: the chain rule run backwards; a small network learns a curve
  D8  recap in symbols

Captions only (common/captions.py).
Render:  python render.py lessons/calculus/slope_at_an_instant.py --headless
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403
from scipy.optimize import brentq

from common.captions import *  # noqa: E402,F403
from common.style import *  # noqa: E402,F403


def shifted(ax, dx=0.0, dy=0.0):
    """ManimGL axes misplace ranges that don't start at 0, so every axis here starts at 0 and data is shifted."""
    return lambda x, y: ax.c2p(x + dx, y + dy)


def path(P, xs, ys, color=SIGNAL_COLOR, width=3.0):
    m = VMobject()
    m.set_points_as_corners([P(x, y) for x, y in zip(xs, ys)])
    return m.set_stroke(color, width).set_joint_type("no_joint")


def reveal(full, tracker, lo, hi):
    """Show the part of a pre-built curve up to tracker's value (lo..hi), without rebuilding it each frame."""
    shown = full.copy()
    shown.add_updater(lambda m: m.pointwise_become_partial(full, 0, max(1e-4, (tracker.get_value() - lo) / (hi - lo))))
    return shown


# ===========================================================================
F = lambda x: 0.9 * np.sin(1.1 * x) + 0.35 * np.sin(2.3 * x + 0.4)            # noqa: E731
DF = lambda x: 0.99 * np.cos(1.1 * x) + 0.805 * np.cos(2.3 * x + 0.4)         # noqa: E731


class D1_Slopes(ReadingScene):
    def construct(self):
        self.chapter_card("The Slope at an Instant", "Derivatives: instantaneous change and sensitivity",
                          kicker="Math in Motion · Lesson 10", hold=1.5)
        top = make_axes((0, 12), (0, 3.0), 11.0, 2.5).move_to([0, 1.75, 0])
        bot = make_axes((0, 12), (0, 4.0), 11.0, 2.3).move_to([0, -1.25, 0])
        Pt, Pb = shifted(top, 6, 1.5), shifted(bot, 6, 2.0)
        xs = np.linspace(-6, 6, 500)
        fcurve = path(Pt, xs, F(xs), SIGNAL_COLOR, 3)
        z0 = Line(Pb(-6, 0), Pb(6, 0)).set_stroke(GRID, 1.5)
        dfull = path(Pb, xs, DF(xs), PROBE_COLOR, 3)
        lt = txt("the curve f(x)", 20, SIGNAL_COLOR).next_to(top, UP, buff=0.05).align_to(top, LEFT)
        lb = txt("its slope at each point, f′(x)", 20, PROBE_COLOR).next_to(bot, UP, buff=0.05).align_to(bot, LEFT)
        self.caption_during("Lesson 9 turned average speed into speed at an instant. That limit has a name: the derivative.",
                            ShowCreation(fcurve), FadeIn(lt), run_time=1.4)
        x0 = ValueTracker(-6.0)

        def tangent():
            x = x0.get_value()
            m = DF(x)
            return Line(Pt(x - 1.0, F(x) - m), Pt(x + 1.0, F(x) + m)).set_stroke(INK, 2.5)
        tan = always_redraw(tangent)
        dot = Dot(radius=0.07, color=INK).add_updater(lambda d: d.move_to(Pt(x0.get_value(), F(x0.get_value()))))
        dot2 = Dot(radius=0.07, color=PROBE_COLOR).add_updater(lambda d: d.move_to(Pb(x0.get_value(), DF(x0.get_value()))))
        dshown = reveal(dfull, x0, -6, 6)
        self.add(dshown)
        self.caption_during("Slide along a curve and ask: how steep is it right here? Point by point, the answers draw a new curve.",
                            FadeIn(tan), FadeIn(dot), FadeIn(dot2), FadeIn(z0), FadeIn(lb), run_time=1.0)
        self.play(x0.animate.set_value(6), run_time=7.0, rate_func=linear)
        dshown.clear_updaters()                     # keep the whole derivative curve on screen from here on
        self.caption("Where the curve climbs, the slope is positive. Where it falls, negative.")
        xp = brentq(DF, 0.5, 1.6)        # a peak: f'(xp) = 0
        self.caption_during("At the top of a hill or the bottom of a valley, the slope is exactly zero.",
                            x0.animate.set_value(xp), run_time=1.5)
        ring = Circle(radius=0.16).set_stroke(GOOD_COLOR, 3).move_to(Pb(xp, 0))
        self.play(ShowCreation(ring), run_time=0.5)
        self.caption("That fact is how we find the best of anything: the most profit, the least error.")
        self.caption("Motion sensors, prices, photo filters and AI models all lean on this one operation. Here's how.")
        dshown.clear_updaters(); dot.clear_updaters(); dot2.clear_updaters()
        self.end_scene(top, bot, fcurve, z0, dshown, lt, lb, tan, dot, dot2, ring)


# ===========================================================================
class D2_Rules(ReadingScene):
    def construct(self):
        self.chapter_card("Two rules from one limit", "The power rule and the chain rule", hold=1.0)
        d = tex("f'(x)=\\lim_{h\\to 0}\\frac{f(x+h)-f(x)}{h}", 46).move_to([0, 2.7, 0])
        self.caption_during("The derivative is that limit, written f′(x): the slope at x.", Write(d), run_time=1.2)
        s1 = tex("(x+h)^3=x^3+3x^2h+3xh^2+h^3", 38)
        s2 = tex("\\frac{(x+h)^3-x^3}{h}=3x^2+3xh+h^2", 38)
        s3 = tex("\\xrightarrow{\\ h\\to 0\\ }\\ 3x^2", 38).set_color(SIGNAL_COLOR)
        grp = VGroup(s1, VGroup(s2, s3).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.35).move_to([0, 0.95, 0])
        self.caption_during("Take f(x) = x³. Expand it, subtract, divide by h: every term but one still carries an h.",
                            FadeIn(s1), run_time=0.8)
        self.play(FadeIn(s2), run_time=0.8)
        pr = tex("\\frac{d}{dx}x^n=n\\,x^{n-1}", 40).move_to([0, -0.6, 0])
        self.caption_during("Let h shrink to zero and only 3x² is left. The same steps give the rule for any power.",
                            FadeIn(s3), FadeIn(pr), run_time=1.0)
        self.finish_reading()
        self.wait(0.5)
        self.play(FadeOut(grp), FadeOut(pr), run_time=0.6)

        self.caption("One more rule does most of the work in AI: the chain rule. When one quantity drives another, their rates multiply.")
        lines = VGroup()
        cols = [INK, TEAL_C, SIGNAL_COLOR]
        names = ["x", "u = 2x", "y = 3u"]
        for i in range(3):
            nl = Line([-5.0, 1.15 - 1.05 * i, 0], [5.0, 1.15 - 1.05 * i, 0]).set_stroke(GRID, 2)
            lab = txt(names[i], 24, cols[i]).next_to(nl, LEFT, buff=0.25)
            lines.add(VGroup(nl, lab))
        self.play(FadeIn(lines), run_time=0.6)
        nud = VGroup()
        for i, L in enumerate((0.45, 0.9, 2.7)):
            y = 1.15 - 1.05 * i
            a = Arrow([-1.5, y, 0], [-1.5 + L, y, 0], buff=0, stroke_width=5).set_color(cols[i])
            t = txt(["nudge by 0.1", "moves 0.2", "moves 0.6"][i], 20, cols[i]).next_to(a, UP, buff=0.06)
            nud.add(VGroup(a, t))
        self.caption_during("Nudge x a little. u moves twice as far, and y moves three times as far as u: six times as far as x.",
                            LaggedStartMap(GrowArrow, VGroup(*[n[0] for n in nud]), lag_ratio=0.5),
                            LaggedStartMap(FadeIn, VGroup(*[n[1] for n in nud]), lag_ratio=0.5), run_time=2.0)
        ch = tex("\\frac{dy}{dx}=\\frac{dy}{du}\\cdot\\frac{du}{dx}=3\\cdot 2=6", 42).move_to([0, -2.25, 0])
        self.caption_during("That's the chain rule. It lets a computer find how a change deep inside a long chain affects the end.",
                            Write(ch), run_time=1.0)
        self.end_scene(d, lines, nud, ch)


# ===========================================================================
def smoothstep(z):
    z = np.clip(z, 0, 1)
    return z * z * (3 - 2 * z)


T_END = 16.0
TT = np.linspace(0, T_END, 1601)
VV = 2 * (smoothstep(TT / 3) - smoothstep((TT - 13) / 3))
AA = np.gradient(VV, TT)
SS = np.concatenate([[0], np.cumsum(0.5 * (VV[1:] + VV[:-1]) * np.diff(TT))])


class D3_Motion(ReadingScene):
    def construct(self):
        self.chapter_card("Motion", "Position, velocity, acceleration", hold=1.0)
        axs = [make_axes((0, 16), (0, h), 7.6, 1.6).move_to([-2.0, 2.15 - 2.05 * i, 0]) for i, h in enumerate((28, 2.6, 2.4))]
        P = [shifted(axs[0], 0, 0), shifted(axs[1], 0, 0.2), shifted(axs[2], 0, 1.2)]
        curves = [path(P[0], TT, SS, SIGNAL_COLOR, 3), path(P[1], TT, VV, PROBE_COLOR, 3), path(P[2], TT, AA, GOOD_COLOR, 3)]
        labs = [tex("s(t)\\ \\text{height (m)}", 30).set_color(SIGNAL_COLOR), tex("v=\\frac{ds}{dt}\\ \\text{(m/s)}", 30).set_color(PROBE_COLOR),
                tex("a=\\frac{dv}{dt}\\ \\text{(m/s}^2)", 30).set_color(GOOD_COLOR)]
        for lab, ax in zip(labs, axs):
            lab.next_to(ax, RIGHT, buff=0.35)
        zl = [Line(P[1](0, 0), P[1](16, 0)).set_stroke(GRID, 1), Line(P[2](0, 0), P[2](16, 0)).set_stroke(GRID, 1)]
        self.caption_during("In physics the derivative is everywhere. Here's a lift climbing 26 metres in 16 seconds.",
                            FadeIn(axs[0]), ShowCreation(curves[0]), FadeIn(labs[0]), run_time=1.4)
        t = ValueTracker(0.0)
        idx = lambda: int(np.clip(round(t.get_value() / T_END * (len(TT) - 1)), 0, len(TT) - 1))   # noqa: E731

        def tline(Pk, Y, slope, scale, col):
            def mk():
                i = idx(); x = TT[i]; y = Y[i]; m = slope[i]
                w = 1.4
                return Line(Pk(x - w, y - m * w), Pk(x + w, y + m * w)).set_stroke(col, 2)
            return always_redraw(mk)
        t1 = tline(P[0], SS, VV, 1, INK)
        self.caption_during("The slope of the height curve is the lift's velocity: v = ds/dt.",
                            FadeIn(axs[1]), FadeIn(zl[0]), FadeIn(labs[1]), FadeIn(t1), run_time=0.8)
        vshown = reveal(curves[1], t, 0, T_END)
        self.add(vshown)
        self.play(t.animate.set_value(T_END), run_time=4.0, rate_func=linear)
        t.set_value(0)
        t2 = tline(P[1], VV, AA, 1, INK)
        self.caption_during("The slope of the velocity curve is the acceleration, a = dv/dt: what you feel as the lift starts and stops.",
                            FadeIn(axs[2]), FadeIn(zl[1]), FadeIn(labs[2]), FadeOut(t1), FadeIn(t2), run_time=0.8)
        ashown = reveal(curves[2], t, 0, T_END)
        self.add(ashown)
        self.play(t.animate.set_value(T_END), run_time=4.0, rate_func=linear)
        card = source_card("Woodman 2007", "accelerometers measure linear acceleration;",
                           "rate-gyroscopes measure angular velocity", width_size=20).move_to([4.75, -0.95, 0])
        self.caption_during("Phones, drones and rockets carry an IMU: accelerometers that measure acceleration, and gyroscopes that measure turning speed.",
                            FadeOut(t2), FadeIn(card), run_time=0.8)
        self.caption("Both are derivatives. To work out where the device has got to, you have to undo them twice: that's integration, in Lesson 11.")
        vshown.clear_updaters(); ashown.clear_updaters()
        self.end_scene(*axs, *curves[:1], vshown, ashown, *labs, *zl, card)


# ===========================================================================
R = lambda q: 50 * q - 0.02 * q ** 2               # noqa: E731   revenue: price 50 - 0.02 q
Cq = lambda q: 2000 + 5 * q + 0.01 * q ** 2        # noqa: E731   cost
MR = lambda q: 50 - 0.04 * q                       # noqa: E731
MC = lambda q: 5 + 0.02 * q                        # noqa: E731


class D4_Marginal(ReadingScene):
    def construct(self):
        self.chapter_card("Marginal thinking", "Where does profit peak?", hold=1.0)
        ax = make_axes((0, 1500), (0, 34), 7.4, 4.6).move_to([-2.4, 0.55, 0])
        P = lambda q, y: ax.c2p(q, y / 1000)          # noqa: E731   money in thousands
        qs = np.linspace(0, 1500, 300)
        rc = path(P, qs, R(qs), GOOD_COLOR, 3)
        cc = path(P, qs, Cq(qs), BAD_COLOR, 3)
        lr = txt("revenue", 22, GOOD_COLOR).next_to(P(1250, R(1250)), UP, buff=0.12)
        lc = txt("cost", 22, BAD_COLOR).next_to(P(1450, Cq(1450)), LEFT, buff=0.15)
        xl = txt("units made and sold, q", 20, MUTED).next_to(ax, DOWN, buff=0.15)
        yl = txt("money, thousands", 20, MUTED).rotate(PI / 2).next_to(ax, LEFT, buff=0.15)
        self.caption("A business asks: how many should we make? Selling more means cutting the price, and making more strains the factory.")
        self.caption_during("So revenue rises but flattens, while cost climbs faster and faster.",
                            ShowCreation(rc), ShowCreation(cc), FadeIn(lr), FadeIn(lc), FadeIn(xl), FadeIn(yl), run_time=1.6)
        q = ValueTracker(250.0)
        gap = always_redraw(lambda: Line(P(q.get_value(), Cq(q.get_value())), P(q.get_value(), R(q.get_value())))
                            .set_stroke(SIGNAL_COLOR, 4))

        def tan(fn, d, col):
            def mk():
                x = q.get_value(); w = 180
                return Line(P(x - w, fn(x) - d(x) * w), P(x + w, fn(x) + d(x) * w)).set_stroke(col, 2)
            return always_redraw(mk)
        tr, tc = tan(R, MR, WHITE), tan(Cq, MC, WHITE)
        rd = VGroup(VGroup(txt("marginal revenue", 22, GOOD_COLOR), DecimalNumber(MR(250), num_decimal_places=2, font_size=30).set_color(GOOD_COLOR)),
                    VGroup(txt("marginal cost", 22, BAD_COLOR), DecimalNumber(MC(250), num_decimal_places=2, font_size=30).set_color(BAD_COLOR)),
                    VGroup(txt("profit (thousands)", 22, SIGNAL_COLOR), DecimalNumber((R(250) - Cq(250)) / 1000, num_decimal_places=2, font_size=30).set_color(SIGNAL_COLOR)))
        for r in rd:
            r.arrange(RIGHT, buff=0.25)
        rd.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([4.55, 1.9, 0])
        rd[0][1].add_updater(lambda m: m.set_value(MR(q.get_value())))
        rd[1][1].add_updater(lambda m: m.set_value(MC(q.get_value())))
        rd[2][1].add_updater(lambda m: m.set_value((R(q.get_value()) - Cq(q.get_value())) / 1000))
        self.caption_during("Profit is the gap between them. The slopes say what one more unit brings in, and what it costs: marginal revenue and marginal cost.",
                            FadeIn(gap), FadeIn(tr), FadeIn(tc), FadeIn(rd), run_time=1.0)
        eqs = VGroup(tex("MR=\\frac{dR}{dq}=50-0.04q", 30), tex("MC=\\frac{dC}{dq}=5+0.02q", 30)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        eqs.move_to([4.55, -0.15, 0])
        self.caption_during("While one more unit brings in more than it costs, make more. The gap keeps growing.",
                            q.animate.set_value(600), FadeIn(eqs), run_time=2.0)
        self.caption_during("Past the point where they're equal, each extra unit loses money and the gap shrinks.",
                            q.animate.set_value(1150), run_time=2.0)
        self.play(q.animate.set_value(750), run_time=1.5)
        best = tex("MR=MC\\ \\Rightarrow\\ 50-0.04q=5+0.02q\\ \\Rightarrow\\ q=750", 30).set_color(SIGNAL_COLOR).move_to([0, -2.6, 0])
        self.caption_during("So profit peaks where MR = MC: here at 750 units, sold at 35 each, for a profit of 14,875.",
                            Write(best), run_time=1.0)
        self.caption("At that point the two tangents are parallel, and the profit curve's own slope is zero: the peak from the start of the lesson.")
        for r in rd:
            r[1].clear_updaters()
        self.end_scene(ax, rc, cc, lr, lc, xl, yl, gap, tr, tc, rd, eqs, best)


# ===========================================================================
def coin_images():
    import skimage.data
    from PIL import Image
    from scipy import ndimage as ndi
    im = skimage.data.coins().astype(float)
    sm = ndi.gaussian_filter(im, 1.0)
    gx, gy = ndi.sobel(sm, axis=1), ndi.sobel(sm, axis=0)
    mag = np.hypot(gx, gy)
    mag = np.clip(mag / np.percentile(mag, 99.3), 0, 1) ** 0.8
    d = Path(tempfile.gettempdir()) / "mim_coins"
    d.mkdir(exist_ok=True)
    Image.fromarray(im.astype(np.uint8)).save(d / "coins.png")
    Image.fromarray((mag * 255).astype(np.uint8)).save(d / "coins_edges.png")
    return im, sm, str(d / "coins.png"), str(d / "coins_edges.png")


ROW = 125


class D5_Edges(ReadingScene):
    def construct(self):
        self.chapter_card("Finding edges", "A derivative across pixels", hold=1.0)
        im, sm, p_img, p_edge = coin_images()
        H, W = im.shape
        pic = ImageMobject(p_img).set_height(3.2).move_to([-3.6, 1.55, 0])
        credit = txt("Greek coins from Pompeii, Brooklyn Museum (no known copyright restrictions)", 15, MUTED).next_to(pic, DOWN, buff=0.08)
        self.caption_during("A photo is a grid of brightness values. An edge is where brightness changes fast: a large derivative.",
                            FadeIn(pic), FadeIn(credit), run_time=1.0)
        y_row = pic.get_top()[1] - (ROW + 0.5) / H * pic.get_height()
        rl = Line([pic.get_left()[0], y_row, 0], [pic.get_right()[0], y_row, 0]).set_stroke(SIGNAL_COLOR, 2)
        ax1 = make_axes((0, W), (0, 255), 6.4, 1.45).move_to([3.4, 2.15, 0])
        ax2 = make_axes((0, W), (0, 2.0), 6.4, 1.45).move_to([3.4, 0.25, 0])
        xs = np.arange(W)
        prof = path(lambda x, y: ax1.c2p(x, y), xs, sm[ROW], SIGNAL_COLOR, 2)
        der = 0.5 * (np.roll(sm[ROW], -1) - np.roll(sm[ROW], 1))
        der[0] = der[-1] = 0
        mx = np.abs(der).max()
        P2 = lambda x, y: ax2.c2p(x, y * 0.95 / mx + 1.0)   # noqa: E731
        dcur = path(P2, xs, der, PROBE_COLOR, 2)
        z2 = Line(P2(0, 0), P2(W, 0)).set_stroke(GRID, 1)
        l1 = txt("brightness along the line", 18, SIGNAL_COLOR).next_to(ax1, UP, buff=0.04).align_to(ax1, LEFT)
        l2 = txt("its derivative: right neighbour minus left, over 2", 18, PROBE_COLOR).next_to(ax2, UP, buff=0.04).align_to(ax2, LEFT)
        self.caption_during("Follow one row of pixels across the coins. The brightness jumps at every rim.",
                            ShowCreation(rl), FadeIn(ax1), ShowCreation(prof), FadeIn(l1), run_time=1.4)
        k = tex("\\frac{I(x+1)-I(x-1)}{2}", 32).next_to(ax2, DOWN, buff=0.2)
        self.caption_during("Take each pixel's right neighbour minus its left one: a derivative with h of one pixel. Every jump becomes a spike.",
                            FadeIn(ax2), FadeIn(z2), ShowCreation(dcur), FadeIn(l2), FadeIn(k), run_time=1.4)
        edges = ImageMobject(p_edge).set_height(2.3).move_to([3.4, -2.0, 0])
        self.finish_reading()
        self.play(FadeOut(k), run_time=0.3)
        gm = tex("|\\nabla I|=\\sqrt{I_x^2+I_y^2}", 32).move_to([-3.6, -1.15, 0])
        self.caption_during("Do it across and down, combine the two, and the outline of every coin lights up.",
                            FadeIn(edges), FadeIn(gm), run_time=1.2)
        self.caption("Phone cameras, lane-keeping systems in cars and software that outlines organs in medical scans all start from this step.")
        self.end_scene(pic, credit, rl, ax1, ax2, prof, dcur, z2, l1, l2, edges, gm)


# ===========================================================================
A1, A2, W_STAR = 1.0, 6.0, np.array([1.2, 0.6])      # error landscape L = A1 (w1-1.2)^2 + A2 (w2-0.6)^2


def loss(w):
    return A1 * (w[0] - W_STAR[0]) ** 2 + A2 * (w[1] - W_STAR[1]) ** 2


def grad(w):
    return np.array([2 * A1 * (w[0] - W_STAR[0]), 2 * A2 * (w[1] - W_STAR[1])])


def descend(w0, eta, n):
    out = [np.array(w0, float)]
    for _ in range(n):
        out.append(out[-1] - eta * grad(out[-1]))
    return np.array(out)


class D6_Descent(ReadingScene):
    def construct(self):
        self.chapter_card("Going downhill", "Gradients and gradient descent", hold=1.0)
        ax = make_axes((0, 4), (0, 2.6), 7.0, 4.55).move_to([-2.6, 0.45, 0])
        P = shifted(ax, 1.0, 0.7)                     # w1 in [-1, 3], w2 in [-0.7, 1.9]
        rings = VGroup()
        th = np.linspace(0, TAU, 160)
        for i, lv in enumerate((0.05, 0.2, 0.5, 1.0, 1.8, 2.8, 4.0)):
            xs = W_STAR[0] + np.sqrt(lv / A1) * np.cos(th)
            ys = W_STAR[1] + np.sqrt(lv / A2) * np.sin(th)
            rings.add(path(P, xs, ys, interpolate_color(BLUE_E, BLUE_B, i / 6), 1.6))
        l1 = txt("weight 1", 20, MUTED).next_to(ax, DOWN, buff=0.12)
        l2 = txt("weight 2", 20, MUTED).rotate(PI / 2).next_to(ax, LEFT, buff=0.12)
        self.caption("AI models learn by the same logic, in many dimensions at once.")
        self.caption_during("A model's error depends on its weights. With two weights the error is a landscape. Real models have billions.",
                            FadeIn(ax), LaggedStartMap(ShowCreation, rings, lag_ratio=0.15), FadeIn(l1), FadeIn(l2), run_time=1.6)
        g = tex("\\nabla L=\\left(\\frac{\\partial L}{\\partial w_1},\\ \\frac{\\partial L}{\\partial w_2}\\right)", 34).move_to([4.2, 2.3, 0])
        w0 = np.array([-0.6, 1.6])
        gv = grad(w0)
        arr = Arrow(P(*w0), P(*(w0 + 0.18 * gv / np.linalg.norm(gv) * 3)), buff=0, stroke_width=5).set_color(BAD_COLOR)
        st = Dot(P(*w0), radius=0.08, color=INK)
        self.caption_during("Partial derivatives give the slope in each direction. Together they make the gradient, which points straight uphill.",
                            FadeIn(g), FadeIn(st), GrowArrow(arr), run_time=1.0)
        upd = tex("w\\ \\leftarrow\\ w-\\eta\\,\\nabla L", 40).set_color(SIGNAL_COLOR).move_to([4.2, 1.0, 0])
        good = descend(w0, 0.06, 40)
        gp = path(P, good[:, 0], good[:, 1], GOOD_COLOR, 2.5)
        gd = VGroup(*[Dot(P(*w), radius=0.04, color=GOOD_COLOR) for w in good[::2]])
        self.caption_during("So step the other way, downhill, a little at a time, and repeat. This is gradient descent.",
                            FadeIn(upd), FadeOut(arr), ShowCreation(gp), LaggedStartMap(FadeIn, gd, lag_ratio=0.1), run_time=2.5)
        eta_g = VGroup(tex("\\eta=0.06", 30).set_color(GOOD_COLOR), txt("reaches the bottom", 22, GOOD_COLOR)).arrange(RIGHT, buff=0.2)
        eta_g.move_to([4.2, -0.2, 0])
        self.play(FadeIn(eta_g), run_time=0.5)
        bad = descend(w0, 0.172, 12)
        inside = (bad[:, 0] > -1) & (bad[:, 0] < 3) & (bad[:, 1] > -0.7) & (bad[:, 1] < 1.9)
        bad = bad[: len(inside) if inside.all() else int(np.argmin(inside))]      # stop where the path leaves the plot
        bp = path(P, bad[:, 0], bad[:, 1], BAD_COLOR, 2.0)
        eta_b = VGroup(tex("\\eta=0.172", 30).set_color(BAD_COLOR), txt("overshoots and bounces out", 22, BAD_COLOR)).arrange(RIGHT, buff=0.2)
        eta_b.move_to([4.2, -0.9, 0])
        self.caption_during("Take steps that are too big and you overshoot the valley, bouncing higher each time. Choosing the step size is part of the craft.",
                            ShowCreation(bp), FadeIn(eta_b), run_time=2.0)
        self.end_scene(ax, rings, l1, l2, g, st, upd, gp, gd, eta_g, bp, eta_b)


# ===========================================================================
def train_net(seed=3, hidden=16, steps=3000, lr=0.05, snaps=(0, 15, 40, 100, 300, 3000)):
    """A 1-16-1 tanh network fitted by plain gradient descent, with the backward pass written out."""
    rng = np.random.default_rng(seed)
    x = np.sort(rng.uniform(-2.5, 2.5, 40))
    y = np.sin(1.6 * x) + 0.3 * x + rng.normal(0, 0.12, x.size)
    W1, b1 = rng.normal(0, 1.0, hidden), rng.normal(0, 0.5, hidden)
    W2, b2 = rng.normal(0, 0.3, hidden), 0.0
    xx = np.linspace(-2.7, 2.7, 200)
    out, losses = {}, []
    for t in range(steps + 1):
        if t in snaps:
            out[t] = np.tanh(np.outer(xx, W1) + b1) @ W2 + b2
        h = np.tanh(np.outer(x, W1) + b1)            # forward
        pred = h @ W2 + b2
        err = pred - y
        losses.append(np.mean(err ** 2))
        g_pred = 2 * err / x.size                    # backward: the chain rule, layer by layer
        gW2, gb2 = h.T @ g_pred, g_pred.sum()
        g_h = np.outer(g_pred, W2) * (1 - h ** 2)
        gW1, gb1 = (g_h * x[:, None]).sum(0), g_h.sum(0)
        W1, b1, W2, b2 = W1 - lr * gW1, b1 - lr * gb1, W2 - lr * gW2, b2 - lr * gb2   # one step downhill
    return x, y, xx, out, np.array(losses)


class D7_Backprop(ReadingScene):
    def construct(self):
        self.chapter_card("Backpropagation", "The chain rule, run backwards", hold=1.0)
        self.caption("How do you get billions of partial derivatives? With the chain rule, run backwards.")
        cols_x = [-5.2, -2.6, 0.0, 2.6]
        layers = [1, 5, 5, 1]
        nodes = VGroup()
        for cx, n in zip(cols_x, layers):
            col = VGroup(*[Circle(radius=0.2).set_stroke(MUTED, 2).set_fill(BG_COLOR, 1) for _ in range(n)]).arrange(DOWN, buff=0.28)
            col.move_to([cx, 0.9, 0])
            nodes.add(col)
        edges = VGroup()
        for a, b in zip(nodes[:-1], nodes[1:]):
            for u in a:
                for w in b:
                    edges.add(Line(u.get_center(), w.get_center(), buff=0.2).set_stroke(GRID, 1.2))
        lab = VGroup(txt("input", 20, MUTED).next_to(nodes[0], DOWN, buff=0.3), txt("prediction", 20, MUTED).next_to(nodes[3], DOWN, buff=0.3))
        lossb = VGroup(txt("error", 24, BAD_COLOR), tex("L", 34).set_color(BAD_COLOR)).arrange(DOWN, buff=0.1).move_to([4.9, 0.9, 0])
        self.add(edges, nodes)
        fw = VGroup(*[e.copy().set_stroke(PROBE_COLOR, 2.4) for e in edges])
        self.caption_during("Data flows forward through the layers to a prediction, and the prediction gives an error.",
                            FadeIn(lab), LaggedStartMap(ShowPassingFlash, fw, lag_ratio=0.01, time_width=0.6), FadeIn(lossb), run_time=2.0)
        bw = VGroup(*[e.copy().set_stroke(BAD_COLOR, 2.4) for e in reversed(edges)])
        ch = tex("\\frac{\\partial L}{\\partial w}=\\frac{\\partial L}{\\partial \\hat y}\\cdot\\frac{\\partial \\hat y}{\\partial h_2}\\cdot\\frac{\\partial h_2}{\\partial h_1}\\cdot\\frac{\\partial h_1}{\\partial w}", 34)
        ch.move_to([0, -1.6, 0])
        self.caption_during("Then the error flows back. Each layer multiplies in its own local derivative, so one backward pass gives the slope for every weight.",
                            LaggedStartMap(ShowPassingFlash, bw, lag_ratio=0.01, time_width=0.6), Write(ch), run_time=2.0)
        card = source_card("Rumelhart, Hinton & Williams 1986", "back-propagation: adjust every weight", "to shrink the error, over and over",
                           width_size=20).move_to([0, -2.75, 0])
        self.caption_during("Repeat: forward, backward, a small downhill step for every weight. That's back-propagation, published in 1986.",
                            FadeIn(card), run_time=0.8)
        self.finish_reading()
        self.wait(0.5)
        self.play(*[FadeOut(m) for m in (nodes, edges, lab, lossb, ch, card)], run_time=0.6)

        x, y, xx, snaps, losses = train_net()
        ax = make_axes((0, 5.4), (0, 4.4), 7.8, 4.3).move_to([-1.8, 0.4, 0])
        P = shifted(ax, 2.7, 2.2)
        pts = VGroup(*[Dot(P(a, b), radius=0.05, color=SIGNAL_COLOR) for a, b in zip(x, y)])
        keys = sorted(snaps)
        fit = path(P, xx, np.clip(snaps[keys[0]], -2.2, 2.2), PROBE_COLOR, 3)
        stl = VGroup(txt("training steps", 22, MUTED), Integer(0, font_size=34).set_color(INK)).arrange(RIGHT, buff=0.2).move_to([4.5, 1.4, 0])
        lsl = VGroup(txt("error", 22, MUTED), DecimalNumber(losses[0], num_decimal_places=3, font_size=34).set_color(BAD_COLOR)).arrange(RIGHT, buff=0.2)
        lsl.next_to(stl, DOWN, buff=0.3).align_to(stl, LEFT)
        self.caption_during("Here a small network, 16 hidden units, learns a curve from 40 noisy points. It starts as a random guess.",
                            FadeIn(ax), FadeIn(pts), ShowCreation(fit), FadeIn(stl), FadeIn(lsl), run_time=1.2)
        self.caption("Each frame is one more batch of forward-and-backward passes. Watch the step counter and the error.")
        for k in keys[1:]:
            new = path(P, xx, np.clip(snaps[k], -2.2, 2.2), PROBE_COLOR, 3)
            self.play(Transform(fit, new), ChangeDecimalToValue(stl[1], k), ChangeDecimalToValue(lsl[1], float(losses[k])), run_time=1.2)
            self.wait(0.3)
        self.caption("Large language and image models are trained the same way: gradients from back-propagation, then steps downhill, at enormous scale.")
        self.end_scene(ax, pts, fit, stl, lsl)


# ===========================================================================
class D8_Recap(ReadingScene):
    def construct(self):
        self.chapter_card("Derivatives in symbols", "", hold=1.0)
        rows = [("f'(x)=\\lim_{h\\to 0}\\frac{f(x+h)-f(x)}{h}", "the slope at an instant"),
                ("\\frac{dy}{dx}=\\frac{dy}{du}\\cdot\\frac{du}{dx}", "rates multiply: the chain rule"),
                ("a=\\frac{dv}{dt}=\\frac{d^2s}{dt^2}", "what an accelerometer measures"),
                ("MR=MC", "where profit peaks"),
                ("|\\nabla I|", "where images have edges"),
                ("w\\leftarrow w-\\eta\\,\\nabla L", "how neural networks learn")]
        g = VGroup()
        for i, (m, w) in enumerate(rows):
            a = tex(m, 32).move_to([-2.6, 2.75 - 0.92 * i, 0])
            b = txt(w, 24, MUTED).move_to([3.2, a.get_center()[1], 0]).align_to([0.9, 0, 0], LEFT)
            g.add(VGroup(a, b))
        self.caption_during("One limit, six jobs.", LaggedStartMap(FadeIn, g, lag_ratio=0.3), run_time=3.0)
        self.caption("Next, Lesson 11 runs the film backwards: adding up tiny pieces to get totals. That's the integral.")
        self.end_scene(g)
