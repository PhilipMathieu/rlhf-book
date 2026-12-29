#!/usr/bin/env python
"""Fetch a paper and cross-reference it against the whole course.

    uv run python notes/training-library/scripts/ingest.py <arxiv-url> --slug tulu3 \
        [--alias "Tulu 3"] [--with C1=2512.13607] [--page CARD=https://...]
    uv run python notes/training-library/scripts/ingest.py --refetch tulu3

--with    another paper the note is *about* (an earlier version of the model)
--context a paper needed only for background (base-model report)
--page    a web page or raw README (model card, dataset card)
--post    KEY=URL: a blog post that is the main source, when there is no paper
--date    publication date of that post, YYYY-MM-DD
--text    KEY=FILE: use this saved text for a page that cannot be fetched
--drop    remove a source by its key

Once data/<slug>.json exists, the URL can be left out to change other sources.

Writes data/<slug>.json (tracked: pinned sources), sources/<slug>/<KEY>.txt and
<KEY>.pdf (ignored: page-tagged text, and the PDF for its figures) and sources/<slug>/dossier.md (ignored: what the
course already says). Needs pdftotext (brew install poppler).
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

import common as c

MIN_PAGE_CHARS = 300  # less than this is an empty shell, not a page
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "paper-notes/1.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


class _Text(HTMLParser):
    """Visible text of a web page; script and style contents dropped."""

    def __init__(self) -> None:
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        self.skip += tag in ("script", "style")

    def handle_endtag(self, tag):
        self.skip -= tag in ("script", "style") and self.skip > 0
        self.out.append(" " if tag in ("a", "b", "i", "em", "strong", "span", "code") else "\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def visible_text(raw: str) -> str:
    if not re.search(r"<html|<!doctype html", raw[:2000], re.I):
        return raw
    parser = _Text()
    parser.feed(raw)
    return re.sub(r"\s*\n\s*", "\n", "".join(parser.out)).strip()


def arxiv_id(text: str) -> tuple[str, str | None]:
    m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", text)
    if not m:
        sys.exit(f"no arXiv id in {text!r}; use --page KEY=URL for non-arXiv sources")
    return m.group(1), m.group(2)


def resolve(ref: str, role: str) -> dict:
    ident, version = arxiv_id(ref)
    feed = ET.fromstring(get(f"https://export.arxiv.org/api/query?id_list={ident}"))
    entry = feed.find("a:entry", ATOM)
    if entry is None or entry.find("a:title", ATOM) is None:
        sys.exit(f"arXiv has no entry for {ident}")
    latest = re.search(r"v\d+$", entry.findtext("a:id", "", ATOM)).group(0)
    return {
        "role": role, "arxiv": ident, "version": version or latest,
        "title": " ".join(entry.findtext("a:title", "", ATOM).split()),
        "published": entry.findtext("a:published", "", ATOM)[:10],
    }


def fetch_text(slug: str, key: str, src: dict) -> None:
    out = c.SOURCES / slug / f"{key}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    if src.get("arxiv"):
        pdf = get(f"https://arxiv.org/pdf/{src['arxiv']}{src['version']}")
        path = out.with_suffix(".pdf")
        path.write_bytes(pdf)
        text = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                              check=True, capture_output=True, text=True).stdout
        chunks = text.rstrip("\f").split("\f")
    elif src.get("saved_by_hand"):
        if not out.is_file():
            print(f"  {key}: MISSING. Open {src['url']}, save its text to a file, and run --text {key}=FILE")
        else:
            print(f"  {key}: {src.get('title') or src['url']} (saved by hand, kept)")
        return
    else:
        chunks = [visible_text(get(src["url"]).decode("utf-8", "replace"))]
        if len(chunks[0].strip()) < MIN_PAGE_CHARS:
            sys.exit(f"{key}: {src['url']} has only {len(chunks[0].strip())} characters of text; it probably "
                     f"needs JavaScript.\nNothing was saved to data/{slug}.json. Try a raw README or another "
                     f"page, or save the text from a browser and add --text {key}=FILE.")
    out.write_text("".join(f"=== page {i} ===\n{t}\n" for i, t in enumerate(chunks, 1)),
                   encoding="utf-8")
    print(f"  {key}: {src.get('title') or src['url']} ({len(chunks)} pages)")


def short(text: str, n: int = 150) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


def bibliography(pgs: dict[int, str]) -> str:
    text = "\n".join(pgs.values())
    cut = [m.end() for m in re.finditer(r"^\s*(References|REFERENCES|Bibliography)\s*$", text, re.M)]
    return text[cut[-1]:] if cut else ""


def transcript_hits(data: dict) -> list[str]:
    return [f"- [{v['title']} {s // 60}:{s % 60:02d}]({v['url']}&t={s}) — {short(c.captions(v['id'], s, s + 12), 160)}"
            for v in c.videos().values() for s in c.spoken_mentions(v, data)]


def dossier(slug: str, data: dict) -> str:
    out = [f"# Dossier: {slug}", "",
           "Generated by ingest.py. Search leads, not findings: open each file before citing it.", ""]

    out += ["## 1. Where the course already names this paper", "",
            "render.py lists these in the factsheet.", ""]
    by_file = defaultdict(list)
    for h in c.direct_mentions(data):
        by_file[h["file"]].append(h)
    for f, hits in by_file.items():
        out.append(f"### {f}")
        out += [f"- L{h['line']} · {h['heading']} · {short(h['text'], 240)}" for h in hits] + [""]
    if not by_file:
        out += ["None. Check the aliases in data/<slug>.json before believing this.", ""]

    out += ["## 2. Said in videos", "", *(transcript_hits(data) or ["None found."]),
            "", "Captions misspell names; also try `cd teach && uv run python transcripts.py search ...`.", ""]

    all_sections = [(p.relative_to(c.REPO).as_posix(), s) for p in c.course_files() for s in c.sections(p)]
    out += ["## 3. Course topics in the paper", "",
            "Keys for `<!-- lookup: ... -->`. A topic with no key needs an entry in data/course_index.json.", ""]
    main_pages = {k: c.pages(slug, k) for k, s in data["sources"].items() if s["role"] in ("paper", "post")}
    rows = []
    for key, topic in c.course_index().items():
        rx = re.compile(topic["pattern"])
        counts = {k: Counter({n: len(rx.findall(c.fold(t))) for n, t in pg.items()}) for k, pg in main_pages.items()}
        total = sum(sum(v.values()) for v in counts.values())
        where = "; ".join(f"{k} p." + ",".join(str(n) for n, x in v.most_common(4) if x) for k, v in counts.items() if sum(v.values()))
        rows.append((total, f"- `{key}` ({topic['title']}): " + (f"{total}×, densest {where}" if total else "no match")))
    out += [r for _, r in sorted(rows, key=lambda x: -x[0])] + [""]

    out += ["## 4. Papers this one cites that the course also cites", ""]
    refs = c.squash("\n".join(bibliography(p) for p in main_pages.values()))
    cited = defaultdict(set)
    for f, s in all_sections:
        for key in re.findall(r"@([\w:.-]+\w)", "\n".join(t for _, t in s["lines"])):
            cited[key].add(f)
        for line in (t for _, t in s["lines"] if "cite-" in t):
            for key in re.findall(r"[\w:.-]+\w", line.split(":", 1)[-1]):
                cited[key].add(f)
    own = c.paper_bib_keys(data)
    for key, e in sorted(c.bib_entries().items()):
        t = c.squash(e["title"])
        if key not in own and key in cited and ((e["arxiv"] and c.squash(e["arxiv"]) in refs) or (len(t) >= 20 and t in refs)):
            out.append(f"- `{key}` {short(e['title'], 90)} → {', '.join(sorted(Path(f).name if 'README' not in f else f for f in cited[key]))}")
    if not refs:
        out.append("No reference list found in the PDF text.")

    for heading, word in (("## 5. Tables, by page", "Table"),
                          ("## 6. Figures, by page (look at them in the PDF)", "Figure")):
        out += ["", heading, ""]
        for k, pg in main_pages.items():
            for n, t in pg.items():
                out += [f"- {k} p.{n}: {short(' '.join(m.group(0).split()), 160)}"
                        for m in re.finditer(rf"^\s*{word} \d+[ :|].*$", t, re.M)]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", nargs="?")
    ap.add_argument("--slug")
    ap.add_argument("--key", default="P", help="short name for the main paper in citations")
    ap.add_argument("--alias", action="append", default=[], help="name the course might use")
    ap.add_argument("--with", dest="with_", action="append", default=[], metavar="KEY=ARXIV")
    ap.add_argument("--context", action="append", default=[], metavar="KEY=ARXIV")
    ap.add_argument("--page", action="append", default=[], metavar="KEY=URL")
    ap.add_argument("--refetch", metavar="SLUG", help="re-download pinned sources, rebuild the dossier")
    ap.add_argument("--post", metavar="KEY=URL", help="main source when there is no paper")
    ap.add_argument("--date", metavar="YYYY-MM-DD", help="publication date of --post")
    ap.add_argument("--text", action="append", default=[], metavar="KEY=FILE")
    ap.add_argument("--drop", action="append", default=[], metavar="KEY")
    a = ap.parse_args()

    slug = a.refetch or a.slug
    if not slug or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        ap.error("give an arXiv URL and --slug (lowercase-with-dashes), or --refetch SLUG")
    path = c.DATA / f"{slug}.json"
    if not (a.url or a.post or path.is_file()):
        ap.error(f"{slug} is new, so it needs an arXiv URL or --post KEY=URL")
    if a.post and not re.fullmatch(r"\d{4}-\d\d-\d\d", a.date or ""):
        ap.error("--post needs --date YYYY-MM-DD")
    data = c.load_data(slug) if path.is_file() else {"slug": slug, "aliases": [], "sources": {}, "scoreboards": []}

    for key in a.drop:
        if key not in data["sources"]:
            ap.error(f"no source {key} in data/{slug}.json; it has {', '.join(data['sources'])}")
        del data["sources"][key]
        for old in (c.SOURCES / slug).glob(f"{key}.*"):
            old.unlink()
    if a.url:
        data["sources"][a.key] = resolve(a.url, "paper")
        if not data["aliases"]:
            data["aliases"] = [data["sources"][a.key]["title"].split(":")[0]]
    for specs, role in ((a.with_, "paper"), (a.context, "context")):
        for spec in specs:
            key, ref = spec.split("=", 1)
            data["sources"][key] = resolve(ref, role)
    if a.post:
        key, url = a.post.split("=", 1)
        data["sources"][key] = {"role": "post", "url": url, "published": a.date,
                                "retrieved": datetime.date.today().isoformat()}
    for spec in a.page:
        key, url = spec.split("=", 1)
        data["sources"][key] = {"role": "page", "url": url, "retrieved": datetime.date.today().isoformat()}
    data["aliases"] = list(dict.fromkeys(data["aliases"] + a.alias))

    for spec in a.text:
        key, file = spec.split("=", 1)
        if key not in data["sources"]:
            ap.error(f"add {key} with --post or --page first")
        text = Path(file).read_text(encoding="utf-8")
        data["sources"][key]["saved_by_hand"] = True
        out = c.SOURCES / slug / f"{key}.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f"=== page 1 ===\n{text}\n", encoding="utf-8")
    print(f"sources for {slug}:")
    for key, src in data["sources"].items():
        fetch_text(slug, key, src)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if any(not (c.SOURCES / slug / f"{k}.txt").is_file() for k in data["sources"]):
        sys.exit("some text is missing, so there is no dossier yet")
    dest = c.SOURCES / slug / "dossier.md"
    dest.write_text(dossier(slug, data), encoding="utf-8")
    print(f"wrote {path.relative_to(c.REPO)}\nwrote {dest.relative_to(c.REPO)}")


if __name__ == "__main__":
    main()
