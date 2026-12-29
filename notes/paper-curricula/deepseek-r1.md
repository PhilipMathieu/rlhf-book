# DeepSeek-R1

| | |
|---|---|
| **Paper** | [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/abs/2501.12948v2) (R1) |
| **Paper date** | 2025-01 |
| **From** | DeepSeek-AI [R1 p. 1] |
| **Base model** | DeepSeek-V3-Base, trained on 14.8 trillion tokens [R1 p. 13] |
| **Sizes** | 671B mixture of experts, 37B active [R1 p. 41] |
| **Recipe** | cold-start SFT → reasoning RL → SFT → general RL |
| **Released** | Weights for R1, R1-Zero and six distilled models; inference code [R1 p. 65] |

## Order of stages

- R1-Zero is a separate run, RL only; its filtered and rewritten outputs supply the cold-start data for R1 [R1 p. 6]
- Checkpoints: Dev1 after the cold-start SFT, Dev2 after reasoning RL, Dev3 after the second SFT, then R1 [R1 p. 6]
- The second SFT starts again from DeepSeek-V3-Base, not from Dev2; Dev2 supplies its reasoning data [R1 p. 6]
- RL is there to find reasoning strategies; SFT is there for tasks without a reliable reward, such as creative writing [R1 p. 63]
- Pipeline diagram: Figure 2 [R1 p. 6]

<!-- lookup: recipes, stage-order -->

**In the course**

- *Post-training recipes:* [Chapter 3, “Canonical Training Recipes”](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lecture 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *Sequential or parallel stages:* [Chapter 3, “Transition to MOPD and Agents”](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents) · [Q&A 3 slide 2](https://rlhfbook.com/teach/course/qa-03/#2) · [video 1:11](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=71)

<!-- /lookup -->

## RL data

| Data | Prompts | Checked by | Source |
|---|---|---|---|
| Math | 26K, no proofs | Match with the reference answer: 1 or 0 | [R1 p. 19] |
| Code | 17K (table), or 17K competition plus 8K bug fixing (text) | Test cases | [R1 p. 19] |
| STEM | 22K multiple choice | Correct option | [R1 p. 19], [R1 p. 20] |
| Logic | 15K, real and synthetic | Automatic | [R1 p. 19], [R1 p. 20] |
| General, R1 only | 66K (table), or 66K helpfulness plus 12,000 harmlessness (text) | Two reward models | [R1 p. 19], [R1 p. 20] |

- Math SFT data and RL prompts come only from competitions before 2023, with 10-gram filtering against the evaluations [R1 p. 40]

<!-- lookup: rlvr, contamination -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *Contamination:* [Chapter 16, “Contamination”](https://rlhfbook.com/c/16-evaluation#contamination) · [Lecture 12 slide 32](https://rlhfbook.com/teach/course/lec12-chap16-evals/#32) · [video 27:02](https://www.youtube.com/watch?v=dFafQmClYq4&t=1622)

<!-- /lookup -->

## Separate run: R1-Zero

| | Value | Source |
|---|---|---|
| **Starts from** | DeepSeek-V3-Base, with no SFT | [R1 p. 2], [R1 p. 4] |
| **Data** | Reasoning prompts: math, coding, logic | [R1 p. 3] |
| **Reward** | Accuracy plus format (`<think>` tags), equal weight; no reward models | [R1 p. 4] |
| **Algorithm** | GRPO | [R1 p. 2] |
| **KL coefficient** | 0.001; the reference model is replaced with the latest policy every 400 steps | [R1 p. 3] |
| **Learning rate** | 3e-6 | [R1 p. 3] |
| **Batch size** | 512: 32 questions × 16 outputs | [R1 p. 3] |
| **Rollouts** | 8,192 outputs at a time, split into 16 mini-batches, one epoch | [R1 p. 3] |
| **Temperature** | 1 | [R1 p. 3] |
| **Max response** | 32,768 tokens, then 65,536 after step 8.2K | [R1 p. 3] |
| **Steps** | 10,400, or 1.6 epochs | [R1 p. 3] |
| **Compute** | 64×8 H800 GPUs for about 198 hours | [R1 p. 35] |

- AIME 2024 rose from 15.6 to 77.9 during training [R1 p. 4]; 86.7 with self-consistency decoding [R1 p. 5]
- Known problems: poor readability and mixed languages [R1 p. 6]
- In early tests, RL gave no meaningful gains on AIME with a 7B dense and a 16B mixture-of-experts model; it did at 32B, 230B and 671B [R1 p. 62], [R1 p. 63]
- A separate RL-only run on Qwen2-Math-7B scored 22.3 on AIME 2024, against 7.9 for its instruct version [R1 p. 62]
- PPO came close to GRPO on MATH after tuning GAE λ from 0.95 to 1.0, tested on DeepSeek-Coder-V2-Lite [R1 p. 16]
- Early in R1's development, tried without success: [process reward models](https://rlhfbook.com/c/05-reward-models#process-reward-models) [R1 p. 63] and Monte Carlo tree search [R1 p. 63], [R1 p. 64]

<!-- lookup: rlvr, grpo, kl-rlvr, format-rewards -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *GRPO:* [Chapter 6, “Group Relative Policy Optimization (GRPO)”](https://rlhfbook.com/c/06-policy-gradients#group-relative-policy-optimization-grpo) · [Lecture 3 slide 81](https://rlhfbook.com/teach/course/lec3-chap6-p1/#81) · [video 51:18](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=3078) · [code](../../code/policy_gradients/README.md)
- *KL penalty in RLVR:* [Chapter 6, “Double Regularization”](https://rlhfbook.com/c/06-policy-gradients#double-regularization) · [Q&A 3 slide 7](https://rlhfbook.com/teach/course/qa-03/#7) · [video 4:17](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=257)
- *Format and language-consistency rewards:* [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 32](https://rlhfbook.com/teach/course/lec5-chap7/#32) · [video 40:10](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2410)

<!-- /lookup -->

## Stage 1: Cold-start SFT

| | Value | Source |
|---|---|---|
| **Starts from** | DeepSeek-V3-Base | [R1 p. 35] |
| **Data** | Thousands of prompts, answered by R1-Zero at temperature 1.0; simple math answered by DeepSeek-V3 | [R1 p. 21], [R1 p. 24] |
| **Code problems** | 5,151 from Codeforces, 2,504 from AtCoder; test cases written by DeepSeek-V2.5 | [R1 p. 21] |
| **Filtering** | Correct final answer, readable format, no repetition or mixed languages | [R1 p. 21] |
| **Rewriting** | Human annotators rewrote examples; an LLM followed them; humans checked the results. DeepSeek-V3 refined the reasoning and summaries | [R1 p. 21] |
| **Style** | First person, one language, with reflection and verification | [R1 p. 20] |
| **Learning rate** | 5e-5 to 5e-6, cosine | [R1 p. 35] |
| **Batch size** | 128 | [R1 p. 35] |
| **Epochs** | 2–3 | [R1 p. 35] |
| **Max context** | 32,768 tokens | [R1 p. 35] |

<!-- lookup: sft, synthetic-data -->

**In the course**

- *Instruction tuning (SFT):* [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)
- *Synthetic data:* [Chapter 12, “The Roles of Synthetic Data”](https://rlhfbook.com/c/12-synthetic-data#the-roles-of-synthetic-data) · [Lecture 7 slide 7](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#7) · [video 4:21](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=261)

<!-- /lookup -->

## Stage 2: Reasoning RL

| | Value | Source |
|---|---|---|
| **Data** | Reasoning prompts | [R1 p. 6] |
| **Reward** | Rule-based, plus language consistency | [R1 p. 6] |
| **Language consistency** | Share of words in the chain of thought that are in the target language | [R1 p. 7] |
| **Algorithm** | GRPO | [R1 p. 2] |
| **KL coefficient** | 0.001; the reference model is replaced with the latest policy every 400 steps | [R1 p. 7] |
| **Clip ratio ε** | 10 | [R1 p. 7] |
| **Learning rate** | 3e-6 | [R1 p. 7] |
| **Batch size** | 512: 32 questions × 16 outputs | [R1 p. 7] |
| **Rollouts** | 8,192 outputs at a time, split into 16 mini-batches, one epoch | [R1 p. 7] |
| **Temperature** | 1 | [R1 p. 7] |
| **Max response** | 32,768 tokens | [R1 p. 7] |

- A lower clip ratio cut gradients for many tokens and hurt performance; a higher one can make training unstable [R1 p. 8]
- Language consistency reward, tested on the distilled Qwen 7B: math about the same, coding slightly lower [R1 p. 35], [R1 p. 37]

<!-- lookup: rlvr, grpo, kl-rlvr, format-rewards -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *GRPO:* [Chapter 6, “Group Relative Policy Optimization (GRPO)”](https://rlhfbook.com/c/06-policy-gradients#group-relative-policy-optimization-grpo) · [Lecture 3 slide 81](https://rlhfbook.com/teach/course/lec3-chap6-p1/#81) · [video 51:18](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=3078) · [code](../../code/policy_gradients/README.md)
- *KL penalty in RLVR:* [Chapter 6, “Double Regularization”](https://rlhfbook.com/c/06-policy-gradients#double-regularization) · [Q&A 3 slide 7](https://rlhfbook.com/teach/course/qa-03/#7) · [video 4:17](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=257)
- *Format and language-consistency rewards:* [Chapter 7, “Common Practices in Training Reasoning Models”](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models) · [Lecture 5 slide 32](https://rlhfbook.com/teach/course/lec5-chap7/#32) · [video 40:10](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=2410)

<!-- /lookup -->

## Stage 3: SFT on 800K samples

| | Value | Source |
|---|---|---|
| **Starts from** | DeepSeek-V3-Base | [R1 p. 35] |
| **Reasoning data** | About 600K samples, by rejection sampling from the stage 2 checkpoint | [R1 p. 26] |
| **Other data** | About 200K samples; reuses part of the DeepSeek-V3 SFT data | [R1 p. 26] |
| **Filtering, reasoning data** | Only correct responses; none with mixed languages, long paragraphs or code blocks in the chain of thought | [R1 p. 26] |
| **Checking, reasoning data** | Rules, or DeepSeek-V3 as a judge with the reference answer | [R1 p. 26] |
| **Settings** | Same as stage 1 | [R1 p. 35] |

| Domain | Samples | Average tokens | Source |
|---|---|---|---|
| Math | 395,285 | 6,094.2 | [R1 p. 27] |
| Code | 211,129 | 7,435.7 | [R1 p. 27] |
| STEM | 10,124 | 4,928.8 | [R1 p. 27] |
| Logic | 10,395 | 2,739.0 | [R1 p. 27] |
| General | 177,812 | 1,419.8 | [R1 p. 27] |
| Total | 804,745 | 5,355.3 | [R1 p. 27] |

<!-- lookup: sft, sft-data, rejection-sampling, generative-rm -->

**In the course**

- *Instruction tuning (SFT):* [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)
- *SFT data and prompt budgets:* [Chapter 4, “Best Practices for Instruction Tuning”](https://rlhfbook.com/c/04-instruction-tuning#best-practices-for-instruction-tuning) · [Lecture 2 slide 25](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#25) · [video 14:40](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=880)
- *Rejection sampling:* [Chapter 9](https://rlhfbook.com/c/09-rejection-sampling) · [Lecture 2 slide 62](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#62) · [video 43:57](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2637) · [code](../../code/rejection_sampling/README.md)
- *Generative reward models and LLM judges:* [Chapter 5, “Generative Reward Modeling (a.k.a. LLM-as-a-judge)”](https://rlhfbook.com/c/05-reward-models#generative-reward-modeling-a.k.a.-llm-as-a-judge) · [Lecture 2 slide 58](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#58) · [video 42:23](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=2543)

<!-- /lookup -->

## Stage 4: General RL

| | Value | Source |
|---|---|---|
| **Data** | Reasoning and general prompts | [R1 p. 8] |
| **Reward, reasoning prompts** | Rule-based | [R1 p. 8] |
| **Reward, general prompts** | Reward model plus format | [R1 p. 8] |
| **Reward, all prompts** | Language consistency added | [R1 p. 8] |
| **Steps** | 1,700; general data and preference rewards only in the last 400 | [R1 p. 8] |
| **Temperature** | 0.7; higher gave incoherent text | [R1 p. 8] |
| **Other settings** | Mostly as in stage 2 | [R1 p. 8] |

| Reward model | Helpfulness | Safety | Source |
|---|---|---|---|
| **Data** | 66,000 pairs | 106,000 prompts with responses | [R1 p. 7] |
| **Labels** | DeepSeek-V3 compares each pair four times; kept if the score gap is over 1 | Safe or unsafe | [R1 p. 7] |
| **Loss** | Pairwise | Pointwise | [R1 p. 7] |
| **Scores** | The final summary only | Reasoning and summary | [R1 p. 6] |
| **Learning rate** | 6e-6 | 6e-6 | [R1 p. 7] |
| **Batch size, epochs** | 256, 1 | 256, 1 | [R1 p. 7] |

- Chosen and rejected responses were kept to similar lengths across the helpfulness data [R1 p. 7]
- Reward hacking: with the helpfulness reward model, reward kept rising while Codeforces scores fell [R1 p. 35], [R1 p. 36]

<!-- lookup: reward-models, preference-data, ai-feedback, reward-hacking, safety -->

**In the course**

- *Reward models:* [Chapter 5, “Training a Bradley-Terry Reward Model”](https://rlhfbook.com/c/05-reward-models#training-a-bradley-terry-reward-model) · [Lecture 2 slide 33](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#33) · [video 25:00](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=1500) · [code](../../code/reward_models/README.md)
- *Preference data:* [Chapter 11, “Collecting Preference Data”](https://rlhfbook.com/c/11-preference-data#collecting-preference-data) · [Lecture 8 slide 23](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#23) · [video 20:22](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1222)
- *AI feedback (RLAIF):* [Chapter 12, “AI Feedback”](https://rlhfbook.com/c/12-synthetic-data#ai-feedback) · [Lecture 7 slide 37](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#37) · [video 37:56](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=2276)
- *Reward hacking:* [Chapter 14, “Managing Proxy Objectives”](https://rlhfbook.com/c/14-over-optimization#managing-proxy-objectives) · [Lecture 11 slide 33](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33) · [video 33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035)
- *Safety and refusals:* [Chapter 14, “Over-Refusal and Too Much RLHF”](https://rlhfbook.com/c/14-over-optimization#over-refusal-and-too-much-rlhf) · [Lecture 9 slide 14](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#14) · [video 11:08](https://www.youtube.com/watch?v=y04JhXpiI4s&t=668)

<!-- /lookup -->

## Compute

| | R1-Zero | SFT data | R1 | Total | Source |
|---|---|---|---|---|---|
| **H800 GPU hours** | 101K | 5K | 41K | 147K | [R1 p. 37] |
| **Cost at $2 per GPU hour** | $202K | $10K | $82K | $294K | [R1 p. 37] |

- R1 used 64×8 H800 GPUs for about 4 days, or roughly 80 hours; this section of the paper gives the model size as 660B [R1 p. 35]
- Rule-based rewards run asynchronously, overlapping with sampling and reward model scoring [R1 p. 17]

## Results by stage

Dev3 is trained from the base model, not from Dev2 [R1 p. 6]

R1-Zero, a separate run: AIME 2024 77.9, GPQA Diamond 75.8, LiveCodeBench 50.0, IF-Eval 46.6, AlpacaEval 2.0 24.7 [R1 p. 9]

<!-- scoreboard: 0 -->
DeepSeek-R1; thinking on; higher is better on every row. Change from the previous column in brackets. [R1 p. 9]

| Benchmark | SFT (Dev1) | RL (Dev2) | SFT (Dev3) | RL (R1) |
|---|---|---|---|---|
| MMLU-Pro | 74.1 | 83.8 (+9.7) | 83.1 (−0.7) | 84.0 (+0.9) |
| GPQA Diamond | 66.1 | 70.7 (+4.6) | 71.2 (+0.5) | 71.5 (+0.3) |
| SimpleQA | 17.8 | 28.2 (+10.4) | 24.9 (−3.3) | 30.1 (+5.2) |
| IF-Eval | 71.7 | 72.0 (+0.3) | 78.1 (+6.1) | 83.3 (+5.2) |
| AlpacaEval 2.0 | 50.1 | 55.8 (+5.7) | 62.1 (+6.3) | 87.6 (+25.5) |
| ArenaHard | 77.0 | 73.2 (−3.8) | 75.6 (+2.4) | 92.3 (+16.7) |
| LiveCodeBench | 57.5 | 63.5 (+6.0) | 64.6 (+1.1) | 65.9 (+1.3) |
| Codeforces percentile | 84.5 | 90.5 (+6.0) | 92.1 (+1.6) | 96.3 (+4.2) |
| SWE-bench Verified | 39.6 | 44.6 (+5.0) | 45.6 (+1.0) | 49.2 (+3.6) |
| Aider-Polyglot | 6.7 | 25.6 (+18.9) | 44.8 (+19.2) | 53.3 (+8.5) |
| AIME 2024 | 59.0 | 74.0 (+15.0) | 78.1 (+4.1) | 79.8 (+1.7) |
| MATH-500 | 94.2 | 95.9 (+1.7) | 95.4 (−0.5) | 97.3 (+1.9) |
| CNMO 2024 | 58.0 | 73.9 (+15.9) | 77.3 (+3.4) | 78.8 (+1.5) |
| C-Eval | 85.7 | 91.9 (+6.2) | 86.4 (−5.5) | 91.8 (+5.4) |

![Score after each stage](figures/deepseek-r1/scoreboard-0.png)
<!-- /scoreboard -->

- Sampled at temperature 0.6 and top-p 0.95, up to 32,768 tokens [R1 p. 40]
- Codeforces rating over the same four checkpoints: 1534, 1687, 1746, 2029 [R1 p. 9]
- Majority voting takes R1 from 79.8 to 86.7 on AIME 2024 [R1 p. 60]

<!-- lookup: inference-scaling, eval-variance -->

**In the course**

- *Inference-time scaling:* [Chapter 7, “RL Training vs. Inference-Time Scaling”](https://rlhfbook.com/c/07-reasoning#rl-training-vs.-inference-time-scaling) · [Lecture 5 slide 7](https://rlhfbook.com/teach/course/lec5-chap7/#7) · [video 5:46](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=346)
- *Evaluation variance:* [Appendix C, “Evaluation Variance”](https://rlhfbook.com/c/appendix-c-practical#evaluation-variance) · [Lecture 12 slide 27](https://rlhfbook.com/teach/course/lec12-chap16-evals/#27) · [video 21:33](https://www.youtube.com/watch?v=dFafQmClYq4&t=1293)

<!-- /lookup -->

## Distilled models

| | Value | Source |
|---|---|---|
| **Data** | The 800K samples from stage 3 (training details), or 800,000 samples generated with DeepSeek-R1 (distillation section) | [R1 p. 35], [R1 p. 60] |
| **Algorithm** | SFT only, no RL | [R1 p. 60] |
| **Learning rate** | Starts as below, cosine decay to one tenth | [R1 p. 35] |
| **Batch size** | 64 | [R1 p. 35] |
| **Epochs** | 2–3 | [R1 p. 35] |
| **Max context** | 32,768 tokens | [R1 p. 35] |

| Base model | Learning rate | AIME 2024 | GPQA Diamond | LiveCodeBench | Source |
|---|---|---|---|---|---|
| Qwen2.5-Math-1.5B | 1e-4 | 28.9 | 33.8 | 16.9 | [R1 p. 35], [R1 p. 61] |
| Qwen2.5-Math-7B | 8e-5 | 55.5 | 49.1 | 37.6 | [R1 p. 35], [R1 p. 61] |
| Qwen2.5-14B | 7e-5 | 69.7 | 59.1 | 53.1 | [R1 p. 35], [R1 p. 61] |
| Qwen2.5-32B | 6e-5 | 72.6 | 62.1 | 57.2 | [R1 p. 35], [R1 p. 61] |
| Llama-3.1-8B | 5e-5 | 50.4 | 49.0 | 39.6 | [R1 p. 35], [R1 p. 61] |
| Llama-3.3-70B-Instruct | 2e-5 | 70.0 | 65.2 | 57.5 | [R1 p. 35], [R1 p. 61] |

- Qwen2.5-32B-Base trained with RL only, for over 10K steps, scores 47.0 on AIME 2024; the distilled 32B scores 72.6 [R1 p. 61], [R1 p. 62]

<!-- lookup: distillation, sft -->

**In the course**

- *Distillation by training on model outputs:* [Chapter 12, “Distillation with Synthetic Data”](https://rlhfbook.com/c/12-synthetic-data#distillation-with-synthetic-data) · [Lecture 7 slide 15](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#15) · [video 8:41](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=521)
- *Instruction tuning (SFT):* [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)

<!-- /lookup -->

## Not reported

- Exact size of the cold-start SFT set, number of steps in stage 2, and the clip ratio for R1-Zero
- Compute for each stage of R1
- A link to the SFT and RL data: the paper says it is released, but gives a placeholder address [R1 p. 66]

## Where the course mentions it

<!-- mentions -->

**Book**

- Chapter 1: [An Intuition for Post-Training](https://rlhfbook.com/c/01-introduction#an-intuition-for-post-training)
- Chapter 3: [Tülu 3: Introducing RLVR to Instruct Models](https://rlhfbook.com/c/03-training-overview#tülu-3-introducing-rlvr-to-instruct-models) · [DeepSeek R1: Scaling RLVR for Reasoning](https://rlhfbook.com/c/03-training-overview#deepseek-r1-scaling-rlvr-for-reasoning)
- Chapter 6: [Group Relative Policy Optimization (GRPO)](https://rlhfbook.com/c/06-policy-gradients#group-relative-policy-optimization-grpo)
- Chapter 7: [The Role of RLVR](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Why Does RL Work Now?](https://rlhfbook.com/c/07-reasoning#why-does-rl-work-now) · [RL Training vs. Inference-Time Scaling](https://rlhfbook.com/c/07-reasoning#rl-training-vs.-inference-time-scaling) · [Understanding Reasoning Training Methods](https://rlhfbook.com/c/07-reasoning#understanding-reasoning-training-methods) · [Reasoning Research Before OpenAI o1 or DeepSeek R1](https://rlhfbook.com/c/07-reasoning#reasoning-research-before-openai-o1-or-deepseek-r1) · [Early Reasoning Models](https://rlhfbook.com/c/07-reasoning#early-reasoning-models) · [Common Practices in Training Reasoning Models](https://rlhfbook.com/c/07-reasoning#common-practices-in-training-reasoning-models)

**Slides**

- Lecture 1: [The path to modern RLHF](https://rlhfbook.com/teach/course/lec1-chap1-3/#29) · [Rejection sampling: The simplest preference optimization](https://rlhfbook.com/teach/course/lec1-chap1-3/#41) · [How training recipes have evolved](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [Reinforcement learning with verifiable rewards](https://rlhfbook.com/teach/course/lec1-chap1-3/#54) · [DeepSeek-R1-Zero: RL scaling](https://rlhfbook.com/teach/course/lec1-chap1-3/#61)
- Lecture 3: [The scaling RL era](https://rlhfbook.com/teach/course/lec3-chap6-p1/#8) · [KL in RLHF vs. RLVR](https://rlhfbook.com/teach/course/lec3-chap6-p1/#40) · [GRPO: PPO for the reasoning era](https://rlhfbook.com/teach/course/lec3-chap6-p1/#81) · [GRPO vs PPO](https://rlhfbook.com/teach/course/lec3-chap6-p1/#84)
- Lecture 4: [Resources](https://rlhfbook.com/teach/course/lec4-chap6-p2/#69)
- Lecture 5: [Recall: What thinking tokens look like](https://rlhfbook.com/teach/course/lec5-chap7/#8) · [DeepSeek R1 (Jan. 20, 2025): The catalyst](https://rlhfbook.com/teach/course/lec5-chap7/#15) · [Recipe decisions (2/4)](https://rlhfbook.com/teach/course/lec5-chap7/#32) · [Recipe decisions (3/4)](https://rlhfbook.com/teach/course/lec5-chap7/#33)
- Lecture 10: [What the curves look like in a real run](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#10)
- Conversation 1: [Canonical recipes over time in post-training](https://rlhfbook.com/teach/course/conversation-01/#2) · [DeepSeek R1 (Jan. 2025) — RL as the centerpiece](https://rlhfbook.com/teach/course/conversation-01/#11) · [DeepSeek evolution after V3](https://rlhfbook.com/teach/course/conversation-01/#12) · [MAI-Thinking-1 (Jun. 2026) — closer to R1 than V4](https://rlhfbook.com/teach/course/conversation-01/#16)
- Q&A 3: [Kept (a version of) it](https://rlhfbook.com/teach/course/qa-03/#8)

**Recordings**

- Traits of next generation reasoning models: [16:45](https://www.youtube.com/watch?v=DZFEX3ppflk&t=1005)
- Understanding Policy Gradient Algorithms for RL on LLMs: [51:05](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=3065)
- Today's Most Impactful Post-Training Research Directions: [5:03](https://www.youtube.com/watch?v=Ud4sQz-5TOk&t=303) · [8:53](https://www.youtube.com/watch?v=Ud4sQz-5TOk&t=533)
- Implementing RL Algorithms for LLMs: [42:29](https://www.youtube.com/watch?v=i-AIMpZHgeg&t=2549)
- The Rise of Reasoning Models: [16:47](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=1007) · [18:48](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=1128)
- Post-Training and RLHF Overview: [32:12](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1932) · [37:45](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=2265)
- The State of Frontier Post-Training Recipes: [7:26](https://www.youtube.com/watch?v=sbXEPxIazqY&t=446) · [19:29](https://www.youtube.com/watch?v=sbXEPxIazqY&t=1169)
- From Classical RL to Frontier LLMs: Async Systems, Score Centering, and "Modern RL": [3:28](https://www.youtube.com/watch?v=viFNbE11cK8&t=208) · [5:30](https://www.youtube.com/watch?v=viFNbE11cK8&t=330)

<!-- /mentions -->

<!-- sources -->

[R1 p. 1]: https://arxiv.org/pdf/2501.12948v2#page=1
[R1 p. 2]: https://arxiv.org/pdf/2501.12948v2#page=2
[R1 p. 3]: https://arxiv.org/pdf/2501.12948v2#page=3
[R1 p. 4]: https://arxiv.org/pdf/2501.12948v2#page=4
[R1 p. 5]: https://arxiv.org/pdf/2501.12948v2#page=5
[R1 p. 6]: https://arxiv.org/pdf/2501.12948v2#page=6
[R1 p. 7]: https://arxiv.org/pdf/2501.12948v2#page=7
[R1 p. 8]: https://arxiv.org/pdf/2501.12948v2#page=8
[R1 p. 9]: https://arxiv.org/pdf/2501.12948v2#page=9
[R1 p. 13]: https://arxiv.org/pdf/2501.12948v2#page=13
[R1 p. 16]: https://arxiv.org/pdf/2501.12948v2#page=16
[R1 p. 17]: https://arxiv.org/pdf/2501.12948v2#page=17
[R1 p. 19]: https://arxiv.org/pdf/2501.12948v2#page=19
[R1 p. 20]: https://arxiv.org/pdf/2501.12948v2#page=20
[R1 p. 21]: https://arxiv.org/pdf/2501.12948v2#page=21
[R1 p. 24]: https://arxiv.org/pdf/2501.12948v2#page=24
[R1 p. 26]: https://arxiv.org/pdf/2501.12948v2#page=26
[R1 p. 27]: https://arxiv.org/pdf/2501.12948v2#page=27
[R1 p. 35]: https://arxiv.org/pdf/2501.12948v2#page=35
[R1 p. 36]: https://arxiv.org/pdf/2501.12948v2#page=36
[R1 p. 37]: https://arxiv.org/pdf/2501.12948v2#page=37
[R1 p. 40]: https://arxiv.org/pdf/2501.12948v2#page=40
[R1 p. 41]: https://arxiv.org/pdf/2501.12948v2#page=41
[R1 p. 60]: https://arxiv.org/pdf/2501.12948v2#page=60
[R1 p. 61]: https://arxiv.org/pdf/2501.12948v2#page=61
[R1 p. 62]: https://arxiv.org/pdf/2501.12948v2#page=62
[R1 p. 63]: https://arxiv.org/pdf/2501.12948v2#page=63
[R1 p. 64]: https://arxiv.org/pdf/2501.12948v2#page=64
[R1 p. 65]: https://arxiv.org/pdf/2501.12948v2#page=65
[R1 p. 66]: https://arxiv.org/pdf/2501.12948v2#page=66

<!-- /sources -->
