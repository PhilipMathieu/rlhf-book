# Paper Curricula Notes

Personal notes (fork-only, never PR upstream) breaking down specific papers'
training curricula — their post-training pipeline stages, what each stage
actually did, and how it maps onto the book chapters and the course lectures
in `teach/course/`.

## Layout

- `README.md` — this index
- `TEMPLATE.md` — copy to `<paper>.md` to start a new paper
- `<paper>.md` — one file per paper: **the readable prose source of truth**
- `scripts/` — figure generators and the HTML exporter
- `figures/<paper>/` — generated figures (gitignored PNGs)
- `html/` — generated standalone HTML exports (gitignored)

## Index

| Paper | Pipeline stages | Where it lands in the course |
|---|---|---|
| [Nemotron-Cascade](nemotron-cascade.md) | Giant SFT (26.6M ex.) → IF RL → multi-domain RL → on-policy distillation (MOPD) → RLHF → long-context RL → code RL → SWE RL | `lec5-chap7.md` (Nano sequel, RLVR curricula), `lec7-chap12-synthetic-data.md` (MOPD ≡ lecture's OPD Part 2), `lec9`/`lec10` (IF-damage ↔ over-optimization, KL), `lec12` (per-stage scoreboard); no DPO — contrast for `lec6` |

Add one row per paper as you start it. Keep the lecture references as paths
(e.g. `teach/course/lec3-chap6-p1.md`) so renames are easy to fix here rather
than hunting through every note.

## Course / chapter cheat sheet

Lecture-to-chapter mapping as of the last sync with upstream — fix this table
when lecture files are renamed or split (see `lec9-plan.md` for the split
precedent).

| Lecture | File | Book chapters | Topic |
|---|---|---|---|
| 0 | `lec0-prereq-review.md` | — | Prereq review |
| 1 | `lec1-chap1-3.md` | 1–3 | Intro, why RLHF |
| 2 | `lec2-chap4-5-9.md` | 4, 5, 9 | Instruction tuning, reward models, RLAIF |
| 3 | `lec3-chap6-p1.md` | 6 (pt 1) | Policy gradients fundamentals |
| 4 | `lec4-chap6-p2.md` | 6 (pt 2) | Policy gradients practice |
| 5 | `lec5-chap7.md` | 7 | The rise of reasoning models (RLVR pipelines; covers Nemotron 3 Nano) |
| 6 | `lec6-chap8-dpo.md` | 8 | DPO / direct alignment |
| 7 | `lec7-chap12-synthetic-data.md` | 12 | Synthetic data, distillation |
| 8 | `lec8-chap10-11-preferences.md` | 10, 11 | Preference data, prompting |
| 9 | `lec9-chap14-appb-overoptimization.md` | 14, App B | Over-optimization |
| 10 | `lec10-chap15-regularization.md` | 15 | Regularization, KL control |
| 11 | `lec11-chap13-tools.md` | 13 | Tools, RLVR/RL systems |
| 12 | `lec12-chap16-evals.md` | 16 | Evals |
| 13 | `lec13-chap17-character.md` | 17 | Character/persona |

Chapter sources live in `book/chapters/` (numbered files); runnable technique
examples live in `code/` (see `code/README.md` for the chapter mapping).

## Conventions

- **Markdown is the source of truth.** Every paper file is readable on its
  own: prose, verbatim hyperparameters with paper section pointers, and the
  cross-link tables. Everything else is generated from it or from data files
  next to it.
- **Figures are placeholders in the Markdown.** Reference figures as
  `![Caption](figures/<paper>/<name>.png)`. The PNGs live in
  `figures/` and are **gitignored by default** — they are regenerable output,
  not content. A figure generator script (`scripts/<paper>_figures.py`)
  writes them. Commit a figure PNG only if it becomes load-bearing and you
  don't want to regenerate (un-ignore it explicitly).
- **Interactive figures:** a generator may also write `<name>.plotly.html`
  next to the PNG. The HTML exporter inlines the plotly version and falls
  back to the PNG image. Write the data-extraction part of the generator as
  a pure function so both the PNG and plotly views come from the same numbers.
- **HTML export is optional and generated.** `html/` is gitignored.
  See `scripts/README.md` for commands.
- Cite papers with an arXiv link; quote hyperparameters verbatim with a
  page/section pointer so claims are checkable later.
- Code that matures into a maintained, reader-facing example can be promoted
  into `code/<technique>/` — at that point it takes on that directory's
  conventions (CHANGELOG, README, smoke tests) and would go upstream.
- Keep commits containing this directory separate from upstream-bound work
  so it never lands in a PR to `rlhf-book`.
