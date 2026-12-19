# Math in Motion

The hidden maths behind everyday technology, animated. Each lesson is a captioned
video made with 3Blue1Brown's [ManimGL](https://github.com/3b1b/manim) plus an
interactive page where readers can hear and play with the idea themselves.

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
| `lessons/chaos/why_forecasts_run_out.py` | Dynamical systems and chaos: the Lorenz equations, Lyapunov exponents, the forecast horizon, ensembles, the logistic map | ① why weather forecasts run out at about two weeks ② ensemble probabilities for farm decisions ③ weather versus climate ④ May's insect-population model |
| `lessons/calculus/getting_infinitely_close.py` | Limits: the ε–δ definition, limits of sequences, functions and averages, Newton's method, series, limits at infinity, long-run stability | ① 0/0 and speed at an instant ② how calculators stop at 16 digits ③ Big-O and how programs scale ④ the Millennium Bridge's crowd-driven sway |
| `lessons/calculus/slope_at_an_instant.py` | Derivatives: the limit definition, power and chain rules, velocity and acceleration, marginal analysis, image gradients, gradient descent and back-propagation | ① what an IMU measures ② where profit peaks (MR = MC) ③ edge detection ④ how neural networks learn |
| `lessons/calculus/adding_up_infinity.py` | Integrals: Riemann sums, the fundamental theorem, probability densities, degree-days, double integration, integral control, Monte Carlo integration | ① energy from power and the rocket equation ② rainfall odds and growing degree-days ③ inertial-navigation drift ④ PID control ⑤ the rendering equation |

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

## Scenes in Lesson 9 (Getting Infinitely Close)

`python render.py lessons/calculus/getting_infinitely_close.py --quality high` renders these in order and joins them into `getting_infinitely_close_full.mp4`. Captions only.

| Scene | What it shows |
|---|---|
| `L1_Halfway` | Halfway to a wall, again and again: 1/2 + 1/4 + … → 1 |
| `L2_ZeroOverZero` | sin(x)/x at 0 is 0/0, yet its values close in on 1; the ε–δ band and window |
| `L3_Instant` | Average speed over a shrinking window, (s(1+h) − s(1))/h = 2 + h → 2 |
| `L4_Newton` | √2 by Newton's method: correct digits double until all 16 are right |
| `L5_Series` | The series for eˣ cut off below the last stored digit; fdlibm's fitted polynomial |
| `L6_BigO` | n² against n log n for a billion items: 32 years against 30 seconds; Big-O as a limit |
| `L7_LongRun` | Settle, approach, or grow; the Millennium Bridge, where walkers add negative damping past ~165 people |
| `L8_Recap` | The lesson in six lines |

## Scenes in Lesson 10 (The Slope at an Instant)

| Scene | What it shows |
|---|---|
| `D1_Slopes` | A tangent slides along a curve and its slope draws the derivative; zero slope at the peak |
| `D2_Rules` | The limit definition; the power rule from (x+h)³; the chain rule as nudges that multiply |
| `D3_Motion` | A lift's height, velocity and acceleration; what an IMU's accelerometers and gyroscopes measure |
| `D4_Marginal` | Revenue and cost curves with tangents; profit peaks where MR = MC (750 units) |
| `D5_Edges` | A row of pixels across Pompeii coins, its derivative spikes, and the gradient-magnitude image |
| `D6_Descent` | Contours of a two-weight error, the gradient, gradient descent, and a step size that overshoots |
| `D7_Backprop` | Forward and backward passes through a network; a 1-16-1 network fitting 40 noisy points |
| `D8_Recap` | The lesson in six lines |

## Scenes in Lesson 11 (Adding Up Infinity)

| Scene | What it shows |
|---|---|
| `I1_Slices` | Midpoint rectangles under a curve, 4 to 128 strips, converging on the integral |
| `I2_Fundamental` | The area under v = 2t traces t²; the fundamental theorem of calculus |
| `I3_Energy` | A day of household power and its kWh; the rocket equation from adding up kicks |
| `I4_Rain` | Monthly rainfall as a gamma curve; probabilities of ranges as areas |
| `I5_Warmth` | Growing degree-days: warmth above a base temperature, added up over a season |
| `I6_Drift` | A 0.01 m/s² accelerometer error integrated twice: 18 m after a minute |
| `I7_Control` | A thermostat with and without an integral term; PID |
| `I8_Rendering` | The rendering equation and Monte Carlo renders at 1, 4, 16 and 256 samples per pixel |
| `I9_Recap` | The lesson in seven lines |

## Scenes in Lesson 6 (Why Forecasts Run Out)

The first lesson of the Dynamical Systems & Chaos topic. The maths is in `common/chaos.py`
(numpy only): the Lorenz system stepped with fourth-order Runge–Kutta, the largest Lyapunov
exponent by the twin-run method (it measures 0.90 to 0.91; the accepted value is about 0.906),
the forecast horizon, ensembles and the logistic map. The interactive page runs the same
maths in the browser.

| Scene | What the viewer sees |
|---|---|
| `W1_Forecasts` | Farm decisions at different distances ahead (spray, irrigate, sow, choose a crop) against the ~2-week ceiling of day-by-day forecasts |
| `W2_Stepping` | A weather model as a dynamical system: state, dx/dt = f(x), Euler steps along a flow |
| `W3_Lorenz` | Lorenz's three equations and the attractor traced point by point |
| `W4_Butterfly` | Two runs 10⁻⁶ apart, together then apart; the log of the gap climbing at slope λ ≈ 0.9 |
| `W5_Horizon` | T = (1/λ) ln(tolerance / error) as bars; ln 10/λ per tenfold; Zhang et al. (2019): ~10 days now, ~2 weeks at best |
| `W6_Ensembles` | 40 nudged runs fanning out; the share in each lobe becomes a probability that fades to climatology |
| `W7_Climate` | Two far-apart starts, different paths, identical statistics; seasonal outlooks |
| `W8_Logistic` | May's x → r x (1 − x): settling, 2- and 4-cycles, chaos; the bifurcation diagram and 3.5699… |
| `W9_Recap` | The lesson in five lines |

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
| `M2b_LiveSpectrum` | The short-time Fourier transform: a sliding Hann window, the formula, and leakage with and without the taper |
| `M3_ClippingHarmonics` | A gain knob bends the squash curve, a pure low-E tone turns square, and odd harmonics appear; an off-centre valve bias adds even harmonics |
| `M3b_WhyOdd` | Proof that an odd squash curve keeps only odd harmonics; the tanh power series; a square wave built term by term; bias and 2f; aliasing vs oversampling, with sound |
| `M4_PowerChords` | E + B vs E + G# through distortion: sum/difference tones land on the root's 41 Hz grid for the fifth, between the lines for the third |
| `M4b_WhereTonesLand` | Intermodulation m f1 + n f2; the fifth's products on one 41.2 Hz family, the third's off it; equal temperament; Herbst (2019) listener ratings |
| `M5_ScoopedMids` | The distorted E5's averaged spectrum reshaped live by the V-shaped EQ |
| `M6_CabSim` | Fizzy amp output, the cab's impulse response, its Fourier transform, and the multiplied result |
| `M6b_Biquads` | The biquad difference equation and transfer function; Audio EQ Cookbook peaking coefficients; a tone stack whose dB curves add as the mids are scooped |
| `M6c_InSymbols` | The lesson in five equations |
| `M7_Recap` | Three take-away cards |




## Credits and licence

Code: MIT (see `LICENSE`). Built on [ManimGL](https://github.com/3b1b/manim) (MIT)
and [PocketSphinx](https://github.com/cmusphinx/pocketsphinx). The amp models are
named "5150-style", "JCM800-style" and "ENGL-style" to describe the character they
approximate; they are not affiliated with or endorsed by those brands.
