# Nemotron-Cascade — Training Curriculum

- **Paper:** Nemotron-Cascade 2: Post-Training LLMs with Cascade RL and Multi-Domain On-Policy Distillation ([arXiv:2603.19220](https://arxiv.org/abs/2603.19220))
- **Companions:** Cascade 1 ([arXiv:2512.13607](https://arxiv.org/abs/2512.13607)), Nemotron 3 Nano report ([arXiv:2512.20848](https://arxiv.org/abs/2512.20848))
- **Model(s):** Nemotron-Cascade 2, starting from Nemotron-3-Nano-30B-A3B-Base (30B MoE, 3B active, 25T pretraining tokens); Cascade 1 variants at 8B/14B
- **Date read:** 2026-12-29
- **One-line summary of the curriculum:** One enormous multi-domain SFT (26.6M examples) → seven short, narrow, fully on-policy GRPO / distillation stages ordered so later stages repair what earlier ones break.

## Pipeline overview

1. **Base model** — Nemotron 3 Nano 30B-A3B base, inherits 25T pretraining tokens. Same base as Nemotron 3 Nano, so the Nano↔Cascade-2 gap is almost pure post-training ([datasheet](sources/nemotron-cascade-datasheet.md), "The same base model scored far higher").
2. **SFT** — 26.6M worked examples across 12 domains (chat 10.6M, math answers 4.4M, competitive programming 4.2M, science 2.7M, scientific coding 1.1M, tool use 822K, math proofs 816K, instruction following 791K, SWE 514K, terminal 490K, long context 234K, safety 4K). Up to 554B tokens — ~8× Nemotron 3 Ultra's SFT stage. 33,000 steps × 64 packs × 256K tokens (~1.5 passes over the data), lr 5e-5 → 5e-6 cosine, 200 warmup steps, AdamW wd 0.1 (Cascade 2 §3, Table 7). Mostly "with reasoning"; an empty think block turns it off. Strong enough that the SFT checkpoint later serves as the math distillation teacher, and there is **no separate math RL stage**.
3. **Instruction-following RL** — GRPO, 180 steps, 369K rollouts, 45,879 prompts with code-verifiable demands ("under 200 words"). Code-only checker; no reward model. Up to 49K tokens per answer; running out of room scores 0. Prompts where every try passes or every try fails are skipped (Cascade 2 §4.2).
4. **Multi-domain RL** — 70 steps, 143K rollouts, 18,147 prompts: 55% STEM MCQA, 30% workplace tools, 15% structured output. Scored by answer keys, final state of a mock database, and a schema validator. Grouped because answers are similar in length and quick to check (Cascade 2 §4.3).
5. **Distillation (MOPD)** — 52 steps, 27K rollouts, 6,171 prompts. Three of the team's *own earlier checkpoints* as per-domain teachers (math: the SFT checkpoint; chat: a side branch of RLHF-on-SFT; instructions/tools/STEM: best checkpoint from stages 3–4). Student writes on-policy, teacher scores each token. 128 prompts × 4 tries, up to 98K tokens (Cascade 2 §4.4). Purpose: rebalance drift from the first two RL stages without more RL.
6. **RLHF** — 25 steps, 51K rollouts. Prompts from HelpSteer3, a commercial-use subset of Arena votes, and synthetic safety prompts. A 235B **generative reward model** compares every pair of the 16 replies. Up to 16K tokens, KL weight 0.03. Reasoning mode only — mixing modes helped scores a little but hurt instruction following beyond repair (Cascade 2 §4.5).
7. **Long-context RL** — 30 steps, 61K rollouts. Nano's multi-document questions, input up to 32K, answer judged by Qwen3-235B. Run **alone** because mixing in other tasks hurt unrelated benchmarks; stopped at 30 steps when answers started to balloon (Cascade 2 §4.6).
8. **Code RL** — 22 steps, 45K rollouts, ~3,500 contest problems after dropping any that gpt-oss-120b solves 8/8. Every unit test must pass; no partial credit. Checking 2,048 programs takes 427 s on 384 CPU cores (Cascade 2 §4.7).
9. **Software-engineering RL** — (a) judged patches: 40–50 steps, ~82–102K rollouts, gpt-oss-120b rates each patch on Cascade 1 repair tasks with easy ones removed; if no try scores above 0.5 the prompt is ignored (§4.8.1). (b) executed agent RL: 3,612 issues (80% R2E-Gym, 20% SWE-Gym), the project's own tests pass/fail in a container, 16 prompts × 64 tries, up to 200 turns and 256K tokens; rollout count not stated (§4.8.2).

Default RL settings throughout: GRPO, fully on-policy (generate, score, one step, repeat), 128 prompts × 16 tries, lr 3e-6 (Cascade 2 §4, Tables 8–10).

### Stage ordering is a first-class design decision

Cascade 1: RLHF → IF → math → code → SWE. Cascade 2 reversed the first two: IF first (because the newer reward model barely disturbs it later), then multi-domain, then distillation to rebalance, then RLHF to win back chat quality, then long context alone, then code, then SWE. The stated rule: there is no universal order — the test is *which stage damages which skill, and whether something later can repair it* (Cascade 2 §4.2; datasheet "The order flipped between versions").

## Stage → course cross-links

| Stage | Book chapter(s) | Lecture(s) | Notes |
|---|---|---|---|
| Base model | `02-related-works.md`, `03-training-overview.md` | `teach/course/lec1-chap1-3.md` | Lecture 1 frames "why RLHF" on the standard base→post-training split; Cascade 2's headline result (Nano base + new post-training ≫ Nano, datasheet payoff table) is a clean lecture-1 anecdote. |
| SFT (26.6M synthetic examples) | `04-instruction-tuning.md`, `12-synthetic-data.md` | `lec2-chap4-5-9.md`, `lec7-chap12-synthetic-data.md` | Lec2 covers IFT mechanics and chat templates; lec7 Part 1 is exactly this data-generation pipeline (seed → author model writes → checkers filter: code verifiers, passing unit tests, role-play judges). Distinctive: SFT data is generated mostly *with* reasoning traces, and "pick the best of several solutions" is taught as its own skill (676K examples). |
| IF RL (code-checker rewards) | `06-policy-gradients.md` (GRPO) | `lec3-chap6-p1.md`, `lec4-chap6-p2.md` | Textbook RLVR: same GRPO machinery as lec3/4's code examples, but the reward is a *deterministic checker*, not a model. The skip-all-pass/all-fail-prompts trick is a nice lec4 aside on advantage collapse (zero group variance → zero gradient). |
| Multi-domain RL (answer keys, DB state, schemas) | `06-policy-gradients.md` | `lec4-chap6-p2.md` | Practical batching lesson for lec4: group tasks only when answer lengths and checker runtimes are similar — one slow checker stalls the whole rollout batch. |
| Distillation (MOPD) | `12-synthetic-data.md` | `lec7-chap12-synthetic-data.md`, `lec10-chap15-regularization.md` | **The star link.** Lec7 Part 2 builds exactly this: word-level (per-token) on-policy distillation, exposure bias in offline KD, the DAgger analogy, off-policy → on-policy. Lec10's "SFT is forward KL, RL is reverse KL — the same two directions appear in distillation" gives the theory frame for why MOPD repairs drift differently than more RL would. Novel vs. lecture: *multiple* self-teachers chosen per domain, teachers are the model's own earlier checkpoints, no warmup SFT (unlike Ultra). |
| RLHF (235B GenRM, pairwise over 16 replies) | `05-reward-models.md`, `10-preferences.md`, `11-preference-data.md` | `lec2-chap4-5-9.md`, `lec8-chap10-11-preferences.md` | Lec2 covers RMs incl. generative RMs; lec8 covers preference data (HelpSteer3, Arena votes are both lecture examples of preference sources). Divergence from the book's "standard" recipe: RLHF is *tiny and late* (25 steps, 51K rollouts vs 369K for IF), reasoning-only, and paired against a KL leash (0.03). The all-pairs-of-16 comparison is GenRM-as-judge at unusual breadth. |
| Long-context RL (LLM judge) | `06-policy-gradients.md` | `lec3-chap6-p1.md` | RLVR with a *judge* instead of a checker — the reward-injection point of lec3's "RLVR: same algorithms, verifiable rewards" applies with the caveat that a judge is not verifiable. The "stopped at 30 steps because answers ballooned" is a live over-optimization signal (see below). |
| Code RL (unit tests, hard problems only) | `06-policy-gradients.md`, `07-reasoning.md` | `lec5-chap7.md`, `lec4-chap6-p2.md` | Lec5 already covers Nemotron 3 Nano — Cascade 2 is the direct sequel on the same base, so it slots into that lecture's timeline. Difficulty filtering (drop what gpt-oss-120b solves 8/8) and the re-sort-every-epoch rule (drop always/never solved, readmit 10% hard / 1% easy) are curriculum-design lessons for lec5's RLVR loop. |
| SWE RL (judged patches, then executed agent RL) | `13-tools.md` | `lec11-chap13-tools.md` | Lec11 Part 3 ("Training for tool use") is the frame: agentic RL in a container with real test runs, 200 turns, 256K context. The two-step design (cheap LLM-judged patches first, expensive executed runs second) is a concrete compute-tiering example. |
| RLHF wrecks strict IF; ordering repairs it | `14-over-optimization.md` | `lec9-chap14-appb-overoptimization.md` | The scoreboard shows it exactly: Cascade 1 RLHF −20.7 IFEval-strict while +20.1 ArenaHard. Lec9's Goodhart/RM-taste material explains it: the RM's taste conflicts with strict formatting rules, and the authors blame prompt overlap with the test set. The fix is *not* a bigger KL — it's stage ordering (repair after damage). |
| KL weight 0.03; small-KL rescue tricks | `15-regularization.md` | `lec10-chap15-regularization.md` | Lec10's KL-penalty section covers exactly this knob. Cascade 1's three-part rescue for a falling-apart RLHF run (KL 1e-3, per-answer loss averaging, reward squashing to [−1,1]) stretched stability from 350 to 950 steps; with a 72B judge, none were needed — a nice empirical footnote to "why over-optimization happens and what helps." |
| Per-stage scoreboard, full eval suite each stage | `16-evaluation.md` | `lec12-chap16-evals.md` | Lec12's "benchmarks mirror the training goals of their era" maps 1:1 onto the scoreboard: the full exam set after *every* stage is what caught the 21-point IFEval loss that averages would have hidden. The medal caveat (2,000 generations per subtask at test time) belongs in lec12's eval-honesty material. |
| **Notable absence: DPO** | `08-direct-alignment.md` | `lec6-chap8-dpo.md` | No preference-optimization stage anywhere in either Cascade paper — RLHF via GRPO + RM only. Good discussion point for lec6: at this scale and with this much RLVR infrastructure, the industry's "DPO is cheaper" argument didn't apply. |

## What's standard vs. novel

**Standard (follows the book's recipe):** SFT-then-RL ordering; GRPO as the workhorse; RLVR with deterministic checkers for code/IF; a preference-based RLHF stage with KL regularization; synthetic SFT data from stronger teachers; skip prompts with zero group variance.

**Novel / divergent:**

- **Scale inversion:** SFT is enormous (554B tokens, ~8× Ultra's) and each RL stage is *tiny* (22–180 steps). The usual story is "RL is where the gains are now"; here SFT did the heavy lifting and RL is a sequence of narrow touch-ups.
- **Cascade ordering as a designed repair chain** — stages are sequenced by what they damage and what repairs it, verified by a full scoreboard after every stage, not by a fixed canonical pipeline.
- **MOPD mid-curve distillation** — on-policy distillation used as a *rebalancing* stage between RL stages, with three self-teachers chosen per domain; reached RLHF-level chat in a third of the steps.
- **No DPO, no separate math RL stage** (math was carried by SFT + distillation from the SFT checkpoint).
- **Reward shaping details:** gate-then-grade (break a rule → 0, else 1 + quality), patch-vs-human-patch judged similarity as reward, difficulty re-sorted every epoch.

## Stage scoreboard

Cascade 1 (8B/14B) published results after every stage; **Cascade 2 has no equivalent per-stage table** — this is the best per-stage view available. Read across a row to follow one skill; deltas vs. the previous column.

| Percent | SFT | RLHF | IF | Math | Code | SWE |
|---|---|---|---|---|---|---|
| ArenaHard, chat | 70.0 | 90.1 (+20.1) | 88.0 (−2.1) | 87.0 (−1.0) | 87.8 | 87.9 |
| IFEval, strict | 70.8 | 50.1 (−20.7) | 90.4 (+40.3) | 92.1 (+1.7) | 90.7 (−1.4) | 90.2 |
| IFBench | 21.2 | 24.5 (+3.3) | 40.5 (+16.0) | 40.4 | 38.1 (−2.3) | 40.8 (+2.7) |
| AIME 2025 | 72.8 | 75.0 (+2.2) | 75.2 | 81.9 (+6.7) | 80.5 (−1.4) | 80.1 |
| AIME 2024 | 83.6 | 86.1 (+2.5) | 86.2 | 90.2 (+4.0) | 89.1 (−1.1) | 89.5 |
| LiveCodeBench v5 | 59.2 | 70.2 (+11.0) | 70.2 | 70.6 | 75.3 (+4.7) | 74.3 (−1.0) |
| LiveCodeBench v6 | 56.7 | 67.2 (+10.5) | 66.7 | 67.4 | 71.5 (+4.1) | 71.1 |
| SWE-bench | 26.1 | 28.2 (+2.1) | 28.3 | 30.6 (+2.3) | 31.6 (+1.0) | 37.2 (+5.6) |
| GPQA | 63.5 | 66.8 (+3.3) | 66.1 | 65.7 | 67.4 (+1.7) | 66.5 |
| MMLU-Pro | 74.4 | 77.8 (+3.4) | 74.5 (−3.3) | 75.0 | 75.3 | 75.7 |

Scores from Cascade 1, Tables 2 and 4–8 ([arXiv:2512.13607](https://arxiv.org/abs/2512.13607)); deltas computed from those scores because a few printed arrows in the 14B column don't match. Most unchanged cells are within the authors' noise band.

**Cascade 2 vs. Nemotron 3 Nano** (same base, datasheet payoff table): LiveCodeBench v6 68.3→87.2, ArenaHard v2 67.7→83.5, MMLU-ProX 59.5→72.5, Terminal-Bench 2.0 8.5→21.1, SWE-bench Verified 38.8→50.2, IFBench 71.5→82.9, HLE 10.6→17.7. Two of fourteen went down: BFCL v4 53.8→52.9, WMT24++ 86.2→84.1. It still trails Qwen3.5-35B-A3B on knowledge and agent work (MMLU-Pro 79.8 vs 85.3, τ²-Bench 58.9 vs 81.2), which the authors attribute to pretraining strength and agent-RL budget.

Generated heatmap (regenerate with `scripts/nemotron-cascade_figures.py`):

![Stage scoreboard heatmap](figures/nemotron-cascade/scoreboard.png)

## Gaps and contradictions

- **SFT counts, card vs. paper:** the dataset card says 13.97M chat examples, the paper ~10.6M; the card also gives 822,213 for both conversational-tool and terminal data while the paper says 490K terminal (one entry looks copied). This note trusts the **paper**.
- **Coding prompts missing:** neither release lists a code RL set, and the SFT card lists no coding subset despite the paper describing 5.3M coding examples.
- **Distillation hyperparameters:** lr 2e-6 in the text vs. 3e-6 in the table. This note trusts the **tables**.
- **RLHF steps:** "around 30" in text vs. 25 in the table. Tables win.
- **Cascade 1 batch sizes:** 128 in text vs. 256 in appendix for RLHF and IF — doubles/halves rollout counts, which is why the overview above gives *steps* for those stages.
- **Agent RL scale:** the final stage has a batch size but no step count, so its rollouts (64 tries × up to 200 turns) are unknown — possibly the most expensive stage in the curriculum.
- **Distillation prompts:** paper says chat prompts were in the mix; the released set lists only math, instructions, STEM, structured output, and workplace tasks.

## Open questions / follow-ups

- Does the damage-repair ordering transfer below 30B, or is it an artifact of the SFT checkpoint already being strong? Cascade 1's 8B intermediate checkpoints are released precisely for rerunning single stages.
- Is MOPD a general-purpose "drift repair" tool, or does it only work because all teachers share the student's SFT origin (as the Ultra contrast suggests)?
- The long-context stage stopped early on answer ballooning — is judge-based RLVR on long documents fundamentally length-unstable?
- Gold-medal results used heavy test-time search (up to 2,000 generations per subtask); what's the pass@1 gap?

## Figures

- `figures/nemotron-cascade/scoreboard.png` (+ `scoreboard.plotly.html`) — from `scripts/nemotron-cascade_figures.py`. Heatmap of the Cascade 1 per-stage scoreboard above; deltas vs. the previous stage.

## Scratch

- Primary working source (besides the arXiv papers) was the interactive datasheet extract "Nemotron-Cascade training pipeline" (HTML + Markdown, shared as a desktop attachment; not copied here — all load-bearing facts are transcribed above with section pointers).
- Hugging Face counts cited by the datasheet were read from card copies dated 13–21 December 2026.
