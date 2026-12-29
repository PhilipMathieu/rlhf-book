# <Paper short name> — Training Curriculum

- **Paper:** <title> ([arXiv:XXXX.XXXXX](https://arxiv.org/abs/XXXX.XXXXX))
- **Model(s):** <base model(s) and sizes>
- **Date read:** YYYY-MM-DD
- **One-line summary of the curriculum:** e.g. "SFT → RM → PPO, no DPO"

## Pipeline overview

Ordered list of stages, each with a one-line "what actually happened".

1. **Stage name** (e.g. mid-training / SFT / RM / preference optimization / RLVR)
   - What was done, at what scale, with what data. Verbatim hyperparameters
     with section/page pointers.

## Stage → course cross-links

| Stage | Book chapter(s) | Lecture(s) | Notes |
|---|---|---|---|
| | | `teach/course/lec*.md` | what the lecture covers vs. what the paper did differently |

## What's standard vs. novel

Which parts follow the book's "standard" recipe and which diverge — this is
usually the interesting part for course material.

## Stage scoreboard

What each stage gained and what it broke, per benchmark, if the paper reports
per-stage (or per-checkpoint) results. Rows are benchmarks, columns are
stages, cells are score with delta vs. the previous column.

| Benchmark | After SFT | After stage 2 | After stage 3 |
|---|---|---|---|
| | | | |

Generated heatmap (regenerate with `scripts/<paper>_figures.py`):

![Stage scoreboard heatmap](figures/<paper>/scoreboard.png)

## Gaps and contradictions

Where the paper disagrees with itself (text vs. table hyperparameters),
where released data disagrees with the paper, and what is simply not
reported. Record which source this note trusts. Distinct from open
questions: these are things the paper *said*, inconsistently.

## Open questions / follow-ups

- ...

## Figures

List of generated figures for this paper and the script that makes them:

- `figures/<paper>/scoreboard.png` (+ `.plotly.html`) — from
  `scripts/<paper>_figures.py`

## Scratch

Scripts and one-off explorations related to this paper: (list them)
