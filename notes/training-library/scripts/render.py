#!/usr/bin/env python
"""Fill the generated parts of the factsheets and the library index.

    uv run python notes/training-library/scripts/render.py [<slug> ...]

With no slug, renders every factsheet. Always refreshes the README. Generated:

    <!-- lookup: dpo, kl -->        where the course covers these topics
    <!-- mentions -->               where the course names this model
    <!-- scoreboard: 0 -->          table and figure from data/<slug>.json
    <!-- sources -->                link targets for [T3 p. 17]
    <!-- library --> and <!-- by-topic -->   in README.md

Topic links come from data/course_index.json.
"""

from __future__ import annotations

import re
import sys
import textwrap

import common as c


def links(topic: str, short: bool = False) -> str:
    """Book section, slide, recording and code; short leaves out the section title."""
    t = c.course_index()[topic]
    chapter, heading = t["book"]
    deck, title = t["slides"]
    book, talk = c.chapter_name(chapter), c.deck_name(deck)
    if short:
        book, talk = book.replace("Chapter", "Ch."), talk.replace("Lecture", "Lec")
    elif heading:
        book += f", “{heading.replace(chr(34), '')}”"
    out = [f"[{book}]({c.book_url(chapter, heading)})",
           f"[{talk} slide {c.slide_numbers(deck)[title]}]({c.slide_url(deck, title)})"]
    if t["video"]:
        out.append(f"[video {t['video'][1]}]({c.video_url(*t['video'])})")
    if t.get("code"):
        out.append(f"[code](../../code/{t['code']}/README.md)")
    return " · ".join(out)


def topics_in(marker: str) -> list[str]:
    return [t.strip() for t in marker.split(",") if t.strip()]


def lookup(marker: str) -> str:
    return "\n**In the course**\n\n" + "\n".join(f"- *{c.course_index()[t]['title']}:* {links(t, short=True)}" for t in topics_in(marker)) + "\n\n"


def mentions(data: dict) -> str:
    """Links only: every section, slide and recording that names the model, one line per source, folded."""
    book, slides, said = {}, {}, {}
    for h in c.direct_mentions(data):
        stem, head = h["file"].rsplit("/", 1)[-1].removesuffix(".md"), h["heading"]
        name = head.replace('"', "").replace("*", "")
        if h["file"].startswith("book/"):
            link = f"[{name}]({c.book_url(stem, head)})" if head != "(top)" else f"[start]({c.book_url(stem, None)})"
            book.setdefault(c.chapter_name(stem), {})[link] = None
        elif h["file"].startswith("teach/") and head in c.slide_numbers(stem):
            slides.setdefault(c.deck_name(stem), {})[f"[{name}]({c.slide_url(stem, head)})"] = None
    for v in c.videos().values():
        for t in c.spoken_mentions(v, data):
            said.setdefault(v["title"].split("|")[0].strip(), {})[f"[{t // 60}:{t % 60:02d}]({v['url']}&t={t})"] = None
    slides = dict(sorted(slides.items(), key=lambda s: (not s[0].startswith("Lec"), s[0].split()[0], int(s[0].split()[1]))))
    groups = [(kind, group) for kind, group in (("Book", book), ("Slides", slides), ("Recordings", said)) if group]
    if not groups:
        return "\nNo mentions found.\n\n"
    counts = ", ".join(f"{kind.lower()} {sum(map(len, group.values()))}" for kind, group in groups)
    body = "\n".join(f"**{kind}**\n\n" + "\n".join(f"- {src}: {' · '.join(where)}" for src, where in group.items()) + "\n"
                     for kind, group in groups)
    return f'\n<details markdown="1">\n<summary>Every mention by name ({counts})</summary>\n\n{body}\n</details>\n\n'


def delta(values: list, j: int) -> float | None:
    if j == 0 or values[j] is None or values[j - 1] is None:
        return None
    return round(values[j] - values[j - 1], 2)


def score(value: float | None) -> str:
    if value is None:
        return "–"
    return f"{value:.1f}" if round(value, 1) == value else f"{value:g}"


def cell(values: list, j: int) -> str:
    """A score and its change from the previous column, for the figure."""
    d = delta(values, j)
    return score(values[j]) + (f" ({d:+.1f})".replace("-", "−") if d is not None else "")


def scoreboard(slug: str, i: int, data: dict) -> str:
    board = data["scoreboards"][i]
    names = [s["name"] for s in board["stages"]]
    where = ", ".join(dict.fromkeys(f"[{s['source']} p. {s['page']}]" for s in board["stages"]))
    lines = [f"{board['variant']}; {board['eval_mode']}. The figure adds the change from the previous column. {where}",
             "", "| Benchmark | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    lines += [f"| {r['name']} | " + " | ".join(map(score, r["values"])) + " |"
              for r in board["rows"]]
    return "\n".join([*lines, "", f"![{board['title']}](figures/{slug}/scoreboard-{i}.png)", ""])


def figure(slug: str, i: int, board: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    stages, rows = board["stages"], board["rows"]
    grid = [[delta(r["values"], j) for j in range(len(stages))] for r in rows]
    shown = [[d if d is not None else 0 for d in row] for row in grid]
    limit = 20
    fig, ax = plt.subplots(figsize=(2.6 + 1.25 * len(stages), 1.5 + 0.42 * len(rows)))
    im = ax.imshow(shown, cmap="RdBu", vmin=-limit, vmax=limit, aspect="auto")
    ax.set_xticks(range(len(stages)), [textwrap.fill(s["name"], 12) for s in stages])
    ax.set_yticks(range(len(rows)), [r["name"] for r in rows])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.set_xticks([x - 0.5 for x in range(1, len(stages))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(rows))], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for y, r in enumerate(rows):
        for x in range(len(stages)):
            ax.text(x, y, cell(r["values"], x), ha="center", va="center", fontsize=8.5,
                    color="white" if abs(shown[y][x]) > 0.65 * limit else "#222222")
    ax.set_title(f"{board['title']}\n{board['variant']}", fontsize=10, loc="left", pad=12)
    fig.colorbar(im, ax=ax, label="change from previous column (points)", extend="both", shrink=0.8)
    out = c.NOTES / "figures" / slug / f"scoreboard-{i}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)


def fill(text: str, name: str, make) -> str:
    """Replace what is between <!-- name[: arg] --> and <!-- /name -->."""
    return re.sub(rf"(<!-- {name}(?::\s*([^>]*?))? -->\n).*?(<!-- /{name} -->)",
                  lambda m: m.group(1) + make((m.group(2) or "").strip()) + m.group(3), text, flags=re.S)


def rendered(slug: str) -> str:
    data = c.load_data(slug)
    text = (c.NOTES / f"{slug}.md").read_text(encoding="utf-8")
    text = fill(text, "lookup", lookup)
    text = fill(text, "mentions", lambda _: mentions(data))
    text = fill(text, "scoreboard", lambda i: scoreboard(slug, int(i), data))
    return fill(text, "sources", lambda _: sources(text, data))


def sources(text: str, data: dict) -> str:
    """Link targets for [T3 p. 17] and [CARD]."""
    text = re.sub(r"<!-- sources -->.*?<!-- /sources -->", "", text, flags=re.S)
    cited = sorted({(k, int(n or 0)) for k, n in c.CITE.findall(text) if k in data["sources"]})
    return "\n" + "\n".join(f"[{k} p. {n}]: {c.page_url(data, k, n)}" if n else f"[{k}]: {c.page_url(data, k, 1)}"
                            for k, n in cited) + "\n\n"


def field(text: str, name: str) -> str:
    m = re.search(rf"^\| \*\*{name}\*\* \| (.+?) \|", text, re.M)
    return re.sub(r"[\s,;]+$", "", c.CITE.sub("", m.group(1))) if m else ""


def readme() -> str:
    notes = {s: (c.NOTES / f"{s}.md").read_text(encoding="utf-8") for s in c.slugs()}
    order = sorted(notes, key=lambda s: field(notes[s], "Paper date"))
    title = {s: re.match(r"# (.+)", notes[s]).group(1) for s in notes}
    rows = ["| Model | Paper date | Sizes | Recipe |", "|---|---|---|---|"]
    rows += [f"| [{title[s]}]({s}.md) | " + " | ".join(field(notes[s], f) for f in ("Paper date", "Sizes", "Recipe")) + " |"
             for s in order]
    used = {s: {t for m in re.findall(r"<!-- lookup: (.+?) -->", notes[s]) for t in topics_in(m)} for s in notes}
    topics = ["| Topic | In the course | Recipes that use it |", "|---|---|---|"]
    for key, t in c.course_index().items():
        who = [f"[{title[s]}]({s}.md)" for s in order if key in used[s]]
        topics.append(f"| {t['title']} | {links(key)} | {', '.join(who) or '–'} |")
    text = (c.NOTES / "README.md").read_text(encoding="utf-8")
    text = fill(text, "library", lambda _: "\n" + "\n".join(rows) + "\n\n")
    return fill(text, "by-topic", lambda _: "\n" + "\n".join(topics) + "\n\n")


def main() -> None:
    for slug in sys.argv[1:] or c.slugs():
        data = c.load_data(slug)
        for i, board in enumerate(data["scoreboards"]):
            figure(slug, i, board)
        (c.NOTES / f"{slug}.md").write_text(rendered(slug), encoding="utf-8")
        print(f"rendered {slug}.md")
    (c.NOTES / "README.md").write_text(readme(), encoding="utf-8")
    print("rendered README.md")


if __name__ == "__main__":
    main()
