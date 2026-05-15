from pathlib import Path

import torch
from torch.utils.data import DataLoader

from training import set_seed, count_params, train_model, export_onnx, save_log, validate
from mnist.mnist import DatasetManager as MnistDatasetManager


def train_mnist_models(device, onnx_dir, model_specs, cfg, data_root):
    onnx_dir = Path(onnx_dir)

    set_seed(cfg.get("seed"), device)

    data_mgr = MnistDatasetManager()
    data_mgr.init(
        model_specs[0]["fn"].INPUT_DIMS,
        root=data_root,
        val_ratio=cfg["val_ratio"],
        test_ratio=cfg["test_ratio"],
        seed=cfg.get("seed"),
    )
    train_loader = DataLoader(
        data_mgr.train_set, batch_size=cfg["batch_size"],
        shuffle=True, num_workers=cfg.get("num_workers", 0),
    )
    val_loader = DataLoader(
        data_mgr.val_set, batch_size=cfg["batch_size"],
        shuffle=False, num_workers=cfg.get("num_workers", 0),
    )

    for spec in model_specs:
        set_seed(cfg.get("seed"), device)

        print(f"\n--- {spec['stem']} ({spec['variant']}) on MNIST ---")
        model = spec["fn"](**spec["kwargs"]).to(device)
        total_p, train_p = count_params(model)
        print(f"Params: {total_p:,}  Trainable: {train_p:,}")
        model, best_val_acc, history, total_time = train_model(
            model, train_loader, val_loader, cfg, device,
        )
        dummy = torch.randn(1, 1, 32, 32).to(device)
        export_onnx(model, dummy, onnx_dir / f"{spec['stem']}.onnx")
        save_log(onnx_dir / f"{spec['stem']}.log", spec["stem"], spec["variant"], "mnist",
                 history, total_time, best_val_acc,
                 history[-1]["epoch"] if history else 0, total_p)
        val_acc = validate(model, val_loader, device)
        print(f"  Val Acc: {val_acc:.2f}%\n")
