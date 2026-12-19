# Interactive pages

Each lesson has a page in the style of [MLU-Explain](https://mlu-explain.github.io/):
the narrated video at the top, then the same ideas as instruments readers can play
with, many with live sound (Web Audio, so nothing to install).

```
web/
  lessons.json        the registry: series info, topics, lessons (drives every hub)
  site_template.html  header and footer of the public hub (portfolio look)
  index.html          stand-alone hub for this repo (lesson list generated from lessons.json)
  shared/mim.css      design tokens + instrument styling (shared by every page)
  shared/mim.js       widget kit: canvas plots, sliders, FFT, filters, audio helpers
  fourier/index.html  Lesson 1 (videos/lesson-1-fourier.mp4 goes in fourier/videos/)
  metal/index.html    Lesson 2 (videos/lesson-2-metal.mp4 goes in metal/videos/)
  harmony/index.html  Lesson 3 (videos/lesson-3-harmony.mp4 goes in harmony/videos/); equations typeset with KaTeX
  mood/index.html     Lesson 4 (videos/lesson-4-mood.mp4 goes in mood/videos/); reuses metal/assets/audio.js
  shape-of-data/index.html  Lesson 5 (videos/lesson-5-shape-of-data.mp4); persistence computed in the browser
  forecasts/index.html      Lesson 6 (videos/lesson-6-forecasts.mp4); Lorenz runs, ensembles and the logistic map computed in the browser
  shared/katex/       KaTeX 0.16 (MIT licence), kept locally so equations render offline
  metal/assets/       audio + data exported from Python (tools/export_web_assets.py)
```

No build step and no frameworks: plain HTML, CSS and JavaScript. Fonts come from
jsDelivr; everything else is local. To typeset equations on a page, load
`shared/katex/katex.min.css` and `.js` and write TeX inside `<span class="tex">` (inline) or
`<span class="texd">` (display), as in `harmony/index.html`.

## Publish (GitHub Pages)

This repo publishes itself at **https://pratikrelekar.github.io/math-in-motion/**,
the same domain as the portfolio:

```bash
python tools/build_site.py
git add -A && git commit -m "Update Math in Motion" && git push
```

`build_site.py` reads `web/lessons.json` and writes `docs/`:

* `docs/index.html`, the series hub, lessons grouped by topic, in the portfolio's look
  (its frame is `web/site_template.html`, copied from the portfolio's header and footer;
  it loads the portfolio's `/style.css` and `/app.js`)
* each lesson page, its assets and its video, plus the shared widget kit
* `docs/.nojekyll`

One-time setup: Settings → Pages → *Deploy from a branch*, branch `main`, folder `/docs`.

The portfolio only links here. `python tools/link_portfolio.py ../pratikrelekar.github.io`
keeps its nav link, homepage section and Projects entry pointing at `/math-in-motion/`
(between `<!-- math-in-motion:... -->` markers) and leaves `math-in-motion.html` there as a
redirect for old links.

Videos come from the `video_source` paths in `lessons.json` (your 1080p renders). To
use YouTube instead, replace the lesson page's `<video>…</video>` with:

```html
<iframe src="https://www.youtube-nocookie.com/embed/VIDEO_ID" title="Lesson video"
        allow="accelerometer; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
```

If your repo is not `github.com/pratikrelekar/math-in-motion`, change `repo` in
`lessons.json` and `REPO_URL` near the bottom of each lesson page.

## Add a new lesson

1. Copy `fourier/` to a new folder, keep the `<head>`, top bar, video block and footer,
   and replace the sections in `<main>`.
2. Each interactive figure is a `<figure class="inst">` with a `.scope` (dark
   panel with canvases) and a `.controls` strip (sliders, buttons). Wire it up with
   the kit in `shared/mim.js`:
   * `new MIM.Plot(canvas, {x:[…], y:[…]})` then `.clear().axes().line(xs, ys, MIM.C.signal)`
   * `MIM.slider("id", {fmt, map, onInput})` binds a range input and its `<output>`
   * `MIM.playButton(button, () => { …start sound…; return stopFn })`: one sound at a time
   * `MIM.fft`, `MIM.biquadMag`, `MIM.makeCurve` (wave-shaper), `MIM.drawAnalyser` (live spectrum)
3. Add it to `web/lessons.json`: under an existing topic, or as a new topic
   (`{"id", "title", "blurb", "lessons": [...]}`). A lesson with `"status": "soon"` is
   listed on the hub as "In production" with no links, until you remove that field. The hub pages, homepage section and
   lesson numbering all come from this file.
4. `python tools/export_web_assets.py` if the lesson needs audio/data from Python, then
   `python tools/build_site.py` and commit.
5. Colours keep their meaning across lessons: `signal` (what we measured), `probe`
   (the test/tool), `pos`/`neg` (adds/subtracts, kept/removed), `trace` (results).
   Colour pairs used together were checked for colour-blind separation.

## Single-file versions

`python tools/build_web.py` writes `web/dist/index.html`, `fourier.html` and
`metal.html`, each with CSS, JS, audio and images inlined: handy for previews or
for sending a lesson to someone as one file.
