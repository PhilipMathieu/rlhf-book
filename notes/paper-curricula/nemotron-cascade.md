# Nemotron-Cascade 2

| | |
|---|---|
| **Paper** | [Nemotron-Cascade 2: Post-Training LLMs with Cascade RL and Multi-Domain On-Policy Distillation](https://arxiv.org/abs/2603.19220v2) (C2) |
| **Also** | [Nemotron-Cascade](https://arxiv.org/abs/2512.13607v2) (C1); [SFT data card](https://huggingface.co/datasets/nvidia/Nemotron-Cascade-2-SFT-Data) (SFTCARD); [RL data card](https://huggingface.co/datasets/nvidia/Nemotron-Cascade-2-RL-data) (RLCARD) |
| **Paper date** | 2026-03 |
| **From** | NVIDIA |
| **Base model** | Nemotron-3-Nano-30B-A3B-Base [C2 p. 1] |
| **Sizes** | 30B mixture of experts, 3B active [C2 p. 1] |
| **Recipe** | SFT → instruction-following RL → multi-domain RL → on-policy distillation → RLHF → long-context RL → code RL → SWE RL |
| **Released** | Model checkpoint, SFT data, RL data [C2 p. 1] |

## Order of stages

- Chosen to limit interference between domains; the paper says no order is universal [C2 p. 10]
- Instruction following comes first because later RLHF barely affects it, and because it gives a strong teacher for distillation [C2 p. 11]
- Cascade 1 used RLHF, instruction following, math, code, SWE [C1 p. 13]

<!-- lookup: recipes, stage-order, forgetting -->

**In the course**

- *Post-training recipes:* [Chapter 3, “Canonical Training Recipes”](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lecture 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *Sequential or parallel stages:* [Chapter 3, “Transition to MOPD and Agents”](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents) · [Q&A 3 slide 2](https://rlhfbook.com/teach/course/qa-03/#2) · [video 1:11](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=71)
- *Forgetting:* [Chapter 15, “Retaining by Doing: On-Policy Data Mitigates Forgetting”](https://rlhfbook.com/c/15-regularization#retaining-by-doing-on-policy-data-mitigates-forgetting) · [Lecture 10 slide 22](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#22) · [video 22:14](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1334)

<!-- /lookup -->

## Shared RL settings

| | Value | Source |
|---|---|---|
| **Algorithm** | GRPO, strictly on-policy, one gradient update per group of rollouts | [C2 p. 11] |
| **KL penalty** | None, except in RLHF | [C2 p. 11], [C2 p. 15] |
| **Learning rate** | 3e-6; for distillation 2e-6 (text) or 3e-6 (table) | [C2 p. 25], [C2 p. 13] |

| Stage | Steps | Prompts × rollouts per step | Max response | Source |
|---|---|---|---|---|
| Instruction following | 180 | 128 × 16 | 49K | [C2 p. 25] |
| Multi-domain | 70 | 128 × 16 | 49K | [C2 p. 25] |
| Distillation | 52 | 128 × 4 | 98K | [C2 p. 25] |
| RLHF | 25 (table) or about 30 (text) | 128 × 16 | 16K | [C2 p. 25], [C2 p. 15] |
| Long context | 30 | 128 × 16 | 49K | [C2 p. 25] |
| Code | 22 | 128 × 16 | 118K | [C2 p. 25] |
| SWE, single-turn | 40–50 | 128 × 16 | | [C2 p. 15], [C2 p. 16] |
| SWE, agentic | not reported | 16 × 64 | 256K context | [C2 p. 16], [C2 p. 26] |

<!-- lookup: grpo, kl -->

**In the course**

- *GRPO:* [Chapter 6, “Group Relative Policy Optimization (GRPO)”](https://rlhfbook.com/c/06-policy-gradients#group-relative-policy-optimization-grpo) · [Lecture 3 slide 81](https://rlhfbook.com/teach/course/lec3-chap6-p1/#81) · [video 51:18](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=3078) · [code](../../code/policy_gradients/README.md)
- *KL penalty:* [Chapter 15, “KL Divergence in RL Optimization”](https://rlhfbook.com/c/15-regularization#kl-divergence-in-rl-optimization) · [Lecture 10 slide 8](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#8) · [video 2:46](https://www.youtube.com/watch?v=IwpYxANrpUs&t=166)

<!-- /lookup -->

## Stage 1: SFT

| | Value | Source |
|---|---|---|
| **Steps** | 33,000, about 1.5 epochs | [C2 p. 24], [C2 p. 6] |
| **Batch size** | 64 sequences, packed to 256K tokens | [C2 p. 24] |
| **Learning rate** | 5e-5 to 5e-6, cosine | [C2 p. 24] |

| Data | Samples | Source |
|---|---|---|
| Math, without proofs | 1.8M with tools, 2.6M without | [C2 p. 7] |
| Competitive coding | 1.9M Python, 1.0M C++, 1.3M Python with tools | [C2 p. 8] |
| Scientific coding | 1.1M | [C2 p. 8] |
| Science | 1.4M and 1.3M, from two sources | [C2 p. 8] |
| General chat | 4.9M and 4.6M with reasoning; 372K without; 700K multi-turn | [C2 p. 8] |
| Instruction following | 230K and 457K with reasoning; 64K and 40K without | [C2 p. 8] |
| Long context | 160K and 74K, from two sources | [C2 p. 8] |
| Conversational tool use | 822K | [C2 p. 9] |
| Software engineering | 125K agentic, 389K single-turn | [C2 p. 9] |
| Terminal use | 490K | [C2 p. 9] |
| Safety | 4K | [C2 p. 9] |

- Response models include GPT-OSS-120B, DeepSeek-V3.2 and Qwen3-235B, chosen by domain [C2 p. 7], [C2 p. 8], [C2 p. 9]

<!-- lookup: sft, sft-data, synthetic-data -->

**In the course**

- *Instruction tuning (SFT):* [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)
- *SFT data and prompt budgets:* [Chapter 4, “Best Practices for Instruction Tuning”](https://rlhfbook.com/c/04-instruction-tuning#best-practices-for-instruction-tuning) · [Lecture 2 slide 25](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#25) · [video 14:40](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=880)
- *Synthetic data:* [Chapter 12, “The Roles of Synthetic Data”](https://rlhfbook.com/c/12-synthetic-data#the-roles-of-synthetic-data) · [Lecture 7 slide 7](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#7) · [video 4:21](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=261)

<!-- /lookup -->

## Stage 2: Instruction-following RL

| | Value | Source |
|---|---|---|
| **Data** | 45,879 prompts with rules code can check | [RLCARD] |
| **Reward** | Rule check only, no reward model | [C2 p. 11] |
| **Filtering** | Prompts dropped when all rollouts pass or all fail | [C2 p. 11] |
| **Length control** | Unfinished responses score zero | [C2 p. 11] |

<!-- lookup: rlvr, instruction-following, prompt-filtering -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *Precise instruction following:* [Chapter 11, “Structured Preference Data”](https://rlhfbook.com/c/11-preference-data#structured-preference-data) · [Lecture 8 slide 32](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#32) · [video 25:56](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1556)
- *Difficulty filtering and curricula:* [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 31](https://rlhfbook.com/teach/course/lec5-chap7/#31) · [video 35:03](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2103)

<!-- /lookup -->

## Stage 3: Multi-domain RL

| | Value | Source |
|---|---|---|
| **Data** | 18,147 prompts | [RLCARD] |
| **Mix** | 55% multiple-choice STEM, 30% tool calling, 15% structured output | [C2 p. 12] |
| **Why together** | No loss on benchmarks; similar response lengths and checking times | [C2 p. 12] |

<!-- lookup: rlvr, agents -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *Tool use and agent environments:* [Chapter 13, “Multistep Tool Reasoning”](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lecture 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)

<!-- /lookup -->

## Stage 4: Multi-domain on-policy distillation

| | Value | Source |
|---|---|---|
| **Data** | 6,171 prompts | [RLCARD] |
| **Math teacher** | The SFT checkpoint | [C2 p. 13] |
| **Chat teacher** | The SFT checkpoint after RLHF, trained as a side branch | [C2 p. 13] |
| **Third teacher** | A checkpoint from after stages 2 and 3 | [C2 p. 13] |
| **Signal** | Log-ratio of teacher to student for each sampled token | [C2 p. 13] |
| **Purpose** | Rebalance skills that drifted during RL | [C2 p. 12] |

- Math-only comparison on AIME 2025, from 89.9: distillation 92.0 within 30 steps, GRPO 91.0 after 25 [C2 p. 14]
- ArenaHard v2 hard prompts: distillation 85.5 after 52 steps, RLHF 80.7 after 160 [C2 p. 14]

<!-- lookup: on-policy-distillation, mopd -->

**In the course**

- *On-policy distillation:* [Chapter 12, “From Offline to On-Policy Distillation”](https://rlhfbook.com/c/12-synthetic-data#from-offline-to-on-policy-distillation) · [Lecture 7 slide 26](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#26) · [video 24:42](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=1482)
- *Distilling from several teachers (MOPD):* [Chapter 12, “Modern OPD Variants”](https://rlhfbook.com/c/12-synthetic-data#modern-opd-variants) · [Lecture 7 slide 30](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#30) · [video 31:52](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=1912)

<!-- /lookup -->

## Stage 5: RLHF

| | Value | Source |
|---|---|---|
| **Data** | HelpSteer3, a subset of Arena preferences, synthetic safety prompts | [C2 p. 14] |
| **Reward** | Generative reward model, Qwen3-235B, comparing every pair of rollouts | [C2 p. 14] |
| **KL coefficient** | 0.03 | [C2 p. 15] |
| **Mode** | Thinking only; mixing modes hurt instruction following | [C2 p. 14] |

<!-- lookup: generative-rm, preference-data, kl, over-optimization -->

**In the course**

- *Generative reward models and LLM judges:* [Chapter 5, “Generative Reward Modeling (a.k.a. LLM-as-a-judge)”](https://rlhfbook.com/c/05-reward-models#generative-reward-modeling-a.k.a.-llm-as-a-judge) · [Lecture 2 slide 58](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#58) · [video 42:23](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2543)
- *Preference data:* [Chapter 11, “Collecting Preference Data”](https://rlhfbook.com/c/11-preference-data#collecting-preference-data) · [Lecture 8 slide 23](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#23) · [video 20:22](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1222)
- *KL penalty:* [Chapter 15, “KL Divergence in RL Optimization”](https://rlhfbook.com/c/15-regularization#kl-divergence-in-rl-optimization) · [Lecture 10 slide 8](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#8) · [video 2:46](https://www.youtube.com/watch?v=IwpYxANrpUs&t=166)
- *Over-optimization:* [Chapter 14](https://rlhfbook.com/c/14-over-optimization) · [Lecture 9 slide 9](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#9) · [video 4:20](https://www.youtube.com/watch?v=y04JhXpiI4s&t=260)

<!-- /lookup -->

## Stage 6: Long-context RL

| | Value | Source |
|---|---|---|
| **Data** | Question answering, inputs up to 32K tokens | [C2 p. 15] |
| **Reward** | LLM judge, Qwen3-235B | [C2 p. 15] |
| **Why alone** | Adding other domains hurt unrelated benchmarks | [C2 p. 15] |
| **Stopped** | At about 30 steps, when responses began to grow quickly | [C2 p. 15] |

<!-- lookup: generative-rm -->

**In the course**

- *Generative reward models and LLM judges:* [Chapter 5, “Generative Reward Modeling (a.k.a. LLM-as-a-judge)”](https://rlhfbook.com/c/05-reward-models#generative-reward-modeling-a.k.a.-llm-as-a-judge) · [Lecture 2 slide 58](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#58) · [video 42:23](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2543)

<!-- /lookup -->

## Stage 7: Code RL

| | Value | Source |
|---|---|---|
| **Data** | 3.5K contest prompts, after dropping those GPT-OSS-120B solves in 8 of 8 tries | [C2 p. 15] |
| **Reward** | All tests pass, or nothing | [C2 p. 15] |
| **Checking** | 2,048 programs per step, 427.2 seconds on 384 CPU cores | [C2 p. 15] |

<!-- lookup: rlvr, prompt-filtering, reward-hacking -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *Difficulty filtering and curricula:* [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 31](https://rlhfbook.com/teach/course/lec5-chap7/#31) · [video 35:03](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2103)
- *Reward hacking:* [Chapter 14, “Managing Proxy Objectives”](https://rlhfbook.com/c/14-over-optimization#managing-proxy-objectives) · [Lecture 11 slide 33](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33) · [video 33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035)

<!-- /lookup -->

## Stage 8: Software-engineering RL

| | Value | Source |
|---|---|---|
| **Single-turn repair** | Patches scored by GPT-OSS-120B; prompts skipped if no rollout scores above 0.5 | [C2 p. 15], [C2 p. 16] |
| **Agentic** | OpenHands, up to 200 turns, scored by running the tests | [C2 p. 16] |
| **Agentic data** | 3,612 samples | [RLCARD] |
| **Agentic filtering** | Drops tasks solved in all 16 tries, and 90% of those never solved | [C2 p. 16] |

- Single-turn training also raised the agentic score, from 49.8% to 50.8% [C2 p. 16]

<!-- lookup: agents, rlvr -->

**In the course**

- *Tool use and agent environments:* [Chapter 13, “Multistep Tool Reasoning”](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lecture 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)
- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)

<!-- /lookup -->

## Results by stage (Cascade 1)

Cascade 2 reports final scores only. Cascade 1 reports every stage:

<!-- scoreboard: 0 -->
Nemotron-Cascade 1, 8B unified model; thinking on, except IFEval (thinking off). Change from the previous column in brackets. [C1 p. 14], [C1 p. 19], [C1 p. 21], [C1 p. 24], [C1 p. 25], [C1 p. 28]

| Benchmark | SFT | RLHF | IF-RL | Math RL | Code RL | SWE RL |
|---|---|---|---|---|---|---|
| MMLU | 83.0 | 83.1 (+0.1) | 83.4 (+0.3) | 83.4 (+0.0) | 83.7 (+0.3) | 83.7 (+0.0) |
| MMLU-Pro | 74.4 | 77.8 (+3.4) | 74.5 (−3.3) | 75.0 (+0.5) | 75.3 (+0.3) | 75.7 (+0.4) |
| GPQA Diamond | 63.5 | 66.8 (+3.3) | 66.1 (−0.7) | 65.7 (−0.4) | 67.4 (+1.7) | 66.5 (−0.9) |
| ArenaHard | 70.0 | 90.1 (+20.1) | 88.0 (−2.1) | 87.0 (−1.0) | 87.8 (+0.8) | 87.9 (+0.1) |
| IFEval | 70.8 | 50.1 (−20.7) | 90.4 (+40.3) | 92.1 (+1.7) | 90.7 (−1.4) | 90.2 (−0.5) |
| IFBench | 21.2 | 24.5 (+3.3) | 40.5 (+16.0) | 40.4 (−0.1) | 38.1 (−2.3) | 40.8 (+2.7) |
| AIME 2024 | 83.6 | 86.1 (+2.5) | 86.2 (+0.1) | 90.2 (+4.0) | 89.1 (−1.1) | 89.5 (+0.4) |
| AIME 2025 | 72.8 | 75.0 (+2.2) | 75.2 (+0.2) | 81.9 (+6.7) | 80.5 (−1.4) | 80.1 (−0.4) |
| LiveCodeBench v5 | 59.2 | 70.2 (+11.0) | 70.2 (+0.0) | 70.6 (+0.4) | 75.3 (+4.7) | 74.3 (−1.0) |
| LiveCodeBench v6 | 56.7 | 67.2 (+10.5) | 66.7 (−0.5) | 67.4 (+0.7) | 71.5 (+4.1) | 71.1 (−0.4) |
| SWE-bench Verified | 26.1 | 28.2 (+2.1) | 28.3 (+0.1) | 30.6 (+2.3) | 31.6 (+1.0) | 37.2 (+5.6) |

![Score after each stage](figures/nemotron-cascade/scoreboard-0.png)
<!-- /scoreboard -->

| Cascade 1 stage, 8B unified | Steps | Source |
|---|---|---|
| RLHF | 800 | [C1 p. 46] |
| Instruction following | 2300, then 800 | [C1 p. 47] |
| Math | 500 | [C1 p. 47] |
| Code | 90 | [C1 p. 48] |

- Each of these stages used 8 rollouts per prompt [C1 p. 46], [C1 p. 47], [C1 p. 48]

## Not reported

- Cascade 2 scores after each stage
- Steps in the agentic SWE stage

## Where the course mentions it

<!-- mentions -->

**Book**

- Chapter 12: [Balancing AI and Human Feedback Data](https://rlhfbook.com/c/12-synthetic-data#balancing-ai-and-human-feedback-data)

**Slides**

- Q&A 3: [Cascade RL: A sequential recipe](https://rlhfbook.com/teach/course/qa-03/#5) · [Cascade RL 2: A sequential recipe + on-pol distillation](https://rlhfbook.com/teach/course/qa-03/#6)

<!-- /mentions -->

<!-- sources -->

[C1 p. 13]: https://arxiv.org/pdf/2512.13607v2#page=13
[C1 p. 14]: https://arxiv.org/pdf/2512.13607v2#page=14
[C1 p. 19]: https://arxiv.org/pdf/2512.13607v2#page=19
[C1 p. 21]: https://arxiv.org/pdf/2512.13607v2#page=21
[C1 p. 24]: https://arxiv.org/pdf/2512.13607v2#page=24
[C1 p. 25]: https://arxiv.org/pdf/2512.13607v2#page=25
[C1 p. 28]: https://arxiv.org/pdf/2512.13607v2#page=28
[C1 p. 46]: https://arxiv.org/pdf/2512.13607v2#page=46
[C1 p. 47]: https://arxiv.org/pdf/2512.13607v2#page=47
[C1 p. 48]: https://arxiv.org/pdf/2512.13607v2#page=48
[C2 p. 1]: https://arxiv.org/pdf/2603.19220v2#page=1
[C2 p. 6]: https://arxiv.org/pdf/2603.19220v2#page=6
[C2 p. 7]: https://arxiv.org/pdf/2603.19220v2#page=7
[C2 p. 8]: https://arxiv.org/pdf/2603.19220v2#page=8
[C2 p. 9]: https://arxiv.org/pdf/2603.19220v2#page=9
[C2 p. 10]: https://arxiv.org/pdf/2603.19220v2#page=10
[C2 p. 11]: https://arxiv.org/pdf/2603.19220v2#page=11
[C2 p. 12]: https://arxiv.org/pdf/2603.19220v2#page=12
[C2 p. 13]: https://arxiv.org/pdf/2603.19220v2#page=13
[C2 p. 14]: https://arxiv.org/pdf/2603.19220v2#page=14
[C2 p. 15]: https://arxiv.org/pdf/2603.19220v2#page=15
[C2 p. 16]: https://arxiv.org/pdf/2603.19220v2#page=16
[C2 p. 24]: https://arxiv.org/pdf/2603.19220v2#page=24
[C2 p. 25]: https://arxiv.org/pdf/2603.19220v2#page=25
[C2 p. 26]: https://arxiv.org/pdf/2603.19220v2#page=26
[RLCARD]: https://huggingface.co/datasets/nvidia/Nemotron-Cascade-2-RL-data/raw/main/README.md

<!-- /sources -->
