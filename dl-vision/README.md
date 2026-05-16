# Deep Learning for Computer Vision
> A concise guide for embedded developers entering the ML/CV domain.

## Key Figures in Machine Learning

| | **Andrew Ng** | **Yann LeCun** |
|---|---|---|
| | [![Andrew Ng](https://upload.wikimedia.org/wikipedia/commons/thumb/2/20/Andrew_Ng_at_TechCrunch_Disrupt_SF_2017.jpg/120px-Andrew_Ng_at_TechCrunch_Disrupt_SF_2017.jpg)](https://en.wikipedia.org/wiki/Andrew_Ng) | [![Yann LeCun](https://upload.wikimedia.org/wikipedia/commons/thumb/8/8e/Laura_Chaubard_%26_Yann_Le_Cun_-_2024_%2853814052697%29_%28cropped%29.jpg/120px-Laura_Chaubard_%26_Yann_Le_Cun_-_2024_%2853814052697%29_%28cropped%29.jpg)](https://en.wikipedia.org/wiki/Yann_LeCun) |
| **Role** | Educator, entrepreneur | Researcher, pioneer |
| **Affiliation** | Stanford, deeplearning.ai, Landing AI | Meta (FAIR), NYU |
| **Key Contribution** | Popularized ML education worldwide; co-founded Google Brain | Father of CNNs; pioneered backpropagation for CNNs |
| **Landmark Work** | CS229, Coursera Deep Learning Specialization, ML Yearning | LeNet-5 (1989/1998), MNIST research, I-JEPA, self-supervised learning |
| **Focus** | Applied AI, AI democratization | Deep learning theory, self-supervised learning, computer vision |
| **Awards** | — | 2018 ACM Turing Award (with Hinton & Bengio) |

## Black-Box View

```mermaid
  stateDiagram
    direction LR
    Input --> Model
    Model --> Output
```

* An **over-simplified** example
  ```C
  // Model X

  int w[] = {-1, 5, 7, 9};
  float process(int x, float y) {
    if (0 < w[0]) {
      return ((x * w[1] + y * w[2]) / w[3]);
    } else {
      return ((x * w[1] - y * w[2]) / w[3]);
    }
  }
  ```
    * `x` & `y` are the **inputs** of Model X
    * Function `process()` defines the **architecture** of Model X
    * Array `w[]` holds the **parameters** (weights & biases) of Model X
    * **Training** = finding the best `w[]` values automatically

* Metrics — Is this model good enough?
  * **Classification**
    * Binary: [Confusion Matrix](https://blog.roboflow.com/what-is-a-confusion-matrix/) → Precision, Recall, Accuracy, [F1 Score](https://en.wikipedia.org/wiki/F-score)
    * Multi-class: [Extension of the above](https://www.evidentlyai.com/classification-metrics/multi-class-metrics)
    * Popular models:

      | Metric | **ResNet-50** | **MobileNetV3-Large** |
      |---|---|---|
      | Top-1 Accuracy | ~80.4% (modern training) | 74.0–75.2% |
      | Parameters | 25.6 M | 5.4 M |
      | FLOPs | 4.1 B | 0.22 B |
      | Model Size | ~98 MB | ~20–22 MB |
      | Best For | Strong baseline, transfer learning | Mobile, real-time, edge |

  * **Object Detection**: mAP, IoU — [metrics overview](https://labelyourdata.com/articles/object-detection-metrics) · [YOLO benchmarking](https://docs.ultralytics.com/modes/benchmark/)

  * **Inference Time**: latency per prediction — critical on edge
  * **Model Size**: parameter count — affects memory and storage

## Training Workflow

```mermaid
flowchart LR
  start@{ shape: circle, label: "Start" }
  p0a[Define Architecture]
  p0b[Collect Data]
  p1[Train]
  p1b[Evaluate]
  d0@{ shape: diamond, label: "Passed?" }
  p1c[Adjust Arch / Hyper-params]
  p2[Deploy]

  start --> p0a
  start --> p0b
  p0a & p0b --> p1
  p1 --> p1b --> d0
  d0 --No--> p1c --> p1
  d0 --Yes--> p2
```

* Mini-batch training: parameters are updated after each batch (32–512 samples), not after the full dataset
* **Transfer Learning** — reuse a pretrained model and fine-tune it on your target dataset. This is the most practical approach for embedded: fewer data, less compute, faster convergence.
* Hyper-parameters: Learning Rate, Batch Size, Epochs, Optimizer, Train/Val/Test Ratio
* Popular Datasets: MNIST · COCO · ImageNet

## Inference Pipeline

```mermaid
flowchart LR
  A[Raw Input] --> B[Preprocess]
  B --> C[Model Inference]
  C --> D[Postprocess]
  D --> E[Output]
```

* **Preprocess** — resize, normalize (mean/std), color conversion (RGB↔BGR), format (HWC→NCHW). This is often the most error-prone step on embedded — must match what the model was trained on.
* **Model Inference** — forward pass through the network. Input tensor → output tensor(s).
* **Postprocess** — convert raw outputs to usable results: argmax for classification, NMS (Non-Maximum Suppression) for detection, thresholding for segmentation.

> On embedded devices, preprocessing and postprocessing are often the bottleneck, not the model itself.

## Examples

* [Classification](examples/classification/README.md) — LeNet-5 · AlexNet · MobileNetV3 — MNIST & Hymenoptera datasets, from-scratch vs. transfer learning, ONNX export
* [Object Detection](examples/object-detection/README.md) — Faster R-CNN ResNet-50-FPN — feature extraction vs. fine-tuning, driver monitoring dataset, mAP evaluation

## Grey-Box View

### Architecture & Parameters

* Model Architecture
  * Input dimensions
  * Number of heads & output dimensions per head
  * Number and types of layers
  * Nodes per layer, activation functions

* Parameters
  * Weights — learned via training
  * Biases — per-node offset term

* Where do the miracles come from?
  * Non-linear Activations
  * **Convolutional Layer**

### Core DL Concepts

* **Activation Functions** — introduce non-linearity (without them, a deep network collapses to a single linear transform)
  * ReLU: `max(0, x)` — default choice, fast, works well
  * Sigmoid: maps output to `[0, 1]` — used for probability outputs

* **Convolutional Layer** — a sliding filter (kernel) that learns local patterns (edges, textures, shapes). Think of it as a *learned feature detector* that shares weights across spatial positions, drastically reducing parameter count vs. a fully-connected layer.

* **Loss Function** — quantifies how wrong the prediction is. It's the compass that guides training.
  * Classification: Cross-Entropy Loss
  * Detection: combination of box regression + classification losses

* **Backpropagation** — computes gradients of the loss w.r.t. each parameter; the optimizer uses these gradients to update weights. This is the core learning mechanism.

## Deployment on Edge Devices

* **Quantization** — reduce numerical precision to shrink model size and speed up inference
  * FP32 → FP16: ~2× size reduction, minor accuracy impact
  * FP32 → INT8: ~4× size reduction, faster on compatible hardware, may need calibration
  * [Post-Training Quantization (PTQ)](https://pytorch.org/docs/stable/quantization.html) vs. Quantization-Aware Training (QAT)

* **Model Optimization**
  * Pruning — remove insignificant weights/connections
  * Knowledge Distillation — train a smaller "student" model from a larger "teacher"

* **Runtime Frameworks**

  | Framework | Target | Key Feature |
  |---|---|---|
  | [TensorRT](https://developer.nvidia.com/tensorrt) | NVIDIA GPU | Graph optimization, INT8, best GPU perf |
  | [TFLite Micro](https://www.tensorflow.org/lite/microcontrollers) | MCU / Cortex-M | Bare-metal, no OS dependency |
  | [ONNX Runtime](https://onnxruntime.ai/) | CPU / GPU / NPU | Cross-platform, broad hardware support |
  | [NCNN](https://github.com/Tencent/ncnn) | ARM CPU / Vulkan | Lightweight, mobile-first |
  | [OpenVINO](https://docs.openvino.ai/) | Intel CPU/GPU/VPU | Optimized for Intel hardware |

* **Hardware Accelerators**: NPU (dedicated neural processor), GPU (parallel compute), DSP (signal processing ops). Most edge SoCs expose one or more of these.

* **[ONNX](https://onnx.ai/) & [Model Zoo](https://github.com/onnx/models)** — universal interchange format; export from PyTorch/TF, import to any runtime.

## Open-Source Ecosystem

* Frameworks: [PyTorch](https://pytorch.org/) · [TensorFlow](https://www.tensorflow.org/)
* Models & Datasets: [HuggingFace](https://huggingface.co/) · [Kaggle](https://www.kaggle.com/)
* Visualizer: [Netron](https://github.com/lutzroeder/netron) — explore model graph & layers

## Credits
* OpenCode
* [frontend-slides](https://github.com/zarazhangrui/frontend-slides) SKILL by @zarazhangrui

## References
* [Backpropagation Applied to Handwritten Zip Code Recognition](http://yann.lecun.com/exdb/publis/pdf/lecun-89e.pdf) — Y. LeCun, 1989
* [LeNet-5 Architecture Explained](https://medium.com/@siddheshb008/lenet-5-architecture-explained-3b559cb2d52b)
* [PyTorch Vision Models](https://docs.pytorch.org/vision/main/models.html)
* [PyTorch Quantization Docs](https://pytorch.org/docs/stable/quantization.html)
* [A Path Towards Autonomous Machine Intelligence](https://openreview.net/forum?id=BZ5a1r-kVsf) — Y. LeCun, 2022 (JEPA proposal)