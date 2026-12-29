---
name: paper-to-course-note
description: Use when given a link to a model paper or technical report to break down, compare with the RLHF Book course, or add to notes/training-library/, or when updating or checking an existing paper note there.
---

# Paper To Course Note

Follow `notes/training-library/PLAYBOOK.md` from step 1. It is the only copy of
the procedure; read it in full before running anything.

The task is complete when:

- `uv run python notes/training-library/scripts/check_note.py` prints `OK` for it
- step 6 of the playbook (the reread) is done; the checker cannot do it

The result is a factsheet for looking things up: facts with page links, and
pointers to where the course covers each technique. It does not judge or correct
the course, teach a lesson, or add commentary. Course files under `teach/` and
`book/` stay unedited.
Notes are fork-only: keep them out of upstream PRs, and commit only when asked.
