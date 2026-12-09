# Math in Motion

The hidden maths behind everyday technology, animated. Each lesson is a narrated
video made with 3Blue1Brown's [ManimGL](https://github.com/3b1b/manim) plus an
interactive page, in the spirit of [MLU-Explain](https://mlu-explain.github.io),
where readers can hear and play with the idea themselves.

![Lesson 1: the frequency detector](web/fourier/assets/poster.jpg)

**Watch and play:** [pratikrelekar.github.io/math-in-motion](https://pratikrelekar.github.io/math-in-motion/)

Each lesson = **one concept + one or two real applications**, told in five beats:
hook → intuition (pictures, no symbols) → the maths (colour-coded to the pictures)
→ application → recap.

| Lesson | Concept | Applications |
|---|---|---|
| `lessons/fourier/fourier_sound.py` | Fourier transform | ① EQ / removing hum & hiss from a recording ② compression (the idea behind MP3) |
| `lessons/metal/maths_of_metal.py` | Fourier transform, with a distorted E5 | ① finding the notes in a chord ② distortion creates harmonics ③ why power chords survive distortion ④ scooped-mids EQ ⑤ cab sims / impulse responses (convolution theorem) |
| `lessons/harmony/why_notes_clash.py` | Consonance and dissonance: beats, roughness, harmonicity | ① why a fifth sounds smooth and a minor second tense ② the Plomp–Levelt / Sethares roughness curve ③ the dissonance curve of real notes ④ equal temperament |
| `lessons/topology/shape_of_data.py` | Topological data analysis: Euler characteristic, Rips complexes, boundary matrices, Betti numbers, persistent homology, cubical complexes and Betti curves of images | ① seeing the shape of a point cloud ② sensor coverage without GPS ③ loops in viral evolution ④ pockets for drug design |
| `lessons/mood/what_music_does.py` | Spectral centroid, autocorrelation, wavelength, cents, binaural beats | ① brightness (and why distortion is bright) ② how apps find tempo ③ why bass is felt and leads the beat ④ dopamine and chills; metal and anger ⑤ myths: 432 Hz, 528 Hz, brainwave tuning, Mozart |

## Scenes in Lesson 3 (Why Some Notes Clash)

The equations are built up on screen, step by step. The maths lives in
`common/consonance.py` (Sethares' roughness model, Zwicker–Terhardt critical bands,
the dissonance curve of harmonic notes, shared periods), and every curve on screen is
computed from it. This lesson is captions-only for now; narration can be added later
with the same pipeline as Lessons 1–2. A literature review behind its claims is in
`lessons/harmony/README.md`.

| Scene | What the viewer sees |
|---|---|
| `H1_SmoothOrTense` | A fifth and a minor second, heard and drawn: one wave repeats neatly, the other doesn't |
| `H2_Beats` | 440 + 443 Hz add up to a beating wave; the sum-to-product identity; beat rate = \|f₁ − f₂\|, counted along with the sound |
| `H3_Roughness` | A tone slides from 1 to 150 Hz above another (wobble → roughness → two notes); the roughness curve built from two exponentials; how it stretches with pitch |
| `H4_AddingUpPartials` | Two stacks of partials; D(r) traced live from unison to the octave, its dips at 6/5, 5/4, 4/3, 3/2, 5/3, 2/1 |
| `H5_Harmonicity` | Shared period T = q/f₁ = 1/gcd; a table of repeat times; equal temperament's slightly flat fifth; the evidence and its cultural caveat |
| `H6_Recap` | The three equations side by side |

## Scenes in Lesson 5 (The Shape of Data)

The first lesson of the Topology & Geometry topic. Everything is computed from scratch in
`common/topology.py` (numpy only): Rips complexes, boundary matrices and their ranks over Z/2,
Betti numbers, and the standard column-reduction algorithm for persistence barcodes. The
interactive page runs a JavaScript port of the same algorithm in the browser.

| Scene | What the viewer sees |
|---|---|
| `T1_WhatShape` | 40 points that look like a ring; topology ignores stretching and counts pieces, loops and hollows |
| `T2_Euler` | V − E + F counted on a tetrahedron, a cube and a glued-grid torus; χ = b₀ − b₁ + b₂ |
| `T3_FromPointsToShapes` | Discs grow around the points: the Vietoris–Rips complex, with b₀ and b₁ updating live |
| `T4_BoundaryAlgebra` | Boundary matrices mod 2 for a square, then with a diagonal and two triangles; b_k = dim ker ∂_k − rank ∂_{k+1}; ∂∂ = 0 |
| `T5_Persistence` | A sweep over every scale drawing the barcode live, then the persistence diagram |
| `T5b_ShapeInAPicture` | A 5×5 brightness grid thresholded at ε: pixels as squares, light joining through corners and darkness only through edges, V − E + F = b₀ − b₁ |
| `T5c_BettiCurves` | An invented night-time image swept from dark to bright: Betti curves whose peaks mark towns, neighbourhoods and enclosed loops; b_k(ε) = bars alive at ε |
| `T5d_CountNotAverage` | Two images with the same mean brightness but different Betti curves; light-per-area regressions (Henderson et al.) and NASA Black Marble |
| `T6_Applications` | Sensor coverage without GPS (de Silva & Ghrist), loops in viral evolution (Chan, Carlsson & Rabadan), protein pockets (CASTp, TopologyNet) |
| `T7_Recap` | Count, build, compute, sweep |

## Scenes in Lesson 4 (What Music Does to Us)

The maths is in `common/mood.py`; captions are timed by `common/captions.py` (shared by
future captions-only lessons). Every study cited on screen is summarised, with its limits,
in `lessons/harmony/README.md`.

| Scene | What the viewer sees |
|---|---|
| `B1_Intro` | Three measurable features and their formulas |
| `B2_Brightness` | The spectral centroid as a balance point, sliding as upper partials grow; Lesson 2's E5 clean vs distorted; what ratings do and don't show |
| `B3_Tempo` | Tempo as a frequency; a drum beat's onset envelope; autocorrelation found by sliding the rhythm over itself; tempo and heart rate |
| `B4_Bass` | Wavelength = c/f drawn to scale; why low tones lead the beat; felt-but-unheard bass at a concert |
| `B5_Brain` | Dopamine at musical peaks; boosting and blocking it changes chills; metal fans and anger |
| `B6_Myths` | 432 vs 440 Hz in cents and in a trial; 528 Hz; binaural beats (stereo, made in the head); the Mozart effect |
| `B7_Recap` | The formulas and findings in one card |

## Scenes in Lesson 2 (The Maths of Metal)

Everything is explained with one E5 power chord, strummed and left to ring. The
strum is synthesised in `common/guitar.py` (`natural_strum`: uneven strum, slightly
detuned strings, pick and pickup position, gentle pitch drift) and the distorted
sound uses the ENGL-style amp model in `common/amps.py`. Every spectrum on screen is
computed from the audio the viewer hears. Change the amp with one line at the top of
the lesson file (`gtr.DEFAULT_AMP = amps.ENGL_STYLE`, `amps.EVH5150_STYLE` or
`amps.JCM800_STYLE`).

| Scene | What the viewer sees |
|---|---|
| `M1_CleanVsDistorted` | The E5 clean, then through the amp; a zoom showing the amp flattening the wave's peaks |
| `M2_FourierOfTheChord` | The Fourier transform, live on the clean E5: test wave, green/red product bars, a sweep that traces the spectrum (E 82, B 123, E 165 plus harmonics), then the formula |
| `M3_ClippingHarmonics` | A gain knob bends the squash curve, a pure low-E tone turns square, and odd harmonics appear; an off-centre valve bias adds even harmonics |
| `M4_PowerChords` | E + B vs E + G# through distortion: sum/difference tones land on the root's 41 Hz grid for the fifth, between the lines for the third |
| `M5_ScoopedMids` | The distorted E5's averaged spectrum reshaped live by the V-shaped EQ |
| `M6_CabSim` | Fizzy amp output, the cab's impulse response, its Fourier transform, and the multiplied result |
| `M7_Recap` | Three take-away cards |

## Interactive pages

`web/` holds the interactive version of every lesson: plain HTML/CSS/JS with live
Web Audio, no build step. See [`web/README.md`](web/README.md) for the widget kit,
and how to add a lesson. The public site is built from it into `docs/`, which GitHub
Pages serves at **https://pratikrelekar.github.io/math-in-motion/**.

```bash
python tools/export_web_assets.py   # audio, data and posters the pages use
python tools/build_site.py          # build the public site into docs/ (commit it)
python tools/build_web.py           # optional: single-file versions in web/dist/
python tools/link_portfolio.py ../pratikrelekar.github.io   # optional: refresh the portfolio's link and blurb
```

### Adding a new topic

1. Make the video: a new file in `lessons/<topic>/`, rendered with `render.py`
   (narrate it with `tools/prepare_narration.py` if you like).
2. Make the interactive page: copy `web/fourier/` to `web/<slug>/` and build its figures
   with the widget kit (`web/README.md`).
3. Register it in `web/lessons.json` (a new topic, or a lesson under an existing one).
4. `python tools/build_site.py`, then commit and push this repo. The site updates by itself.
   (Run `python tools/link_portfolio.py ../pratikrelekar.github.io` too if you want the
   portfolio's homepage blurb to mention the new lesson.)

## Install

**System packages**

| | macOS (Homebrew) | Ubuntu / Debian | Windows |
|---|---|---|---|
| FFmpeg | `brew install ffmpeg` | `sudo apt install ffmpeg` | [ffmpeg.org](https://ffmpeg.org) and add to PATH |
| LaTeX (for formulas) | `brew install --cask mactex-no-gui` | `sudo apt install texlive texlive-latex-extra texlive-fonts-extra dvisvgm` | [MiKTeX](https://miktex.org) |
| Pango (for text) | `brew install pango pkg-config` | `sudo apt install libpango1.0-dev pkg-config` | included with the wheel |

The captions use the free **Inter** font ([Google Fonts](https://fonts.google.com/specimen/Inter)).
To use another font, change `FONT` in `common/style.py`.

**Python** (3.10+ recommended):

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Render

Run these from the repo root.

```bash
# interactive preview window (fast iteration)
manimgl lessons/fourier/fourier_sound.py S3_FrequencyDetector

# write one scene to videos/
manimgl lessons/fourier/fourier_sound.py S3_FrequencyDetector -w -l        # 480p draft
manimgl lessons/fourier/fourier_sound.py S3_FrequencyDetector -w --hd      # 1080p

# all scenes, stitched into one video with sound → media/fourier_sound/high/fourier_sound_full.mp4
python render.py lessons/fourier/fourier_sound.py --quality high

# on a Linux server with no screen
python render.py lessons/fourier/fourier_sound.py --headless

# re-render one scene, then re-stitch without rendering the rest
python render.py lessons/metal/maths_of_metal.py --scenes M3_ClippingHarmonics --no-concat
python render.py lessons/metal/maths_of_metal.py --stitch-only
```

Rendering is GPU-accelerated (OpenGL). A draft scene takes seconds on a laptop with a GPU,
but minutes on a machine that has to draw on the CPU.

## Narration (your own voice)

1. Record one file per scene (phone voice memos are fine), named as in
   `tools/narration_map.py` (`L1_scene1.m4a` … `L2_scene7.m4a`), with a couple of
   seconds of silence at the start.
2. Process them:

   ```bash
   pip install pocketsphinx           # offline speech aligner (model included)
   python tools/prepare_narration.py path/to/recordings/
   ```

   This cleans the voice (rumble filter, de-noise, gate, de-ess, compression,
   two-pass loudness normalisation to -16 LUFS), force-aligns each recording to
   its script, and cuts it into one clip per caption in `assets/narration/`.
   Check `assets/narration/report.txt` to see which words landed in which clip.
3. Render as usual. Each caption plays its clip and the scene waits for the
   sentence to finish; `render.py` then rebuilds every scene's soundtrack with
   the voice on top and music/tones ducked about 10 dB while you speak.

To narrate a new lesson, add its recordings to `tools/narration_map.py`: the
script text (numbers spelled out, `{a|b}` for alternative readings) and the
first words of the sentence that goes with each caption.

## Project layout

```
common/
  style.py     palette, fonts, axes/curve/bar helpers, LessonScene base class (captions, title cards)
  signals.py   the maths: Tone, synth(), match_score() (= Fourier transform at one frequency), EQ curves
  audio.py     makes .wav files: tones, glides, band-limited noise, real FFT filtering
  guitar.py    synthetic electric guitar: strings, natural strum, simple amp, cab impulse response, room
  amps.py      oversampled valve-amp models: JCM800-, 5150- and ENGL-style
  consonance.py  beats, roughness (Sethares / Plomp-Levelt), critical bands, dissonance curves, shared periods
  mood.py      spectral centroid, drum patterns, onset envelopes, autocorrelation tempo, wavelength, cents, binaural
  captions.py  ReadingScene: captions that stay up long enough to read, for lessons without narration
  topology.py  Rips complexes, boundary matrices over Z/2, Betti numbers, persistence barcodes,
               thresholded images (cubical complexes), Betti curves, an invented night-lights image
lessons/
  fourier/fourier_sound.py
  metal/maths_of_metal.py
  harmony/why_notes_clash.py   (+ README.md: the literature review behind Lessons 3 and 4)
  mood/what_music_does.py
  topology/shape_of_data.py
  _template/new_concept.py   copy this to start a new concept
render.py      render all scenes of a lesson, mix voice + music, and stitch them
tools/         narration pipeline (narration_map.py, prepare_narration.py),
               export_web_assets.py, build_site.py, link_portfolio.py, build_web.py
web/           interactive pages: hub, lessons, shared widget kit (mim.css / mim.js)
docs/          the published website (built from web/ by tools/build_site.py; served by GitHub Pages)
assets/audio/  generated .wav files (created on render)
assets/narration/  processed voice clips + manifest.json (created by tools/prepare_narration.py)
```

## Adding a new concept

1. `cp -r lessons/_template lessons/<concept>` and rename the file.
2. Put the maths in `common/` (or a new module) so you can test it without rendering.
3. Write one `LessonScene` subclass per beat. Use `self.caption()` for the plain-language
   story and `ValueTracker` + `always_redraw` for anything the viewer should watch change.
4. `python render.py lessons/<concept>/<file>.py`

## The interactive site

The pages in `web/` are that site: one per lesson, each with the video on top and
interactive figures below, plus a hub page linking them. `tools/build_site.py` turns
them into `docs/`, which GitHub Pages serves (Settings → Pages → Deploy from a branch →
`main`, `/docs`).

## ManimGL 1.7 gotchas (already handled here)

* `Text(..., color=X)` and `Dot(..., color=X)` ignore the colour. Use `.set_color(X)`
  (the `txt()` and `dot()` helpers do this).
* Without `-w`, `manimgl` opens a preview window and waits for you after the scene. Use `-w` (or `render.py`) for batch renders.
* On Python 3.13, install `audioop-lts` or sound mixing fails on import.
* Build busy curves from numpy arrays with `curve_from_samples` (vectorised `axes.c2p`)
  instead of `axes.get_graph`, and update bars in place (`Bars.set_data`) instead of
  recreating them every frame.

## Credits and licence

Code: MIT (see `LICENSE`). Built on [ManimGL](https://github.com/3b1b/manim) (MIT)
and [PocketSphinx](https://github.com/cmusphinx/pocketsphinx). The amp models are
named "5150-style", "JCM800-style" and "ENGL-style" to describe the character they
approximate; they are not affiliated with or endorsed by those brands.
