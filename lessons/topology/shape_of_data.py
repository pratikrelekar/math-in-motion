"""
Lesson 5 · The Shape of Data: topological data analysis.

  T1  what shape is this data? topology counts pieces, loops and voids
  T2  Euler characteristic: V - E + F, the same for every way of cutting a surface up
  T3  from points to shapes: the Vietoris-Rips complex at scale epsilon
  T4  the algebra: boundary matrices over Z/2, b_k = dim ker d_k - rank d_{k+1}
  T5  persistent homology: sweep epsilon, record births and deaths, read the barcode
  T5b shape in a picture: threshold a brightness grid, pixels as squares, counting pieces and holes
  T5c Betti curves of an invented night-time image: peaks mark the brightness scales of its structure
  T5d counting versus averaging: equal mean brightness, different shape
  T6  applications: sensor coverage without GPS, loops in viral evolution, protein pockets
  T7  recap

Captions only (common/captions.py). Maths: common/topology.py.
Render:  python render.py lessons/topology/shape_of_data.py --headless
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common import topology as topo  # noqa: E402
from common.captions import *  # noqa: E402,F403
from common.style import *  # noqa: E402,F403

PT = INK
EDGE = BLUE_C
FILL = TEAL_C
B0C, B1C, B2C = BLUE_C, GOLD_C, MAROON_B


def cloud_mobs(pts, center, scale, radius=0.06, color=PT):
    return VGroup(*[dot(center + scale * np.array([x, y, 0]), color, radius) for x, y in pts])


class Complex(VGroup):
    """A Rips complex drawn from a fixed point cloud; rebuild(eps) redraws edges and triangles."""

    def __init__(self, pts, center, scale, show_balls=True, **kw):
        super().__init__(**kw)
        self.pts = np.asarray(pts)
        self.D = topo.pairwise(self.pts)
        self.P = np.array([center + scale * np.array([x, y, 0]) for x, y in self.pts])
        self.scale_ = scale
        self.show_balls = show_balls
        self.balls, self.tris, self.edges = VGroup(), VGroup(), VGroup()
        self.dots = VGroup(*[dot(p, PT, 0.055) for p in self.P])
        self.add(self.balls, self.tris, self.edges, self.dots)

    def rebuild(self, eps):
        n = len(self.P)
        D, P = self.D, self.P
        self.balls.set_submobjects([Circle(radius=max(eps / 2 * self.scale_, 1e-3)).move_to(p)
                                    .set_fill(EDGE, 0.07).set_stroke(EDGE, 0.6, 0.25) for p in P] if self.show_balls else [])
        E = [(i, j) for i in range(n) for j in range(i + 1, n) if D[i, j] <= eps]
        self.edges.set_submobjects([Line(P[i], P[j]).set_stroke(EDGE, 1.6, 0.85) for i, j in E])
        tris = []
        for i, j in E:
            for k in range(j + 1, n):
                if D[i, k] <= eps and D[j, k] <= eps:
                    tris.append(Polygon(P[i], P[j], P[k]).set_fill(FILL, 0.22).set_stroke(width=0))
        self.tris.set_submobjects(tris)
        return self


def counter(label, color, value_fn, size=34):
    return always_redraw(lambda: VGroup(tex(label, size, color=color),
                                        Integer(value_fn(), font_size=size).set_color(INK)).arrange(RIGHT, buff=0.2))


# ---------------------------------------------------------------------------
class T1_WhatShape(ReadingScene):
    def construct(self):
        self.chapter_card("The Shape of Data", "Counting pieces, loops and voids",
                          kicker="Math in Motion · Lesson 5", hold=1.5)
        pts = topo.noisy_circle(40, noise=0.08, seed=1)
        cloud = cloud_mobs(pts, LEFT * 3.2 + 0.3 * UP, 2.0, 0.07)
        nums = VGroup(*[txt(f"({x:+.2f}, {y:+.2f})", 20, MUTED) for x, y in pts[:12]], txt("…  28 more", 20, MUTED))
        nums.arrange(DOWN, buff=0.1, aligned_edge=LEFT).move_to(3.6 * RIGHT + 0.3 * UP)
        self.caption_during("Here are 40 measurements. What shape are they?",
                            LaggedStartMap(FadeIn, cloud, scale=0.5, lag_ratio=0.03), run_time=1.6)
        self.caption_during("You see a ring at a glance. A computer sees 80 numbers.",
                            LaggedStartMap(FadeIn, nums, lag_ratio=0.05), run_time=1.2)
        self.caption("Topology is the maths of shape that doesn't care about stretching or bending.")
        self.finish_reading()
        self.play(FadeOut(nums), cloud.animate.set_opacity(0.25), run_time=0.6)

        ring = Circle(radius=1.4).set_stroke(GOLD_C, 4).move_to(cloud)
        square = Square(side_length=2.4).set_stroke(GOLD_C, 4).move_to(3.2 * RIGHT + 0.3 * UP)
        blob = VMobject().set_points_smoothly([3.2 * RIGHT + 0.3 * UP + np.array([np.cos(t) * (1.2 + 0.35 * np.sin(3 * t)),
                                                                                  np.sin(t) * (1.1 + 0.3 * np.cos(2 * t)), 0])
                                               for t in np.linspace(0, TAU, 40)]).set_stroke(GOLD_C, 4)
        self.caption_during("Squash a ring into a square or a wobbly loop: to a topologist, nothing changed.",
                            ShowCreation(ring), run_time=1.0)
        self.play(TransformFromCopy(ring, square), run_time=1.2)
        self.play(Transform(square, blob), run_time=1.2)
        self.caption("What stays the same is what topology counts: one piece, with one loop.")
        self.finish_reading()
        self.play(FadeOut(VGroup(cloud, ring, square)), run_time=0.6)

        icons = VGroup()
        pieces = VGroup(*[dot(np.array([x, y, 0]), B0C, 0.11) for x, y in [(-0.4, 0.2), (0.35, 0.35), (0.0, -0.35)]])
        loop = Circle(radius=0.55).set_stroke(B1C, 5)
        shell = VGroup(Circle(radius=0.6).set_stroke(B2C, 5),
                       Ellipse(width=1.2, height=0.35).set_stroke(B2C, 2, 0.6),
                       txt("hollow", 18, B2C))
        for shape, name, sym in [(pieces, "pieces", r"b_0"), (loop, "loops", r"b_1"), (shell, "enclosed voids", r"b_2")]:
            icons.add(VGroup(shape, tex(sym, 40, color=INK), txt(name, 24, MUTED)).arrange(DOWN, buff=0.3))
        icons.arrange(RIGHT, buff=2.0).move_to(0.4 * UP)
        self.caption_during("Topology counts three things: separate pieces, loops, and enclosed hollows.",
                            LaggedStartMap(FadeIn, icons, shift=0.2 * UP, lag_ratio=0.3), run_time=1.6)
        self.caption("Their counts are called Betti numbers. This lesson computes them from raw data.")
        self.end_scene(icons)


# ---------------------------------------------------------------------------
class T2_Euler(ReadingScene):
    def construct(self):
        self.chapter_card("Counting a shape", "Euler's V − E + F", hold=1.0)

        def show_counts(V, E, F, where):
            g = VGroup(tex(rf"V = {V}", 36, color=B0C), tex(rf"E = {E}", 36, color=EDGE),
                       tex(rf"F = {F}", 36, color=FILL), tex(rf"V - E + F = {V - E + F}", 40, color=GOLD_C))
            return g.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(where)

        # tetrahedron, flattened: a triangle with a point in the middle (plus the outside face)
        c = 3.0 * LEFT + 0.3 * UP
        A, B, Cc, M = c + 1.9 * UP, c + 1.65 * DL * 1.2, c + 1.65 * DR * 1.2, c + 0.1 * DOWN
        tet = VGroup(*[Line(p, q).set_stroke(EDGE, 3) for p, q in [(A, B), (B, Cc), (Cc, A), (M, A), (M, B), (M, Cc)]],
                     *[dot(p, B0C, 0.09) for p in (A, B, Cc, M)])
        tfill = VGroup(*[Polygon(*tri).set_fill(FILL, 0.18).set_stroke(width=0) for tri in [(A, B, M), (B, Cc, M), (Cc, A, M)]])
        self.caption_during("A tetrahedron, flattened onto the page: the outside counts as one more face.",
                            FadeIn(tfill), ShowCreation(tet), run_time=1.4)
        counts = show_counts(4, 6, 4, 3.2 * RIGHT + 0.3 * UP)
        self.caption_during("4 corners, 6 edges, 4 faces. Corners minus edges plus faces: 2.",
                            LaggedStartMap(FadeIn, counts, lag_ratio=0.3), run_time=1.4)
        self.finish_reading()
        self.play(FadeOut(VGroup(tet, tfill, counts)), run_time=0.5)

        outer = Square(side_length=3.6).move_to(c)
        inner = Square(side_length=1.5).move_to(c)
        cube = VGroup(outer.set_stroke(EDGE, 3), inner.set_stroke(EDGE, 3),
                      *[Line(outer.get_corner(d), inner.get_corner(d)).set_stroke(EDGE, 3) for d in (UL, UR, DL, DR)],
                      *[dot(m.get_corner(d), B0C, 0.09) for m in (outer, inner) for d in (UL, UR, DL, DR)])
        counts = show_counts(8, 12, 6, 3.2 * RIGHT + 0.3 * UP)
        self.caption_during("A cube: 8 corners, 12 edges, 6 faces. Again 2.", ShowCreation(cube),
                            LaggedStartMap(FadeIn, counts, lag_ratio=0.3), run_time=1.6)
        self.caption("Every solid without holes gives 2, however you cut its surface into pieces.")
        self.finish_reading()
        self.play(FadeOut(VGroup(cube, counts)), run_time=0.5)

        # a torus: a 3x3 grid with opposite edges glued
        m, s = 3, 1.15
        o = c + np.array([-1.5 * s, -1.5 * s, 0])
        P = lambda i, j: o + np.array([j * s, i * s, 0])  # noqa: E731
        grid = VGroup()
        for i in range(m):
            for j in range(m):
                a, b, cc, d = P(i, j), P(i + 1, j), P(i, j + 1), P(i + 1, j + 1)
                grid.add(Polygon(a, cc, d).set_fill(FILL, 0.14).set_stroke(width=0), Polygon(a, b, d).set_fill(FILL, 0.2).set_stroke(width=0))
        lines = VGroup(*[Line(P(i, 0), P(i, m)).set_stroke(EDGE, 2.5) for i in range(m + 1)],
                       *[Line(P(0, j), P(m, j)).set_stroke(EDGE, 2.5) for j in range(m + 1)],
                       *[Line(P(i, j), P(i + 1, j + 1)).set_stroke(EDGE, 2.5) for i in range(m) for j in range(m)])
        glue = VGroup(*[Arrow(P(0, k) + 0.25 * DOWN, P(0, k + 1) + 0.25 * DOWN, buff=0.05, thickness=2).set_color(GOLD_C) for k in range(m)],
                      *[Arrow(P(m, k) + 0.25 * UP, P(m, k + 1) + 0.25 * UP, buff=0.05, thickness=2).set_color(GOLD_C) for k in range(m)],
                      *[Arrow(P(k, 0) + 0.25 * LEFT, P(k + 1, 0) + 0.25 * LEFT, buff=0.05, thickness=2).set_color(MAROON_B) for k in range(m)],
                      *[Arrow(P(k, m) + 0.25 * RIGHT, P(k + 1, m) + 0.25 * RIGHT, buff=0.05, thickness=2).set_color(MAROON_B) for k in range(m)])
        self.caption_during("Now a doughnut surface: take this grid and glue opposite edges together.",
                            FadeIn(grid), ShowCreation(lines), run_time=1.4)
        self.caption_during("Gold edges meet gold, pink meets pink. Glued points count once.", FadeIn(glue), run_time=0.8)
        V, E, T = topo.torus_grid(3)
        counts = show_counts(len(V), len(E), len(T), 3.2 * RIGHT + 0.3 * UP)
        self.caption_during(f"{len(V)} corners, {len(E)} edges, {len(T)} triangles: V − E + F = 0. Not 2.",
                            LaggedStartMap(FadeIn, counts, lag_ratio=0.3), run_time=1.4)
        self.finish_reading()
        self.play(FadeOut(VGroup(grid, lines, glue, counts)), run_time=0.5)

        eq = tex(r"\chi = V - E + F = b_0 - b_1 + b_2", 50, t2c={"b_0": B0C, "b_1": B1C, "b_2": B2C}).move_to(1.4 * UP)
        rows = VGroup(tex(r"\text{sphere: } 1 - 0 + 1 = 2", 40), tex(r"\text{torus: } 1 - 2 + 1 = 0", 40)).arrange(DOWN, buff=0.35)
        rows.next_to(eq, DOWN, buff=0.7)
        self.caption_during("This number, the Euler characteristic χ, equals pieces minus loops plus hollows.",
                            Write(eq), run_time=1.4)
        self.caption_during("A sphere: one piece, no loops, one hollow. A torus has two independent loops.",
                            FadeIn(rows, shift=0.2 * UP), run_time=1.0)
        self.caption("Counting simple pieces reveals the holes. That is the whole trick of this lesson.")
        self.end_scene(eq, rows)


# ---------------------------------------------------------------------------
class T3_FromPointsToShapes(ReadingScene):
    def construct(self):
        self.chapter_card("From points to shapes", "The Vietoris–Rips complex", hold=1.0)
        pts = topo.noisy_circle(24, noise=0.07, seed=5)
        pairs = topo.rips_persistence(pts, 2.1)
        eps = ValueTracker(0.0)
        cx = Complex(pts, 2.6 * LEFT + 0.25 * UP, 2.1)
        cx.rebuild(0.0)
        cx.add_updater(lambda m: m.rebuild(eps.get_value()))
        b0 = counter(r"b_0 =", B0C, lambda: topo.betti_at(pairs, eps.get_value())[0])
        b1 = counter(r"b_1 =", B1C, lambda: topo.betti_at(pairs, eps.get_value())[1])
        ev = always_redraw(lambda: VGroup(tex(r"\varepsilon =", 34), DecimalNumber(eps.get_value(), num_decimal_places=2, font_size=34).set_color(INK))
                           .arrange(RIGHT, buff=0.2))
        panel = VGroup(ev, b0, b1)
        for k, m in enumerate(panel):
            m.add_updater(lambda mob, k=k: mob.move_to(np.array([3.6, 1.4 - 0.8 * k, 0]), aligned_edge=LEFT))
        rule = VGroup(txt("edge: two points within ε", 22, EDGE),
                      txt("triangle: all three edges present", 22, FILL)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        rule.move_to(np.array([3.6, -1.4, 0]), aligned_edge=LEFT)
        self.play(FadeIn(cx), run_time=0.6)
        self.add(panel)
        self.caption_during("Points have no shape on their own. So grow a disc around each one.",
                            FadeIn(rule[0]), ApplyMethod(eps.set_value, 0.18), run_time=2.0)
        self.caption_during("Where discs overlap, draw an edge. Where three edges close up, fill a triangle.",
                            FadeIn(rule[1]), ApplyMethod(eps.set_value, 0.3), run_time=2.0)
        self.caption_during("Small ε: many separate pieces, merging as ε grows. b₀ counts them.", ApplyMethod(eps.set_value, 0.85, rate_func=linear), run_time=4.0)
        self.caption_during("The pieces join into one ring. Now b₀ = 1, and b₁ = 1: one loop.",
                            ApplyMethod(eps.set_value, 1.2, rate_func=linear), run_time=3.0)
        self.caption_during("Keep growing and the triangles fill the middle. The loop disappears.",
                            ApplyMethod(eps.set_value, 1.9, rate_func=linear), run_time=4.0)
        eq = tex(r"R_\varepsilon = \{ \sigma : |x_i - x_j| \le \varepsilon \text{ for all } x_i, x_j \in \sigma \}", 34)
        eq.to_edge(UP, buff=0.35)
        self.caption_during("This is the Vietoris–Rips complex. But which ε shows the real shape?", Write(eq),
                            ApplyMethod(eps.set_value, 1.2), run_time=1.6)
        self.caption("Too small and you see dust; too big and you see a blob. The answer: look at all of them.")
        cx.clear_updaters()
        for m in panel:
            m.clear_updaters()
        self.end_scene(cx, panel, rule, eq)


# ---------------------------------------------------------------------------
class T4_BoundaryAlgebra(ReadingScene):
    def construct(self):
        self.chapter_card("How a computer finds a hole", "Boundaries, mod 2", hold=1.0)
        c = 3.8 * LEFT + 0.6 * UP
        s = 1.25
        V = [c + s * np.array(p) for p in [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]]
        vl = VGroup(*[tex(f"v_{i}", 30, color=B0C).next_to(V[i], [DL, DR, UR, UL][i], buff=0.12) for i in range(4)])
        E = [(0, 1), (1, 2), (2, 3), (0, 3)]
        el = VGroup(*[Line(V[a], V[b]).set_stroke(EDGE, 4) for a, b in E])
        elab = VGroup(*[tex(f"e_{k}", 28, color=EDGE).next_to(el[k], [DOWN, RIGHT, UP, LEFT][k], buff=0.12) for k in range(4)])
        vd = VGroup(*[dot(p, B0C, 0.09) for p in V])
        self.play(ShowCreation(el), FadeIn(vd), FadeIn(vl), FadeIn(elab), run_time=1.0)

        rule = tex(r"\partial e_0 = v_0 + v_1 \qquad (\text{mod } 2:\ 1 + 1 = 0)", 36).to_edge(UP, buff=0.4).shift(1.3 * RIGHT)
        self.caption_during("The boundary of an edge is its two ends. We count mod 2, so 1 + 1 = 0.", Write(rule), run_time=1.2)
        d1 = tex(r"\partial_1 = \begin{pmatrix} 1 & 0 & 0 & 1 \\ 1 & 1 & 0 & 0 \\ 0 & 1 & 1 & 0 \\ 0 & 0 & 1 & 1 \end{pmatrix}", 38)
        d1.move_to(2.4 * RIGHT + 0.4 * UP)
        cols = txt("columns e₀ e₁ e₂ e₃, rows v₀ v₁ v₂ v₃", 20, MUTED).next_to(d1, DOWN, buff=0.25)
        self.caption_during("Write every edge's boundary as a column of 0s and 1s: the boundary matrix.",
                            FadeIn(d1), FadeIn(cols), run_time=1.2)
        cyc = tex(r"\partial(e_0 + e_1 + e_2 + e_3) = 0", 38, color=GOLD_C).next_to(cols, DOWN, buff=0.4)
        self.caption_during("Add all four edges: every corner appears twice, so the boundary is 0. A cycle.",
                            Write(cyc), *[el[k].animate.set_stroke(GOLD_C, 6) for k in range(4)], run_time=1.2)
        eq = tex(r"b_1 = \dim\ker\partial_1 - \operatorname{rank}\partial_2 = 1 - 0 = 1", 38, t2c={"b_1": B1C})
        eq.next_to(cyc, DOWN, buff=0.35)
        self.caption_during("Cycles are loops, unless they are the edge of something filled in. Here nothing is.",
                            Write(eq), run_time=1.4)
        self.finish_reading()

        # fill it in
        diag = Line(V[0], V[2]).set_stroke(EDGE, 4)
        t0 = Polygon(V[0], V[1], V[2]).set_fill(FILL, 0.3).set_stroke(width=0)
        t1 = Polygon(V[0], V[2], V[3]).set_fill(FILL, 0.3).set_stroke(width=0)
        lab = VGroup(tex("e_4", 28, color=EDGE).move_to(c + 0.35 * UL), tex("t_0", 28, color=FILL).move_to(c + 0.6 * DR),
                     tex("t_1", 28, color=FILL).move_to(c + 0.6 * UL + 0.35 * UP))
        d2 = tex(r"\partial_2 = \begin{pmatrix} 1 & 0 \\ 1 & 0 \\ 0 & 1 \\ 0 & 1 \\ 1 & 1 \end{pmatrix}", 34).move_to(2.4 * RIGHT + 0.4 * UP)
        cols2 = txt("columns t₀ t₁, rows e₀ … e₄", 20, MUTED).next_to(d2, DOWN, buff=0.2)
        self.play(FadeOut(VGroup(d1, cols, cyc, eq)), *[el[k].animate.set_stroke(EDGE, 4) for k in range(4)], run_time=0.5)
        self.caption_during("Now add a diagonal and fill both triangles.", FadeIn(t0), FadeIn(t1), ShowCreation(diag), FadeIn(lab), run_time=1.2)
        self.caption_during("A triangle's boundary is its three edges: a second matrix, ∂₂.", FadeIn(d2), FadeIn(cols2), run_time=1.0)
        eq2 = tex(r"b_1 = (5 - 3) - 2 = 0", 40, t2c={"b_1": B1C}).next_to(cols2, DOWN, buff=0.4)
        self.caption_during("Two cycles now, but both are edges of filled triangles. Subtract them: no hole left.",
                            Write(eq2), run_time=1.2)
        dd = tex(r"\partial \circ \partial = 0", 44, color=GOLD_C).next_to(eq2, DOWN, buff=0.45)
        self.caption_during("The boundary of a boundary is always zero. That one fact makes the whole method work.",
                            Write(dd), run_time=1.0)
        self.caption("And it's only ranks of 0-1 matrices: a computer can do it for millions of points.")
        self.end_scene(el, vd, vl, elab, rule, diag, t0, t1, lab, d2, cols2, eq2, dd)


# ---------------------------------------------------------------------------
class T5_Persistence(ReadingScene):
    def construct(self):
        self.chapter_card("Persistent homology", "Every scale at once", hold=1.0)
        pts = topo.noisy_circle(40, noise=0.15, seed=3)
        EMAX = 1.6
        pairs = topo.rips_persistence(pts, 2.2)
        eps = ValueTracker(0.0)
        cx = Complex(pts, 4.1 * LEFT + 0.3 * UP, 1.45, show_balls=False)
        cx.rebuild(0.0)
        cx.add_updater(lambda m: m.rebuild(eps.get_value()))

        h0 = sorted(pairs[0], key=lambda p: -min(p[1], 9))
        h1 = sorted(pairs[1], key=lambda p: p[0])
        ax = make_axes([0, EMAX, 0.4], [0, 1], 6.6, 5.0).move_to(2.9 * RIGHT + 0.25 * UP)
        xt = VGroup(*[txt(f"{v:g}", 16, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.08) for v in (0, 0.4, 0.8, 1.2, 1.6)])
        xl = txt("ε", 22, MUTED).next_to(ax.c2p(EMAX, 0), RIGHT, buff=0.1)
        n0, n1 = len(h0), len(h1)
        y0 = lambda k: 0.98 - 0.62 * k / max(1, n0 - 1)       # noqa: E731
        y1 = lambda k: 0.26 - 0.2 * k / max(1, n1 - 1)        # noqa: E731

        def bars():
            e = eps.get_value()
            g = VGroup()
            for k, (b, d) in enumerate(h0):
                if e > b:
                    g.add(Line(ax.c2p(b, y0(k)), ax.c2p(min(e, d, EMAX), y0(k))).set_stroke(B0C, 2.2))
            for k, (b, d) in enumerate(h1):
                if e > b:
                    g.add(Line(ax.c2p(b, y1(k)), ax.c2p(min(e, d, EMAX), y1(k))).set_stroke(B1C, 4))
            g.add(Line(ax.c2p(e, 0), ax.c2p(e, 1)).set_stroke(INK, 1.5, 0.6))
            return g
        bar_mob = always_redraw(bars)
        l0 = txt("pieces (H₀)", 20, B0C).next_to(ax.c2p(0, 0.98), LEFT, buff=0.15)
        l1 = txt("loops (H₁)", 20, B1C).next_to(ax.c2p(0, 0.2), LEFT, buff=0.15)

        self.play(FadeIn(cx), ShowCreation(ax), FadeIn(xt), FadeIn(xl), FadeIn(l0), FadeIn(l1), run_time=0.8)
        self.add(bar_mob)
        self.caption_during("Don't choose one ε. Sweep through all of them, and keep a record.",
                            ApplyMethod(eps.set_value, 0.12, rate_func=linear), run_time=2.5)
        self.caption_during("Every piece starts its own bar. Each time two pieces merge, one bar ends.",
                            ApplyMethod(eps.set_value, 0.45, rate_func=linear), run_time=4.0)
        self.caption_during("A loop's bar starts when the ring closes...", ApplyMethod(eps.set_value, 0.9, rate_func=linear), run_time=3.5)
        self.caption_during("...and ends when triangles fill it in.", ApplyMethod(eps.set_value, EMAX, rate_func=linear), run_time=4.0)
        self.caption("This picture is a barcode. Long bars are real features of the shape.")
        self.caption("The tiny loop bars come from noise: they are born and die almost at once.")
        cx.clear_updaters(); bar_mob.clear_updaters()
        self.finish_reading()
        self.play(FadeOut(cx), run_time=0.4)

        # persistence diagram
        dax = make_axes([0, EMAX, 0.4], [0, EMAX, 0.4], 3.6, 3.6).move_to(4.2 * LEFT + 0.3 * UP)
        diag = DashedLine(dax.c2p(0, 0), dax.c2p(EMAX, EMAX)).set_stroke(MUTED, 1.5)
        dots = VGroup(*[dot(dax.c2p(b, min(d, EMAX)), B1C, 0.08) for b, d in h1],
                      *[dot(dax.c2p(b, min(d, EMAX)), B0C, 0.05) for b, d in h0 if d < 9])
        dl = VGroup(txt("born", 18, MUTED).next_to(dax, DOWN, buff=0.15), txt("dies", 18, MUTED).rotate(PI / 2).next_to(dax, LEFT, buff=0.15))
        self.caption_during("Or plot each bar as a point: when it was born, and when it died.",
                            ShowCreation(dax), ShowCreation(diag), FadeIn(dl), LaggedStartMap(FadeIn, dots, lag_ratio=0.02), run_time=1.6)
        self.caption("Points far from the diagonal lived long: they are the shape. Points near it are noise.")
        self.caption("That's persistent homology: shape measured at every scale, with noise sorted out.")
        self.end_scene(ax, xt, xl, l0, l1, bar_mob, dax, diag, dots, dl)

# ---------------------------------------------------------------------------
# images: thresholds and Betti curves
# ---------------------------------------------------------------------------
RAMP = ["#1d2140", "#4b2a7a", "#a63a6b", "#e0703a", "#f7c25a", "#fff4cf"]
OFF = "#14171c"


def ramp(v):
    """Brightness 0..1 -> a night-light colour (dark indigo through orange to near-white)."""
    v = float(np.clip(v, 0, 1)) ** 0.6 * (len(RAMP) - 1)
    k = min(int(v), len(RAMP) - 2)
    return interpolate_color(RAMP[k], RAMP[k + 1], v - k)


class PixelGrid(VGroup):
    """A brightness image drawn as squares; set_eps(e) switches off pixels dimmer than e."""

    def __init__(self, img, side, center=ORIGIN, numbers=False, stroke=0.0, **kw):
        super().__init__(**kw)
        self.img = np.asarray(img, float)
        H, W = self.img.shape
        s = side / max(H, W)
        self.sq = VGroup()
        self.cols = []
        for i in range(H):
            for j in range(W):
                q = Square(side_length=s).move_to(center + s * np.array([j - (W - 1) / 2, (H - 1) / 2 - i, 0]))
                q.set_stroke(GRID if stroke else BG_COLOR, stroke or 0.0)
                c = ramp(self.img[i, j])
                q.set_fill(c, 1.0)
                self.cols.append(c)
                self.sq.add(q)
        self.add(self.sq)
        self.nums = VGroup()
        if numbers:
            for q, v in zip(self.sq, self.img.ravel()):
                self.nums.add(txt(f"{v:.1f}", 20, BG_COLOR if v > 0.45 else INK).move_to(q))
            self.add(self.nums)
        self.state = np.ones(H * W, bool)

    def set_eps(self, e):
        on = self.img.ravel() >= e - 1e-9
        for k in np.nonzero(on != self.state)[0]:
            self.sq[k].set_fill(self.cols[k] if on[k] else OFF, 1.0)
            if len(self.nums):
                self.nums[k].set_opacity(1.0 if on[k] else 0.25)
        self.state = on
        return self


def step_points(ax, xs, ys, upto):
    out = []
    for x, y in zip(xs, ys):
        if x > upto:
            break
        if out:
            out.append(ax.c2p(x, ax.p2c(out[-1])[1]))
        out.append(ax.c2p(x, y))
    return out


def curve_mob(ax, xs, ys, upto, color, width=3):
    pts = step_points(ax, xs, ys, upto)
    if len(pts) < 2:
        return VMobject()
    return VMobject().set_points_as_corners(pts).set_stroke(color, width)


def live_count(label, color, fn, size=30):
    """A 'b_k = n' readout that stays where it is put (the number updates in place)."""
    num = Integer(fn(), font_size=size).set_color(INK)
    g = VGroup(tex(label, size, color=color), num).arrange(RIGHT, buff=0.15)
    num.add_updater(lambda m: m.set_value(fn()))
    return g


SMALL = np.array([[.3, .4, .3, .2, .1],
                  [.4, .0, .2, .5, .2],
                  [.3, .1, .3, .6, .4],
                  [.2, .4, .1, .7, .9],
                  [.1, .3, .2, .5, .8]])


class T5b_ShapeInAPicture(ReadingScene):
    def construct(self):
        self.chapter_card("Shape in a picture", "Thresholds and Betti curves", hold=1.0)
        grid = PixelGrid(SMALL, 4.2, 3.4 * LEFT + 0.45 * UP, numbers=True, stroke=1.0)
        self.caption_during("A satellite image of the Earth at night is a grid of brightness values.",
                            LaggedStartMap(FadeIn, grid.sq, lag_ratio=0.02), FadeIn(grid.nums), run_time=1.4)

        rules = VGroup(txt("keep every pixel with brightness ≥ ε", 22, INK),
                       txt("each kept pixel is a filled square", 22, MUTED),
                       txt("squares touching at an edge or a corner are joined", 22, MUTED),
                       txt("a hole is a dark patch sealed in by light", 22, MUTED)).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        rules.move_to(3.2 * RIGHT + 2.55 * UP)
        self.caption_during("Pick a threshold ε. Keep the pixels at least that bright, switch the rest off.",
                            FadeIn(rules, lag_ratio=0.1), run_time=1.2)

        eps = ValueTracker(0.0)
        levels = [round(0.1 * k, 1) for k in range(11)]
        bvals = [topo.betti_image(SMALL >= e - 1e-9) for e in levels]
        b0s, b1s = [b[0] for b in bvals], [b[1] for b in bvals]
        ax = make_axes([0, 1.05, 0.2], [0, 3.4, 1], 5.4, 2.4).move_to(3.2 * RIGHT + 1.05 * DOWN)
        xt = VGroup(*[txt(f"{v:.1f}", 16, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.08) for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0)])
        yt = VGroup(*[txt(str(v), 16, MUTED).next_to(ax.c2p(0, v), LEFT, buff=0.08) for v in (1, 2, 3)])
        xl = txt("ε", 22, MUTED).next_to(ax.c2p(1.05, 0), RIGHT, buff=0.1)
        cur = lambda: int(round(eps.get_value() * 10))      # noqa: E731
        c0 = always_redraw(lambda: curve_mob(ax, levels + [1.05], b0s + [b0s[-1]], eps.get_value() + 1e-6, B0C, 3.5))
        c1 = always_redraw(lambda: curve_mob(ax, levels + [1.05], b1s + [b1s[-1]], eps.get_value() + 1e-6, B1C, 3.5))
        cnt = VGroup(live_count("b_0 =", B0C, lambda: b0s[cur()]), live_count("b_1 =", B1C, lambda: b1s[cur()]))
        epsl = always_redraw(lambda: VGroup(tex(r"\varepsilon =", 30), DecimalNumber(eps.get_value(), num_decimal_places=1, font_size=30)
                                            .set_color(INK)).arrange(RIGHT, buff=0.15).next_to(ax, UP, buff=0.3).align_to(ax, LEFT))
        cnt.arrange(RIGHT, buff=0.6).next_to(ax, UP, buff=0.3).align_to(ax, RIGHT)
        self.play(ShowCreation(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), FadeIn(epsl), FadeIn(cnt), run_time=0.6)
        self.add(c0, c1)

        def to(e, text, rt=1.2):
            self.caption_during(text, ApplyMethod(eps.set_value, e, rate_func=linear), UpdateFromFunc(grid, lambda g: g.set_eps(eps.get_value() + 1e-9)), run_time=rt)

        to(0.1, "ε = 0.1: the one black pixel is sealed in by light. One piece, one hole.")
        to(0.2, "ε = 0.2: two dark patches are sealed in. Two holes.")
        to(0.3, "ε = 0.3: one hole leaks out to the edge, so it stops counting.")
        to(0.4, "ε = 0.4: the light breaks apart. Three pieces, no holes.")
        to(0.9, "Raise ε further and only the brightest patch survives...", rt=2.2)
        to(1.0, "...until nothing is left.")
        self.caption("Plot b₀ and b₁ against ε: these are the Betti curves of the image.")
        self.finish_reading()

        # why corners count, and a quick Euler check
        for m in (c0, c1, epsl, *cnt[0], *cnt[1]):
            m.clear_updaters()
        self.play(FadeOut(VGroup(grid, rules, ax, xt, yt, xl, epsl, cnt, c0, c1)), run_time=0.5)
        dia = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], float)
        dg = PixelGrid(dia * 0.8, 2.4, 3.6 * LEFT + 0.9 * UP, stroke=1.0)
        for q, v in zip(dg.sq, dia.ravel()):
            if not v:
                q.set_fill(OFF, 1)
        note = VGroup(txt("Four squares meet only at corners,", 24),
                      txt("yet they still close a loop round the centre.", 24),
                      txt("Dark pixels may only connect through edges;", 24, MUTED),
                      txt("if they could slip through corners, no loop would close.", 24, MUTED)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        note.next_to(dg, RIGHT, buff=0.7).shift(0.2 * UP)
        self.caption_during("A rule matters here: light joins through corners, darkness only through edges.",
                            FadeIn(dg), FadeIn(note, lag_ratio=0.1), run_time=1.2)
        V, E, F = 12, 16, 4
        ec = tex(rf"V - E + F = {V} - {E} + {F} = 0 = b_0 - b_1", 34).next_to(VGroup(dg, note), DOWN, buff=0.55)
        self.caption_during("Check with Euler: count the corners, sides and squares. 12 − 16 + 4 = 0 = 1 − 1.", Write(ec), run_time=1.2)
        self.caption("For any thresholded image in the plane, V − E + F = b₀ − b₁. A computer checks it in one pass.")
        self.end_scene(dg, note, ec)


class T5c_BettiCurves(ReadingScene):
    def construct(self):
        self.chapter_card("Betti curves", "Reading structure from light", hold=1.0)
        img, _ = topo.night_lights()
        E = np.round(np.arange(0.02, 0.981, 0.01), 2)
        b0, b1 = topo.betti_curves(img, E)
        grid = PixelGrid(img, 5.0, 3.75 * LEFT + 0.5 * UP)
        frame = SurroundingRectangle(grid, buff=0.04).set_stroke(GRID, 1.5)
        eps = ValueTracker(0.0)
        ax = make_axes([0, 1.0, 0.2], [0, 14, 2], 5.8, 3.4).move_to(3.15 * RIGHT + 0.05 * UP)
        xt = VGroup(*[txt(f"{v:.1f}", 16, MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.08) for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0)])
        yt = VGroup(*[txt(str(v), 16, MUTED).next_to(ax.c2p(0, v), LEFT, buff=0.08) for v in (0, 4, 8, 12)])
        xl = txt("brightness threshold ε", 20, MUTED).next_to(ax, DOWN, buff=0.4)
        idx = lambda: int(np.clip(np.searchsorted(E, eps.get_value() - 1e-9), 0, len(E) - 1))   # noqa: E731
        c0 = always_redraw(lambda: curve_mob(ax, list(E), list(b0), eps.get_value(), B0C, 3))
        c1 = always_redraw(lambda: curve_mob(ax, list(E), list(b1), eps.get_value(), B1C, 3))
        vline = always_redraw(lambda: Line(ax.c2p(eps.get_value(), 0), ax.c2p(eps.get_value(), 14)).set_stroke(INK, 1.2, 0.5))
        cnt = VGroup(live_count("b_0 =", B0C, lambda: int(b0[idx()])), live_count("b_1 =", B1C, lambda: int(b1[idx()]))).arrange(RIGHT, buff=0.6)
        cnt.next_to(ax, UP, buff=0.35)

        self.caption_during("An invented night-time image: a city, a park inside a ring road, a lake, small towns, one very bright site.",
                            FadeIn(grid), ShowCreation(frame), run_time=1.4)
        self.play(ShowCreation(ax), FadeIn(xt), FadeIn(yt), FadeIn(xl), FadeIn(cnt), run_time=0.6)
        self.add(c0, c1, vline)
        upd = lambda: UpdateFromFunc(grid, lambda g: g.set_eps(eps.get_value()))   # noqa: E731

        def to(e, text, rt):
            self.caption_during(text, ApplyMethod(eps.set_value, e, rate_func=linear), upd(), run_time=rt)

        to(0.07, "Sweep ε upward. At first the city is one piece, and every small town is a piece of its own.", 2.0)
        to(0.20, "The towns are dim, so they go dark one by one, and b₀ falls.", 2.4)
        to(0.36, "Then the city's dim fringe switches off and it splits into its neighbourhoods: b₀ climbs again.", 2.6)
        to(0.60, "Next only the bright core and the single bright site are left...", 2.0)
        to(0.98, "...and the site, one bright point, outlasts the whole city.", 2.0)

        def mark(x, y, s, col):
            return VGroup(Dot(ax.c2p(x, y), radius=0.05).set_color(col),
                          txt(s, 18, col).next_to(ax.c2p(x, y), UP, buff=0.12))
        c0.clear_updaters(); c1.clear_updaters()
        for m in (*cnt[0], *cnt[1]):
            m.clear_updaters()
        back = ValueTracker(0.98)
        self.play(ApplyMethod(back.set_value, 0.0, rate_func=smooth), UpdateFromFunc(grid, lambda g: g.set_eps(back.get_value())),
                  FadeOut(cnt), run_time=1.0)
        m1 = mark(0.07, 13, "towns", B0C)
        m2 = mark(0.36, 12, "neighbourhoods", B0C)
        m3 = mark(0.21, 3, "loops", B1C)
        m3[1].next_to(ax.c2p(0.21, 3), LEFT, buff=0.15)
        self.caption_during("The peaks pick out the brightness levels where the structure lives.",
                            LaggedStartMap(FadeIn, VGroup(m1, m2, m3), lag_ratio=0.3), run_time=1.2)
        self.caption("Nobody told the method those levels. It found them by sweeping every one.")
        self.caption("b₁ counts dark patches walled in by light: the park, the lake, gaps between neighbourhoods.")
        self.finish_reading()

        # the curve is the barcode counted
        bars = [(b, d) for b, d in topo.h0_bars(img) if b - d >= 0.01]   # drop bars shorter than 0.01 (sensor-noise specks)
        vline.clear_updaters()
        self.play(FadeOut(VGroup(grid, frame, m1, m2, m3, vline)), run_time=0.5)
        bx = make_axes([0, 1.0, 0.2], [0, 1, 1], 5.0, 4.6).move_to(3.75 * LEFT + 0.35 * UP)
        nb = len(bars)
        yb = lambda k: 0.98 - 0.96 * k / max(1, nb - 1)    # noqa: E731
        barm = VGroup(*[Line(bx.c2p(max(d, 0), yb(k)), bx.c2p(b, yb(k))).set_stroke(B0C, 2.2) for k, (b, d) in enumerate(bars)])
        bl = txt("pieces (H₀), longest bar first", 18, B0C).next_to(bx, UP, buff=0.15)
        self.caption_during("Each piece has a bar: it lives from the level where it merges up to its brightest pixel.",
                            ShowCreation(bx), LaggedStartMap(ShowCreation, barm, lag_ratio=0.01), FadeIn(bl), run_time=1.6)
        probe = ValueTracker(0.07)
        pl = always_redraw(lambda: Line(bx.c2p(probe.get_value(), 0), bx.c2p(probe.get_value(), 1)).set_stroke(GOLD_C, 2))
        pl2 = always_redraw(lambda: Line(ax.c2p(probe.get_value(), 0), ax.c2p(probe.get_value(), 14)).set_stroke(GOLD_C, 2))
        cover = lambda: sum(1 for b, d in bars if d < probe.get_value() <= b)   # noqa: E731
        lab = always_redraw(lambda: VGroup(txt("bars crossed:", 20, GOLD_C), Integer(cover(), font_size=26).set_color(INK))
                            .arrange(RIGHT, buff=0.15).next_to(bx, DOWN, buff=0.3))
        idx2 = lambda: int(np.clip(np.searchsorted(E, probe.get_value() - 1e-9), 0, len(E) - 1))   # noqa: E731
        cnt2 = live_count("b_0 =", B0C, lambda: int(b0[idx2()])).next_to(ax, UP, buff=0.35)
        self.add(pl, pl2, lab, cnt2)
        ident = tex(r"\beta_k(\varepsilon) = \#\{\text{bars } (b, d) : d < \varepsilon \le b\}", 34).to_edge(UP, buff=0.35)
        self.caption_during("Cut through the barcode at any ε and count the bars you cross: that is b₀ at ε.",
                            ApplyMethod(probe.set_value, 0.36, rate_func=smooth), run_time=2.4)
        self.caption_during("So a Betti curve is the barcode counted level by level. Same information, easier to compare.",
                            Write(ident), ApplyMethod(probe.set_value, 0.2, rate_func=smooth), run_time=2.0)
        for m in (pl, pl2, lab, *cnt2):
            m.clear_updaters()
        self.end_scene(bx, barm, bl, pl, pl2, lab, cnt2, ident, ax, xt, yt, xl, c0, c1)


class T5d_CountNotAverage(ReadingScene):
    def construct(self):
        self.chapter_card("Count, don't just average", "Same total light, different places", hold=1.0)
        n = 32
        y, x = np.mgrid[0:n, 0:n] / (n - 1)
        g = lambda cx, cy, s: np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))   # noqa: E731
        A = 0.95 * g(0.5, 0.5, 0.045)
        rng = np.random.default_rng(4)
        pts = []
        while len(pts) < 12:
            p = rng.uniform(0.1, 0.9, 2)
            if all(np.hypot(*(p - q)) > 0.2 for q in pts):
                pts.append(p)
        B = sum(rng.uniform(0.8, 1.2) * g(p[0], p[1], 0.03) for p in pts)
        B *= A.sum() / B.sum()                      # exactly the same total (and mean) brightness
        E = np.round(np.arange(0.01, 0.97, 0.01), 2)
        panels = VGroup()
        for k, (im, name) in enumerate([(A, "A: one very bright site"), (B, "B: twelve dim towns")]):
            c = (-3.4 if k == 0 else 3.4) * RIGHT + 1.35 * UP
            pg = PixelGrid(im, 3.0, c)
            fr = SurroundingRectangle(pg, buff=0.03).set_stroke(GRID, 1.5)
            lab = txt(name, 22, INK).next_to(fr, UP, buff=0.15)
            mean = txt(f"mean brightness {im.mean():.4f}", 20, MUTED).next_to(fr, DOWN, buff=0.15)
            panels.add(VGroup(pg, fr, lab, mean))
        self.caption_during("Two images with exactly the same average brightness.",
                            LaggedStartMap(FadeIn, panels, lag_ratio=0.4), run_time=1.6)
        self.caption("A single average can't tell one bright site from a dozen small towns.")
        curves = VGroup()
        for k, im in enumerate([A, B]):
            c0, _ = topo.betti_curves(im, E)
            axk = make_axes([0, 1.0, 0.2], [0, 13, 4], 4.0, 1.5).move_to((-3.4 if k == 0 else 3.4) * RIGHT + 2.0 * DOWN)
            yl = VGroup(*[txt(str(v), 14, MUTED).next_to(axk.c2p(0, v), LEFT, buff=0.06) for v in (0, 12)])
            xl = txt("ε", 18, MUTED).next_to(axk.c2p(1.0, 0), RIGHT, buff=0.08)
            cm = curve_mob(axk, list(E), list(c0), 1.0, B0C, 3)
            curves.add(VGroup(axk, yl, xl, cm, tex("b_0", 26, color=B0C).next_to(axk.c2p(0, 13), RIGHT, buff=0.1)))
        self.caption_during("Their Betti curves can. A shows one piece; B shows twelve at low thresholds.",
                            *[ShowCreation(c[3]) for c in curves], *[FadeIn(VGroup(c[0], c[1], c[2], c[4])) for c in curves], run_time=1.8)
        self.caption("A town counts as soon as a single one of its pixels clears ε, however dim the town is.")
        self.finish_reading()
        self.play(FadeOut(VGroup(panels, curves)), run_time=0.5)

        eq = tex(r"\ln \text{GDP}_{jt} = \psi \, \ln\left(\text{light per area}\right)_{jt} + c_j + d_t", 40).move_to(1.6 * UP)
        card = source_card("Henderson, Storeygard & Weil 2012",
                           "188 countries, 1992–2008: ψ ≈ 0.28 with country and year effects",
                           "Dim, sparse pixels fall below the sensor's floor and go uncounted").next_to(eq, DOWN, buff=0.5)
        self.caption_during("Economists already use the average: light per area tracks a country's output.",
                            Write(eq), run_time=1.4)
        self.caption_during("It works well at country scale. The authors also note what it misses at the dim end.",
                            FadeIn(card, lag_ratio=0.1), run_time=1.0)
        card2 = source_card("NASA Black Marble (Román et al. 2018)",
                            "Night images at 500 m, corrected for moonlight, atmosphere, snow and vegetation").next_to(card, DOWN, buff=0.45)
        self.caption_during("Cleaned images such as NASA's Black Marble make counting pieces and loops practical.",
                            FadeIn(card2, lag_ratio=0.1), run_time=1.0)
        self.caption("Average brightness says how much light. Betti curves say how it is arranged.")
        self.end_scene(eq, card, card2)


# ---------------------------------------------------------------------------
class T6_Applications(ReadingScene):
    def construct(self):
        # sensors
        self.chapter_card("Use it: sensors without GPS", "Is there a blind spot?", hold=1.0)
        rng = np.random.default_rng(13)
        P = rng.uniform(-1, 1, (90, 2))
        P = P[np.hypot(P[:, 0] - 0.25, P[:, 1] + 0.1) > 0.42][:60]
        rs = 0.42
        cx = Complex(P, 0.3 * UP, 2.4, show_balls=False).rebuild(rs)
        cover = VGroup(*[Circle(radius=rs / np.sqrt(3) * 2.4).move_to(p).set_fill(GOOD_COLOR, 0.12).set_stroke(width=0) for p in cx.P])
        frame = Square(side_length=4.8).move_to(0.3 * UP).set_stroke(MUTED, 2)
        self.caption_during("Scatter sensors over a field. Each knows only which neighbours it can hear.",
                            ShowCreation(frame), FadeIn(cx.dots), run_time=1.2)
        self.caption_during("Draw who-hears-whom, and fill every triangle of mutual neighbours: a Rips complex.",
                            ShowCreation(cx.edges), FadeIn(cx.tris), run_time=1.6)
        V, E, T = topo.rips(P, rs)
        b0, b1 = topo.betti(V, E, T)
        hole = Circle(radius=0.42 * 2.4).move_to(0.3 * UP + 2.4 * np.array([0.25, -0.1, 0])).set_stroke(GOLD_C, 3)
        self.caption_during(f"Its homology finds {b1} loop{'s' if b1 != 1 else ''} that never fill in: a possible blind spot.",
                            ShowCreation(hole), run_time=1.0)
        self.caption_during("In the plane: no hole in the complex means no gap, if each sensor senses at least 1/√3 of its range.",
                            FadeIn(cover), run_time=1.0)
        cite = txt("de Silva & Ghrist 2007 · no coordinates needed", 22, ACCENT).to_edge(UP, buff=0.3)
        self.caption_during("De Silva and Ghrist proved this without the sensors knowing where they are.", FadeIn(cite), run_time=0.8)
        self.finish_reading()
        self.play(FadeOut(VGroup(cx, cover, frame, hole, cite)), run_time=0.6)

        # viruses
        self.chapter_card("Use it: viral evolution", "Trees have no loops", hold=1.0)
        def node(p, col=INK):
            return dot(np.array(p + (0,)), col, 0.09)
        tree_pts = [(-5.0, 0), (-4.0, 1.2), (-4.0, -1.2), (-3.0, 1.8), (-3.0, 0.6), (-3.0, -0.6), (-3.0, -1.8)]
        tree = VGroup(*[Line(np.array(tree_pts[a] + (0,)), np.array(tree_pts[b] + (0,))).set_stroke(EDGE, 3)
                        for a, b in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]], *[node(p) for p in tree_pts])
        tl = VGroup(txt("mutation only: a tree", 22, MUTED), tex(r"b_1 = 0", 34, color=B1C)).arrange(DOWN, buff=0.15).next_to(tree, DOWN, buff=0.3)
        net_pts = [(1.0, 0), (2.0, 1.2), (2.0, -1.2), (3.0, 1.8), (3.0, 0.6), (3.0, -0.6), (3.0, -1.8), (4.2, 0)]
        net = VGroup(*[Line(np.array(net_pts[a] + (0,)), np.array(net_pts[b] + (0,))).set_stroke(EDGE, 3)
                       for a, b in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]],
                     Line(np.array(net_pts[4] + (0,)), np.array(net_pts[7] + (0,))).set_stroke(GOLD_C, 4),
                     Line(np.array(net_pts[5] + (0,)), np.array(net_pts[7] + (0,))).set_stroke(GOLD_C, 4),
                     *[node(p) for p in net_pts[:7]], node(net_pts[7], GOLD_C))
        nl = VGroup(txt("two strains swap genes: a loop", 22, MUTED), tex(r"b_1 = 1", 34, color=B1C)).arrange(DOWN, buff=0.15).next_to(net, DOWN, buff=0.3)
        self.caption_during("Evolution by mutation alone draws a family tree, and trees have no loops.",
                            ShowCreation(tree), FadeIn(tl), run_time=1.2)
        self.caption_during("When two viruses swap genes, two branches join again, and a loop appears.",
                            ShowCreation(net), FadeIn(nl), run_time=1.2)
        card = source_card("Chan, Carlsson & Rabadan 2013 · flu and HIV genomes",
                           "Persistent homology counted the loops: about 20 gene swaps a year in avian flu,",
                           "fewer than one a year in human H3N2.", width_size=24).move_to(2.9 * UP)
        self.caption_during("Applied to real genomes, the loop count estimates how often viruses swap genes.",
                            FadeIn(card, shift=0.2 * DOWN), run_time=1.0)
        self.caption("A loop suggests an exchange; it doesn't prove one. The authors treat it as a lower-bound estimate.")
        self.finish_reading()
        self.play(FadeOut(VGroup(tree, tl, net, nl, card)), run_time=0.6)

        # proteins
        self.chapter_card("Use it: drug design", "Pockets and cavities in proteins", hold=1.0)
        rng = np.random.default_rng(4)
        ang = np.linspace(0, TAU, 26, endpoint=False)
        atoms = VGroup()
        for a in ang:
            if 0.3 < a < 1.2:                  # leave a mouth: the pocket opening
                continue
            r = 1.9 + 0.15 * rng.standard_normal()
            atoms.add(Circle(radius=0.36).move_to(np.array([np.cos(a) * r, np.sin(a) * r - 0.2, 0])).set_fill(BLUE_E, 0.9).set_stroke(BLUE_C, 2))
        for a in np.linspace(0, TAU, 12, endpoint=False):
            r = 2.7
            if 0.0 < a < 1.6:
                continue
            atoms.add(Circle(radius=0.36).move_to(np.array([np.cos(a) * r, np.sin(a) * r - 0.2, 0])).set_fill(BLUE_E, 0.9).set_stroke(BLUE_C, 2))
        drug = VGroup(*[Circle(radius=0.22).move_to(np.array([x, y - 0.2, 0])).set_fill(GOLD_C, 0.9).set_stroke(width=0)
                        for x, y in [(0.0, 0.0), (0.35, 0.2), (0.1, 0.42)]]).shift(4.2 * RIGHT + 1.6 * UP)
        self.caption_during("A protein is a folded chain of atoms, with pockets where a drug molecule can fit.",
                            LaggedStartMap(FadeIn, atoms, lag_ratio=0.03), run_time=1.6)
        self.caption_during("Finding those pockets, and their size, is a shape question.", FadeIn(drug), run_time=0.8)
        self.play(drug.animate.shift(4.0 * LEFT + 1.5 * DOWN), run_time=1.4)
        cards = VGroup(source_card("CASTp (Tian et al. 2018)", "finds and measures pockets and cavities", "with alpha shapes, a cousin of the Rips complex.", width_size=21),
                       source_card("TopologyNet (Cang & Wei 2017)", "persistence barcodes + deep learning predicted", "drug–protein binding strength:", "correlation 0.83 on 195 test complexes.", width_size=21))
        cards.arrange(DOWN, buff=0.4).to_edge(RIGHT, buff=0.5).shift(0.4 * UP)
        self.play(VGroup(atoms, drug).animate.shift(3.0 * LEFT), run_time=0.6)
        self.caption_during("Tools like CASTp find pockets and cavities with alpha shapes, a cousin of these complexes.",
                            FadeIn(cards[0]), run_time=0.8)
        self.caption_during("And barcodes of protein–drug complexes became inputs to deep learning that predicts binding.",
                            FadeIn(cards[1]), run_time=0.8)
        self.end_scene(atoms, drug, cards)


# ---------------------------------------------------------------------------
class T7_Recap(ReadingScene):
    def construct(self):
        items = VGroup(
            VGroup(txt("Count", 26, ACCENT), tex(r"\chi = V - E + F = b_0 - b_1 + b_2", 36)),
            VGroup(txt("Build", 26, ACCENT), tex(r"R_\varepsilon:\ \text{connect points within } \varepsilon", 36)),
            VGroup(txt("Compute", 26, ACCENT), tex(r"b_k = \dim\ker\partial_k - \operatorname{rank}\partial_{k+1}", 36)),
            VGroup(txt("Sweep", 26, ACCENT), txt("long bars are shape, short bars are noise", 26)),
            VGroup(txt("Threshold", 26, ACCENT), tex(r"\beta_k(\varepsilon) = \#\{\text{bars alive at } \varepsilon\}", 36)),
        )
        for it in items:
            it.arrange(RIGHT, buff=0.5)
        items.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(0.5 * UP)
        self.caption_during("Count pieces and holes. Build shapes from points. Let linear algebra find the loops.",
                            LaggedStartMap(FadeIn, items, shift=0.2 * UP, lag_ratio=0.3), run_time=2.0)
        self.caption("Then sweep every scale and keep what persists.")
        self.caption("For pictures, sweep the brightness: Betti curves show how the light is arranged.")
        self.caption("Next: curved space, from GPS satellites to the wiring of the brain.")
        self.end_scene(items)
