# Tülu 3

| | |
|---|---|
| **Paper** | [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5) (T3) |
| **Also** | [405B release post](https://allenai.org/blog/tulu-3-405B) (BLOG405) |
| **Paper date** | 2024-11 |
| **From** | Allen Institute for AI and University of Washington [T3 p. 1] |
| **Base model** | Llama 3.1 base [BLOG405] |
| **Sizes** | 8B, 70B, 405B |
| **Recipe** | SFT → DPO → RLVR |
| **Released** | Models, data, training code, evaluation code [T3 p. 1] |

## Data

| | Value | Source |
|---|---|---|
| **Prompt pool** | 23,327,961 prompts, before sampling | [T3 p. 12] |
| **Used for SFT** | 939,344 prompts | [T3 p. 12] |
| **Used for DPO** | 425,145 prompts available; mixes below | [T3 p. 12] |
| **Persona prompts** | Synthetic math, code and instruction-following prompts, written by GPT-4o from ~250K personas | [T3 p. 13] |
| **Decontamination** | 8-gram matching; a test item matches if more than 50% of its tokens overlap one training item | [T3 p. 14] |
| **Threshold** | A dataset is contaminated if it overlaps more than 2% of any evaluation | [T3 p. 14] |

<!-- lookup: recipes, sft-data, synthetic-data, contamination -->

**In the course**

- *Post-training recipes:* [Chapter 3, “Canonical Training Recipes”](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lecture 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *SFT data and prompt budgets:* [Chapter 4, “Best Practices for Instruction Tuning”](https://rlhfbook.com/c/04-instruction-tuning#best-practices-for-instruction-tuning) · [Lecture 2 slide 25](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#25) · [video 14:40](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=880)
- *Synthetic data:* [Chapter 12, “The Roles of Synthetic Data”](https://rlhfbook.com/c/12-synthetic-data#the-roles-of-synthetic-data) · [Lecture 7 slide 7](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#7) · [video 4:21](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=261)
- *Contamination:* [Chapter 16, “Contamination”](https://rlhfbook.com/c/16-evaluation#contamination) · [Lecture 12 slide 32](https://rlhfbook.com/teach/course/lec12-chap16-evals/#32) · [video 27:02](https://www.youtube.com/watch?v=dFafQmClYq4&t=1622)

<!-- /lookup -->

## Stage 1: SFT

| | 8B | 70B | 405B | Source |
|---|---|---|---|---|
| **Learning rate** | 5e-6 | 2e-6 | 2e-6 | [T3 p. 17], [T3 p. 47] |
| **Batch size** | 128 | 128 | 256 | [T3 p. 17], [T3 p. 47] |
| **Epochs** | 2 | 2 | 2 | [T3 p. 17], [T3 p. 47] |
| **Max tokens** | 4,096 | 4,096 | 4,096 | [T3 p. 17], [T3 p. 47] |

- Average score was still rising at the full data size [T3 p. 17]
- Without persona data, 8B IFEval is 53.6 instead of 72.8; without math data, GSM8K is 64.1 instead of 76.2 [T3 p. 17]

<!-- lookup: sft -->

**In the course**

- *Instruction tuning (SFT):* [Chapter 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lecture 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)

<!-- /lookup -->

## Stage 2: Preference tuning

| | Value | Source |
|---|---|---|
| **Data** | 271,409 pairs (8B); 334,302 pairs (70B) | [T3 p. 23] |
| **Responses** | 4 per prompt from a pool of 22 models, plus some from the Tülu SFT model | [T3 p. 22] |
| **Labels** | GPT-4o ratings from 1 to 5 on helpfulness, instruction following, honesty and truthfulness | [T3 p. 22] |
| **Algorithm** | Length-normalized DPO | [T3 p. 21] |

| | 8B | 70B | 405B | Source |
|---|---|---|---|---|
| **Learning rate** | 5e-7 | 2e-7 | 2e-7 | [T3 p. 28], [T3 p. 47] |
| **Batch size** | 128 | 128 | 256 | [T3 p. 28], [T3 p. 47] |
| **β** | 5 | 5 | 5 | [T3 p. 28], [T3 p. 47] |
| **Epochs** | 1 | 1 | 1 | [T3 p. 28], [T3 p. 47] |
| **Compute** | 10 h, 8 H100 | 19 h, 64 H100 | | [T3 p. 27] |

- Also tried: DPO, SimPO [T3 p. 27] and PPO. PPO scored about the same or slightly lower, at 28 hours on two nodes against 4 on one [T3 p. 29]
- More unique prompts helped [T3 p. 23]; extra pairs from the same prompts did not [T3 p. 24]

<!-- lookup: dpo, preference-data, on-policy-preferences, ai-feedback, instruction-following, dpo-vs-rl -->

**In the course**

- *DPO:* [Chapter 8, “How DPO Works”](https://rlhfbook.com/c/08-direct-alignment#how-dpo-works) · [Lecture 6 slide 36](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#36) · [video 24:17](https://www.youtube.com/watch?v=6g6b4gvO-y0&t=1457) · [code](../../code/direct_alignment/README.md)
- *Preference data:* [Chapter 11, “Collecting Preference Data”](https://rlhfbook.com/c/11-preference-data#collecting-preference-data) · [Lecture 8 slide 23](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#23) · [video 20:22](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1222)
- *On-policy synthetic preferences:* [Chapter 8, “DAAs with Synthetic Preference Data”](https://rlhfbook.com/c/08-direct-alignment#daas-with-synthetic-preference-data) · [Lecture 6 slide 47](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#47) · [video 36:52](https://www.youtube.com/watch?v=6g6b4gvO-y0&t=2212)
- *AI feedback (RLAIF):* [Chapter 12, “AI Feedback”](https://rlhfbook.com/c/12-synthetic-data#ai-feedback) · [Lecture 7 slide 37](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#37) · [video 37:56](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=2276)
- *Precise instruction following:* [Chapter 11, “Structured Preference Data”](https://rlhfbook.com/c/11-preference-data#structured-preference-data) · [Lecture 8 slide 32](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#32) · [video 25:56](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1556)
- *DPO compared with RL:* [Chapter 8, “DAAs vs. RL: Online vs. Offline Data”](https://rlhfbook.com/c/08-direct-alignment#daas-vs.-rl-online-vs.-offline-data) · [Lecture 6 slide 48](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#48)

<!-- /lookup -->

## Stage 3: RLVR

| | Value | Source |
|---|---|---|
| **Data, 8B and 70B** | 29,946 prompts: GSM8K 7,473, MATH 7,500, instruction following 14,973 | [T3 p. 30] |
| **Data, 405B** | MATH only | [T3 p. 47] |
| **Reward** | 10 if verified correct, otherwise 0 | [T3 p. 31] |
| **Algorithm** | PPO with a KL penalty | [T3 p. 31] |
| **Value model** | Started from a reward model | [T3 p. 32] |
| **Value model, 405B** | 8B in size | [T3 p. 46] |
| **Discount, GAE λ, clip** | 1.0, 0.95, 0.2 | [T3 p. 29] |

| | 8B | 70B | 405B | Source |
|---|---|---|---|---|
| **Learning rate** | 3e-7 | 1e-7 | 1e-7 | [T3 p. 29], [T3 p. 47] |
| **Batch size** | 224 | 640 | 1,856 | [T3 p. 29], [T3 p. 47] |
| **KL coefficient β** | 0.05 | 0.07 (table) or 0.7 (text) | 0.05 | [T3 p. 29], [T3 p. 36], [T3 p. 47] |
| **Updates per batch** | 4 | 4 | 1 | [T3 p. 29], [T3 p. 47] |
| **Episodes** | 100,000 | 100,000 (table) or 400,000 (text) | 300,000 | [T3 p. 29], [T3 p. 36], [T3 p. 47] |
| **Compute** | 65 h, 8 GPUs | 60 h, 48 GPUs | 46 h, 256 GPUs | [T3 p. 34] |

- 405B ran 75 steps and stopped early for compute; MATH had not saturated [T3 p. 47]
- Verifiable rewards alone beat adding reward-model scores [T3 p. 34]
- Starting from SFT instead of DPO reached the same reward with larger KL [T3 p. 34]
- Larger KL usually went with lower average scores [T3 p. 34]

<!-- lookup: rlvr, ppo, value-function, kl-rlvr, over-optimization, async-rl -->

**In the course**

- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *PPO:* [Chapter 6, “Proximal Policy Optimization (PPO)”](https://rlhfbook.com/c/06-policy-gradients#proximal-policy-optimization-ppo) · [Lecture 3 slide 56](https://rlhfbook.com/teach/course/lec3-chap6-p1/#56) · [video 34:10](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=2050) · [code](../../code/policy_gradients/README.md)
- *Value function:* [Chapter 6, “Value Functions and PPO”](https://rlhfbook.com/c/06-policy-gradients#value-functions-and-ppo) · [Lecture 4 slide 30](https://rlhfbook.com/teach/course/lec4-chap6-p2/#30) · [video 27:41](https://www.youtube.com/watch?v=i-AIMpZHgeg&t=1661)
- *KL penalty in RLVR:* [Chapter 6, “Double Regularization”](https://rlhfbook.com/c/06-policy-gradients#double-regularization) · [Q&A 3 slide 7](https://rlhfbook.com/teach/course/qa-03/#7) · [video 4:17](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=257)
- *Over-optimization:* [Chapter 14](https://rlhfbook.com/c/14-over-optimization) · [Lecture 9 slide 9](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#9) · [video 4:20](https://www.youtube.com/watch?v=y04JhXpiI4s&t=260)
- *Asynchronous RL:* [Chapter 6, “Asynchronous RL Systems”](https://rlhfbook.com/c/06-policy-gradients#asynchronous-rl-systems) · [Lecture 4 slide 47](https://rlhfbook.com/teach/course/lec4-chap6-p2/#47) · [video 21:08](https://www.youtube.com/watch?v=viFNbE11cK8&t=1268)

<!-- /lookup -->

## Results by stage

<!-- scoreboard: 0 -->
Tülu 3 405B; no thinking mode; higher is better on every row. Change from the previous column in brackets. [T3 p. 8]

| Benchmark | SFT | DPO | RLVR |
|---|---|---|---|
| MMLU | 84.4 | 86.6 (+2.2) | 87.0 (+0.4) |
| PopQA | 55.7 | 55.4 (−0.3) | 55.5 (+0.1) |
| BigBenchHard | 88.0 | 88.8 (+0.8) | 88.6 (−0.2) |
| MATH | 63.4 | 59.9 (−3.5) | 67.3 (+7.4) |
| GSM8K | 93.6 | 94.2 (+0.6) | 95.5 (+1.3) |
| HumanEval | 95.7 | 97.2 (+1.5) | 95.9 (−1.3) |
| HumanEval+ | 93.3 | 93.9 (+0.6) | 92.9 (−1.0) |
| IFEval | 82.4 | 85.0 (+2.6) | 86.0 (+1.0) |
| AlpacaEval 2 | 30.4 | 49.8 (+19.4) | 51.4 (+1.6) |
| Safety | 87.7 | 85.5 (−2.2) | 86.7 (+1.2) |

![Score after each stage](figures/tulu3/scoreboard-0.png)
<!-- /scoreboard -->

<!-- lookup: chat-evals, eval-variance -->

**In the course**

- *Chat style and chat evaluations:* [Appendix B, “The Chattiness Balance”](https://rlhfbook.com/c/appendix-b-style#the-chattiness-balance) · [Lecture 9 slide 21](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#21) · [video 17:23](https://www.youtube.com/watch?v=y04JhXpiI4s&t=1043)
- *Evaluation variance:* [Appendix C, “Evaluation Variance”](https://rlhfbook.com/c/appendix-c-practical#evaluation-variance) · [Lecture 12 slide 27](https://rlhfbook.com/teach/course/lec12-chap16-evals/#27) · [video 21:33](https://www.youtube.com/watch?v=dFafQmClYq4&t=1293)

<!-- /lookup -->

## Not reported

- SFT size in tokens

## Where the course mentions it

<!-- mentions -->

**Book**

- Chapter 1: [RLHF in Three Steps](https://rlhfbook.com/c/01-introduction#rlhf-in-three-steps) · [What Does RLHF Do?](https://rlhfbook.com/c/01-introduction#what-does-rlhf-do) · [An Intuition for Post-Training](https://rlhfbook.com/c/01-introduction#an-intuition-for-post-training) · [How We Got Here](https://rlhfbook.com/c/01-introduction#how-we-got-here)
- Chapter 2: [2023 to the Present: The ChatGPT Era](https://rlhfbook.com/c/02-related-works#to-the-present-the-chatgpt-era)
- Chapter 3: [Subtle Advantages of RL in Post-Training Language Models](https://rlhfbook.com/c/03-training-overview#subtle-advantages-of-rl-in-post-training-language-models) · [Tülu 3: Introducing RLVR to Instruct Models](https://rlhfbook.com/c/03-training-overview#tülu-3-introducing-rlvr-to-instruct-models)
- Chapter 4: [Best Practices for Instruction Tuning](https://rlhfbook.com/c/04-instruction-tuning#best-practices-for-instruction-tuning)
- Chapter 6: [Implementation](https://rlhfbook.com/c/06-policy-gradients#implementation) · [Double Regularization](https://rlhfbook.com/c/06-policy-gradients#double-regularization)
- Chapter 7: [Reasoning and Inference-Time Scaling](https://rlhfbook.com/c/07-reasoning#reasoning-and-inference-time-scaling) · [The Role of RLVR](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Why Does RL Work Now?](https://rlhfbook.com/c/07-reasoning#why-does-rl-work-now) · [Reasoning Research Before OpenAI o1 or DeepSeek R1](https://rlhfbook.com/c/07-reasoning#reasoning-research-before-openai-o1-or-deepseek-r1)
- Chapter 8: [Direct-Alignment Algorithms](https://rlhfbook.com/c/08-direct-alignment#direct-alignment-algorithms) · [Numerical Concerns, Weaknesses, and Alternatives](https://rlhfbook.com/c/08-direct-alignment#numerical-concerns-weaknesses-and-alternatives) · [DAAs with Synthetic Preference Data](https://rlhfbook.com/c/08-direct-alignment#daas-with-synthetic-preference-data)
- Chapter 11: [Structured Preference Data](https://rlhfbook.com/c/11-preference-data#structured-preference-data)
- Chapter 12: [The Roles of Synthetic Data](https://rlhfbook.com/c/12-synthetic-data#the-roles-of-synthetic-data) · [Balancing AI and Human Feedback Data](https://rlhfbook.com/c/12-synthetic-data#balancing-ai-and-human-feedback-data)
- Chapter 16: [Reasoning-Era Evaluation Prompts](https://rlhfbook.com/c/16-evaluation#reasoning-era-evaluation-prompts) · [Contamination](https://rlhfbook.com/c/16-evaluation#contamination)
- Appendix B: [Beyond Just Style](https://rlhfbook.com/c/appendix-b-style#beyond-just-style)
- Appendix C: [Compute Costs of Post-Training](https://rlhfbook.com/c/appendix-c-practical#compute-costs-of-post-training)

**Slides**

- Lecture 1: [Post-training makes it answer like a chatbot](https://rlhfbook.com/teach/course/lec1-chap1-3/#15) · [The path to modern RLHF](https://rlhfbook.com/teach/course/lec1-chap1-3/#29) · [How training recipes have evolved](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [From RLHF to post-training](https://rlhfbook.com/teach/course/lec1-chap1-3/#47) · [Reinforcement learning with verifiable rewards](https://rlhfbook.com/teach/course/lec1-chap1-3/#54)
- Lecture 2: [Chat templates vary across models](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#16) · [Best practices for instruction tuning](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#21) · [Data scaling for IFT](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#23) · [Ingredients for post-training: Prompts](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#25)
- Lecture 3: [RLVR: Same algorithms, verifiable rewards](https://rlhfbook.com/teach/course/lec3-chap6-p1/#9)
- Lecture 4: [Value function initialization](https://rlhfbook.com/teach/course/lec4-chap6-p2/#30) · [Resources](https://rlhfbook.com/teach/course/lec4-chap6-p2/#69)
- Lecture 5: [The RLVR feedback loop](https://rlhfbook.com/teach/course/lec5-chap7/#6) · [The research that came before](https://rlhfbook.com/teach/course/lec5-chap7/#12)
- Lecture 6: [DAAs work with synthetic preference data](https://rlhfbook.com/teach/course/lec6-chap8-dpo/#47)
- Lecture 7: [Canonical, early synthetic datasets and their scale](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#11)
- Lecture 8: [Structured (synthetic) preference data](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#32)
- Lecture 9: [Same base model -- what did preference tuning change?](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#19) · [Done right, preference tuning helps capabilities/skills too](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#25)
- Lecture 12: [The emergence of zero-shot prompting took time!](https://rlhfbook.com/teach/course/lec12-chap16-evals/#14) · [Encouraging the models to reason](https://rlhfbook.com/teach/course/lec12-chap16-evals/#15) · [Managing eval noise](https://rlhfbook.com/teach/course/lec12-chap16-evals/#28) · [Contamination: Is training on test intentional?](https://rlhfbook.com/teach/course/lec12-chap16-evals/#32)
- Conversation 1: [Canonical recipes over time in post-training](https://rlhfbook.com/teach/course/conversation-01/#2) · [Tülu 3 (Nov. 2024) — simple three-stage post-training](https://rlhfbook.com/teach/course/conversation-01/#9) · [Olmo 3 (Dec. 2025) — a reasoning update to the Tülu 3 recipe](https://rlhfbook.com/teach/course/conversation-01/#10)
- Q&A 3: [Q2: Why does RLVR often omit the KL penalty?](https://rlhfbook.com/teach/course/qa-03/#7) · [Q3: How does the ~1M SFT prompt budget scale with model size?](https://rlhfbook.com/teach/course/qa-03/#9)

**Recordings**

- RLHF Foundations, IFT, Reward Modeling, Rejection Sampling: [15:58](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=958) · [19:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=1160)
- Post-Training Recipe Questions Answered: [4:49](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=289)
- Direct Preference Optimization (DPO) and Friends: [38:17](https://www.youtube.com/watch?v=6g6b4gvO-y0&t=2297)
- Today's Most Impactful Post-Training Research Directions: [5:09](https://www.youtube.com/watch?v=Ud4sQz-5TOk&t=309) · [38:12](https://www.youtube.com/watch?v=Ud4sQz-5TOk&t=2292)
- The Rise of Reasoning Models: [13:49](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=829)
- From Academic Research to a Frontier LLM: A Case Study in DPO: [17:18](https://www.youtube.com/watch?v=rhA7pLVt4E0&t=1038) · [19:46](https://www.youtube.com/watch?v=rhA7pLVt4E0&t=1186) · [21:47](https://www.youtube.com/watch?v=rhA7pLVt4E0&t=1307) · [29:00](https://www.youtube.com/watch?v=rhA7pLVt4E0&t=1740) · [46:07](https://www.youtube.com/watch?v=rhA7pLVt4E0&t=2767)
- The State of Frontier Post-Training Recipes: [19:44](https://www.youtube.com/watch?v=sbXEPxIazqY&t=1184)
- Experimenting with Reinforcement Learning with Verifiable Rewards (RLVR): [10:07](https://www.youtube.com/watch?v=zYeIqzULzr0&t=607) · [21:30](https://www.youtube.com/watch?v=zYeIqzULzr0&t=1290) · [36:50](https://www.youtube.com/watch?v=zYeIqzULzr0&t=2210)

<!-- /mentions -->

<!-- sources -->

[BLOG405]: https://allenai.org/blog/tulu-3-405B
[T3 p. 1]: https://arxiv.org/pdf/2411.15124v5#page=1
[T3 p. 8]: https://arxiv.org/pdf/2411.15124v5#page=8
[T3 p. 12]: https://arxiv.org/pdf/2411.15124v5#page=12
[T3 p. 13]: https://arxiv.org/pdf/2411.15124v5#page=13
[T3 p. 14]: https://arxiv.org/pdf/2411.15124v5#page=14
[T3 p. 17]: https://arxiv.org/pdf/2411.15124v5#page=17
[T3 p. 21]: https://arxiv.org/pdf/2411.15124v5#page=21
[T3 p. 22]: https://arxiv.org/pdf/2411.15124v5#page=22
[T3 p. 23]: https://arxiv.org/pdf/2411.15124v5#page=23
[T3 p. 24]: https://arxiv.org/pdf/2411.15124v5#page=24
[T3 p. 27]: https://arxiv.org/pdf/2411.15124v5#page=27
[T3 p. 28]: https://arxiv.org/pdf/2411.15124v5#page=28
[T3 p. 29]: https://arxiv.org/pdf/2411.15124v5#page=29
[T3 p. 30]: https://arxiv.org/pdf/2411.15124v5#page=30
[T3 p. 31]: https://arxiv.org/pdf/2411.15124v5#page=31
[T3 p. 32]: https://arxiv.org/pdf/2411.15124v5#page=32
[T3 p. 34]: https://arxiv.org/pdf/2411.15124v5#page=34
[T3 p. 36]: https://arxiv.org/pdf/2411.15124v5#page=36
[T3 p. 46]: https://arxiv.org/pdf/2411.15124v5#page=46
[T3 p. 47]: https://arxiv.org/pdf/2411.15124v5#page=47

<!-- /sources -->
