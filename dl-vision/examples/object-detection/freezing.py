import torch.nn as nn


def freeze_backbone(model: nn.Module) -> None:
    """Freeze the entire backbone (ResNet body + FPN).

    Everything else (RPN, ROI heads, box predictor) remains trainable.
    """
    for name, param in model.named_parameters():
        if "backbone" in name:
            param.requires_grad = False


def unfreeze_layer4(model: nn.Module) -> None:
    """Unfreeze ResNet's layer4 block plus head/RPN.

    Unfreezes:
    - backbone.body.layer4 (last ResNet residual block)
    - rpn (region proposal network)
    - roi_heads (box predictor, box regressor, etc.)
    """
    for name, param in model.named_parameters():
        if "backbone.body.layer4" in name:
            param.requires_grad = True
        if "rpn" in name or "roi_heads" in name:
            param.requires_grad = True


def count_params(model: nn.Module) -> tuple[int, int]:
    """Return (trainable_params, total_params)."""
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    return trainable, total


def freeze_status(model: nn.Module) -> dict:
    """Return per-group frozen/trainable parameter counts.

    Keys: 'backbone.layer1' through 'backbone.layer4', 'backbone.other',
          'rpn', 'roi_heads', 'transform', 'other'
    Values: {'frozen': int, 'trainable': int}
    """
    groups: dict[str, dict[str, int]] = {}

    for name, param in model.named_parameters():
        parts = name.split(".")

        if "backbone.body.layer" in name:
            for part in parts:
                if part.startswith("layer"):
                    key = "backbone." + part
                    break
            else:
                key = "backbone.other"
        elif parts[0] in ("rpn", "roi_heads", "transform"):
            key = parts[0]
        elif "backbone" in name:
            key = "backbone.other"
        else:
            key = "other"

        if key not in groups:
            groups[key] = {"frozen": 0, "trainable": 0}

        if param.requires_grad:
            groups[key]["trainable"] += param.numel()
        else:
            groups[key]["frozen"] += param.numel()

    return groups


def print_freeze_status(model: nn.Module) -> None:
    """Print a table of frozen vs. trainable parameters per component."""
    status = freeze_status(model)
    trainable, total = count_params(model)

    print(f"{'Component':<28} {'Frozen':>14} {'Trainable':>14} {'% Train':>10}")
    print("-" * 68)

    for key in sorted(status.keys()):
        f = status[key]["frozen"]
        t = status[key]["trainable"]
        pct = t / (f + t) * 100 if (f + t) > 0 else 0
        frozen_str = f"{f:>13,}" if f > 0 else f"{'—':>13}"
        train_str = f"{t:>13,}" if t > 0 else f"{'—':>13}"
        print(f"  {key:<26} {frozen_str} {train_str} {pct:>9.1f}%")

    print("-" * 68)
    pct_all = trainable / total * 100 if total > 0 else 0
    print(f"  {'Total':<26} {f'{total - trainable:>13,}':>14} {f'{trainable:>13,}':>14} {pct_all:>9.1f}%")
