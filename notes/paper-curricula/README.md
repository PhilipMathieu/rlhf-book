# Paper Curricula Notes

Personal notes (fork-only, never PR upstream) breaking down specific papers'
training curricula — their post-training pipeline stages, what each stage
actually did, and how it maps onto the book chapters and the course lectures
in `teach/course/`.

## Layout

- `README.md` — this index
- `<paper>.md` — one file per paper (copy `TEMPLATE.md` to start)
- `scripts/` — exploratory analysis code; run from the repo root with
  `uv run python notes/paper-curricula/scripts/<script>.py`

## Index

| Paper | Pipeline stages | Where it lands in the course |
|---|---|---|
| _(none yet)_ | | |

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
| 5 | `lec5-chap7.md` | 7 | Reward model training (RLHF recipe) |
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

- Notes are plain Markdown, any format that helps; no footer/analytics/slide
  conventions apply since nothing here is published.
- Cite papers with an arXiv link; quote hyperparameters verbatim with a page/
  section pointer so claims are checkable later.
- Code that matures into a maintained, reader-facing example can be promoted
  into `code/<technique>/` — at that point it takes on that directory's
  conventions (CHANGELOG, README, smoke tests) and would go upstream.
- Keep commits containing this directory separate from upstream-bound work
  so it never lands in a PR to `rlhf-book`.
