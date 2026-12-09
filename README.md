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



## Credits and licence

Code: MIT (see `LICENSE`). Built on [ManimGL](https://github.com/3b1b/manim) (MIT)
and [PocketSphinx](https://github.com/cmusphinx/pocketsphinx). The amp models are
named "5150-style", "JCM800-style" and "ENGL-style" to describe the character they
approximate; they are not affiliated with or endorsed by those brands.
