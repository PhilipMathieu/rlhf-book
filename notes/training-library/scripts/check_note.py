#!/usr/bin/env python
"""Check factsheets for typos, wrong page links and broken course links.

    uv run python notes/training-library/scripts/check_note.py [<slug> ...]
    uv run python notes/training-library/scripts/check_note.py --show <slug>
    uv run python notes/training-library/scripts/check_note.py --live

Every row, bullet or paragraph with a number links its page, as [T3 p. 17], and
each number must be on a page it links. --show prints each line beside the best
matching passage, for a reread. --live checks the course links against the
website, since slide numbers move when decks change.
"""

from __future__ import annotations

import argparse
import base64
import html
import math
import re
import sys
import urllib.request

import common as c
import render

REQUIRED = ["Not reported", "Where the course mentions it"]
FIELDS = ["Paper", "Paper date", "From", "Base model", "Sizes", "Recipe"]
SCALE = {"": 1, "k": 1e3, "m": 1e6, "b": 1e9, "t": 1e12}
NUMBER = re.compile(r"(?<![a-z\d.])(\d+(?:,\d{3})*(?:\.\d+)?)([kmbt])?(?![a-z\d])")
SCI = re.compile(  # 3e-6, 3 × 10−6, 1e6, 3 × 10^6; 3 × 106 is not read as a power
    r"(?<![a-z\d.])(\d+(?:\.\d+)?) ?(?:(?:e|[×x*] ?10 ?\^?) ?[-−](\d+)(?!\d)|(?:e|[×x*] ?10 ?\^) ?\+?(\d+)(?![a-z\d]))")
BARE_POWER = re.compile(r"(?<![a-z\d.])(\d+(?:\.\d+)?) ?(?:e|[×x*] ?10)(?![a-z\d]| ?\^| ?[-−+]\d)")  # exponent lost
SUPERSCRIPT = re.compile(r"(?<=10)[⁺⁻]?[⁰¹²³⁴-⁹]+")
EXPONENTS = re.compile(r"^[ \t]*[-−]\d{1,2}(?:[ \t]+[-−]\d{1,2})*[ \t]*$", re.M)  # a line of them
NAMES = re.compile(  # digits that are part of a name
    r"\b(?:stages?|tables?|figures?|aime|alpacaeval|arenahard v|terminal-bench|terminus"
    r"|cascade|t[uü]lu|qwen|llama|nemotron|olmo|glm|gpt|claude|gemini|deepseek|kimi)[ -]?[a-z]?\d[\d.]*(?:(?:,| and) \d+)*"
    r"|\b(?-i:[A-Z])[A-Za-z0-9.]*-\d[\d.]*[kmbt]?\b", re.I)


def blocks(text: str):
    """Hand-written table rows, bullets and paragraphs."""
    text = re.sub(r"<!-- (\w[\w-]*)(?::[^>]*)? -->.*?<!-- /\1 -->", "", text, flags=re.S)
    text = re.sub(r"^\|.*\|\n(?=\|---)", "", text, flags=re.M)  # table headers
    for block in re.split(r"\n\s*\n|\n(?=- )|\n(?=\|)", text):
        block = block.strip()
        if block and not block.startswith(("#", "|---")):
            yield block


def plain(text: str) -> str:
    """Folded text, with 10⁶ as 10^6 so that it does not become 106."""
    return c.fold(SUPERSCRIPT.sub(lambda m: "^" + m[0], text))


def power(m: re.Match) -> float:
    return float(f"{m[1]}e-{m[2]}" if m[2] else f"{m[1]}e{m[3]}")


def powers(text: str) -> set[float]:
    """0.000003 for each 3e-6. PDF text often puts the exponents of a table row on
    their own line just above it; each belongs to the number that ends below it.
    With one exponent per number they pair in order; otherwise only a clear match counts."""
    text = plain(text)
    found = {power(m) for m in SCI.finditer(text)}
    lines = [line for line in text.splitlines() if line.strip()]
    for above, line in zip(lines, lines[1:]):
        if EXPONENTS.match(above):
            raised = [(m.start(), m[1]) for m in re.finditer(r"[-−](\d+)", above)]
            bare = list(BARE_POWER.finditer(line))
            near = [(m, r) for m in bare for r in raised if abs(r[0] - m.end()) <= 3]
            if len(raised) == len(bare):
                near = [pair for pair in zip(bare, raised) if pair in near]
            for m, r in near:
                if sum(m is a or r is b for a, b in near) == 1:  # neither has another candidate
                    found.add(float(f"{m[1]}e-{r[1]}"))
    return found


def values(text: str) -> set[float]:
    """Ordinary numbers; the digits of a power of ten do not count on their own."""
    text = BARE_POWER.sub(" ", SCI.sub(" ", EXPONENTS.sub(" ", plain(text))))
    found = {float(n.replace(",", "")) * SCALE[u] for n, u in NUMBER.findall(text)}
    return found | {float(n) for n in re.findall(r"\d+(?:\.\d+)?", text.replace(",", ""))}


def missing_numbers(claim: str, evidence: str) -> list[str]:
    have, bad = values(evidence) | powers(evidence), []  # 3e-6 and 0.000003 are the same value
    claim = plain(claim)
    for m in SCI.finditer(claim):
        if not any(math.isclose(v, power(m)) for v in have):
            bad.append(m[0])
    claim = SCI.sub(" ", claim)
    for m in NUMBER.finditer(claim):
        value = float(m[1].replace(",", "")) * SCALE[m[2] or ""]
        slack = 0.5 * SCALE[m[2]] * (0.1 if "." in m[1] else 1) if m[2] else 0
        if not any(abs(v - value) <= slack or math.isclose(v, value) for v in have):
            bad.append(m[0].upper())
    return bad


def check(slug: str) -> list[str]:
    text, data, errs = (c.NOTES / f"{slug}.md").read_text(encoding="utf-8"), c.load_data(slug), []
    heads = re.findall(r"^## (.+)$", text, re.M)
    errs += [f"missing section: ## {h}" for h in REQUIRED if h not in heads]
    errs += [f"missing field: {f}" for f in FIELDS if not render.field(text, f)]
    errs += [f"template placeholder left in: {p}" for p in re.findall(r"<[a-zA-Z][^>\n]*\.\.\.>|TODO", text)]
    if not any(s.get("published", "").startswith(render.field(text, "Paper date")) for s in data["sources"].values()):
        errs.append("Paper date is not the date of any pinned source")
    for t in {t for m in re.findall(r"<!-- lookup: (.+?) -->", text) for t in render.topics_in(m)} - c.course_index().keys():
        errs.append(f"lookup topic {t!r} is not in data/course_index.json")
    for stage in re.split(r"\n(?=## )", text):
        if stage.startswith("## Stage") and "<!-- lookup:" not in stage:
            errs.append(f"no lookup under '{stage.splitlines()[0][3:]}'")
    for target in re.findall(r"\]\((?!https?://)([^)#\s]+)", text):
        if not (c.NOTES / target).exists():
            errs.append(f"broken link: {target}")

    for block in blocks(text):
        cites = c.CITE.findall(block)
        for key, n in cites:
            if key not in data["sources"]:
                errs.append(f"unknown source [{key}]")
            elif int(n or 1) not in c.pages(slug, key):
                errs.append(f"{key} has no page {n}")
        cites = [(k, n) for k, n in cites if k in data["sources"]]
        if block.startswith(("| **Paper", "| **Also")) or (block.startswith("| **Sizes") and not cites):
            continue
        claim = re.sub(r"^\| \*\*.*?\*\* \|", "", c.CITE.sub(" ", block))  # drop the row label
        claim = NAMES.sub(" ", re.sub(r"\]\([^)]*\)", "]", claim))
        if not re.search(r"(?<![A-Za-z\d])\d", claim):
            continue
        line = " ".join(block.split())[:90]
        if not cites:
            errs.append(f"number without a page link: {line}")
        elif bad := missing_numbers(claim, "\n".join(c.pages(slug, k).get(int(n or 1), "") for k, n in cites)):
            errs.append(f"{', '.join(bad)} not on the linked page: {line}")

    for board in data["scoreboards"]:
        errs += check_scoreboard(board, slug)
    if not errs and render.rendered(slug) != text:
        errs.append(f"generated parts are out of date; run render.py {slug}")
    return errs


def row_cells(line: str) -> list[float | None]:
    """Numbers in a table line, ignoring (notes) and arrow deltas."""
    line = re.sub(r"\([^)]*\)|[↑↓]\s*[\d.]+", " ", line)
    line = re.sub(r"(?<=\d),(?=\d{3})", "", line)
    return [None if t in "–-—" else float(t)
            for t in re.findall(r"(?<![\w.])(?:\d+(?:\.\d+)?|[–—-])(?![\w])", line)]


def check_scoreboard(board: dict, slug: str) -> list[str]:
    errs = [f"scoreboard needs {f!r}" for f in ("title", "variant", "eval_mode") if not board.get(f)]
    for j, stage in enumerate(board["stages"]):
        lines = c.pages(slug, stage["source"])[stage["page"]].splitlines()
        for row in board["rows"]:
            value = row["values"][j]
            if value is None:
                continue
            label = c.fold(row.get("label", row["name"]))
            col = stage["column"] + row.get("shift", 0)
            found = [row_cells(line[at + len(label):]) for line in lines if (at := c.fold(line).find(label)) >= 0]
            if not any(len(cells) > col and cells[col] == value for cells in found):
                errs.append(f"scoreboard: {row['name']} / {stage['name']} = {value} not in "
                            f"{stage['source']} p. {stage['page']} column {col}; row reads {found or 'absent'}")
    return errs


def show(slug: str) -> None:
    """Each hand-written line, then the closest passage on every page it links."""
    text = (c.NOTES / f"{slug}.md").read_text(encoding="utf-8")
    data = c.load_data(slug)
    for block in blocks(text):
        cites = [(k, int(n or 1)) for k, n in c.CITE.findall(block) if k in data["sources"]]
        print(f"\n> {' '.join(block.split())}")
        want = {w for w in c.tokens(c.CITE.sub(" ", block)) if len(w) > 3 or w[0].isdigit()}
        for key, n in cites:
            words = c.pages(slug, key).get(n, "").split()
            sets = [set(c.tokens(w)) & want for w in words]
            best = max(range(0, max(1, len(words)), 10), default=0,
                       key=lambda i: len(set().union(*sets[i:i + 60])) if sets else 0)
            print(f"  [{key} p. {n}] ...{' '.join(words[best:best + 60])}...")


def course_urls(text: str) -> list[str]:
    """Course links in Markdown: [text](url), <url> or bare."""
    return [u.rstrip(".,;:*") for u in re.findall(rf"{re.escape(c.SITE)}/[^\s()\[\]<>|\"]+", text)]


def live() -> list[str]:
    """Compare every course link with the published site."""
    errs, cache = [], {}

    def page(url: str) -> str:
        if url not in cache:
            req = urllib.request.Request(url, headers={"User-Agent": "paper-notes/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                cache[url] = r.read().decode("utf-8", "replace")
        return cache[url]

    targets = set()
    for t in c.course_index().values():
        targets |= {("book", *t["book"]), ("slides", *t["slides"])}
    for slug in c.slugs():
        for h in c.direct_mentions(c.load_data(slug)):
            stem = h["file"].rsplit("/", 1)[-1].removesuffix(".md")
            if h["file"].startswith("book/"):
                targets.add(("book", stem, None if h["heading"] == "(top)" else h["heading"]))
            elif h["file"].startswith("teach/") and h["heading"] in c.slide_numbers(stem):
                targets.add(("slides", stem, h["heading"]))
    # Course links typed into a factsheet, outside the generated blocks
    typed = {u for slug in c.slugs() for block in blocks((c.NOTES / f"{slug}.md").read_text(encoding="utf-8"))
             for u in course_urls(block)}
    for link in sorted(typed):
        url, _, anchor = link.partition("#")
        try:
            body = page(url)
        except OSError as e:
            errs.append(f"{link}: {e}")
            continue
        slide = f'data-index="{int(anchor) - 1}"' if anchor.isdigit() else f'id="{html.escape(anchor)}"'
        if anchor and slide not in body:
            errs.append(f"{url} has no #{anchor}")
    for kind, stem, heading in sorted(targets, key=str):
        try:
            if kind == "book":
                url, _, anchor = c.book_url(stem, heading).partition("#")
                if f'id="{html.escape(anchor)}"' not in page(url) and anchor:
                    errs.append(f"{url} has no #{anchor}")
            else:
                url, _, n = c.slide_url(stem, heading).partition("#")
                decks = re.findall(r'data-index="(\d+)"[^>]*data-colloquium-md="([^"]+)"', page(url))
                source = {int(i) + 1: base64.b64decode(s).decode("utf-8", "replace") for i, s in decks}
                if heading not in source.get(int(n), ""):
                    now = [i for i, s in source.items() if heading in s]
                    errs.append(f"{url}#{n} is not {heading!r}" + (f"; it is now slide {now[0]}" if now else ""))
        except OSError as e:
            errs.append(f"{stem}: {e}")
    print(f"checked {len(targets)} course links and {len(typed)} typed by hand, on {len(cache)} pages")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args()
    slugs, failed = a.slugs or c.slugs(), False
    if a.show:
        for slug in slugs:
            show(slug)
        return 0
    if a.live:
        errs = live()
        print("\n".join(f"  - {e}" for e in errs) or "live links: OK")
        return int(bool(errs))
    for slug in slugs:
        try:
            errs = check(slug)
        except (FileNotFoundError, KeyError) as e:
            errs = [str(e.args[0]) if isinstance(e, KeyError) else str(e)]
        failed |= bool(errs)
        print(f"{slug}: {'OK' if not errs else f'{len(errs)} problem(s)'}")
        for e in errs:
            print(f"  - {e}")
    if not a.slugs and render.readme() != (c.NOTES / "README.md").read_text(encoding="utf-8"):
        print("README.md: library tables are out of date; run render.py")
        failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
