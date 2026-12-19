#!/usr/bin/env python3
"""
Build the public website into docs/, which GitHub Pages serves at
https://pratikrelekar.github.io/math-in-motion/

    python tools/build_site.py

Driven by web/lessons.json. Run it again after adding a lesson or topic, then commit docs/.

  docs/index.html            the series hub, in the portfolio's look (frame from web/site_template.html)
  docs/shared/               the widget kit (mim.css, mim.js)
  docs/<slug>/               each lesson page with its assets
  docs/<slug>/videos/        each lesson's video, copied from the render in media/ when present
  docs/.nojekyll             tells GitHub Pages to serve the files as they are

The hub borrows /style.css and /app.js from the portfolio, which lives on the same domain,
so the series always matches the rest of the site.
"""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
DOCS = ROOT / "docs"
HOME_URL = "/"                      # the portfolio's home page
NAV_LABEL = "Math in Motion"
esc = html.escape


def owner() -> str:
    t = (WEB / "site_template.html").read_text()
    i = t.find('class="brand"')
    return t[t.find(">", i) + 1:t.find("<", i)].strip() if i >= 0 else "Home"


def lesson_page(s: str) -> str:
    """Add the portfolio's home to the breadcrumb; the hub stays at ../index.html."""
    crumbs = (f'<span class="crumbs"><a href="{HOME_URL}">{esc(owner())}</a>'
              f'<span class="sep" aria-hidden="true">/</span><a href="../index.html">{NAV_LABEL}</a></span>')
    return s.replace(f'<a href="../index.html">{NAV_LABEL}</a>', crumbs, 1)


def copy_lessons(reg: dict):
    shutil.copytree(WEB / "shared", DOCS / "shared", dirs_exist_ok=True)
    for topic in reg["topics"]:
        for les in topic["lessons"]:
            if les.get("status") == "soon":
                continue
            slug = les["slug"]
            shutil.copytree(WEB / slug, DOCS / slug, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("videos"))
            page = DOCS / slug / "index.html"
            page.write_text(lesson_page(page.read_text()))
            target = DOCS / slug / "videos" / les["video_file"]
            source = ROOT / les.get("video_source", "")
            if les.get("video_source") and source.is_file():
                target.parent.mkdir(exist_ok=True)
                if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
                    shutil.copy2(source, target)
                    print(f"  video  {target.relative_to(ROOT)}")
            elif not target.exists():
                print(f"  ! no video for {slug}: render it, or put the file at {target.relative_to(ROOT)}")


def hub_main(reg: dict) -> str:
    s = reg["series"]
    out = ['<main class="shell main">',
           '<p class="eyebrow">Explainer series</p>',
           f'<h1 class="page-title">{esc(s["title"])}</h1>',
           f'<p class="lead">{esc(s["tagline"])} {esc(s["intro"])}</p>']
    for topic in reg["topics"]:
        out.append(f'<section class="section mim-topic" id="{esc(topic["id"])}">')
        out.append(f'<h2 class="section-heading">{esc(topic["title"])}</h2>')
        if topic.get("blurb"):
            out.append(f'<p class="section-desc">{esc(topic["blurb"])}</p>')
        for les in topic["lessons"]:
            if les.get("status") == "soon":                 # announced, not built yet: no links
                out.append(
                    '<article class="feature mim-lesson mim-soon">'
                    '<div class="mim-thumb" aria-hidden="true"><span>In production</span></div>'
                    '<div>'
                    f'<span class="meta">{"Lesson " + str(les["number"]) + " · " if les.get("number") else ""}Coming soon</span>'
                    f'<h3>{esc(les["title"])}</h3>'
                    f'<p>{esc(les["summary"])}</p>'
                    + (f'<p class="small-note">{esc(les["includes"])}</p>' if les.get("includes") else "") +
                    '</div></article>')
                continue
            href = f'{les["slug"]}/'
            out.append(
                '<article class="feature mim-lesson">'
                f'<a class="mim-thumb" href="{href}" tabindex="-1" aria-hidden="true">'
                f'<img src="{les["slug"]}/assets/poster.jpg" alt="" loading="lazy" width="1280" height="720"></a>'
                '<div>'
                f'<span class="meta">Lesson {les["number"]} · Video + interactive</span>'
                f'<h3><a href="{href}">{esc(les["title"])}</a></h3>'
                f'<p>{esc(les["summary"])}</p>'
                f'<p class="small-note">{esc(les["includes"])}</p>'
                f'<div class="socials"><a href="{href}">Watch and play →</a>'
                f'<a href="{esc(s["repo"])}" target="_blank" rel="noopener noreferrer">Code ↗</a></div>'
                '</div></article>')
        out.append('</section>')
    if reg.get("coming_next"):
        out.append('<section class="section"><h2 class="section-heading">Coming next</h2>'
                   f'<p class="section-desc">{esc(reg["coming_next"])}</p></section>')
    out.append('<p class="small-note">Animations made with <a href="https://github.com/3b1b/manim" target="_blank" '
               'rel="noopener noreferrer">Manim</a>, the open-source library created by Grant Sanderson (3Blue1Brown).</p>')
    out.append('</main>')
    return "\n".join(out)


def write_hub(reg: dict):
    frame = (WEB / "site_template.html").read_text()
    frame = frame[frame.index("-->") + 3:].lstrip()          # drop the explanatory comment
    (DOCS / "index.html").write_text(frame.replace("<!-- MAIN -->", hub_main(reg)))


def main():
    reg = json.loads((WEB / "lessons.json").read_text())
    DOCS.mkdir(exist_ok=True)
    (DOCS / ".nojekyll").write_text("")
    copy_lessons(reg)
    write_hub(reg)
    n = sum(1 for t in reg["topics"] for l in t["lessons"] if l.get("status") != "soon")
    print(f"✔ built docs/ with {n} lessons. Commit it; GitHub Pages serves it at /math-in-motion/")


if __name__ == "__main__":
    main()
