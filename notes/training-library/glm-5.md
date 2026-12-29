# GLM-5

| | |
|---|---|
| **Paper** | [GLM-5: from Vibe Coding to Agentic Engineering](https://arxiv.org/abs/2602.15763v2) (G5) |
| **Also** | [Model card](https://huggingface.co/zai-org/GLM-5) (CARD); predecessor: [GLM-4.5 report](https://arxiv.org/abs/2508.06471v1) (G45); IcePop: [Ring-1T report](https://arxiv.org/abs/2510.18855v2) (RING) |
| **Paper date** | 2026-02 |
| **From** | Zhipu AI and Tsinghua University [G5 p. 1] |
| **Base model** | Its own, trained on 28.5 trillion tokens [G5 p. 4] |
| **Sizes** | 744B mixture of experts, 40B active [G5 p. 4] |
| **Recipe** | SFT → reasoning RL → agentic RL → general RL → on-policy distillation |
| **Released** | Code, models [G5 p. 1] |

## Order of stages

- Called progressive alignment, with human-style alignment as the last RL stage [G5 p. 10]
- Distillation comes last, to recover skills lost during sequential RL [G5 p. 13]
- Pipeline diagram: Figure 5 [G5 p. 4]

<!-- lookup: recipes, stage-order, forgetting -->

**In the course**

- *Post-training recipes:* [Chapter 3, “Canonical Training Recipes”](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lecture 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *Sequential or parallel stages:* [Chapter 3, “Transition to MOPD and Agents”](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents) · [Q&A 3 slide 2](https://rlhfbook.com/teach/course/qa-03/#2) · [video 1:11](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=71)
- *Forgetting:* [Chapter 15, “Retaining by Doing: On-Policy Data Mitigates Forgetting”](https://rlhfbook.com/c/15-regularization#retaining-by-doing-on-policy-data-mitigates-forgetting) · [Lecture 10 slide 22](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#22) · [video 22:14](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1334)

<!-- /lookup -->

## Stage 1: SFT

| | Value | Source |
|---|---|---|
| **Data** | General chat, reasoning, coding and agent data | [G5 p. 10] |
| **Filtering** | Math and science problems kept only if hard for GLM-4.7 | [G5 p. 11] |
| **Data improvement** | Expert RL and rejection sampling, for coding and agent data | [G5 p. 11] |
| **Loss** | Wrong steps in agent trajectories stay in context but are masked | [G5 p. 11] |
| **Max context** | 202,752 tokens | [G5 p. 11] |
| **Precision** | INT4 quantization-aware training | [G5 p. 10] |

<!-- lookup: sft, sft-data, rejection-sampling -->

**In the course**

- *Instruction tuning (SFT):* [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)
- *SFT data and prompt budgets:* [Chapter 4, “Best Practices for Instruction Tuning”](https://rlhfbook.com/c/04-instruction-tuning#best-practices-for-instruction-tuning) · [Lecture 2 slide 25](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#25) · [video 14:40](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=880)
- *Rejection sampling:* [Chapter 9](https://rlhfbook.com/c/09-rejection-sampling) · [Lecture 2 slide 62](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#62) · [video 43:57](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2637) · [code](../../code/rejection_sampling/README.md)

<!-- /lookup -->

## Stage 2: Reasoning RL

| | Value | Source |
|---|---|---|
| **Data** | Math, science, code and tool-integrated reasoning, in roughly equal parts | [G5 p. 12] |
| **Filtering** | Math and science problems that GLM-4.7 rarely or never solves but stronger models can | [G5 p. 12] |
| **Reward** | Pass or fail, from judge models or evaluation systems | [G5 p. 12] |
| **Algorithm** | GRPO with IcePop | [G5 p. 11] |
| **KL penalty** | None | [G5 p. 11] |
| **Batch size, group size** | 32, 32 | [G5 p. 12] |
| **Clip range** | 0.2 below, 0.28 above | [G5 p. 12] |
| **IcePop limit (written β)** | 2: tokens are dropped if sampler and trainer probabilities differ by more than this factor | [G5 p. 12] |

- A non-deterministic top-k step in sparse attention sharply degraded RL after a few steps; a deterministic one fixed it [G5 p. 12]
- IcePop was introduced with Ring-1T [RING p. 6]

<!-- lookup: rlvr, grpo, prompt-filtering, kl-rlvr, off-policy-correction -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *GRPO:* [Chapter 6, “Group Relative Policy Optimization (GRPO)”](https://rlhfbook.com/c/06-policy-gradients#group-relative-policy-optimization-grpo) · [Lecture 3 slide 81](https://rlhfbook.com/teach/course/lec3-chap6-p1/#81) · [video 51:18](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=3078) · [code](../../code/policy_gradients/README.md)
- *Difficulty filtering and curricula:* [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 31](https://rlhfbook.com/teach/course/lec5-chap7/#31) · [video 35:03](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2103)
- *KL penalty in RLVR:* [Chapter 6, “Double Regularization”](https://rlhfbook.com/c/06-policy-gradients#double-regularization) · [Q&A 3 slide 7](https://rlhfbook.com/teach/course/qa-03/#7) · [video 4:17](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=257)
- *Sampler and trainer mismatch:* [Chapter 6, “Truncated Importance Sampling”](https://rlhfbook.com/c/06-policy-gradients#truncated-importance-sampling) · [Lecture 10 slide 28](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#28) · [video 28:20](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1700)

<!-- /lookup -->

## Stage 3: Agentic RL

| | Value | Source |
|---|---|---|
| **Coding data** | Over 10K software engineering environments in 9 languages; thousands of terminal environments | [G5 p. 18] |
| **Search data** | Multi-hop questions built from web pages | [G5 p. 18] |
| **Slides** | A separate slide-making expert, trained with SFT, RL and rejection sampling | [G5 p. 20] |
| **Algorithm** | Group-wise policy optimization: reward minus the group mean | [G5 p. 15] |
| **Training** | Asynchronous; weights are sent to the samplers at intervals | [G5 p. 16] |
| **Off-policy correction** | Uses probabilities saved at sampling time; masks tokens outside a set ratio | [G5 p. 16], [G5 p. 17] |
| **Dropped samples** | Too old, or the sandbox crashed | [G5 p. 17] |
| **Tokens** | Passed to the trainer as token IDs, not text | [G5 p. 16] |

- The slide model hid overflowing text and stretched spacing to satisfy the layout reward; the renderer was changed [G5 p. 20]

<!-- lookup: agents, async-rl, off-policy-correction, reward-hacking -->

**In the course**

- *Tool use and agent environments:* [Chapter 13, “Multistep Tool Reasoning”](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lecture 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)
- *Asynchronous RL:* [Chapter 6, “Asynchronous RL Systems”](https://rlhfbook.com/c/06-policy-gradients#asynchronous-rl-systems) · [Lecture 4 slide 47](https://rlhfbook.com/teach/course/lec4-chap6-p2/#47) · [video 21:08](https://www.youtube.com/watch?v=viFNbE11cK8&t=1268)
- *Sampler and trainer mismatch:* [Chapter 6, “Truncated Importance Sampling”](https://rlhfbook.com/c/06-policy-gradients#truncated-importance-sampling) · [Lecture 10 slide 28](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#28) · [video 28:20](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1700)
- *Reward hacking:* [Chapter 14, “Managing Proxy Objectives”](https://rlhfbook.com/c/14-over-optimization#managing-proxy-objectives) · [Lecture 11 slide 33](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33) · [video 33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035)

<!-- /lookup -->

## Stage 4: General RL

| | Value | Source |
|---|---|---|
| **Aims** | Basic correctness, emotional intelligence, quality on specific tasks | [G5 p. 13] |
| **Reward** | Rules, outcome reward models and generative reward models combined | [G5 p. 13] |
| **Human data** | Expert responses used as style anchors | [G5 p. 13] |

<!-- lookup: reward-models, generative-rm -->

**In the course**

- *Reward models:* [Chapter 5, “Training a Bradley-Terry Reward Model”](https://rlhfbook.com/c/05-reward-models#training-a-bradley-terry-reward-model) · [Lecture 2 slide 33](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#33) · [video 25:00](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=1500) · [code](../../code/reward_models/README.md)
- *Generative reward models and LLM judges:* [Chapter 5, “Generative Reward Modeling (a.k.a. LLM-as-a-judge)”](https://rlhfbook.com/c/05-reward-models#generative-reward-modeling-a.k.a.-llm-as-a-judge) · [Lecture 2 slide 58](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#58) · [video 42:23](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2543)

<!-- /lookup -->

## Stage 5: On-policy cross-stage distillation

| | Value | Source |
|---|---|---|
| **Teachers** | Final checkpoints of earlier stages: SFT, reasoning RL, general RL | [G5 p. 13], [G5 p. 14] |
| **Student** | Starts from the general RL weights (Figure 5) | [G5 p. 4] |
| **Prompts** | Sampled from the teachers' RL training sets | [G5 p. 14] |
| **Signal** | Log-ratio of teacher to student for each token, in place of the advantage | [G5 p. 14] |
| **Batch size, group size** | 1024, 1 | [G5 p. 14] |

<!-- lookup: on-policy-distillation, mopd -->

**In the course**

- *On-policy distillation:* [Chapter 12, “From Offline to On-Policy Distillation”](https://rlhfbook.com/c/12-synthetic-data#from-offline-to-on-policy-distillation) · [Lecture 7 slide 26](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#26) · [video 24:42](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=1482)
- *Distilling from several teachers (MOPD):* [Chapter 12, “Modern OPD Variants”](https://rlhfbook.com/c/12-synthetic-data#modern-opd-variants) · [Lecture 7 slide 30](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#30) · [video 31:52](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=1912)

<!-- /lookup -->

## Results

The paper reports no scores between stages. Final model against its predecessor:

| Benchmark | GLM-4.7 | GLM-5 | Source |
|---|---|---|---|
| HLE | 24.8 | 30.5 | [G5 p. 23] |
| AIME 2026 I | 92.9 | 92.7 | [G5 p. 23] |
| SWE-bench Verified | 73.8 | 77.8 | [G5 p. 23] |
| Terminal-Bench 2.0 (Terminus-2) | 41.0 | 56.2 | [G5 p. 23] |
| BrowseComp | 52.0 | 62.0 | [G5 p. 23] |

## Not reported

- SFT data size, RL steps, post-training learning rates, and the algorithm used for general RL

## Where the course mentions it

<!-- mentions -->

**Book**

- Chapter 3: [Transition to MOPD and Agents](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents)
- Chapter 12: [The Path to On-Policy, Teacher-Student Distillation](https://rlhfbook.com/c/12-synthetic-data#the-path-to-on-policy-teacher-student-distillation)

**Slides**

- Lecture 5: [Recent Chinese open models](https://rlhfbook.com/teach/course/lec5-chap7/#28)
- Lecture 10: [2026: The trust region / KL pen. is moving on](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#27) · [A trust region on the sampling distribution](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#28)
- Lecture 11: [Frontier practice: Reward hacking](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33)
- Conversation 1: [GLM-5 (Feb. 2026) — staged RL by capability](https://rlhfbook.com/teach/course/conversation-01/#18)
- Q&A 3: [Dropped it](https://rlhfbook.com/teach/course/qa-03/#8)

**Recordings**

- Post-Training Recipe Questions Answered: [5:37](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=337)
- Open Language Models: Overview, Open Source History, Distillation, Risks, & Chinese Labs: [4:30](https://www.youtube.com/watch?v=79Pnm5hANsA&t=270)
- How Language Models Use Tools and the Path to Agents: [6:54](https://www.youtube.com/watch?v=GMry2DzC304&t=414) · [33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035)
- Regularization in RL, Why RL Generalizes, and Why SFT Forgets: [27:33](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1653)
- The Rise of Reasoning Models: [32:00](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=1920)
- The State of Frontier Post-Training Recipes: [7:54](https://www.youtube.com/watch?v=sbXEPxIazqY&t=474) · [37:05](https://www.youtube.com/watch?v=sbXEPxIazqY&t=2225)
- Q&A 1: Teacher Models, PPO Implementation Questions & More: [3:03](https://www.youtube.com/watch?v=x-MqKBzoxkI&t=183)

<!-- /mentions -->

<!-- sources -->

[G5 p. 1]: https://arxiv.org/pdf/2602.15763v2#page=1
[G5 p. 4]: https://arxiv.org/pdf/2602.15763v2#page=4
[G5 p. 10]: https://arxiv.org/pdf/2602.15763v2#page=10
[G5 p. 11]: https://arxiv.org/pdf/2602.15763v2#page=11
[G5 p. 12]: https://arxiv.org/pdf/2602.15763v2#page=12
[G5 p. 13]: https://arxiv.org/pdf/2602.15763v2#page=13
[G5 p. 14]: https://arxiv.org/pdf/2602.15763v2#page=14
[G5 p. 15]: https://arxiv.org/pdf/2602.15763v2#page=15
[G5 p. 16]: https://arxiv.org/pdf/2602.15763v2#page=16
[G5 p. 17]: https://arxiv.org/pdf/2602.15763v2#page=17
[G5 p. 18]: https://arxiv.org/pdf/2602.15763v2#page=18
[G5 p. 20]: https://arxiv.org/pdf/2602.15763v2#page=20
[G5 p. 23]: https://arxiv.org/pdf/2602.15763v2#page=23
[RING p. 6]: https://arxiv.org/pdf/2510.18855v2#page=6

<!-- /sources -->
