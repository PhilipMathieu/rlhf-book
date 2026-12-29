#!/usr/bin/env python
"""Export a training-library note to standalone HTML.

Usage (from the repo root):

    uv run --with markdown python notes/training-library/scripts/export_html.py \\
        notes/training-library/<paper>.md [-o notes/training-library/html/<paper>.html]

Renders tables and footnotes, and embeds figures in the page, so the output is
one self-contained file in html/ (gitignored).
"""

from __future__ import annotations

import argparse
import base64
import pathlib
import re
import sys

import markdown

HERE = pathlib.Path(__file__).resolve().parent
ROOT_DIR = HERE.parent  # notes/training-library/

STYLE = """
body{margin:0;background:#fff;color:#111;font:16px/1.6 Georgia,serif}
main{max-width:46rem;margin:0 auto;padding:3rem 1.25rem 6rem}
h1{font-size:2rem;line-height:1.15;margin:0 0 .5rem}
h2{font-size:1.35rem;margin-top:2.5rem;border-top:1px solid #ddd;padding-top:1rem}
table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem;font-variant-numeric:tabular-nums}
th,td{border:1px solid #ddd;padding:.35rem .55rem;text-align:left;vertical-align:top}
td:last-child a{white-space:nowrap}
img{max-width:100%;height:auto}
figcaption,.fig-missing{font-size:.85rem;color:#555;margin-top:.4rem}
figure{margin:1.5rem 0}
a{color:#1240e0}
code,pre{font-family:ui-monospace,Menlo,monospace;font-size:.9em}
pre{background:#f5f5f5;padding:.8rem;overflow-x:auto}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{style}</style></head>
<body><main>{body}</main></body></html>
"""

IMG_RE = re.compile(r'<img([^>]*?)src="([^"]+)"([^>]*)>')
TITLE_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.S)


def inline_figures(html: str, base: pathlib.Path) -> str:
    """Embed local images as data URIs; say so visibly when one is missing."""

    def repl(m: re.Match) -> str:
        before, src, after = m.groups()
        if re.match(r"https?:|data:", src):
            return m.group(0)
        path = base / src
        if not path.is_file():
            return f'<p class="fig-missing">Figure not built: <code>{src}</code></p>'
        alt = re.search(r'alt="([^"]*)"', before + after)
        kind = "svg+xml" if path.suffix == ".svg" else path.suffix[1:]
        data = base64.b64encode(path.read_bytes()).decode()
        return (f'<figure><img{before}src="data:image/{kind};base64,{data}"{after}>'
                f"<figcaption>{alt.group(1) if alt else path.stem}</figcaption></figure>")

    return IMG_RE.sub(repl, html)


def absolute_links(html: str, base: pathlib.Path) -> str:
    """Point relative links at the repo files, since html/ is one level down."""
    return re.sub(r'href="(?!https?:|#|mailto:)([^"#]+)',
                  lambda m: f'href="{(base / m.group(1)).resolve().as_uri()}', html)


def export(md_path: pathlib.Path, out_path: pathlib.Path) -> None:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables", "footnotes", "md_in_html"])
    body = absolute_links(inline_figures(body, md_path.parent), md_path.parent)
    m = TITLE_RE.search(body)
    title = (m.group(1).strip() if m else md_path.stem).replace("<br>", " ")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        TEMPLATE.format(title=title, style=STYLE, body=body), encoding="utf-8"
    )
    print(f"wrote {out_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("md", type=pathlib.Path, help="paper note .md to export")
    ap.add_argument(
        "-o", "--out", type=pathlib.Path, default=None,
        help="output .html (default: html/<stem>.html next to the notes)",
    )
    args = ap.parse_args()
    md = args.md.resolve()
    if not md.is_file():
        sys.exit(f"not found: {md}")
    out = args.out or (ROOT_DIR / "html" / (md.stem + ".html"))
    export(md, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
