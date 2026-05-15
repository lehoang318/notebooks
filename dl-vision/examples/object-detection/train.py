import torch
from torch.utils.data import DataLoader
from torch.utils.tensorboard import SummaryWriter
from torchvision.models.detection import (
    FasterRCNN_ResNet50_FPN_V2_Weights,
    fasterrcnn_resnet50_fpn_v2,
)
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.models import ResNet50_Weights
from torchmetrics.detection import MeanAveragePrecision
from tqdm import tqdm

import config
from utils import format_predictions, format_targets


def build_model(num_classes: int) -> torch.nn.Module:
    weights = FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT
    backbone_weights = ResNet50_Weights.IMAGENET1K_V1
    model = fasterrcnn_resnet50_fpn_v2(weights=weights, weights_backbone=backbone_weights)

    in_features = model.roi_heads.box_predictor.cls_score.in_features
    model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes)

    model.transform.min_size = (config.MIN_SIZE,)
    model.transform.max_size = config.MAX_SIZE

    return model


def train_one_epoch(
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    data_loader: DataLoader,
    device: torch.device,
    epoch: int,
    writer: SummaryWriter,
) -> dict[str, float]:
    model.train()
    loss_dict_total = {}
    total_loss = 0.0
    num_batches = 0

    pbar = tqdm(data_loader, desc=f"  Train", leave=False)
    for images, targets in pbar:
        images = [img.to(device) for img in images]
        targets = [{k: v.to(device) for k, v in t.items()} for t in targets]

        loss_dict = model(images, targets)
        losses = sum(loss_dict.values())

        optimizer.zero_grad()
        losses.backward()
        optimizer.step()

        total_loss += losses.item()
        num_batches += 1
        for k, v in loss_dict.items():
            loss_dict_total[k] = loss_dict_total.get(k, 0) + v.item()

        pbar.set_postfix(loss=f"{losses.item():.4f}")

    avg_loss = total_loss / num_batches
    writer.add_scalar("train/loss", avg_loss, epoch)
    for k, v in loss_dict_total.items():
        writer.add_scalar(f"train/{k}", v / num_batches, epoch)

    return {"loss": avg_loss}


def validate(
    model: torch.nn.Module,
    data_loader: DataLoader,
    device: torch.device,
    epoch: int,
    writer: SummaryWriter,
) -> dict[str, float]:
    model.eval()
    metric = MeanAveragePrecision(box_format="xyxy", iou_type="bbox")

    with torch.no_grad():
        for images, targets in tqdm(data_loader, desc=f"  Val", leave=False):
            images = [img.to(device) for img in images]
            outputs = model(images)

            preds = format_predictions(outputs)
            gt = format_targets(targets)

            metric.update(preds, gt)

    results = metric.compute()
    writer.add_scalar("val/map", results["map"].item(), epoch)
    writer.add_scalar("val/map_50", results["map_50"].item(), epoch)
    writer.add_scalar("val/map_75", results["map_75"].item(), epoch)

    return {
        "map": results["map"].item(),
        "map_50": results["map_50"].item(),
        "map_75": results["map_75"].item(),
    }



