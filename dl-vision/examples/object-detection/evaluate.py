import torch
from torch.utils.data import DataLoader
from torchmetrics.detection import MeanAveragePrecision

import config
from utils import format_predictions, format_targets


def evaluate(model: torch.nn.Module, data_loader: DataLoader) -> dict:
    metric = MeanAveragePrecision(box_format="xyxy", iou_type="bbox", class_metrics=True)

    with torch.no_grad():
        for images, targets in data_loader:
            images = [img.to(config.DEVICE) for img in images]
            outputs = model(images)

            preds = format_predictions(outputs)
            gt = format_targets(targets)

            metric.update(preds, gt)

    return metric.compute()



