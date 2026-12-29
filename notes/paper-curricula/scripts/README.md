# Exploratory scripts for paper-curricula notes

Scratch code for pulling apart papers' training setups. Not part of the
maintained `code/` examples — no CI, no changelog, fork-only.

Run from the repo root. The root env has `matplotlib`; anything else
(`plotly`, `markdown`) comes via `--with`.

## Figure generators — `scripts/<paper>_figures.py`

One per paper. It reads numbers extracted from the paper (keep them as a
literal data structure at the top of the script, with section pointers) and
writes into `figures/<paper>/`:

- `<name>.png` — static figure (matplotlib, in the root env)
- `<name>.plotly.html` — optional interactive version (needs
  `uv run --with plotly ...`), same numbers, same name

Reference the figure in the note as `![Caption](figures/<paper>/<name>.png)`.
PNGs are gitignored; the note keeps working because the exporter shows a
placeholder when the PNG is missing.

Writing a plotly standalone fragment:

```python
import plotly.graph_objects as go
fig = go.Figure(...)
fig.write_html(
    out / "scoreboard.plotly.html",
    include_plotlyjs="cdn",   # first inlined figure loads plotly from CDN
    full_html=False,          # fragment, the exporter wraps it
    config={"displaylogo": False},
)
```

## HTML export

Optional readable rendering of a note with inlined interactive figures:

```bash
uv run --with markdown python notes/paper-curricula/scripts/export_html.py \
    notes/paper-curricula/<paper>.md
```

Output defaults to `notes/paper-curricula/html/<paper>.html` (gitignored).
If `<name>.plotly.html` sits next to a referenced PNG, it is inlined instead
of the image; a missing PNG becomes a visible "generated figure not built"
placeholder.
