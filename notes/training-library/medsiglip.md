# MedSigLIP

| | |
|---|---|
| **Paper** | [MedGemma Technical Report](https://arxiv.org/abs/2507.05201v4) (MG) |
| **Also** | [MedSigLIP model card](https://developers.google.com/health-ai-developer-foundations/medsiglip/model-card) (MSC); [MedGemma 1 model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1) (MC1); base-encoder paper: [Sigmoid Loss for Language Image Pre-Training](https://arxiv.org/abs/2303.15343v4) (S); sibling notes: [MedGemma 4B](medgemma-4b.md), [MedGemma 27B](medgemma-27b.md) |
| **Paper date** | 2025-07 |
| **From** | Google Research and Google DeepMind [MG p. 1] |
| **Base model** | SigLIP-400M [MG p. 3] |
| **Sizes** | 400M parameter vision encoder and 400M parameter text encoder [MSC] |
| **Recipe** | fine-tune the SigLIP vision encoder on medical image-text pairs mixed into the original SigLIP training data [MG p. 5] |
| **Released** | weights under HAI-DEF terms of use; model created July 9, 2025, version 1.0.0 [MSC] |

MedSigLIP is the standalone medical image encoder of the MedGemma collection, based on SigLIP-400M and sharing the encoder that powers MedGemma's image interpretation [MG p. 3]. It is recommended for medical image applications without text generation, such as data-efficient classification, zero-shot classification, and image retrieval [MC1].

## Stage 1: Vision encoder fine-tuning

| | Value | Source |
|---|---|---|
| **Data** | over 33M medical image-text pairs (635k from various medical modalities and 32.6M histopathology patches) | [MG p. 5] |
| **Datasets** | chest X-rays, dermatology images, ophthalmology images, histopathology slides, and slices of CT and MRI volumes, with associated descriptions or reports | [MSC] |
| **Replay** | the original SigLIP training data (e.g., WebLI) was retained and medical data was mixed with 2% weight, to retain SigLIP's existing performance | [MG p. 5] |
| **Replay (card)** | the medical data was combined with natural (non-medical) image and text pairs to retain the ability to parse natural images | [MSC] |
| **Resolution** | the released MedSigLIP is based on 448×448 resolution for efficient experimentation; it shares the same model weights as the 896×896 encoder, with down-sampled positional embeddings | [MG p. 5] |
| **Inputs** | images normalized to (-1, 1) at 448 x 448 resolution, with up to 64 text tokens | [MSC] |
| **Framework** | training done using JAX | [MSC] |

<!-- lookup: forgetting -->

**In the course**

- *Forgetting:* [Ch. 15](https://rlhfbook.com/c/15-regularization#retaining-by-doing-on-policy-data-mitigates-forgetting) · [Lec 10 slide 22](https://rlhfbook.com/teach/course/lec10-chap15-regularization/#22) · [video 22:14](https://www.youtube.com/watch?v=IwpYxANrpUs&t=1334)

<!-- /lookup -->

## Results

MedSigLIP was evaluated on zero-shot classification and on linear probe classification (logistic regression with the SAGA solver on image embeddings extracted without use of the text encoder) [MG p. 18].

| Evaluation | MedSigLIP | Comparison | Source |
|---|---|---|---|
| CXR zero-shot AUC, average over findings | 0.844 | 0.824 for the ELIXR-based CXR Foundation model | [MG p. 20] |
| Dermatology zero-shot AUC (79 conditions) | 0.851 | 0.843 linear probe with Derm Foundation | [MG p. 20] |
| Dermatology linear probe AUC | 0.881 | 0.843 linear probe with Derm Foundation | [MG p. 20] |
| Ophthalmology zero-shot AUC (5-class diabetic retinopathy) | 0.759 | no HAI-DEF model for comparison | [MG p. 20] |
| Ophthalmology linear probe AUC | 0.857 | no HAI-DEF model for comparison | [MG p. 20] |
| Histopathology average zero-shot AUC | 0.870 | 0.897 linear probe with Path Foundation | [MG p. 20] |
| Histopathology average linear probe AUC | 0.878 | 0.897 linear probe with Path Foundation | [MG p. 20] |

- On CXR, MedSigLIP's zero-shot performance was on average 2.0% higher than CXR Foundation despite a lower image resolution (448×448 vs 1280×1280), and fracture classification improved over ELIXR by 7.1% [MG p. 19]
- For ophthalmology, linear probe performance exceeded zero-shot performance by 9.8% [MG p. 19]
- For histopathology, Path Foundation's linear probe performance is 1.9% better on average [MG p. 19]
- Across the 7 findings used for linear probing on CXR, MedSigLIP demonstrated strong performance when the training set sample size is larger than or equal to 512 examples [MG p. 19]

## Not reported

- Training hyperparameters for the encoder fine-tuning: learning rate, epochs, batch size, and compute [MG p. 5]
- Whether the text encoder was also fine-tuned on medical text; the report describes fine-tuning the vision encoder [MG p. 5]
- Per-stage scores; MedSigLIP has a single training stage [MG p. 5]

## Where the course mentions it

<!-- mentions -->

No mentions found.

<!-- /mentions -->

<!-- sources -->

[MC1]: https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1.md
[MG p. 1]: https://arxiv.org/pdf/2507.05201v4#page=1
[MG p. 3]: https://arxiv.org/pdf/2507.05201v4#page=3
[MG p. 5]: https://arxiv.org/pdf/2507.05201v4#page=5
[MG p. 18]: https://arxiv.org/pdf/2507.05201v4#page=18
[MG p. 19]: https://arxiv.org/pdf/2507.05201v4#page=19
[MG p. 20]: https://arxiv.org/pdf/2507.05201v4#page=20
[MSC]: https://developers.google.com/health-ai-developer-foundations/medsiglip/model-card.md

<!-- /sources -->
