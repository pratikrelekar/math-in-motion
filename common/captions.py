"""
Caption timing for lessons without narration (Lesson 4 onward).

ReadingScene keeps every caption on screen long enough to read (READ_CPS characters a second),
lets a caption fade in while other animations run (caption_during), and keeps pre-planned glides
locked to their soundtrack (fit_plan). If narration is added later with tools/prepare_narration.py,
the voice clips take over the timing exactly as in Lessons 1 and 2.
"""
from __future__ import annotations

from manimlib import *  # noqa: F401,F403

from common.style import *  # noqa: F401,F403

READ_CPS = 15.0
MIN_READ = 2.2


def read_time(text: str) -> float:
    return max(MIN_READ, len(text) / READ_CPS)


def fit_plan(plan):
    """Stretch each planned glide (caption, duration, end value) so its caption can be read."""
    return [(cap, max(dur, read_time(cap)) if cap else dur, end) for cap, dur, end in plan]


def tex(s, size=40, t2c=None, color=INK):
    m = Tex(s, font_size=size, t2c=t2c or {})
    if not t2c:
        m.set_color(color)
    return m


def label_box(mob, color=ACCENT, buff=0.2):
    return SurroundingRectangle(mob, buff=buff).set_stroke(color, 2)


def source_card(cite: str, *lines: str, width_size=28):
    """A small evidence card: the citation in the accent colour, then one or two plain lines."""
    g = VGroup(txt(cite, 22, ACCENT), *[txt(l, width_size) for l in lines]).arrange(DOWN, buff=0.14)
    return g


class ReadingScene(LessonScene):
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
        self._read_until = self.get_time() + (0 if self.narration else read_time(text) - run_time)
        if wait:
            self.wait(wait)
        return mob

    def caption_during(self, text, *anims, run_time=1.0, **play_kw):
        """Show a caption while other animations run; the caption itself always fades in 0.6 s."""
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
        self._read_until = self.get_time() + read_time(text) - run_time

    def end_scene(self, *mobs):
        self.finish_reading()
        self.wait_for_voice()
        fades = [FadeOut(m) for m in mobs]
        if self.caption_mob is not None:
            fades.append(FadeOut(self.caption_mob))
        self.play(*fades, run_time=0.8)
        self.caption_mob = None
