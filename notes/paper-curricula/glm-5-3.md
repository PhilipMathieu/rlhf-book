# GLM-5.3

| | |
|---|---|
| **Paper** | [GLM-5.3: Frontier Coding with Emergent Cyber Capabilities](https://z.ai/blog/glm-5.3) (BLOG); a blog post, no technical report |
| **Also** | [Model card](https://huggingface.co/zai-org/GLM-5.3) (CARD); [model config](https://huggingface.co/zai-org/GLM-5.3/blob/main/config.json) (CONFIG); predecessor: [GLM-5.2 post](https://z.ai/blog/glm-5.2) (B52); earlier model: [GLM-5 factsheet](glm-5.md) |
| **Paper date** | 2026-08 |
| **From** | Z.ai |
| **Base model** | Same as GLM-5.2 [BLOG] |
| **Sizes** | Mixture of experts, 256 experts and 78 layers; total not stated [CONFIG] |
| **Recipe** | GLM-5.2 base → scaled-up agentic RL; full stage order not reported |
| **Released** | Weights, license listed as "glm-5.3" [CARD] |

## What changed from GLM-5.2

- All gains come from post-training: more environments, more varied tasks, more training compute [BLOG]
- Vulnerability discovery data and environments were added to the training mix [BLOG]
- The RL methods introduced with GLM-5.2 were kept [BLOG]

<!-- lookup: recipes -->

**In the course**

- *Post-training recipes:* [Chapter 3, “Canonical Training Recipes”](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lecture 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)

<!-- /lookup -->

## Environments and rewards

| | Value | Source |
|---|---|---|
| **Tasks** | Long units of professional work, such as speeding up a training stack; some are several days of work for an engineer | [BLOG] |
| **How they are made** | Research agents collect task patterns from real work and turn them into runnable environments with several dependent steps and hidden state | [BLOG] |
| **Solvability check** | A judge agent attempts each task | [BLOG] |
| **Reward** | Pass or fail, from a verifier | [BLOG] |
| **How verifiers are made** | For some tasks, generated without access to the reference solution | [BLOG] |
| **Verifier checks** | Must behave correctly on the known solution, on no action, and on the unsolved state | [BLOG] |
| **Closing shortcuts** | Solver attempts are used to find and remove ways to cheat the reward | [BLOG] |

- The pipelines still need a meaningful amount of human work [BLOG]

<!-- lookup: agents, rlvr, reward-hacking -->

**In the course**

- *Tool use and agent environments:* [Chapter 13, “Multistep Tool Reasoning”](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lecture 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)
- *RL with verifiable rewards (RLVR):* [Chapter 7, “The Role of RLVR”](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lecture 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)
- *Reward hacking:* [Chapter 14, “Managing Proxy Objectives”](https://rlhfbook.com/c/14-over-optimization#managing-proxy-objectives) · [Lecture 11 slide 33](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33) · [video 33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035)

<!-- /lookup -->

## RL method, carried over from GLM-5.2

The GLM-5.3 post names the method SAO with compaction [BLOG]. The GLM-5.2 post
describes the long-horizon RL method without using that name [B52]:

| | Value | Source |
|---|---|---|
| **Algorithm** | PPO with a critic, learning from single rollouts instead of groups | [B52] |
| **Advantage** | Estimated for each token by the critic | [B52] |
| **Why not group-wise** | Compaction splits long runs into pieces, so rollouts of one prompt give different numbers of traces | [B52] |
| **Compaction** | All pieces are used for training, with a token-level loss | [B52] |
| **Blocking hacks** | A rule-based filter flags tool calls, then an LLM judge checks intent | [B52] |
| **When a hack is caught** | The call is blocked and returns dummy information; the rollout continues | [B52] |

<!-- lookup: ppo, value-function, reward-hacking -->

**In the course**

- *PPO:* [Chapter 6, “Proximal Policy Optimization (PPO)”](https://rlhfbook.com/c/06-policy-gradients#proximal-policy-optimization-ppo) · [Lecture 3 slide 56](https://rlhfbook.com/teach/course/lec3-chap6-p1/#56) · [video 34:10](https://www.youtube.com/watch?v=K_Sj_-1BUMM&t=2050) · [code](../../code/policy_gradients/README.md)
- *Value function:* [Chapter 6, “Value Functions and PPO”](https://rlhfbook.com/c/06-policy-gradients#value-functions-and-ppo) · [Lecture 4 slide 30](https://rlhfbook.com/teach/course/lec4-chap6-p2/#30) · [video 27:41](https://www.youtube.com/watch?v=i-AIMpZHgeg&t=1661)
- *Reward hacking:* [Chapter 14, “Managing Proxy Objectives”](https://rlhfbook.com/c/14-over-optimization#managing-proxy-objectives) · [Lecture 11 slide 33](https://rlhfbook.com/teach/course/lec11-chap13-tools/#33) · [video 33:55](https://www.youtube.com/watch?v=GMry2DzC304&t=2035)

<!-- /lookup -->

## Training system

| | Value | Source |
|---|---|---|
| **Framework** | slime, with Megatron for training and SGLang for rollouts | [BLOG] |
| **Sampler and trainer mismatch** | Average log-probability difference at the 1e-7 level in their evaluation | [BLOG] |
| **Throughput** | More than 2.3× faster end-to-end RL training on long coding tasks | [BLOG] |
| **Distillation support** | Several teachers, with top-k or full-vocabulary on-policy distillation | [BLOG] |

- GLM-5.2 merged more than ten expert models by on-policy distillation, in about two days [B52]. The GLM-5.3 post does not say whether this was repeated.

<!-- lookup: async-rl, off-policy-correction -->

**In the course**

- *Asynchronous RL:* [Chapter 6, “Asynchronous RL Systems”](https://rlhfbook.com/c/06-policy-gradients#asynchronous-rl-systems) · [Lecture 4 slide 47](https://rlhfbook.com/teach/course/lec4-chap6-p2/#47) · [video 21:08](https://www.youtube.com/watch?v=viFNbE11cK8&t=1268)
- *Sampler and trainer mismatch:* [Chapter 6, “Truncated Importance Sampling”](https://rlhfbook.com/c/06-policy-gradients#truncated-importance-sampling) · [Lecture 10 slide 28](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#28) · [video 28:20](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1700)

<!-- /lookup -->

## Results

No scores between stages. Final model against its predecessor:

| Benchmark | GLM-5.2 | GLM-5.3 | Source |
|---|---|---|---|
| Terminal Bench 2.1 | 81.0 | 88.2 | [CARD] |
| Terminal Bench 3.0 | 4.6 | 28.3 | [CARD] |
| DeepSWE v1.1 | 46.2 | 66.9 | [CARD] |
| Toolathlon Verified | 59.9 | 73.0 | [CARD] |
| HLE w/ Tools | 54.7 | 62.5 | [CARD] |
| CyberGym | 77.2 | 84.5 | [CARD] |
| ExploitBench | 24.4 | 54.4 | [CARD] |

## Not reported

- Stage order, SFT, and whether there was a general or preference-based RL stage
- Number of environments, RL steps, learning rates, batch sizes, and any KL penalty
- Whether several expert models were distilled into the final one, as in GLM-5.2

## Where the course mentions it

<!-- mentions -->

**Recordings**

- Amazon's Ergo Open Model, US-China Gap Check-In, Escalating Geopolitics, and 2027 RSI Predictions: [1:31](https://www.youtube.com/watch?v=_1rvyvl6k8k&t=91)

<!-- /mentions -->

<!-- sources -->

[B52]: https://z.ai/blog/glm-5.2
[BLOG]: https://z.ai/blog/glm-5.3
[CARD]: https://huggingface.co/zai-org/GLM-5.3/raw/main/README.md
[CONFIG]: https://huggingface.co/zai-org/GLM-5.3/raw/main/config.json

<!-- /sources -->
