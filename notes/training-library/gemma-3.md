# Gemma 3

| | |
|---|---|
| **Paper** | [Gemma 3 Technical Report](https://arxiv.org/abs/2503.19786v1) (G3) |
| **Also** | successor report: [Gemma 4 Technical Report](https://arxiv.org/abs/2607.02770v2) (G4, see [Gemma 4](gemma-4.md)); medical derivatives: [MedGemma 4B](medgemma-4b.md), [MedGemma 27B](medgemma-27b.md), [MedSigLIP](medsiglip.md) |
| **Paper date** | 2025-03 |
| **From** | Gemma Team, Google DeepMind [G3 p. 1] |
| **Base model** | none; pre-trained from scratch with a recipe similar to Gemma 2 [G3 p. 3] |
| **Sizes** | 1B, 4B, 12B, 27B [G3 p. 2] |
| **Recipe** | pre-training with knowledge distillation → post-training (distillation from a large IT teacher + RL with BOND, WARM, WARP) [G3 p. 3] [G3 p. 4] |
| **Released** | all models released to the community [G3 p. 1] |

Gemma 3 adds vision understanding, wider language coverage, and a context of at least 128K tokens (32K for the 1B model) [G3 p. 1] [G3 p. 2]. Most models use a tailored SigLIP vision encoder whose embeddings are condensed to 256 vectors per image [G3 p. 1].

## Order of stages

Pre-training with knowledge distillation, then a post-training (instruction-tuning) stage that combines distillation from a large instruction-tuned teacher with an RL finetuning phase [G3 p. 3] [G3 p. 4].

<!-- lookup: recipes, stage-order -->

**In the course**

- *Post-training recipes:* [Ch. 3](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lec 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *Sequential or parallel stages:* [Ch. 3](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents) · [Q&A 3 slide 2](https://rlhfbook.com/teach/course/qa-03/#2) · [video 1:11](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=71)

<!-- /lookup -->

## Stage 1: Pre-training

| | Value | Source |
|---|---|---|
| **Distillation** | 256 logits per token sampled, weighted by teacher probabilities; the student learns the teacher's distribution over these samples via cross-entropy loss, with non-sampled logits set to zero probability and renormalized | [G3 p. 3] |
| **Token budget** | 14T tokens for the 27B, 12T for the 12B, 4T for the 4B, and 2T for the 1B, a slightly larger budget than Gemma 2 accounting for the mix of images and text | [G3 p. 3] |
| **Data** | more multilingual data than Gemma 2, both monolingual and parallel, with a rebalancing strategy for language representation | [G3 p. 3] |
| **Tokenizer** | the Gemini 2.0 tokenizer: SentencePiece with split digits, preserved whitespace, and byte-level encodings | [G3 p. 3] |
| **Vocabulary** | 256k entries according to the Table 1 caption; 262k entries according to the pre-training section | [G3 p. 2] [G3 p. 3] |
| **Filtering** | evaluation sets decontaminated from the pre-training mixture, recitation risk reduced, and a quality reweighing step applied | [G3 p. 3] |
| **Vision encoder** | a 400M variant of SigLIP at 896 x 896 input, finetuned on visual assistant task data, shared across the 4B, 12B, and 27B models and kept frozen during training | [G3 p. 2] |
| **Long context** | 5 local layers for every global layer, with a span of 1024 tokens on the local layers; RoPE base frequency raised from 10k to 1M on global layers and kept at 10k on local layers | [G3 p. 1] [G3 p. 2] |

<!-- lookup: distillation, contamination -->

**In the course**

- *Distillation by training on model outputs:* [Ch. 12](https://rlhfbook.com/c/12-synthetic-data#distillation-with-synthetic-data) · [Lec 7 slide 15](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#15) · [video 8:41](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=521)
- *Contamination:* [Ch. 16](https://rlhfbook.com/c/16-evaluation#contamination) · [Lec 12 slide 32](https://rlhfbook.com/teach/course/lec12-chap16-evals/#32) · [video 27:02](https://www.youtube.com/watch?v=dFafQmClYq4&t=1622)

<!-- /lookup -->

## Stage 2: Post-training (instruction tuning)

| | Value | Source |
|---|---|---|
| **Approach** | an improved version of knowledge distillation from a large IT teacher, along with a RL finetuning phase based on improved versions of BOND, WARM, and WARP | [G3 p. 4] |
| **Rewards** | weight averaged reward models trained with human feedback data, code execution feedback, and ground-truth rewards for solving math problems | [G3 p. 4] |
| **Focus** | mathematics, reasoning, and chat abilities, plus the new capabilities: long context and image inputs | [G3 p. 1] [G3 p. 4] |
| **Data filtering** | examples showing personal information, unsafe or toxic model outputs, mistaken self-identification, and duplicates removed; subsets encouraging in-context attribution, hedging, and refusals included to minimize hallucinations | [G3 p. 4] |

<!-- lookup: sft, distillation, reward-models, preference-data, rlvr -->

**In the course**

- *Instruction tuning (SFT):* [Ch. 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lec 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)
- *Distillation by training on model outputs:* [Ch. 12](https://rlhfbook.com/c/12-synthetic-data#distillation-with-synthetic-data) · [Lec 7 slide 15](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#15) · [video 8:41](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=521)
- *Reward models:* [Ch. 5](https://rlhfbook.com/c/05-reward-models#training-a-bradley-terry-reward-model) · [Lec 2 slide 33](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#33) · [video 25:00](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=1500) · [code](../../code/reward_models/README.md)
- *Preference data:* [Ch. 11](https://rlhfbook.com/c/11-preference-data#collecting-preference-data) · [Lec 8 slide 23](https://rlhfbook.com/teach/course/lec8-chap10-11-preferences/#23) · [video 20:22](https://www.youtube.com/watch?v=Y2tv5vuaxFs&t=1222)
- *RL with verifiable rewards (RLVR):* [Ch. 7](https://rlhfbook.com/c/07-reasoning#the-role-of-rlvr) · [Lec 5 slide 5](https://rlhfbook.com/teach/course/lec5-chap7/#5) · [video 3:29](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=209)

<!-- /lookup -->

## Ablations

- Long context: instead of training with 128K sequences from scratch, the models are pre-trained with 32K sequences [G3 p. 7]
- Teacher size: for short training horizons a smaller teacher is better, but the trend reverses for longer training [G3 p. 8]
- Vision encoder resolution: higher-resolution encoders perform better than smaller ones [G3 p. 8]
- Pan & Scan (adaptive windowing at inference) boosts tasks with varying aspect ratios or text reading in images [G3 p. 8]

## Results

- On LMSYS Chatbot Arena, Gemma 3 27B IT scored an Elo of 1338, among the top 10 models and above other non-thinking open models; Gemma 2 27B IT scored 1220 [G3 p. 5]
- Standard benchmarks compare the final IT models with Gemma 2 and the Gemini models [G3 p. 6]

<!-- lookup: chat-evals -->

**In the course**

- *Chat style and chat evaluations:* [Appendix B](https://rlhfbook.com/c/appendix-b-style#the-chattiness-balance) · [Lec 9 slide 21](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#21) · [video 17:23](https://www.youtube.com/watch?v=y04JhXpiI4s&t=1043)

<!-- /lookup -->

## Not reported

- RL hyperparameters: learning rates, batch sizes, KL coefficients, and the weightings of the BOND, WARM, and WARP objectives [G3 p. 4]
- The identity and size of the large IT teacher [G3 p. 4]
- The post-training data mixture and its size [G3 p. 4]
- Scores of the same model after each stage; pre-trained and instruction-tuned models are evaluated separately [G3 p. 6]

## Where the course mentions it

<!-- mentions -->

<details markdown="1">
<summary>Every mention by name (book 1, recordings 1)</summary>

**Book**

- Appendix A: [Extended Glossary](https://rlhfbook.com/c/appendix-a-definitions#extended-glossary)

**Recordings**

- Recapping Open Models in 2025: [33:56](https://www.youtube.com/watch?v=WfwtvzouZGA&t=2036)

</details>

<!-- /mentions -->

<!-- sources -->

[G3 p. 1]: https://arxiv.org/pdf/2503.19786v1#page=1
[G3 p. 2]: https://arxiv.org/pdf/2503.19786v1#page=2
[G3 p. 3]: https://arxiv.org/pdf/2503.19786v1#page=3
[G3 p. 4]: https://arxiv.org/pdf/2503.19786v1#page=4
[G3 p. 5]: https://arxiv.org/pdf/2503.19786v1#page=5
[G3 p. 6]: https://arxiv.org/pdf/2503.19786v1#page=6
[G3 p. 7]: https://arxiv.org/pdf/2503.19786v1#page=7
[G3 p. 8]: https://arxiv.org/pdf/2503.19786v1#page=8

<!-- /sources -->
