"""
TEMPLATE · copy this folder to lessons/<your_concept>/ and fill it in.

Every lesson follows the same five beats, so viewers always know where they are:

  1. HOOK         a real-world thing they already know (a song, a photo, a map)
  2. INTUITION    the idea with pictures and no symbols
  3. THE MATHS    the formula, colour-coded to match the pictures
  4. APPLICATION  one or two real uses, animated end to end
  5. RECAP        three take-aways

Rules of thumb that make the Fourier lesson work:
  * Use real data at true scale where you can (it keeps you honest).
  * Use colour by MEANING: SIGNAL_COLOR for "what we measured", PROBE_COLOR for
    "the tool we apply", GOOD/BAD for kept/removed (see common/style.py).
  * One idea per caption, short enough to read in ~3 seconds.
  * Keep the maths in common/signals.py (or a new module), drawing code here.
  * Animate a ValueTracker and let curves follow it with always_redraw or
    updaters, rather than hand-writing many Transform steps.

Render:  manimgl lessons/_template/new_concept.py S1_Hook -w
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manimlib import *  # noqa: E402,F403

from common.style import *  # noqa: E402,F403


class S1_Hook(LessonScene):
    def construct(self):
        self.chapter_card("Your Concept", "One line on why anyone should care", kicker="Math in Motion · Lesson N")
        self.caption("Start from something the viewer already knows.", wait=2)
        self.clear_caption()


class S2_Intuition(LessonScene):
    def construct(self):
        axes = make_axes((0, 10), (-1.5, 1.5), width=11, height=3).shift(0.5 * UP)
        knob = ValueTracker(1.0)    # the one quantity the viewer should watch change

        x = np.linspace(0, 10, 500)
        curve = always_redraw(lambda: curve_from_samples(axes, x, np.sin(knob.get_value() * x), SIGNAL_COLOR, 4))

        self.caption("Show the idea with a picture first.")
        self.play(FadeIn(axes), FadeIn(curve))
        self.caption("Then change one thing and let the picture react.")
        self.play(knob.animate.set_value(3.0), run_time=3)
        self.wait()


class S3_TheMaths(LessonScene):
    def construct(self):
        formula = Tex(R"y = \sin(k x)", t2c={"k": PROBE_COLOR, "y": SIGNAL_COLOR}, font_size=72)
        self.caption("Only now introduce the symbols, coloured to match the pictures.")
        self.play(Write(formula))
        self.wait(2)


class S4_Application(LessonScene):
    def construct(self):
        self.chapter_card("Application", "Where this shows up in the real world", hold=1.0)
        self.caption("Animate the application end to end: input → maths → useful output.", wait=3)


class S5_Recap(LessonScene):
    def construct(self):
        points = VGroup(*[txt(f"{i}. take-away", size=36) for i in (1, 2, 3)]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        self.play(LaggedStartMap(FadeIn, points, shift=0.2 * RIGHT, lag_ratio=0.3))
        self.wait(2)
