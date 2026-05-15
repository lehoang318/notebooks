# Object Detection Example

> Train a Faster R-CNN object detector for driver monitoring — detect eyes, cigarettes,
> phones, and seatbelts. Demonstrates feature extraction vs. fine-tuning transfer learning
> strategies with a ResNet-50 FPN V2 backbone. Intended for embedded developers who are
> new to machine learning.

---

## Objectives

- **Train a two-stage detector** — Faster R-CNN with a ResNet-50 backbone generates region
  proposals (stage 1) then classifies each one (stage 2)
- **Compare two transfer learning strategies** — **feature extraction** (freeze the backbone,
  train only the detection head) vs. **fine-tuning** (unfreeze the top part of the backbone
  and train together at a lower learning rate)
- **Evaluate with COCO-standard metrics** — mAP, mAP@50, mAP@75, and per-class average
  precision
- **Understand the full detection pipeline** — from input image through backbone → FPN →
  RPN → ROI Align → box predictor
- **Visualise predictions** — bounding boxes overlaid on test images at configurable
  confidence thresholds

---

## Model: Faster R‑CNN with ResNet‑50 FPN V2

The detector follows the classic two-stage design:

```
Input → [Body (ResNet‑50)] → [FPN] → [RPN] → [ROI Align] → [Box Predictor] → Boxes + Labels
          \_________________  _________________/   \___________  ____________/
                             ↓                                     ↓
                    Feature Extractor                        Detection Head
                    (pre-trained on ImageNet)              (replaced for our task)
```

- **Feature extractor** — a ResNet-50 conv network followed by a Feature Pyramid Network
  (FPN). It transforms the input image into a set of multi-scale feature maps. The weights
  start from an ImageNet pre-trained checkpoint.
- **Detection head** — a Region Proposal Network (RPN) that scans the feature maps for
  candidate boxes, followed by a box predictor that classifies each proposal and refines
  its coordinates. These layers are randomly initialised and must be trained from scratch.

### ResNet‑50 Body (Backbone)

50-layer residual network organised into four stages. Each stage is a stack of identical
bottleneck blocks (×N). The output stride tells you how much the spatial resolution has
shrunk relative to the input.

| # | Stage | Bottleneck Blocks | Output C | Output Stride | Params |
|---|-------|-------------------|----------|--------------|--------|
| — | Conv7×7 + BN + ReLU + MaxPool | — | 64 | 4 | ~10 K |
| 1 | Layer1 | **3** | 256 | 4 | ~216 K |
| 2 | Layer2 | **4** | 512 | 8 | ~1.2 M |
| 3 | Layer3 | **6** | 1,024 | 16 | ~7.1 M |
| 4 | Layer4 | **3** | 2,048 | 32 | ~15.0 M |
|   | | | | **Subtotal** | **~23.5 M** |

### FPN (Feature Pyramid Network)

FPN adds lateral (1×1) and top-down (3×3) convolutions on top of the ResNet stages. It
produces four feature-map levels — P2 through P5 — each with 256 channels and a stride of
4, 8, 16, and 32 pixels respectively. Multi-scale features are essential for detecting
both small objects (e.g., a cigarette) and large ones (e.g., a seatbelt).

| # | Operation | Input C | Output C | Stride | Params |
|---|-----------|---------|----------|--------|--------|
| — | Lateral 1×1 convs ×4 | 256 / 512 / 1024 / 2048 | 256 | 4–32 | ~1.0 M |
| — | Top-down 3×3 convs ×4 | 256 | 256 | 4–32 | ~2.4 M |
|   | | | | **Subtotal** | **~3.4 M** |

### Detection Head

| # | Component | Input | Output | Params |
|---|-----------|-------|--------|--------|
| 1 | RPN (Region Proposal Network) | FPN features (256‑ch) | Objectness score + box deltas per anchor | ~1.2 M |
| 2 | ROI Align | Proposals + FPN features | 7×7 crops per proposal | 0 |
| 3 | Box Predictor (replaced) | 7×7 × 256 | 6 class scores + box deltas (5 objects + background) | ~15.2 M |
|   | | | **Subtotal** | **~16.4 M** |

> The **box predictor** is replaced because the original ImageNet model predicts 1000
> classes. Our version predicts only the 5 objects we care about, plus a background class.

### Parameter Breakdown

| Component | Total Params | Feature Extraction | Fine-Tuning |
|-----------|-------------|-------------------|-------------|
| backbone.body.layer1 | 215,808 | Frozen | Frozen |
| backbone.body.layer2 | 1,219,584 | Frozen | Frozen |
| backbone.body.layer3 | 7,098,368 | Frozen | Frozen |
| backbone.body.layer4 | 14,964,736 | Frozen | **Trainable** |
| backbone (other, incl. FPN) | 3,355,968 | Frozen | Frozen |
| rpn | 1,184,015 | **Trainable** | **Trainable** |
| roi_heads | 15,238,174 | **Trainable** | **Trainable** |
| **Total** | **43,276,653** | **~16.4 M (37.9%)** | **~31.4 M (72.5%)** |

---

## Datasets

### ImageNet (Pre‑training)

The ResNet‑50 backbone was originally trained on ImageNet. We load these weights and
reuse them — the model never sees ImageNet during this example.

| Property | Value |
|----------|-------|
| Content | General objects (1,000 classes) |
| Images | ~1.2 million |
| Input | RGB, 224×224 |
| Normalisation | mean = [0.485, 0.456, 0.406], std = [0.229, 0.224, 0.225] |

### Driver Monitoring System (Fine‑tuning)

A custom in-car camera dataset. The model must detect five objects relevant to driver
safety.

| Property | Value |
|----------|-------|
| Content | In-car driver images |
| Classes | Open Eye, Closed Eye, Cigarette, Phone, Seatbelt |
| Images | 5,957 train / 2,389 val / 1,538 test |
| Input | RGB, resized to min = 320 px, max = 480 px |
| Labels | YOLO format — one `.txt` file per image with normalized `cx cy w h` per object |
| Augmentation | RandomHorizontalFlip (train only), ToTensor |
| Download | Kaggle dataset at `/mnt/wspace/oss/kaggle/driver-monitoing-system` |

---

## Workflow

### CLI

```bash
jupyter notebook transfer_learning_demo.ipynb
```

The notebook walks through the entire workflow interactively.

### Pipeline

```mermaid
flowchart LR
    start@{ shape: circle, label: "Start" }
    load_data["Load DMS dataset<br/>5,957 / 2,389 / 1,538"]
    build_model["Build Faster R-CNN<br/>ResNet-50 FPN V2<br/>(ImageNet pretrained)"]
    stage1["Stage 1: Feature Extraction<br/>Freeze backbone<br/>Train head (3 epochs, lr=0.005)"]
    eval1["Evaluate (test set)"]
    stage2["Stage 2: Fine-Tuning<br/>Unfreeze layer4<br/>Train (3 epochs, lr=0.001)"]
    eval2["Evaluate (test set)"]
    compare["Compare strategies<br/>(mAP, per-class AP)"]
    visualize["Visualize predictions"]
    stop@{ shape: circle, label: "Done" }

    start --> load_data --> build_model --> stage1 --> eval1 --> stage2 --> eval2 --> compare --> visualize --> stop
```

### Step by Step

1. **Data loading** — `DMSDataset` reads JPEG images and their YOLO-format label files.
   A `collate_fn` packs variable-size images and targets into mini-batches. The dataset is
   split into train (5,957), validation (2,389), and test (1,538).

2. **Model initialisation** — `fasterrcnn_resnet50_fpn_v2` is loaded with ImageNet
   pre-trained weights. The 1000-class box predictor is replaced with `FastRCNNPredictor`
   for 6 classes (5 objects + background). Input size bounds are set to
   `min_size = 320`, `max_size = 480`.

3. **Stage 1 — Feature extraction** — The entire backbone (ResNet body + FPN) is
   **frozen**. Only the RPN and ROI heads (~16.4 M params, 37.9% of the total) are
   trained for 3 epochs at `lr = 0.005` with SGD + momentum. This is fast and stable.

4. **Stage 2 — Fine-tuning** — `layer4` of the ResNet backbone is **unfrozen**,
   adding ~15 M trainable parameters (~31.4 M trainable, 72.5% of the total). Training
   continues for 3 more epochs at a **lower** learning rate (`lr = 0.001`) to avoid
   destroying the pre-trained features.

5. **Evaluation** — Both stages are evaluated on the held-out test set using
   `MeanAveragePrecision` from torchmetrics (COCO-style). Results are reported as
   mAP, mAP@50, mAP@75, and per-class AP. Bar charts and loss/mAP curves compare the
   two strategies.

6. **Visualisation** — Random test images are fed forward through the fine-tuned model.
   Bounding boxes with class labels and confidence scores are drawn at
   `threshold ≥ 0.5`.

### Feature Extraction vs. Fine‑Tuning

| | Feature Extraction | Fine‑Tuning |
|---|---|---|
| **What** | Freeze backbone, train only the head | Unfreeze layer4, train jointly |
| **Trainable params** | ~16.4 M (37.9%) | ~31.4 M (72.5%) |
| **Training speed** | Fast | Slower |
| **Risk of overfitting** | Low | Moderate |
| **Best for** | Small datasets, similar domains | Medium datasets, domain shift |
| **Test mAP** | 0.469 | **0.503** |
| **Test mAP@50** | 0.776 | **0.816** |
| **Test mAP@75** | 0.511 | **0.550** |

> Fine-tuning outperforms feature extraction across all metrics, especially at stricter
> IoU thresholds (mAP@75). The gain comes from adapting the backbone's high-level
> features to the in-car driving domain. The key is using a **lower learning rate** to
> preserve the general visual knowledge from ImageNet.

### Output Files

After running the notebook, the following are created:

| File | Contents |
|------|----------|
| `outputs/checkpoints/best_model.pth` | Best model weights (highest validation mAP) |
| `outputs/checkpoints/checkpoint_epoch_*.pth` | Periodic snapshots (every 5 epochs) |
| `outputs/tensorboard/` | TensorBoard logs (training loss, mAP curves) |

> Files in `outputs/` are gitignored. Only the notebook and source code are tracked.

---

## Directory Structure

```
examples/object-detection/
├── transfer_learning_demo.ipynb     Main notebook — full two-stage workflow
├── train.py                         CLI training script (single-stage)
├── evaluate.py                      CLI evaluation script
├── config.py                        Hyperparameters & paths
├── dataset.py                       DMS dataset loader (YOLO-format labels)
├── freezing.py                      Utilities: freeze/unfreeze backbone layers
├── utils.py                         Prediction and target formatting helpers
├── visualization.py                 Bounding box drawing with matplotlib
│
├── outputs/
│   ├── checkpoints/                 Saved model weights (gitignored)
│   └── tensorboard/                 Training event logs (gitignored)
│
└── README.md                        This file
```

---

## References

- [Faster R‑CNN: Towards Real-Time Object Detection with Region Proposal Networks — Ren et al., 2015](https://arxiv.org/abs/1506.01497)
- [Deep Residual Learning for Image Recognition — He et al., 2015](https://arxiv.org/abs/1512.03385)
- [Feature Pyramid Networks for Object Detection — Lin et al., 2017](https://arxiv.org/abs/1612.03144)
- [PyTorch Vision Detection Models](https://pytorch.org/vision/stable/models.html)
- [dl-vision.md](../../dl-vision.md) — Main project guide with foundational ML/CV concepts
