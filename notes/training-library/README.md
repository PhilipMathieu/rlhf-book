# Training recipe library

Factsheets on how specific models were post-trained, each stage linked to where
the RLHF Book course covers it. Personal notes: fork-only, never PR upstream.

## Models

<!-- library -->

| Model | Paper date | Sizes | Recipe |
|---|---|---|---|
| [Tülu 3](tulu3.md) | 2024-11 | 8B, 70B, 405B | SFT → DPO → RLVR |
| [DeepSeek-R1](deepseek-r1.md) | 2025-01 | 671B mixture of experts, 37B active | cold-start SFT → reasoning RL → SFT → general RL |
| [Gemma 3](gemma-3.md) | 2025-03 | 1B, 4B, 12B, 27B | pre-training with knowledge distillation → post-training (distillation from a large IT teacher + RL with BOND, WARM, WARP) |
| [MedGemma 27B](medgemma-27b.md) | 2025-07 | 27B, optimized for text-only inputs | post-training alone (distillation + RL); no vision encoder enhancement or decoder pretraining |
| [MedGemma 4B](medgemma-4b.md) | 2025-07 | 4B language model with a 400M SigLIP vision encoder | vision encoder enhancement → multimodal decoder pretraining → post-training (distillation + RL) |
| [MedSigLIP](medsiglip.md) | 2025-07 | 400M parameter vision encoder and 400M parameter text encoder | fine-tune the SigLIP vision encoder on medical image-text pairs mixed into the original SigLIP training data |
| [GLM-5](glm-5.md) | 2026-02 | 744B mixture of experts, 40B active | SFT → reasoning RL → agentic RL → general RL → on-policy distillation |
| [Nemotron-Cascade 2](nemotron-cascade.md) | 2026-03 | 30B mixture of experts, 3B active | SFT → instruction-following RL → multi-domain RL → on-policy distillation → RLHF → long-context RL → code RL → SWE RL |
| [Gemma 4](gemma-4.md) | 2026-07 | E2B (2.3B effective), E4B (4.5B effective), 12B, 26B-A4B (MoE, 3.8B active), 31B | pre-training similar to Gemma 3 → post-training similar to Gemma 3, plus a thinking mode |
| [GLM-5.3](glm-5-3.md) | 2026-08 | Mixture of experts, 256 experts and 78 layers; total not stated | GLM-5.2 base → scaled-up agentic RL; full stage order not reported |
| [MedGemma 2](medgemma-2.md) | 2026-12 | E4B (~8B total, 4.5B effective) and 26B MoE A4B (25.2B total, 3.8B active) | post-trained from Gemma 4 on medical data; stage order not reported |

<!-- /library -->

## By course topic

Going the other way: from a topic in the course to the recipes that use it.

<!-- by-topic -->

| Topic | In the course | Recipes that use it |
|---|---|---|
| Post-training recipes | [Chapter 3, “Canonical Training Recipes”](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lecture 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [MedGemma 27B](medgemma-27b.md), [MedGemma 4B](medgemma-4b.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md), [Gemma 4](gemma-4.md), [GLM-5.3](glm-5-3.md), [MedGemma 2](medgemma-2.md) |
| Sequential or parallel stages | [Chapter 3, “Transition to MOPD and Agents”](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents) · [Q&A 3 slide 2](https://rlhfbook.com/teach/course/qa-03/#2) · [video 1:11](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=71) | [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [MedGemma 27B](medgemma-27b.md), [MedGemma 4B](medgemma-4b.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md), [Gemma 4](gemma-4.md) |
| Instruction tuning (SFT) | [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [MedGemma 4B](medgemma-4b.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md), [Gemma 4](gemma-4.md) |
| SFT data and prompt budgets | [Chapter 4, “Best Practices for Instruction Tuning”](https://rlhfbook.com/c/04-instruction-tuning#best-practices-for-instruction-tuning) · [Lecture 2 slide 25](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#25) · [video 14:40](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=880) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| Synthetic data | [Chapter 12, “The Roles of Synthetic Data”](https://rlhfbook.com/c/12-synthetic-data#the-roles-of-synthetic-data) · [Lecture 7 slide 7](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#7) · [video 4:21](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=261) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [MedGemma 27B](medgemma-27b.md), [MedGemma 4B](medgemma-4b.md), [Nemotron-Cascade 2](nemotron-cascade.md), [MedGemma 2](medgemma-2.md) |
| Distillation by training on model outputs | [Chapter 12, “Distillation with Synthetic Data”](https://rlhfbook.com/c/12-synthetic-data#distillation-with-synthetic-data) · [Lecture 7 slide 15](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#15) · [video 8:41](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=521) | [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [MedGemma 27B](medgemma-27b.md), [MedGemma 4B](medgemma-4b.md), [Gemma 4](gemma-4.md) |
| Preference data | [Chapter 11, “Collecting Preference Data”](https://rlhfbook.com/c/11-preference-data#collecting-preference-data) · [Lecture 8 slide 23](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#23) · [video 20:22](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1222) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| On-policy synthetic preferences | [Chapter 8, “DAAs with Synthetic Preference Data”](https://rlhfbook.com/c/08-direct-alignment#daas-with-synthetic-preference-data) · [Lecture 6 slide 47](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#47) · [video 36:52](https://www.youtube.com/watch?v=6g6b4gvO-y0&t=2212) | [Tülu 3](tulu3.md) |
| AI feedback (RLAIF) | [Chapter 12, “AI Feedback”](https://rlhfbook.com/c/12-synthetic-data#ai-feedback) · [Lecture 7 slide 37](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#37) · [video 37:56](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=2276) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md) |
| Precise instruction following | [Chapter 11, “Structured Preference Data”](https://rlhfbook.com/c/11-preference-data#structured-preference-data) · [Lecture 8 slide 32](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#32) · [video 25:56](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1556) | [Tülu 3](tulu3.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| DPO | [Chapter 8, “How DPO Works”](https://rlhfbook.com/c/08-direct-alignment#how-dpo-works) · [Lecture 6 slide 36](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#36) · [video 24:17](https://www.youtube.com/watch?v=6g6b4gvO-y0&t=1457) · [code](../../code/direct_alignment/README.md) | [Tülu 3](tulu3.md) |
| DPO compared with RL | [Chapter 8, “DAAs vs. RL: Online vs. Offline Data”](https://rlhfbook.com/c/08-direct-alignment#daas-vs.-rl-online-vs.-offline-data) · [Lecture 6 slide 48](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#48) | [Tülu 3](tulu3.md) |
| Reward models | [Chapter 5, “Training a Bradley-Terry Reward Model”](https://rlhfbook.com/c/05-reward-models#training-a-bradley-terry-reward-model) · [Lecture 2 slide 33](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#33) · [video 25:00](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=1500) · [code](../../code/reward_models/README.md) | [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [MedGemma 27B](medgemma-27b.md), [MedGemma 4B](medgemma-4b.md), [GLM-5](glm-5.md), [Gemma 4](gemma-4.md) |
| Generative reward models and LLM judges | [Chapter 5, “Generative Reward Modeling (a.k.a. LLM-as-a-judge)”](https://rlhfbook.com/c/05-reward-models#generative-reward-modeling-a.k.a.-llm-as-a-judge) · [Lecture 2 slide 58](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#58) · [video 42:23](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2543) | [DeepSeek-R1](deepseek-r1.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| PPO | [Chapter 6, “Proximal Policy Optimization (PPO)”](https://rlhfbook.com/c/06-policy-gradients#proximal-policy-optimization-ppo) · [Lecture 3 slide 56](https://rlhfbook.com/teach/course/lec3-chap6-p1/#56) · [video 34:10](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=2050) · [code](../../code/policy_gradients/README.md) | [Tülu 3](tulu3.md), [GLM-5.3](glm-5-3.md) |
| Value function | [Chapter 6, “Value Functions and PPO”](https://rlhfbook.com/c/06-policy-gradients#value-functions-and-ppo) · [Lecture 4 slide 30](https://rlhfbook.com/teach/course/lec4-chap6-p2/#30) · [video 27:41](https://www.youtube.com/watch?v=i-AIMpZHgeg&t=1661) | [Tülu 3](tulu3.md), [GLM-5.3](glm-5-3.md) |
| GRPO | [Chapter 6, “Group Relative Policy Optimization (GRPO)”](https://rlhfbook.com/c/06-policy-gradients#group-relative-policy-optimization-grpo) · [Lecture 3 slide 81](https://rlhfbook.com/teach/course/lec3-chap6-p1/#81) · [video 51:18](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=3078) · [code](../../code/policy_gradients/README.md) | [DeepSeek-R1](deepseek-r1.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| RL with verifiable rewards (RLVR) | [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [MedGemma 27B](medgemma-27b.md), [MedGemma 4B](medgemma-4b.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md), [GLM-5.3](glm-5-3.md) |
| Format and language-consistency rewards | [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 32](https://rlhfbook.com/teach/course/lec5-chap7/#32) · [video 40:10](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2410) | [DeepSeek-R1](deepseek-r1.md) |
| Inference-time scaling | [Chapter 7, “RL Training vs. Inference-Time Scaling”](https://rlhfbook.com/c/07-reasoning#rl-training-vs.-inference-time-scaling) · [Lecture 5 slide 7](https://rlhfbook.com/teach/course/lec5-chap7/#7) · [video 5:46](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=346) | [DeepSeek-R1](deepseek-r1.md), [MedGemma 27B](medgemma-27b.md), [Gemma 4](gemma-4.md), [MedGemma 2](medgemma-2.md) |
| Difficulty filtering and curricula | [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 31](https://rlhfbook.com/teach/course/lec5-chap7/#31) · [video 35:03](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2103) | [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| KL penalty | [Chapter 15, “KL Divergence in RL Optimization”](https://rlhfbook.com/c/15-regularization#kl-divergence-in-rl-optimization) · [Lecture 10 slide 8](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#8) · [video 2:46](https://www.youtube.com/watch?v=IwpYxANrpUs&t=166) | [Nemotron-Cascade 2](nemotron-cascade.md) |
| KL penalty in RLVR | [Chapter 6, “Double Regularization”](https://rlhfbook.com/c/06-policy-gradients#double-regularization) · [Q&A 3 slide 7](https://rlhfbook.com/teach/course/qa-03/#7) · [video 4:17](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=257) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [GLM-5](glm-5.md) |
| Over-optimization | [Chapter 14](https://rlhfbook.com/c/14-over-optimization) · [Lecture 9 slide 9](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#9) · [video 4:20](https://www.youtube.com/watch?v=y04JhXpiI4s&t=260) | [Tülu 3](tulu3.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| Reward hacking | [Chapter 14, “Managing Proxy Objectives”](https://rlhfbook.com/c/14-over-optimization#managing-proxy-objectives) · [Lecture 11 slide 33](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33) · [video 33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035) | [DeepSeek-R1](deepseek-r1.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md), [GLM-5.3](glm-5-3.md) |
| Forgetting | [Chapter 15, “Retaining by Doing: On-Policy Data Mitigates Forgetting”](https://rlhfbook.com/c/15-regularization#retaining-by-doing-on-policy-data-mitigates-forgetting) · [Lecture 10 slide 22](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#22) · [video 22:14](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1334) | [MedGemma 4B](medgemma-4b.md), [MedSigLIP](medsiglip.md), [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| Asynchronous RL | [Chapter 6, “Asynchronous RL Systems”](https://rlhfbook.com/c/06-policy-gradients#asynchronous-rl-systems) · [Lecture 4 slide 47](https://rlhfbook.com/teach/course/lec4-chap6-p2/#47) · [video 21:08](https://www.youtube.com/watch?v=viFNbE11cK8&t=1268) | [Tülu 3](tulu3.md), [GLM-5](glm-5.md), [GLM-5.3](glm-5-3.md) |
| Sampler and trainer mismatch | [Chapter 6, “Truncated Importance Sampling”](https://rlhfbook.com/c/06-policy-gradients#truncated-importance-sampling) · [Lecture 10 slide 28](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#28) · [video 28:20](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1700) | [GLM-5](glm-5.md), [GLM-5.3](glm-5-3.md) |
| On-policy distillation | [Chapter 12, “From Offline to On-Policy Distillation”](https://rlhfbook.com/c/12-synthetic-data#from-offline-to-on-policy-distillation) · [Lecture 7 slide 26](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#26) · [video 24:42](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=1482) | [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| Distilling from several teachers (MOPD) | [Chapter 12, “Modern OPD Variants”](https://rlhfbook.com/c/12-synthetic-data#modern-opd-variants) · [Lecture 7 slide 30](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#30) · [video 31:52](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=1912) | [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md) |
| Tool use and agent environments | [Chapter 13, “Multistep Tool Reasoning”](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lecture 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589) | [GLM-5](glm-5.md), [Nemotron-Cascade 2](nemotron-cascade.md), [Gemma 4](gemma-4.md), [GLM-5.3](glm-5-3.md), [MedGemma 2](medgemma-2.md) |
| Rejection sampling | [Chapter 9](https://rlhfbook.com/c/09-rejection-sampling) · [Lecture 2 slide 62](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#62) · [video 43:57](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2637) · [code](../../code/rejection_sampling/README.md) | [DeepSeek-R1](deepseek-r1.md), [GLM-5](glm-5.md) |
| Chat style and chat evaluations | [Appendix B, “The Chattiness Balance”](https://rlhfbook.com/c/appendix-b-style#the-chattiness-balance) · [Lecture 9 slide 21](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#21) · [video 17:23](https://www.youtube.com/watch?v=y04JhXpiI4s&t=1043) | [Tülu 3](tulu3.md), [Gemma 3](gemma-3.md), [Gemma 4](gemma-4.md) |
| Safety and refusals | [Chapter 14, “Over-Refusal and Too Much RLHF”](https://rlhfbook.com/c/14-over-optimization#over-refusal-and-too-much-rlhf) · [Lecture 9 slide 14](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#14) · [video 11:08](https://www.youtube.com/watch?v=y04JhXpiI4s&t=668) | [DeepSeek-R1](deepseek-r1.md) |
| Rubrics | [Chapter 12, “Rubrics: Prompt-Specific AI Feedback for Training”](https://rlhfbook.com/c/12-synthetic-data#rubrics-prompt-specific-ai-feedback-for-training) · [Lecture 7 slide 46](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#46) · [video 45:40](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=2740) | – |
| Contamination | [Chapter 16, “Contamination”](https://rlhfbook.com/c/16-evaluation#contamination) · [Lecture 12 slide 32](https://rlhfbook.com/teach/course/lec12-chap16-evals/#32) · [video 27:02](https://www.youtube.com/watch?v=dFafQmClYq4&t=1622) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md), [Gemma 3](gemma-3.md), [Gemma 4](gemma-4.md) |
| Evaluation variance | [Appendix C, “Evaluation Variance”](https://rlhfbook.com/c/appendix-c-practical#evaluation-variance) · [Lecture 12 slide 27](https://rlhfbook.com/teach/course/lec12-chap16-evals/#27) · [video 21:33](https://www.youtube.com/watch?v=dFafQmClYq4&t=1293) | [Tülu 3](tulu3.md), [DeepSeek-R1](deepseek-r1.md) |

<!-- /by-topic -->

## Add a model

```text
/paper-to-course-note https://arxiv.org/abs/2411.15124
```

The steps are in [PLAYBOOK.md](PLAYBOOK.md).

## Course / chapter cheat sheet

Lecture-to-chapter mapping as of the last sync with upstream — fix this table
when lecture files are renamed or split (see `lec9-plan.md` for the split
precedent).

| Lecture | File | Book chapters | Topic |
|---|---|---|---|
| 0 | `lec0-prereq-review.md` | — | Prereq review |
| 1 | `lec1-chap1-3.md` | 1–3 | Intro, why RLHF |
| 2 | `lec2-chap4-5-9.md` | 4, 5, 9 | Instruction tuning, reward models, rejection sampling |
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
| Q&A 1–3 | `qa-01.md`, `qa-02.md`, `qa-03.md` | — | Reader questions; Q&A 3 covers Nemotron-Cascade |
| Conversation 1 | `conversation-01.md` | — | How post-training recipes evolved |

Chapter sources live in `book/chapters/` (numbered files); runnable technique
examples live in `code/` (see `code/README.md` for the chapter mapping).

## Files

- `<slug>.md`: one factsheet per model, all in the shape of `TEMPLATE.md`
- `data/<slug>.json`: pinned paper versions and scores after each stage
- `data/course_index.json`: every course topic and its book section, slide,
  recording and code. All course links come from here, so fix them here.
- `scripts/`: fetch, render, check and export; see [its README](scripts/README.md)
- `figures/<slug>/`: score heatmaps
- `sources/`, `html/`: downloaded papers and HTML exports (gitignored)

Tables between `<!-- name -->` markers are generated by `render.py`; edit the
data or the markers, not the tables.
