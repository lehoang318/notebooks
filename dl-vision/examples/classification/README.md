# Image Classification Example

> Train convolutional neural networks for image classification — from classic LeNet-5 to modern
> MobileNetV3. Each model is exported to ONNX for cross-platform deployment. Intended for
> embedded developers who are new to machine learning.

---

## Objectives

- **See three CNN architectures** side by side — LeNet-5 (1998, ~61K parameters), AlexNet (2012,
  ~57M), MobileNetV3 Large (2019, ~5.5M)
- **Compare training from scratch vs. transfer learning** — LeNet-5 is trained from random
  weights; AlexNet and MobileNetV3 start from ImageNet pre-trained weights and are
  fine-tuned on a small custom dataset
- **Export models to ONNX** — the open format that lets you run the same model on
  CPU, GPU, NPU, or a microcontroller
- **Measure what matters on edge** — accuracy, inference time, parameter count, model size
- **Generate a self-contained HTML report** — interactive charts that compare all 6 model
  variants across these metrics

---

## Models

All three architectures share the same high-level structure:

```
Input → [Feature Extractor] → [Classifier] → Output
```

- **Feature extractor** — convolutional layers that learn to detect patterns (edges, textures,
  shapes). Think of it as a pipeline of learned image filters.
- **Classifier** — fully-connected layers that look at the extracted features and decide which
  class the image belongs to.

---

### LeNet-5

Yann LeCun's classic 7‑layer CNN (1998). Two variants are trained:

- **Original** — `Tanh` activation, `AvgPool2d` (as in the 1998 paper)
- **Modern** — `ReLU` activation, `MaxPool2d` (common modern drop-in replacement)

**Feature Extractor**

| # | Operation | Input (C×H×W) | Output (C×H×W) | Kernel | Params |
|---|-----------|---------------|-----------------|--------|--------|
| 1 | Conv2d | 1×32×32 | 6×28×28 | 5×5 | 156 |
|   | Activation | 6×28×28 | 6×28×28 | - | 0 |
|   | Pool (×2) | 6×28×28 | 6×14×14 | 2×2, s2 | 0 |
| 2 | Conv2d | 6×14×14 | 16×10×10 | 5×5 | 2,416 |
|   | Activation | 16×10×10 | 16×10×10 | - | 0 |
|   | Pool (×2) | 16×10×10 | 16×5×5 | 2×2, s2 | 0 |
| 3 | Conv2d | 16×5×5 | 120×1×1 | 5×5 | 48,120 |
|   | Activation | 120×1×1 | 120×1×1 | - | 0 |
| | | | **Subtotal** | | **~50.7K** |

**Classifier**

| # | Operation | Input | Output | Params |
|---|-----------|-------|--------|--------|
|   | Flatten | 120×1×1 | 120 | 0 |
| 4 | Linear + Activation | 120 | 84 | 10,164 |
| 5 | Linear | 84 | N | 84N + 84 |
| | | **Subtotal** | | **~10.3K** |

**Total: ~61K parameters**

> Conv layers use weight sharing — a single 5×5 filter slides across the image detecting
> the same pattern everywhere. This is what keeps the parameter count tiny compared to
> fully-connected layers.

| Dataset  | Variant | Input | Classes | Activation | Pooling | Params |
|----------|---------|-------|---------|------------|---------|--------|
| MNIST    | Original | 1×32×32 | 10 | Tanh | AvgPool2d | 61,706 |
| MNIST    | Modern   | 1×32×32 | 10 | ReLU | MaxPool2d | 61,706 |
| Ants/Bees | Original | 1×32×32 | 2 | Tanh | AvgPool2d | 61,026 |
| Ants/Bees | Modern   | 1×32×32 | 2 | ReLU | MaxPool2d | 61,026 |

---

### AlexNet

The model that sparked the deep learning boom (Krizhevsky et al., 2012). Here it is used
via **transfer learning**: we start from ImageNet pre-trained weights and fine-tune all
layers at a low learning rate.

**Feature Extractor (5 Conv layers)**

| # | Operation | Input (C×H×W) | Output (C×H×W) | Kernel | Stride | Pad | Params |
|---|-----------|---------------|-----------------|--------|--------|-----|--------|
| 1 | Conv2d + ReLU | 3×224×224 | 64×55×55 | 11 | 4 | 2 | 23,296 |
|   | MaxPool2d | 64×55×55 | 64×27×27 | 3 | 2 | 0 | 0 |
| 2 | Conv2d + ReLU | 64×27×27 | 192×27×27 | 5 | 1 | 2 | 307,392 |
|   | MaxPool2d | 192×27×27 | 192×13×13 | 3 | 2 | 0 | 0 |
| 3 | Conv2d + ReLU | 192×13×13 | 384×13×13 | 3 | 1 | 1 | 663,936 |
| 4 | Conv2d + ReLU | 384×13×13 | 256×13×13 | 3 | 1 | 1 | 884,992 |
| 5 | Conv2d + ReLU | 256×13×13 | 256×13×13 | 3 | 1 | 1 | 590,080 |
|   | MaxPool2d | 256×13×13 | 256×6×6 | 3 | 2 | 0 | 0 |
| | | | **Subtotal** | | | | **~2.47M** |

**Classifier (3 FC layers)**

| # | Operation | Input | Output | Params |
|---|-----------|-------|--------|--------|
| 1 | Dropout + Linear + ReLU | 9,216 | 4,096 | 37,752,832 |
| 2 | Dropout + Linear + ReLU | 4,096 | 4,096 | 16,781,312 |
| 3 | Linear | 4,096 | 2 | 8,194 |
| | | **Subtotal** | | **~54.5M** |

**Total: ~57M parameters** (all fine-tuned at lr=0.001)

> The classifier dominates — ~96% of all parameters are in the three FC layers. The
> convolutional feature extractor is relatively cheap. This is a common pattern: most
> compute is in conv layers, but most parameters are in the FC head.

| Dataset  | Params | Pre-trained On | Strategy |
|----------|--------|----------------|----------|
| Ants/Bees | ~57M | ImageNet (1.2M images, 1000 classes) | Fine-tune all layers (lr=0.001) |

---

### MobileNetV3 Large

A modern efficient CNN designed for mobile and edge devices (Howard et al., 2019). Key
innovations:

- **Depthwise separable convolutions** — factor each convolution into depthwise (filter
  per channel) + pointwise (1×1 project). This is the main source of efficiency.
- **Squeeze-and-Excitation (SE)** — learns which feature channels are important and
  weights them accordingly.
- **Hard-swish activation** — faster to compute than standard swish/sigmoid.

**Stem**

| # | Operation | Input (C×H×W) | Output (C×H×W) | Kernel | Stride | Params |
|---|-----------|---------------|-----------------|--------|--------|--------|
| - | Conv2d + BN + Hard-swish | 3×224×224 | 16×112×112 | 3 | 2 | ~0.5K |

**Bottleneck Blocks (Body)**

Consecutive identical blocks are grouped with a ×N multiplier.

| # | Config | Input (C×H×W) | Output (C×H×W) | Repeat | Params |
|---|--------|---------------|-----------------|--------|--------|
| 1 | exp=16, k3, s1, SE, RE | 16×112×112 | 16×112×112 | 1 | ~0.6K |
| 2 | exp=64, k3, s2, SE, RE | 16×112×112 | 24×56×56 | 1 | ~6K |
| 3 | exp=72, k3, s1, SE, RE | 24×56×56 | 24×56×56 | 1 | ~7K |
| 4 | exp=72, k5, s2, SE, RE | 24×56×56 | 40×28×28 | 1 | ~10K |
| 5–6 | exp=120, k5, s1, SE, RE | 40×28×28 | 40×28×28 | **2** | ~41K |
| 7 | exp=240, k3, s2, HS | 40×28×28 | 80×14×14 | 1 | ~32K |
| 8 | exp=200, k3, s1, HS | 80×14×14 | 80×14×14 | 1 | ~35K |
| 9–10 | exp=184, k3, s1, HS | 80×14×14 | 80×14×14 | **2** | ~64K |
| 11 | exp=480, k3, s1, SE, HS | 80×14×14 | 112×14×14 | 1 | ~210K |
| 12 | exp=672, k3, s1, SE, HS | 112×14×14 | 112×14×14 | 1 | ~390K |
| 13 | exp=672, k5, s2, SE, HS | 112×14×14 | 160×7×7 | 1 | ~430K |
| 14–15 | exp=960, k5, s1, SE, HS | 160×7×7 | 160×7×7 | **2** | ~1.6M |
| | | | **Subtotal** | **15** | **~2.8M** |

**Classifier**

| # | Operation | Input | Output | Params |
|---|-----------|-------|--------|--------|
| - | Conv2d + BN + HS (neck) | 160×7×7 | 960×7×7 | ~155K |
| - | Global Avg Pool + Flatten | 960×7×7 | 960 | 0 |
| 1 | Linear + Hard-swish | 960 | 1,280 | ~1.23M |
| 2 | Linear | 1,280 | 2 | ~2.6K |
| | | **Subtotal** | | **~1.39M** |

**Total: ~4.2M parameters** (with 2-class head; the full 1000-class ImageNet version has ~5.5M)

| Dataset  | Params | Pre-trained On | Strategy |
|----------|--------|----------------|----------|
| Ants/Bees | ~4.2M | ImageNet (1.2M images, 1000 classes) | Fine-tune all layers (lr=0.001) |

> **Bottleneck block internals** — each block expands channels (1×1 conv), filters per
> channel (depthwise 3×3 or 5×5), optionally applies SE, then projects back down (1×1
> conv). The depthwise + pointwise factorization reduces FLOPs by ~5–10× vs. a standard
> convolution of the same size.

---

### Quick Comparison

| Model | Params | Model Size | FLOPs | Input | Strategy |
|-------|--------|-----------|-------|-------|----------|
| LeNet-5 Original | ~61 K | ~244 KB | ~1 M | 1×32×32 | From scratch |
| LeNet-5 Modern | ~61 K | ~244 KB | ~1 M | 1×32×32 | From scratch |
| AlexNet | ~57 M | ~228 MB | ~1.5 B | 3×224×224 | Fine-tuned |
| MobileNetV3 Large | ~4.2 M | ~17 MB | ~0.22 B | 3×224×224 | Fine-tuned |

- K = thousand, M = million, B = billion
- FLOPs ≈ computational cost (higher = slower on edge hardware)
- Model size is FP32; INT8 quantization reduces this by ~4×
- LeNet-5 fits in a microcontroller; MobileNetV3 fits in a phone/edge SoC; AlexNet needs a GPU or NPU

---

## Datasets

### MNIST

The "Hello World" of computer vision.

| Property | Value |
|----------|-------|
| Content | Handwritten digits (0–9) |
| Images | 70,000 grayscale, 28×28 pixels |
| Split | 48,000 train / 6,000 val / 6,000 test (from training set) + 10,000 test (official) |
| Preprocessing | Resized to 32×32, CenterCrop, normalized to mean=0.1307, std=0.3081 |
| Download | Automatic via `torchvision.datasets.MNIST` |

### Hymenoptera (Ants & Bees)

A small dataset from the PyTorch tutorials. Demonstrates the value of transfer learning.

| Property | Value |
|----------|-------|
| Content | Ants and bees (2 classes) |
| Images | ~400 color images, various resolutions |
| Split | ~240 train / ~80 val / ~80 test |
| Preprocessing (LeNet-5) | Resize to 32×32, **grayscale**, MNIST normalization |
| Preprocessing (AlexNet / MobileNetV3) | Resize to 256, CenterCrop to 224×224, **RGB**, ImageNet normalization (mean=[0.485,0.456,0.406], std=[0.229,0.224,0.225]) |
| Download | Automatic from `https://download.pytorch.org/tutorial/hymenoptera_data.zip` |

> Why different preprocessing? — LeNet-5 expects 32×32 grayscale input matching the MNIST
> domain. AlexNet and MobileNetV3 were pre-trained on ImageNet (RGB 224×224) so they must
> receive images normalized with the exact same statistics used during pre-training.

---

## Workflow

### CLI

```bash
# Train everything, test, and generate report (default)
python main.py

# Train only — export ONNX models to a custom directory
python main.py --train

# Test only — requires ONNX files to exist already
python main.py --test
```

Running with no arguments does both: if ONNX files don't exist yet, it trains first,
then tests and generates the HTML report.

### Pipeline

```mermaid
flowchart LR
    start@{ shape: circle, label: "Start" }

    load["Load config.json"]

    subgraph MNIST[" "]
        mdata["Load MNIST<br/>48K / 6K / 6K"]
        m1["Train LeNet-5 Original<br/>(Tanh + AvgPool)"]
        m2["Train LeNet-5 Modern<br/>(ReLU + MaxPool)"]
    end

    subgraph AB[" "]
        adata["Download & load<br/>Hymenoptera data<br/>~240 / 80 / 80"]
        a1["Train LeNet-5 Original<br/>(from scratch, lr=0.1)"]
        a2["Train LeNet-5 Modern<br/>(from scratch, lr=0.1)"]
        a3["Fine-tune AlexNet<br/>(from ImageNet, lr=0.001)"]
        a4["Fine-tune MobileNetV3<br/>(from ImageNet, lr=0.001)"]
    end

    onnx["Export to ONNX"]
    test["Test ONNX models<br/>(onnxruntime)"]
    report["Generate report.html<br/>(Chart.js)"]
    stop@{ shape: circle, label: "Done" }

    start --> load
    load --> mdata
    mdata --> m1 & m2
    m1 & m2 --> onnx
    load --> adata
    adata --> a1 & a2 & a3 & a4
    a1 & a2 & a3 & a4 --> onnx
    onnx --> test --> report --> stop
```

### Step by Step

1. **Configuration** — `config.json` controls all hyperparameters (epochs, batch size,
   learning rate, early stopping patience) separately for MNIST and Ants&Bees sections.
   Fine-tuning uses a 100× lower learning rate (0.001 vs 0.1).

2. **Data loading** — MNIST is downloaded once via `torchvision.datasets`. Hymenoptera is
   downloaded and extracted from the PyTorch tutorial URL. Both are split into
   train / val / test sets deterministically (seeded random split).

3. **Training** — Each model is trained with SGD + momentum + StepLR scheduler.
   Early stopping halts training when validation accuracy plateaus (default patience = 5
   epochs, 3 for MNIST). The best weights (highest val accuracy) are saved.

4. **ONNX export** — After training, each model is exported to ONNX format with
   dynamic batch size. These `.onnx` files can be loaded by any ONNX-compatible runtime
   (ONNX Runtime, TensorRT, OpenVINO, etc.).

5. **Testing** — ONNX models are loaded via `onnxruntime.InferenceSession` and run on
   the test split. Accuracy, inference time per image, and total test time are recorded.

6. **Report** — An interactive HTML page is generated with:
   - Line charts of validation accuracy vs. epoch for each model
   - Results table with all metrics
   - Color-coded model identification

### Output Files

After `python main.py` completes, the following are created:

| File | Format | Contents |
|------|--------|----------|
| `onnx/lenet-5.mnist.onnx` | ONNX | LeNet-5 Original trained on MNIST |
| `onnx/lenet-5.mnist.modern.onnx` | ONNX | LeNet-5 Modern trained on MNIST |
| `onnx/lenet-5.ab.onnx` | ONNX | LeNet-5 Original trained on Ants&Bees |
| `onnx/lenet-5.ab.modern.onnx` | ONNX | LeNet-5 Modern trained on Ants&Bees |
| `onnx/alexnet.onnx` | ONNX | AlexNet fine-tuned on Ants&Bees |
| `onnx/mobilenetv3.onnx` | ONNX | MobileNetV3 Large fine-tuned on Ants&Bees |
| `onnx/*.log.json` | JSON | Per-epoch training history + final metrics |
| `onnx/report.html` | HTML | Interactive comparison report |
| `ants_bees/checkpoints/*.pth` | PyTorch | Pre-trained weights (committed to repo) |

> Files with `.onnx`, `.log.json`, and `.data` extensions are gitignored. Only the
> checkpoint `.pth` files and the HTML report are tracked.

---

## Directory Structure

```
examples/classification/
├── main.py                   CLI entry point (train → test → report)
├── config.json               Hyperparameters for all experiments
├── training.py               Shared utilities: seed, train loop, ONNX export, logging
├── report.py                 ONNX testing + HTML report generation
│
├── mnist/
│   ├── lenet.py              LeNet-5 model definition (MNIST, 10 classes)
│   ├── mnist.py              MNIST dataset manager (download, split, transforms)
│   └── train.py              MNIST training orchestration
│
├── ants_bees/
│   ├── lenet.py              LeNet-5 model definition (binary classification)
│   ├── transfer.py           AlexNet + MobileNetV3 via torchvision (pre-trained)
│   ├── dataset.py            Hymenoptera downloader + transforms per model type
│   ├── train.py              Ants&Bees training orchestration
│   └── checkpoints/          Pre-trained .pth files (available for inference)
│
├── data/
│   ├── mnist/                Downloaded MNIST dataset (gitignored)
│   └── ants_bees/            Downloaded Hymenoptera dataset (gitignored)
│
├── onnx/                     Generated ONNX files + logs + report (gitignored)
└── README.md                 This file
```

---

## References

- [LeNet-5 — Y. LeCun, 1998](http://yann.lecun.com/exdb/publis/pdf/lecun-98.pdf)
- [AlexNet — Krizhevsky et al., 2012](https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html)
- [MobileNetV3 — Howard et al., 2019](https://arxiv.org/abs/1905.02244)
- [ONNX Runtime](https://onnxruntime.ai/)
- [PyTorch Vision Models](https://pytorch.org/vision/stable/models.html)
- [dl-vision.md](../../dl-vision.md) — Main project guide with foundational ML/CV concepts
