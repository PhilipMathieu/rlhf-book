# Scripts for the recipe library

[The playbook](../PLAYBOOK.md) says when to run each one. Run from the repo
root with `uv run python notes/training-library/scripts/<script>`.

| Script | Does | Needs |
|---|---|---|
| `ingest.py <arxiv-url> --slug S --key K` | pins sources, downloads text and PDFs, writes the dossier | network, `pdftotext` (`brew install poppler`) |
| `ingest.py --slug S --page K=URL` or `--drop K` | adds or removes one source | same |
| `ingest.py --refetch S` | downloads the pinned versions again, e.g. on a new machine | same |
| `render.py [S]` | fills lookups, mentions, scores and page links, and the library tables | |
| `check_note.py [S]` | finds numbers that are not on the linked page, and broken or stale links | `sources/S/` |
| `check_note.py --show S` | prints each line beside the passage it links | `sources/S/` |
| `check_note.py --live` | compares course links with the website | network |
| `export_html.py <note>.md` | standalone HTML in `html/` | `uv run --with markdown python ...` |

`common.py` holds shared helpers.
