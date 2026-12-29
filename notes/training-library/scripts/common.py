"""Shared pieces: page-tagged paper text, token matching, and the course index."""

from __future__ import annotations

import functools
import json
import re
import unicodedata
from pathlib import Path

NOTES = Path(__file__).resolve().parent.parent
REPO = NOTES.parent.parent
DATA = NOTES / "data"
SOURCES = NOTES / "sources"
BIBS = [REPO / "teach/course/refs.bib", REPO / "book/chapters/bib.bib"]
PAGE_RE = re.compile(r"^=== page (\d+) ===$", re.M)


def fold(text: str) -> str:
    """Lowercase and strip accents, so Tülu == Tulu."""
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def tokens(text: str) -> list[str]:
    """Words and numbers; 1,024 -> 1024, and end-of-sentence dots dropped."""
    text = re.sub(r"(?<=\d),(?=\d{3})", "", fold(text))
    return [t.strip(".") for t in re.findall(r"[a-z0-9.]+", text) if t.strip(".")]


def contains(haystack: list[str], needle: list[str]) -> bool:
    n = len(needle)
    return n > 0 and any(
        haystack[i : i + n] == needle for i in range(len(haystack) - n + 1)
    )


def squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", fold(text))


SITE = "https://rlhfbook.com"
CITE = re.compile(r"\[([A-Z][A-Z0-9]*)(?: p\. (\d+))?\](?!\()")  # [T3 p. 17] or [CARD]


@functools.cache
def course_index() -> dict[str, dict]:
    """topic -> where the course covers it. The only place these links are kept."""
    return json.loads((DATA / "course_index.json").read_text(encoding="utf-8"))


def slugs() -> list[str]:
    """Models with a factsheet; one that is only fetched so far is left out."""
    return sorted(p.stem for p in DATA.glob("*.json") if p.stem != "course_index" and (NOTES / p.with_suffix(".md").name).is_file())


def book_url(chapter: str, heading: str | None) -> str:
    """Live chapter page, at the anchor Pandoc gives the heading."""
    if not heading:
        return f"{SITE}/c/{chapter}"
    heads = [s["heading"] for s in sections(REPO / f"book/chapters/{chapter}.md")]
    if heading not in heads:
        raise KeyError(f"{chapter}.md has no heading {heading!r}")
    plain = re.sub(r"[`*$]", "", heading).lower()
    anchor = re.sub(r"\s+", "-", re.sub(r"[^\w\s.-]", "", plain).strip())
    return f"{SITE}/c/{chapter}#{re.sub(r'^[^a-z]+', '', anchor)}"


@functools.cache
def slide_numbers(deck: str) -> dict[str, int]:
    """Slide title -> number of the first slide with it, as in the deck's #N links."""
    lines = (REPO / f"teach/course/{deck}.md").read_text(encoding="utf-8").splitlines()
    out: dict[str, int] = {}
    number, fence = 1, False
    for line in lines[lines.index("---", 1) + 1:]:
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence and line.strip() == "---":
            number += 1
        elif not fence and (m := re.match(r"#{1,4} (.+)", line)):
            out.setdefault(re.sub(r"\s*\{#.*\}\s*$", "", m.group(1)).strip(), number)
    return out


def slide_url(deck: str, title: str) -> str:
    return f"{SITE}/teach/course/{deck}/#{slide_numbers(deck)[title]}"


def video_url(video: str, clock: str) -> str:
    return f"https://www.youtube.com/watch?v={video}&t={seconds(clock)}"


def deck_name(deck: str) -> str:
    kind, num = re.match(r"(lec|qa-|conversation-)(\d+)", deck).groups()
    return {"lec": "Lecture", "qa-": "Q&A", "conversation-": "Conversation"}[kind] + f" {int(num)}"


def chapter_name(chapter: str) -> str:
    num = chapter.split("-")[0]
    return f"Chapter {int(num)}" if num.isdigit() else f"Appendix {chapter.split('-')[1].upper()}"


def load_data(slug: str) -> dict:
    return json.loads((DATA / f"{slug}.json").read_text(encoding="utf-8"))


def pages(slug: str, key: str) -> dict[int, str]:
    path = SOURCES / slug / f"{key}.txt"
    src = load_data(slug)["sources"].get(key, {})
    if not path.is_file() and src.get("saved_by_hand"):
        raise FileNotFoundError(f"{key} was saved by hand and is not on this machine: save the text of "
                                f"{src['url']} and run ingest.py --slug {slug} --text {key}=FILE")
    if not path.is_file():
        raise FileNotFoundError(
            f"{path.relative_to(REPO)} is missing; run: "
            f"uv run python notes/training-library/scripts/ingest.py --refetch {slug}"
        )
    parts = PAGE_RE.split(path.read_text(encoding="utf-8"))
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def course_files() -> list[Path]:
    """Everything a reader can be pointed at: every deck (lectures, Q&As,
    conversations), every chapter, and the runnable code READMEs."""
    decks = [p for p in (REPO / "teach/course").glob("*.md") if "-plan" not in p.stem]
    chapters = [p for p in (REPO / "book/chapters").glob("*.md") if p.stem != "README"]
    return sorted(decks) + sorted(chapters) + sorted((REPO / "code").glob("*/README.md"))


def sections(path: Path) -> list[dict]:
    """Split Markdown into {heading, line, lines}; skips front matter and fences.

    Slide directives between a `---` and the next heading (cite-right, columns)
    belong to the slide they introduce, not the one before."""
    lines = path.read_text(encoding="utf-8").splitlines()
    out = [{"heading": "(top)", "line": 1, "lines": [], "level": 0}]
    start, fence, comment = 0, False, False
    held = None  # directives seen since the last ---
    if lines and lines[0] == "---" and "---" in lines[1:]:
        start = lines.index("---", 1) + 1
    for i, line in enumerate(lines[start:], start + 1):
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"#{1,4} (.+)", line)
        if held is not None and not m:
            comment = comment or line.lstrip().startswith("<!--")
            if comment or not line.strip():
                held.append((i, line))
                comment = comment and "-->" not in line
                continue
        if held is not None and not m:  # a slide with no heading
            out[-1]["lines"] += held
            held = None
        if m:
            heading = re.sub(r"\s*\{#.*\}\s*$", "", m.group(1)).strip()
            out.append({"heading": heading, "line": i, "lines": [], "level": len(line) - len(line.lstrip("#"))})
            out[-1]["lines"] += held or []
            held = None
        out[-1]["lines"].append((i, line))
        if not fence and line.strip() == "---":
            held = []
    out[-1]["lines"] += held or []
    return out


@functools.cache
def videos() -> dict[str, dict]:
    path = REPO / "teach/transcripts.json"
    return {v["id"]: v for v in json.loads(path.read_text(encoding="utf-8"))} if path.is_file() else {}


def seconds(clock: str) -> int:
    total = 0
    for part in clock.split(":"):
        total = total * 60 + int(part)
    return total


def captions(video: str, start: int, end: int) -> str:
    """What is said between two times; rolling captions repeat, so overlaps are merged."""
    words: list[str] = []
    for cue in videos()[video]["cues"]:
        if start <= cue["start"] <= end:
            new = cue["text"].split()
            k = next((k for k in range(min(len(new), len(words)), 0, -1) if words[-k:] == new[:k]), 0)
            words += new[k:]
    return " ".join(words)


def bib_entries() -> dict[str, dict]:
    """key -> {title, arxiv} merged over the course and book bibliographies."""
    found: dict[str, dict] = {}
    for bib in BIBS:
        for chunk in re.split(r"\n(?=@)", bib.read_text(encoding="utf-8")):
            head = re.match(r"@\w+\{([^,\s]+),", chunk)
            if not head:
                continue
            title = re.search(r"\btitle\s*=\s*[{\"](.+?)[}\"],?\s*\n", chunk, re.S)
            arxiv = re.search(r"\b(\d{4}\.\d{4,5})\b", chunk)
            entry = found.setdefault(head.group(1), {"title": "", "arxiv": None})
            entry["title"] = entry["title"] or (
                re.sub(r"[{}\s]+", " ", title.group(1)).strip() if title else ""
            )
            entry["arxiv"] = entry["arxiv"] or (arxiv.group(1) if arxiv else None)
    return found


def paper_bib_keys(data: dict) -> set[str]:
    ids = {s.get("arxiv") for s in data["sources"].values() if s["role"] == "paper"}
    return {k for k, e in bib_entries().items() if e["arxiv"] and e["arxiv"] in ids}


def alias_pattern(data: dict) -> str:
    """Any name of the model, but not a later version: GLM-5 is not GLM-5.2."""
    names = [r"[\s-]*".join(map(re.escape, re.split(r"[\s-]+", fold(a.strip())))) for a in data["aliases"]
             if any(ch.isalnum() for ch in a)]
    if not names:
        return r"(?!)"  # no name to look for: match nothing
    return rf"(?<![a-z0-9])(?:{'|'.join(names)})(?![a-z0-9]|[.]\d)"


def direct_mentions(data: dict) -> list[dict]:
    """Every course line naming this paper by arXiv id, bib key, or alias."""
    ids = [re.escape(s["arxiv"]) for s in data["sources"].values()
           if s["role"] == "paper" and s.get("arxiv")]
    keys = [rf"(?<![\w-]){re.escape(k)}(?![\w-])" for k in paper_bib_keys(data)]
    pattern = re.compile("|".join(ids + keys + [alias_pattern(data)]))
    hits = []
    for path in course_files():
        for sec in sections(path):
            for n, line in sec["lines"]:
                if pattern.search(fold(line)):
                    hits.append({"file": path.relative_to(REPO).as_posix(),
                                 "heading": sec["heading"], "line": n, "text": line.strip()})
    return hits


def spoken_mentions(video: dict, data: dict) -> list[int]:
    """Start times, at least two minutes apart, at which a recording names the model."""
    rx, out = re.compile(alias_pattern(data)), []
    cues = video["cues"]
    for i, cue in enumerate(cues):
        window = cue["text"] + " " + (cues[i + 1]["text"] if i + 1 < len(cues) else "")
        if rx.search(fold(window)) and (not out or cue["start"] - out[-1] > 120):
            out.append(int(cue["start"]))
    return out


def page_url(data: dict, key: str, page: int) -> str:
    src = data["sources"][key]
    return src["url"] if "url" in src else f"https://arxiv.org/pdf/{src['arxiv']}{src['version']}#page={page}"
