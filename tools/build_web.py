#!/usr/bin/env python3
"""
Bundle each web page into ONE self-contained HTML file (CSS, JS, audio and
poster images inlined) in web/dist/. Handy for previews, for emailing a
lesson, or for hosting with zero folder structure.

    python tools/build_web.py

Videos are not inlined (too big): dist pages look for them in videos/ next to
the HTML file, and show a friendly placeholder if they are missing.
"""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
DIST = WEB / "dist"
PAGES = {"index.html": "index.html", "fourier/index.html": "fourier.html", "metal/index.html": "metal.html"}
LINKS = {"../index.html": "index.html", "../fourier/index.html": "fourier.html", "../metal/index.html": "metal.html",
         "fourier/index.html": "fourier.html", "metal/index.html": "metal.html"}


def data_uri(path: Path) -> str:
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}[path.suffix.lower()]
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def bundle(src: Path) -> str:
    html, base = src.read_text(), src.parent

    def css(m):
        return "<style>\n" + (base / m.group(1)).resolve().read_text() + "\n</style>"

    def js(m):
        return "<script>\n" + (base / m.group(1)).resolve().read_text().replace("</script", "<\\/script") + "\n</script>"

    html = re.sub(r'<link rel="stylesheet" href="((?:\.\./)?shared/[^"]+)">', css, html)
    html = re.sub(r'<script src="((?:\.\./)?(?:shared|assets)/[^"]+|assets/[^"]+)"></script>', js, html)
    html = re.sub(r'(poster|src)="((?:[a-z]+/)?assets/[^"]+\.(?:jpg|png))"',
                  lambda m: f'{m.group(1)}="{data_uri((base / m.group(2)).resolve())}"', html)
    for a, b in LINKS.items():
        html = html.replace(f'href="{a}"', f'href="{b}"')
    html = html.replace('src="videos/', 'src="videos/')
    return html


def main():
    DIST.mkdir(exist_ok=True)
    for src, name in PAGES.items():
        out = DIST / name
        out.write_text(bundle(WEB / src))
        print(f"  {out.relative_to(ROOT)}  ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
