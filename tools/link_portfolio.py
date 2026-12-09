#!/usr/bin/env python3
"""
Point the portfolio (pratikrelekar.github.io) at the series, which this repo publishes itself.

    python tools/link_portfolio.py ../pratikrelekar.github.io

Driven by web/lessons.json. Safe to run again after adding a lesson (it refreshes the homepage blurb):

  every top-level page   a "Math in Motion" nav link to /math-in-motion/ (added once, before About)
  index.html             a homepage section       } between <!-- math-in-motion:... --> markers
  projects.html          an entry for the code    } (edit outside them freely)
  math-in-motion.html    a redirect to /math-in-motion/, so older links keep working

The lessons themselves are NOT copied: they live in this repo's docs/ folder (tools/build_site.py).
If the portfolio still has an old math-in-motion/ folder from the earlier setup, the script tells you
to delete it, because it would clash with this repo's pages at the same address.
"""
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
HUB = "/math-in-motion/"
OLD_HUB = "math-in-motion.html"
NAV_LABEL = "Math in Motion"
esc = html.escape


def markers(name: str):
    return f"<!-- math-in-motion:{name}:start -->", f"<!-- math-in-motion:{name}:end -->"


def put_between(text: str, name: str, block: str, insert_at) -> str:
    a, b = markers(name)
    wrapped = f"{a}{block}{b}"
    if a in text and b in text:
        return re.sub(re.escape(a) + r".*?" + re.escape(b), lambda m: wrapped, text, flags=re.S)
    i = insert_at(text)
    return text[:i] + wrapped + text[i:]


ABOUT_LINK = re.compile(r'(<a(?=[^>]*href="about\.html")[^>]*>About</a>)')


def add_nav(text: str) -> str:
    text = text.replace(f'href="{OLD_HUB}"', f'href="{HUB}"')          # from the earlier setup
    nav = re.search(r"<nav[^>]*data-links[^>]*>.*?</nav>", text, re.S)
    if not nav or f'href="{HUB}"' in nav.group(0):
        return text
    link = f'<a href="{HUB}">{NAV_LABEL}</a>'
    new_nav = ABOUT_LINK.sub(lambda m: link + m.group(1), nav.group(0), count=1)
    if new_nav == nav.group(0):
        new_nav = nav.group(0).replace("</nav>", link + "</nav>")
    return text[:nav.start()] + new_nav + text[nav.end():]


def homepage_block(reg: dict) -> str:
    s = reg["series"]
    done = [(t, l) for t in reg["topics"] for l in t["lessons"] if l.get("status") != "soon"]
    n = len(done)
    mid = lambda t: t[0].lower() + t[1:] if t.startswith("The ") else t   # noqa: E731
    topics = ", ".join(dict.fromkeys(mid(t["title"]) for t, _ in done))
    latest = done[-1][1]["title"]
    return ('<section class="section"><h2 class="section-heading">Math in Motion</h2>'
            f'<article class="feature"><span class="meta">{esc(s["tags"])}</span>'
            f'<h3>{esc(s["tagline"])}</h3>'
            f'<p>A growing series of narrated videos and interactive explainers you can hear and play with. '
            f'{n} lesson{"s" if n != 1 else ""} so far, on {esc(topics)}. Latest: {esc(latest)}.</p>'
            f'<a class="textlink" href="{HUB}">Watch and play →</a></article></section>')


def projects_block(reg: dict) -> str:
    s = reg["series"]
    return ('<article class="feature"><span class="meta">Open source · Python · ManimGL · Web Audio</span>'
            f'<h3>{esc(s["title"])}</h3>'
            '<p>Narrated, animated explainers of the maths behind everyday technology, each paired with an interactive page. '
            'Includes a synthetic guitar and oversampled valve-amp models, an offline narration pipeline that force-aligns '
            'recorded voice to the animation, and a dependency-free widget kit for live audio in the browser.</p>'
            f'<div class="socials"><a href="{HUB}">Lessons</a>'
            f'<a href="{esc(s["repo"])}" target="_blank" rel="noopener noreferrer">Code ↗</a></div></article>')


REDIRECT = ('<!doctype html><meta charset="utf-8"><title>Math in Motion</title>'
            f'<link rel="canonical" href="{HUB}"><meta http-equiv="refresh" content="0; url={HUB}">'
            f'<p><a href="{HUB}">Math in Motion</a></p>\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", type=Path, help="path to the portfolio repo (folder containing index.html)")
    site = ap.parse_args().site.resolve()
    if not (site / "index.html").exists() or not (site / "projects.html").exists():
        raise SystemExit(f"{site} doesn't look like the portfolio (needs index.html and projects.html)")
    reg = json.loads((WEB / "lessons.json").read_text())
    for page in sorted(site.glob("*.html")):
        if page.name == OLD_HUB:
            continue
        t = page.read_text()
        t2 = add_nav(t)
        if page.name == "index.html":
            anchor = '<section class="section"><h2 class="section-heading">Selected industry project'
            t2 = put_between(t2, "home", homepage_block(reg),
                             lambda x: x.find(anchor) if anchor in x else x.rindex("</main>"))
        if page.name == "projects.html":
            t2 = put_between(t2, "projects", projects_block(reg), lambda x: x.rindex("</main>"))
        if t2 != t:
            page.write_text(t2)
            print(f"  edited {page.name}")
    (site / OLD_HUB).write_text(REDIRECT)
    print(f"  wrote  {OLD_HUB} (redirect to {HUB})")
    if (site / "math-in-motion").is_dir():
        print("  ! delete the old math-in-motion/ folder from the portfolio: this repo now serves that address")
    print("✔ portfolio linked to", HUB)


if __name__ == "__main__":
    main()
