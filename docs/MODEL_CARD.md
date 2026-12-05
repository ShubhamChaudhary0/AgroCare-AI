# Model card — AgroCare AI v1.0.0

## Overview

| Item | Detail |
|---|---|
| Model | MobileNetV2 (ImageNet, frozen) + 2-layer MLP head |
| Version | 1.0.0 |
| Trained | 2026-11-30 |
| Task | Single-label classification of 38 crop-health classes + 1 rejection class |
| Input | RGB image, 160 × 160 after centre-crop and resize |
| Output | 39 logits → temperature-calibrated softmax |
| Parameters | ~2.6 M in the head; MobileNetV2 backbone frozen (~2.2 M trainable head parameters) |
| Artefact | `model/agrocare_model.keras` (~19 MB) |
| Runtime | CPU-friendly; TensorFlow 2.15 / Python 3.10 |
| License | Code: project repository; weights derived from ImageNet-pretrained MobileNetV2 and PlantVillage |

## Intended use

AgroCare AI is intended for:

- **Education and demonstration** of transfer learning, calibration and uncertainty-aware
  UI design in a final-year engineering project.
- **First-pass screening** of a clear, single-leaf photo from one of the 14 supported
  crops, to help a grower decide what to look up or ask an expert about.
- **Bilingual extension work**: the architecture and knowledge base are designed so that
  crops, classes and languages can be added.

It is **not** intended for:

- autonomous diagnosis, pesticide selection, dose calculation or crop destruction;
- regulatory, insurance or certification decisions;
- unsupported crops, non-leaf subjects, fruits/vegetables with no leaf context, or
  whole-field photographs;
- replacing a laboratory test or a qualified agricultural extension officer.

## Training data

- **PlantVillage** unaugmented release (Hughes & Salathé, 2015; CC BY 3.0), accessed via
  the `vipoooool/new-plant-diseases-dataset` mirror.
- 38 crop-health classes across 14 crops: apple, blueberry, cherry, corn, grape, orange,
  peach, pepper (bell), potato, raspberry, soybean, squash, strawberry, tomato.
- `Background_without_leaves` images were used as the 39th **unsupported** class.
- Total 55,448 images; seeded class-aware split of 51,258 / 1,905 / 2,285.
- The committed run used a 260-image-per-class cap for training (9,917 images), 50 per
  class for validation and 60 per class for test where available.

PlantDoc (Singh et al., 2020) was used **only for external evaluation**, never for
training. It is not part of the deployed model.

## Architecture and training

1. Frozen MobileNetV2 backbone (ImageNet weights), input 160 × 160.
2. Features extracted once and cached to make CPU training practical.
3. Head: batch normalisation → dense 512 (ReLU, L2) → dropout 0.35 → dense 256
   (ReLU, L2) → dropout 0.2 → 39 logits.
4. Adam (1.5e-3), sparse categorical cross-entropy, class weights, batch size 64.
5. Early stopping (patience 10) and `ReduceLROnPlateau`.
6. Temperature scaling fitted on the validation split; deployed `T = 1.70`.

The model is deliberately small and CPU-friendly. It is not a foundation model and does
not use self-supervised pretraining beyond ImageNet.

## Metrics

### In-distribution (PlantVillage held-out test)

| Metric | All 39 | 38 supported |
|---|---:|---:|
| Top-1 accuracy | 94.40% | **94.25%** |
| Macro F1 | 94.26% | 94.11% |
| Top-3 accuracy | 99.26% | — |
| ECE | 0.0078 | — |
| Unsupported recall | 60/60 | — |

### External field (PlantDoc test, 230 images / 27 classes)

| Metric | Value |
|---|---:|
| Top-1 | 16.96% |
| Top-3 | 39.57% |
| Flagged uncertain | 61.74% |
| Coverage | 38.26% |
| Selective accuracy | 21.59% |

**Interpretation:** the model is reliable only on images that resemble its training
distribution. The field result is a domain-gap finding, not a claim of field readiness.

## Decision thresholds

The app returns `uncertain = true` when any of these hold:

- the top class is `unsupported`;
- calibrated confidence < 0.60;
- top-1 minus top-2 margin < 0.15;
- image-quality status is `poor`.

Thresholds are stored in `model/metadata.json` so deployment matches calibration.

## Ethical considerations

- **Safety:** a wrong diagnosis can lead to unnecessary pesticide use or crop loss. The UI
  must keep the screening disclaimer visible and route uncertain results to human help.
- **Bias:** the training data is dominated by a small number of countries, crops and
  camera conditions. Performance on other regions, phone cameras and farming practices is
  unknown and likely lower.
- **Language:** Hindi text is provided for accessibility but has not been validated by a
  native-speaking agronomist. Machine translations should not be treated as final.
- **Privacy:** no accounts and no third-party inference. Photos are stored only in the
  anonymous session history and can be deleted by the user.
- **Dual use:** the model could be used to justify aggressive chemical treatment. The
  guidance must remain educational and defer to local labels and extension advice.

## Limitations

- 14 crops / 38 classes only; unsupported crops are rejected, not diagnosed.
- No severity scoring, lesion segmentation or yield-impact estimate.
- Lab-style images; field performance is poor (17% zero-shot on PlantDoc).
- Some classes are visually similar (tomato early/late blight, corn rust/Cercospora).
- PlantVillage split is image-level, so near-duplicate leakage is possible.
- Single-label classification; mixed infections are not modelled.
- Hindi guidance needs agronomist review.

## Maintenance

- Retrain when new labelled field data or new crops become available.
- Re-run `python training/prepare_data.py` and `python training/train.py`, then
  `python scripts/evaluate_field.py`.
- Bump `version` in `model/metadata.json`; keep the old artefact for rollback.
- Re-check calibration and the confusion matrix after every retrain.
- Never silently change thresholds without re-evaluating coverage and selective accuracy.

## Citation and credits

- Hughes, D. P., & Salathé, M. (2015). An open access repository of images on plant health.
  *Frontiers in Plant Science*, 6, 964.
- Singh, D., Jain, N., Jain, P., Kayal, P., Kumawat, S., & Batra, N. (2020). PlantDoc: A
  dataset for visual plant disease detection. *CODS-COMAD 2020*.
- Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2:
  Inverted residuals and linear bottlenecks. *CVPR 2018*.
