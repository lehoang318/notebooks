import json
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import StepLR


def set_seed(seed, device):
    if seed is None:
        return
    torch.manual_seed(seed)
    if device.type == "cuda":
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def count_params(model):
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


def train_one_epoch(model, loader, optimizer, criterion, device):
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * images.size(0)
        _, preds = torch.max(outputs, 1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)
    return total_loss / total, 100.0 * correct / total


@torch.no_grad()
def validate(model, loader, device):
    model.eval()
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        _, preds = torch.max(outputs, 1)
        total += labels.size(0)
        correct += (preds == labels).sum().item()
    return 100.0 * correct / total


def train_model(model, train_loader, val_loader, cfg, device):
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.SGD(
        model.parameters(),
        lr=cfg["learning_rate"],
        momentum=cfg["momentum"],
        weight_decay=cfg.get("weight_decay", 0),
    )
    scheduler = StepLR(
        optimizer,
        step_size=cfg.get("lr_step_size", 7),
        gamma=cfg.get("lr_gamma", 0.1),
    )

    patience = cfg.get("patience", 5)
    best_val_acc = 0.0
    best_state = {k: v.clone() for k, v in model.state_dict().items()}
    best_epoch = 0
    stale = 0
    history = []

    total_start = time.time()
    for epoch in range(1, cfg["epochs"] + 1):
        epoch_start = time.time()
        avg_loss, train_acc = train_one_epoch(
            model, train_loader, optimizer, criterion, device,
        )
        val_acc = validate(model, val_loader, device)
        epoch_time = time.time() - epoch_start

        mark = ""
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_epoch = epoch
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
            stale = 0
            mark = " [best]"
        else:
            stale += 1

        scheduler.step()
        lr = scheduler.get_last_lr()[0]
        print(
            f"[Epoch {epoch}/{cfg['epochs']}] "
            f"Loss: {avg_loss:.4f} | Train Acc: {train_acc:.2f}% | "
            f"Val Acc: {val_acc:.2f}% | LR: {lr:.6f}{mark}"
        )

        history.append({
            "epoch": epoch,
            "train_acc": round(train_acc, 2),
            "val_acc": round(val_acc, 2),
            "epoch_time": round(epoch_time, 3),
            "lr": round(lr, 6),
        })

        if stale >= patience:
            print(f"  Early stopping (no improvement for {patience} epochs)")
            break

    total_time = time.time() - total_start
    print(f"Total training time: {total_time:.2f}s")
    print(f"Best val acc: {best_val_acc:.2f}% (epoch {best_epoch})")
    model.load_state_dict(best_state)
    return model, best_val_acc, history, total_time


def export_onnx(model, dummy_input, output_path):
    model.eval()
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model, dummy_input, str(p),
        input_names=["input"], output_names=["output"],
        dynamic_axes={
            "input": {0: "batch_size"},
            "output": {0: "batch_size"},
        },
    )
    print(f"  Exported to {p}")


def save_log(log_path, model_name, variant, dataset, history, total_train_time,
             best_val_acc, best_epoch, num_params):
    data = {
        "model": model_name,
        "variant": variant,
        "dataset": dataset,
        "history": history,
        "total_train_time": round(total_train_time, 3),
        "best_val_acc": round(best_val_acc, 2),
        "best_epoch": best_epoch,
        "num_params": num_params,
    }
    with open(log_path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"  Log saved to {log_path}")
