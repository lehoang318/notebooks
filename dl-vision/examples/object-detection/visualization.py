import random

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import torch
from torchvision.transforms.functional import to_pil_image

CLASS_COLORS = [
    "#00CC00",  # Green   — Open Eye
    "#FF4444",  # Red     — Closed Eye
    "#4488FF",  # Blue    — Cigarette
    "#FFAA00",  # Orange  — Phone
    "#CC44FF",  # Purple  — Seatbelt
]


def _get_color(cls_id: int) -> str:
    return CLASS_COLORS[(cls_id - 1) % len(CLASS_COLORS)]


def _normalize_axes(axes, rows, cols):
    if rows == 1 and cols == 1:
        return [[axes]]
    if rows == 1:
        return [list(axes)]
    if cols == 1:
        return [[ax] for ax in axes]
    return axes


def _hide_empty_axes(axes_2d, n, rows, cols):
    for i in range(n, rows * cols):
        r, c = i // cols, i % cols
        axes_2d[r][c].axis("off")


def _draw_label(ax, x1, y1, text, color, fontsize=7):
    ax.text(
        x1,
        y1 - 2,
        text,
        fontsize=fontsize,
        color="white",
        bbox=dict(facecolor=color, alpha=0.8, pad=1, edgecolor="none"),
    )


def show_dataset_samples(
    dataset,
    class_names: list[str] | None = None,
    num: int = 6,
    figsize: tuple[int, int] = (14, 6),
) -> list[int]:
    """Display sample images with ground-truth bounding boxes."""
    n = min(num, len(dataset))
    if n == 0:
        print("Dataset is empty.")
        return []

    indices = random.sample(range(len(dataset)), n)

    cols = min(3, n)
    rows = (n + cols - 1) // cols

    fig, axes = plt.subplots(rows, cols, figsize=figsize)
    axes_2d = _normalize_axes(axes, rows, cols)

    for i, idx in enumerate(indices):
        r, c = i // cols, i % cols
        ax = axes_2d[r][c]

        img, target = dataset[idx]
        if isinstance(img, torch.Tensor):
            img = to_pil_image(img)

        ax.imshow(img)
        for j in range(len(target["boxes"])):
            cls_id = int(target["labels"][j].item())
            x1, y1, x2, y2 = target["boxes"][j].tolist()
            w, h = x2 - x1, y2 - y1
            color = _get_color(cls_id)
            rect = patches.Rectangle(
                (x1, y1), w, h, linewidth=2, edgecolor=color, facecolor="none"
            )
            ax.add_patch(rect)
            name = (
                class_names[cls_id - 1]
                if class_names and cls_id - 1 < len(class_names)
                else f"Class {cls_id}"
            )
            _draw_label(ax, x1, y1, name, color)

        ax.axis("off")

    _hide_empty_axes(axes_2d, n, rows, cols)

    plt.tight_layout()
    plt.show()
    return indices


def show_model_predictions(
    model,
    dataset,
    class_names: list[str] | None = None,
    device: torch.device | None = None,
    num: int = 6,
    threshold: float = 0.5,
    figsize: tuple[int, int] = (14, 6),
) -> None:
    """Display model predictions on random dataset images."""
    model.eval()
    n = min(num, len(dataset))
    if n == 0:
        print("Dataset is empty.")
        return

    indices = random.sample(range(len(dataset)), n)

    cols = min(3, n)
    rows = (n + cols - 1) // cols

    fig, axes = plt.subplots(rows, cols, figsize=figsize)
    axes_2d = _normalize_axes(axes, rows, cols)

    for i, idx in enumerate(indices):
        r, c = i // cols, i % cols
        ax = axes_2d[r][c]

        img_tensor, _ = dataset[idx]
        pil_img = to_pil_image(img_tensor)

        with torch.no_grad():
            output = model([img_tensor.to(device)])[0]

        ax.imshow(pil_img)
        keep = output["scores"] >= threshold
        boxes = output["boxes"][keep]
        labels = output["labels"][keep]
        scores = output["scores"][keep]

        for j in range(len(boxes)):
            cls_id = int(labels[j].item())
            x1, y1, x2, y2 = boxes[j].tolist()
            w, h = x2 - x1, y2 - y1
            color = _get_color(cls_id)
            rect = patches.Rectangle(
                (x1, y1), w, h, linewidth=2, edgecolor=color, facecolor="none"
            )
            ax.add_patch(rect)
            name = (
                class_names[cls_id - 1]
                if class_names and cls_id - 1 < len(class_names)
                else f"Class {cls_id}"
            )
            _draw_label(ax, x1, y1, f"{name} {scores[j].item():.2f}", color)

        ax.axis("off")

    _hide_empty_axes(axes_2d, n, rows, cols)

    plt.tight_layout()
    plt.show()
