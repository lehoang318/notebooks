import torch


def format_predictions(outputs: list[dict]) -> list[dict]:
    preds = []
    for output in outputs:
        preds.append(
            {
                "boxes": output["boxes"].cpu(),
                "labels": output["labels"].cpu(),
                "scores": output["scores"].cpu(),
            }
        )
    return preds


def format_targets(targets: list[dict]) -> list[dict]:
    gt = []
    for target in targets:
        gt.append(
            {
                "boxes": target["boxes"].cpu(),
                "labels": target["labels"].cpu(),
            }
        )
    return gt


def has_per_class_map(results: dict) -> bool:
    if "map_per_class" not in results:
        return False
    v = results["map_per_class"]
    return isinstance(v, torch.Tensor) and v.ndim > 0 and len(v) > 0



