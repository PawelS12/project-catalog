<!-- catalog:start -->
# diabetic-retinopathy-ai

| | |
|---|---|
| Repository | [PawelS12/diabetic-retinopathy-ai](https://github.com/PawelS12/diabetic-retinopathy-ai) (public) |
| Description | Diabetic Retinopathy Classification using EfficientNet-B2 |
| Category | Engineering & research |
| Status | finished |
| Language | Python |
| Years | 2025 |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A Python model that classifies retinal fundus images into the five stages of diabetic retinopathy, from none to proliferative. It fine-tunes EfficientNet-B2 (260×260 input) in PyTorch on the Kaggle Diabetic Retinopathy Resized dataset, with class weighting, data augmentation and mixed-precision training, and explains its predictions with Grad-CAM. A Tkinter desktop app runs the model; training curves, per-class metrics and the confusion matrix are kept in the repository. A joint project: I was one of its co-authors, together with [WinterWollf](https://github.com/WinterWollf).
