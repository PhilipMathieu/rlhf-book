# Gemma 4

| | |
|---|---|
| **Paper** | [Gemma 4 Technical Report](https://arxiv.org/abs/2607.02770v2) (G4) |
| **Also** | predecessor report: [Gemma 3 Technical Report](https://arxiv.org/abs/2503.19786v1) (G3, see [Gemma 3](gemma-3.md)); medical derivative: [MedGemma 2](medgemma-2.md) |
| **Paper date** | 2026-07 |
| **From** | Gemma Team, Google DeepMind [G4 p. 1] |
| **Base model** | none; pre-training follows a recipe similar to Gemma 3 [G4 p. 3] |
| **Sizes** | E2B (2.3B effective), E4B (4.5B effective), 12B, 26B-A4B (MoE, 3.8B active), 31B [G4 p. 1] [G4 p. 2] |
| **Recipe** | pre-training similar to Gemma 3 → post-training similar to Gemma 3, plus a thinking mode [G4 p. 3] [G4 p. 5] |
| **Released** | open weights under an Apache 2.0 license [G4 p. 1] |

Gemma 4 is a natively multimodal family: dense models from 2.3B to 31B parameters and a Mixture-of-Experts variant with 3.8B activated and 26B total parameters, with improved vision and audio encoders and a thinking mode that generates reasoning traces before responding [G4 p. 1].

## Order of stages

Pre-training, then instruction tuning; the post-training approach is similar to Gemma 3 with the addition of a thinking mode [G4 p. 5].

<!-- lookup: recipes, stage-order -->

**In the course**

- *Post-training recipes:* [Ch. 3](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lec 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *Sequential or parallel stages:* [Ch. 3](https://rlhfbook.com/c/03-training-overview#transition-to-mopd-and-agents) · [Q&A 3 slide 2](https://rlhfbook.com/teach/course/qa-03/#2) · [video 1:11](https://www.youtube.com/watch?v=6StK9ttLNbQ&t=71)

<!-- /lookup -->

## Stage 1: Pre-training

| | Value | Source |
|---|---|---|
| **Recipe** | a similar pre-training as Gemma 3, which trained with knowledge distillation | [G4 p. 3] [G3 p. 3] |
| **Data** | a large-scale, diverse collection from a wide range of domains and modalities, including web documents, code, images, and audio (for E2B, E4B, and 12B), with a cutoff date of January 2025 | [G4 p. 3] |
| **Tokenizer** | SentencePiece with split digits, preserved whitespace, and byte-level encodings; the vocabulary has 262k entries | [G4 p. 3] |
| **Filtering** | data filtered to decontaminate benchmarks and to reduce the risk of unwanted or unsafe utterances and the risk of recitation | [G4 p. 3] |
| **Encoders** | vision and audio encoder weights kept frozen during pre-training | [G4 p. 2] [G4 p. 3] |

<!-- lookup: distillation, contamination -->

**In the course**

- *Distillation by training on model outputs:* [Ch. 12](https://rlhfbook.com/c/12-synthetic-data#distillation-with-synthetic-data) · [Lec 7 slide 15](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#15) · [video 8:41](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=521)
- *Contamination:* [Ch. 16](https://rlhfbook.com/c/16-evaluation#contamination) · [Lec 12 slide 32](https://rlhfbook.com/teach/course/lec12-chap16-evals/#32) · [video 27:02](https://www.youtube.com/watch?v=dFafQmClYq4&t=1622)

<!-- /lookup -->

## Stage 2: Post-training (instruction tuning)

| | Value | Source |
|---|---|---|
| **Approach** | a similar post-training approach as in Gemma 3; Gemma 3 combined distillation from a large IT teacher with RL finetuning based on BOND, WARM, and WARP | [G4 p. 5] [G3 p. 4] |
| **Thinking mode** | the significant difference: the model can output a reasoning trace before answering | [G4 p. 5] |
| **Data filtering** | examples showing personal information, unsafe or toxic model outputs, mistaken self-identification, and duplicated examples filtered; subsets encouraging in-context attribution, hedging, and refusals included | [G4 p. 5] |

<!-- lookup: sft, distillation, reward-models -->

**In the course**

- *Instruction tuning (SFT):* [Ch. 4](https://rlhfbook.com/c/04-instruction-tuning) · [Lec 2 slide 6](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#6) · [video 4:20](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=260) · [code](../../code/instruction_tuning/README.md)
- *Distillation by training on model outputs:* [Ch. 12](https://rlhfbook.com/c/12-synthetic-data#distillation-with-synthetic-data) · [Lec 7 slide 15](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#15) · [video 8:41](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=521)
- *Reward models:* [Ch. 5](https://rlhfbook.com/c/05-reward-models#training-a-bradley-terry-reward-model) · [Lec 2 slide 33](https://rlhfbook.com/teach/course/lec2-chap4-5-9/#33) · [video 25:00](https://www.youtube.com/watch?v=4gIwiSPmQkU&t=1500) · [code](../../code/reward_models/README.md)

<!-- /lookup -->

## Thinking mode and tool calling

- Thinking is activated by adding a think token in a leading system turn; the reasoning trace is emitted in a thought channel before the answer [G4 p. 17]
- Function declaration and function calling have dedicated control tokens in the conversation format [G4 p. 17]
- IT models output an end-of-turn token at the end of generation, while PT models output an end-of-sequence token [G4 p. 5]

<!-- lookup: inference-scaling, agents -->

**In the course**

- *Inference-time scaling:* [Ch. 7](https://rlhfbook.com/c/07-reasoning#rl-training-vs.-inference-time-scaling) · [Lec 5 slide 7](https://rlhfbook.com/teach/course/lec5-chap7/#7) · [video 5:46](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=346)
- *Tool use and agent environments:* [Ch. 13](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lec 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)

<!-- /lookup -->

## Architecture notes

- E2B and E4B use per-layer embeddings, making them 2.3B and 4.5B effective out of 5B and 8B total parameters [G4 p. 2]
- E2B and E4B come with a 150M vision encoder and a 305M audio encoder based on the Universal Speech Model; larger models use a 550M vision encoder, except the unified 12B [G4 p. 2]
- The audio encoder processes audio in 40ms chunks with Mel filterbank inputs, reduced by 55% from 680M to 305M parameters relative to Gemma 3n [G4 p. 2]
- Gemma 4 12B is encoder-free: raw 40ms audio chunks and 48×48×3 RGB image patches are projected directly into the LLM embedding space, replacing the separate encoders [G4 p. 3]
- A multi-token prediction drafter head is trained with the models for speculative decoding [G4 p. 4]
- Local to global attention ratios follow 4-to-1 for E2B and 5-to-1 for the rest, with p-RoPE (p = 0.25) on global layers, reducing the global KV cache by 37.5% [G4 p. 1] [G4 p. 2]

## Results

- On Arena Text (as of June 19, 2026), Gemma 4 31B scored an Elo of 1451, the leading dense open model on the leaderboard, and Gemma 4 26B-A4B scored 1438 [G4 p. 4]
- On static benchmarks, Gemma 4 31B improves over Gemma 3 27B across the board, while E2B roughly matches Gemma 3 27B performance with 10x less parameters [G4 p. 6]
- Examples from the benchmark table: MMLU Pro 85.2 for 31B against 67.6 for Gemma 3 27B, and AIME 2026 (no tools) 89.2 against 20.8 [G4 p. 5]

<!-- lookup: chat-evals -->

**In the course**

- *Chat style and chat evaluations:* [Appendix B](https://rlhfbook.com/c/appendix-b-style#the-chattiness-balance) · [Lec 9 slide 21](https://rlhfbook.com/teach/course/lec9-chap14-appb-overoptimization/#21) · [video 17:23](https://www.youtube.com/watch?v=y04JhXpiI4s&t=1043)

<!-- /lookup -->

## Not reported

- Pre-training token counts per model [G4 p. 3]
- The post-training RL algorithm names, rewards, and hyperparameters beyond the reference to Gemma 3 [G4 p. 5]
- The identity and size of any distillation teacher [G4 p. 5]
- Scores of the same model after each stage [G4 p. 5]

## Where the course mentions it

<!-- mentions -->

<details markdown="1">
<summary>Every mention by name (recordings 2)</summary>

**Recordings**

- Open Language Models: Overview, Open Source History, Distillation, Risks, & Chinese Labs: [36:22](https://www.youtube.com/watch?v=79Pnm5hANsA&t=2182)
- The Rise of Reasoning Models: [31:40](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=1900)

</details>

<!-- /mentions -->

<!-- sources -->

[G3 p. 3]: https://arxiv.org/pdf/2503.19786v1#page=3
[G3 p. 4]: https://arxiv.org/pdf/2503.19786v1#page=4
[G4 p. 1]: https://arxiv.org/pdf/2607.02770v2#page=1
[G4 p. 2]: https://arxiv.org/pdf/2607.02770v2#page=2
[G4 p. 3]: https://arxiv.org/pdf/2607.02770v2#page=3
[G4 p. 4]: https://arxiv.org/pdf/2607.02770v2#page=4
[G4 p. 5]: https://arxiv.org/pdf/2607.02770v2#page=5
[G4 p. 6]: https://arxiv.org/pdf/2607.02770v2#page=6
[G4 p. 17]: https://arxiv.org/pdf/2607.02770v2#page=17

<!-- /sources -->
