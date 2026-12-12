"""
Shared look-and-feel for every lesson.

Change colours, fonts or caption behaviour here once and every lesson
picks it up, the way MLU-Explain keeps one visual language across articles.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from manimlib import *  # noqa: F401,F403  (ManimGL's own convention)

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
BG_COLOR = "#0E1117"        # near-black, easier on the eyes than pure black
INK = "#E8E6E3"             # main text colour
MUTED = "#8B949E"           # secondary text, axes labels
GRID = "#30363D"

# Semantic colours: use these by *meaning*, not by hue, so lessons stay consistent
SIGNAL_COLOR = YELLOW_C     # "the thing we measured"
PROBE_COLOR = BLUE_C        # "the test / tool we apply"
GOOD_COLOR = GREEN_C        # positive contribution, kept, correct
BAD_COLOR = RED_C           # negative contribution, noise, removed
ACCENT = TEAL_C

# Several distinct things (e.g. notes of a chord)
SERIES_COLORS = [BLUE_C, TEAL_C, MAROON_B, GOLD_C, PURPLE_B]

# ---------------------------------------------------------------------------
# Typography
# ---------------------------------------------------------------------------
FONT = "Inter"              # free Google font; any installed family works ("Arial", "Helvetica"...).
                            # If it is missing, Pango silently falls back to a default font.
CAPTION_SIZE = 30
LABEL_SIZE = 22
TITLE_SIZE = 64


def txt(s: str, size: float = LABEL_SIZE, color=INK, **kwargs) -> Text:
    """Text with the house font and colour."""
    # Note: in ManimGL 1.7 Text ignores a `color=` kwarg, so colour is set afterwards.
    return Text(s, font=FONT, font_size=size, **kwargs).set_color(color)


# ---------------------------------------------------------------------------
# Plot helpers
# ---------------------------------------------------------------------------
def make_axes(
    x_range,
    y_range,
    width: float,
    height: float,
    with_ticks: bool = False,
    color=MUTED,
) -> Axes:
    """Minimal, quiet axes: data should be the brightest thing on screen."""
    axes = Axes(
        x_range=x_range,
        y_range=y_range,
        width=width,
        height=height,
        axis_config=dict(
            stroke_color=color,
            stroke_width=2,
            include_tip=False,
            include_ticks=with_ticks,
            tick_size=0.05,
        ),
    )
    return axes


def curve_from_samples(axes: Axes, xs, ys, color=SIGNAL_COLOR, width: float = 3) -> VMobject:
    """
    Draw a curve straight from numpy arrays. Much faster than axes.get_graph
    for busy signals (thousands of points) and for curves rebuilt every frame.
    """
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    pts = axes.c2p(xs, ys)              # vectorised: one call for all points
    curve = VMobject()
    curve.set_points_as_corners(pts)
    curve.set_stroke(color, width)
    curve.set_joint_type("no_joint")
    return curve


def dot(point, color=INK, radius: float = 0.08) -> Dot:
    """Dot with a colour (ManimGL 1.7's Dot ignores a `color=` kwarg)."""
    return Dot(point, radius=radius).set_color(color)


class Bars(VGroup):
    """
    Vertical bars standing on the x-axis of `axes`, one per x value.
    Heights may be negative. Built once and updated in place with
    set_data(), so it is cheap to animate every frame.
    """

    def __init__(self, axes: Axes, xs, heights, colors=None, bar_width: float = 0.06,
                 opacity: float = 0.9, **kwargs):
        super().__init__(*[VMobject() for _ in range(len(xs))], **kwargs)
        self.axes = axes
        self.xs = np.asarray(xs, dtype=float)
        self.bar_width = bar_width
        self.opacity = opacity
        self._style = [None] * len(xs)
        self.set_stroke(width=0)
        self.set_data(heights, colors)

    def set_data(self, heights, colors=None, opacities=None):
        hs = np.asarray(heights, dtype=float)
        base = self.axes.c2p(self.xs, np.zeros_like(hs))
        top = self.axes.c2p(self.xs, hs)
        hw = 0.5 * self.bar_width * RIGHT
        for i, bar in enumerate(self.submobjects):
            b, t = base[i], top[i]
            if abs(t[1] - b[1]) < 1e-3:
                t = b + 1e-3 * UP
            bar.set_points_as_corners([b - hw, t - hw, t + hw, b + hw, b - hw])
            style = (
                colors[i] if colors is not None else SIGNAL_COLOR,
                opacities[i] if opacities is not None else self.opacity,
            )
            if style != self._style[i]:
                bar.set_fill(*style)
                self._style[i] = style
        return self


def spectrum_bars(axes: Axes, freqs, heights, colors=None, bar_width: float = 0.06, opacity: float = 0.9) -> Bars:
    """Convenience wrapper: a static set of spectrum bars."""
    return Bars(axes, freqs, heights, colors=colors, bar_width=bar_width, opacity=opacity)


# ---------------------------------------------------------------------------
# Base scene
# ---------------------------------------------------------------------------
class LessonScene(Scene):
    """
    Every lesson scene inherits from this. It provides:
      * the shared background colour
      * self.caption(...)      a one-line explanation pinned to the bottom
      * self.chapter_card(...) a title card between sections
    """

    default_camera_config = dict(background_color=BG_COLOR)

    caption_mob: Mobject | None = None

    # -- narration ------------------------------------------------------------
    def setup(self):
        super().setup()
        self.caption_mob = None
        self._cap_i = 0                 # how many captions have been shown (voice clips are keyed by this)
        self.voice_end = 0.0            # when the current voice clip finishes
        self.audio_events = []          # every sound, for the final mix (see render.py)
        self.narration = load_narration().get(type(self).__name__, {})

    def voice_duration(self, key) -> float:
        clip = self.narration.get(str(key))
        return clip["dur"] if clip else 0.0

    def _speak(self, key):
        """Start the voice clip for `key`, first letting the previous one finish."""
        clip = self.narration.get(str(key))
        if not clip:
            return
        gap = self.voice_end + VOICE_GAP - self.get_time()
        if gap > 0.02:
            self.wait(gap)
        dur = clip["dur"]
        if VOICE_ON:
            self._sound(clip["file"], 0.0, "voice")
        elif key == "title":
            dur = min(dur, TITLE_HOLD)
        self.voice_end = self.get_time() + dur

    def wait_for_voice(self, pad: float = 0.5):
        """Hold the picture until the narrator has finished (call before the scene's last fade)."""
        remaining = self.voice_end + pad - self.get_time()
        if remaining > 0.02:
            self.wait(remaining)

    def _sound(self, path, gain, kind):
        self.audio_events.append(dict(time=self.get_time(), file=str(path), gain=gain, kind=kind))
        self.add_sound(str(path), gain=gain or None)       # also in ManimGL's own mix, as a fallback

    def tear_down(self):
        """Leave a note of every sound beside the video, so render.py can build the final mix."""
        try:
            movie = self.file_writer.get_movie_file_path()
            if movie and self.audio_events and not self.skip_animations:
                Path(str(movie) + ".audio.json").write_text(json.dumps(self.audio_events, indent=1))
        except Exception as e:                            # never let bookkeeping break a render
            print(f"(could not write audio note: {e})")
        super().tear_down()

    # -- captions -----------------------------------------------------------
    def caption(self, text: str, wait: float = 0.0, run_time: float = 0.6, **text_kw):
        """
        Replace the bottom caption, and start its voice clip if there is one.
        Captions carry the plain-language story; keep each short enough to read in ~3 s.
        """
        self._speak(self._cap_i)
        self._cap_i += 1
        new = txt(text, size=text_kw.pop("size", CAPTION_SIZE), **text_kw)
        if new.get_width() > FRAME_WIDTH - 1.0:
            new.set_width(FRAME_WIDTH - 1.0)
        new.to_edge(DOWN, buff=0.35)

        anims = [FadeIn(new, shift=0.15 * UP)]
        if self.caption_mob is not None:
            anims.append(FadeOut(self.caption_mob, shift=0.15 * UP))
        self.play(*anims, run_time=run_time)
        self.caption_mob = new
        if wait:
            self.wait(wait)
        return new

    def clear_caption(self, run_time: float = 0.4):
        if self.caption_mob is not None:
            self.play(FadeOut(self.caption_mob), run_time=run_time)
            self.caption_mob = None

    # -- title cards ----------------------------------------------------------
    def chapter_card(self, title: str, subtitle: str = "", kicker: str = "", hold: float = 1.5):
        group = VGroup()
        if kicker:
            group.add(txt(kicker.upper(), size=24, color=ACCENT))
        group.add(txt(title, size=TITLE_SIZE))
        if subtitle:
            group.add(txt(subtitle, size=32, color=MUTED))
        group.arrange(DOWN, buff=0.35)
        underline = Line(LEFT, RIGHT).set_width(group.get_width() * 0.6)
        underline.set_stroke(ACCENT, 3).next_to(group, DOWN, buff=0.4)

        self._speak("title")
        self.play(LaggedStartMap(FadeIn, group, shift=0.2 * UP, lag_ratio=0.25), run_time=1.5)
        self.play(ShowCreation(underline), run_time=0.6)
        self.wait(max(hold, self.voice_end + 0.3 - self.get_time()))
        self.play(FadeOut(group), FadeOut(underline), run_time=0.7)

    # -- sound ----------------------------------------------------------------
    def play_sound(self, path, gain: float = -6.0, after_voice: bool = True):
        """
        Attach a sound to the video. By default a featured sound (a chord, a
        before/after example) waits for the narrator to finish the sentence, so
        it is heard on its own. Pass after_voice=False for background beds that
        should play under the voice.
        """
        if after_voice:
            self.wait_for_voice(pad=0.25)
        self._sound(path, gain, "music")


# ---------------------------------------------------------------------------
# Narration helpers
# ---------------------------------------------------------------------------
VOICE_GAP = 0.35            # seconds of breath between one sentence and the next
NARRATION_MANIFEST = Path(__file__).resolve().parent.parent / "assets" / "narration" / "manifest.json"
# Captions only (the default): the voice clips are placeholders until the author records narration, so no
# voice is played. Each scene keeps the timing its clips gave it, so the captions stay up long enough to read
# and a recorded voice can later be dropped onto the same timeline. Set MIM_VOICE=on to hear the clips.
VOICE_ON = os.environ.get("MIM_VOICE", "off").lower() == "on"
TITLE_HOLD = 3.0            # captions only: hold a chapter card this long, not as long as its spoken title
_narration_cache = None


def load_narration() -> dict:
    """Voice clips per scene, written by tools/prepare_narration.py (empty if there are none)."""
    global _narration_cache
    if _narration_cache is None:
        try:
            _narration_cache = json.loads(NARRATION_MANIFEST.read_text())
        except (OSError, ValueError):
            _narration_cache = {}
    return _narration_cache


def step_time(step, cap_time=0.6) -> float:
    """How long one timeline step lasts (caption fade + glide + hold)."""
    t = cap_time if step.get("caption") else 0.0
    if "glide" in step:
        t += step["glide"][0]
    return t + step.get("dur", 0.0) + step.get("hold", 0.0)


def fit_timeline(timeline, voice_durs, cap_time=0.6):
    """
    Stretch a pre-planned timeline so each caption lasts at least as long as its
    voice clip. Done before the soundtrack is planned, so sound and picture stay locked.
    """
    blocks, current = [], None
    for step in timeline:
        if step.get("caption"):
            current = [step]
            blocks.append(current)
        elif current is not None:
            current.append(step)
    for i, block in enumerate(blocks):
        need = (voice_durs[i] if i < len(voice_durs) else 0.0) + VOICE_GAP
        have = sum(step_time(s, cap_time) for s in block)
        if need > have:
            block[-1]["hold"] = block[-1].get("hold", 0.0) + (need - have)
    return timeline
