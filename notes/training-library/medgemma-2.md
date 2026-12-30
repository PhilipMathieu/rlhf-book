# MedGemma 2

| | |
|---|---|
| **Paper** | no technical report; [MedGemma 2 model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card) (CARD) |
| **Also** | base-model report: [Gemma 4 Technical Report](https://arxiv.org/abs/2607.02770v2) (G4, see [Gemma 4](gemma-4.md)); earlier models: [MedGemma 4B](medgemma-4b.md), [MedGemma 27B](medgemma-27b.md), [MedSigLIP](medsiglip.md) |
| **Paper date** | 2026-12 |
| **From** | Google [CARD] |
| **Base model** | Gemma 4, same decoder-only transformer architecture with no base architectural modifications [CARD] |
| **Sizes** | E4B (~8B total, 4.5B effective) and 26B MoE A4B (25.2B total, 3.8B active) [CARD] |
| **Recipe** | post-trained from Gemma 4 on medical data; stage order not reported [CARD] |
| **Released** | two instruction-tuned checkpoints, model version 2.0.0, HAI-DEF terms of use [CARD] |

MedGemma 2 is an update to the MedGemma collection built on the Gemma 4 architecture. The 4B variant follows the Gemma 4 E4B dense design; the 26B variant follows the Gemma 4 26B Mixture-of-Experts (A4B) design [CARD].

## Post-training

| | Value | Source |
|---|---|---|
| **Base** | the LLM component is post-trained, starting from Gemma 4 | [CARD] |
| **Data** | de-identified and licensed medical data: medical text, medical question-answer pairs, FHIR-based EHR data, 2D and 3D radiology images, histopathology images, ophthalmology images, dermatology images, medical documents, and (for the 4B model) medical audio | [CARD] |
| **Data (card, model data section)** | also radiology images (chest X-ray, CT, MRI, ultrasound, and mammography), electrocardiograms, endoscopy and surgical video, genomics data, and agentic tool-use trajectories; medical audio data was used to train only the 4B model | [CARD] |
| **Synthetic data** | synthetic datasets generated internally at Google were also used, e.g., a synthetic dataset of approximately 60,000 health-relevant user queries and question-answer data drawn from synthetic FHIR records | [CARD] |
| **Vision encoder** | the native Gemma 4 vision encoders, without additional medical pre-training of the vision encoder; unlike MedGemma 1 and 1.5, which used a MedSigLIP-derived vision encoder | [CARD] |
| **Audio encoder** | the 4B model uses the native Gemma 4 audio encoder, fine-tuned for medical dictation transcription | [CARD] |

The card does not break post-training into stages or name the algorithms used.

<!-- lookup: recipes, agents, synthetic-data -->

**In the course**

- *Post-training recipes:* [Ch. 3](https://rlhfbook.com/c/03-training-overview#canonical-training-recipes) · [Lec 1 slide 44](https://rlhfbook.com/teach/course/lec1-chap1-3/#44) · [video 31:40](https://www.youtube.com/watch?v=o6l6tJQgUg4&t=1900)
- *Tool use and agent environments:* [Ch. 13](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lec 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)
- *Synthetic data:* [Ch. 12](https://rlhfbook.com/c/12-synthetic-data#the-roles-of-synthetic-data) · [Lec 7 slide 7](https://rlhfbook.com/teach/course/lec7-chap12-synthetic-data/#7) · [video 4:21](https://www.youtube.com/watch?v=6nyJ8y8ghsE&t=261)

<!-- /lookup -->

## Capabilities

- Native tool calling and clinical reasoning: generating structured HL7 FHIR API queries, SQL queries, and Python code for external execution for clinical calculations [CARD]
- Clinical grounding: answers with grounded references to supplied contextual material, such as clinical guidelines and biomedical literature [CARD]
- Thinking mode, enabled with a think token at the start of the system prompt; the reasoning trace is emitted in a thought channel before the final answer [CARD]
- Long-context EHR and document understanding, validated across 128K-token context windows [CARD]
- Native medical audio understanding and dictation transcription, 4B only [CARD]

<!-- lookup: agents, inference-scaling -->

**In the course**

- *Tool use and agent environments:* [Ch. 13](https://rlhfbook.com/c/13-tools#multistep-tool-reasoning) · [Lec 11 slide 26](https://rlhfbook.com/teach/course/lec11-chap13-tools/#26) · [video 26:29](https://www.youtube.com/watch?v=GMry2DzC304&t=1589)
- *Inference-time scaling:* [Ch. 7](https://rlhfbook.com/c/07-reasoning#rl-training-vs.-inference-time-scaling) · [Lec 5 slide 7](https://rlhfbook.com/teach/course/lec5-chap7/#7) · [video 5:46](https://www.youtube.com/watch?v=o4AB5xHIDdM&t=346)

<!-- /lookup -->

## Specifications

| | E4B | 26B MoE (A4B) | Source |
|---|---|---|---|
| Total parameters | ~8B including per-layer embeddings | 25.2B | [CARD] |
| Effective / active parameters | 4.5B effective | 3.8B active | [CARD] |
| Layers | 42 | 30 | [CARD] |
| Vision encoder parameters | ~150M | ~550M | [CARD] |
| Audio encoder parameters | ~300M | N/A | [CARD] |
| Input modalities | text, vision (images, volumes, video), and audio | text and vision (images, volumes, video) | [CARD] |

The overview describes a context window of up to 128K tokens for the E4B and up to 256K tokens for the 26B MoE, while the specifications table says both sizes are validated at 128K tokens; the inputs section explains that the underlying Gemma 4 26B A4B architecture supports up to 256K total context but MedGemma 2 checkpoints are validated up to 128K tokens [CARD].

## Results

Selected benchmarks against the Gemma 4 base models of the same size [CARD]:

| Benchmark | Gemma 4 base | MedGemma 2 | Source |
|---|---|---|---|
| MedQA (4-op), E4B | 74.0 | 82.3 | [CARD] |
| MedMCQA, E4B | 62.6 | 63.8 | [CARD] |
| PubMedQA, E4B | 73.0 | 78.6 | [CARD] |
| MIMIC-CXR macro F1, E4B | 74.2 | 86.3 | [CARD] |
| MIMIC-CXR macro F1, 26B | 84.9 | 89.8 | [CARD] |
| MedAgentBench success rate, E4B | 48.7 | 53.3 | [CARD] |
| MedAgentBench success rate, 26B | 81.3 | 86.3 | [CARD] |
| EHRQA (text) accuracy, E4B | 97.1 | 97.4 | [CARD] |
| EHRQA (FHIR) accuracy, E4B | 94.6 | 95.6 | [CARD] |

The card also reports imaging, grounding, medical record, document understanding, and medical audio evaluations, with MedGemma 1.5 4B shown for comparison on several of them [CARD].

## Not reported

- A technical report; the model card is the only source [CARD]
- The post-training stage order and the algorithms used (distillation, SFT, RL) [CARD]
- RL reward design, hyperparameters, learning rates, and compute [CARD]
- Training dataset sizes, except where stated for individual datasets [CARD]
- Evaluations on CT, MRI, whole-slide histopathology, genomics, electrocardiogram, endoscopy and surgical video, ultrasound, and mammography inputs [CARD]

## Where the course mentions it

<!-- mentions -->

No mentions found.

<!-- /mentions -->

<!-- sources -->

[CARD]: https://developers.google.com/health-ai-developer-foundations/medgemma/model-card.md

<!-- /sources -->
