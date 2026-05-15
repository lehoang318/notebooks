from pathlib import Path

import torch

from training import set_seed, count_params, train_model, export_onnx, save_log, validate
from ants_bees.dataset import DatasetManager as ABDataManager
from ants_bees.lenet import LeNet5 as ABLeNet5
from ants_bees.transfer import get_transfer_model


def _make_dummy(stem):
    if stem in ("alexnet", "mobilenetv3"):
        return torch.randn(1, 3, 224, 224)
    return torch.randn(1, 1, 32, 32)


def train_ab_models(device, onnx_dir, model_specs, cfg, data_root):
    onnx_dir = Path(onnx_dir)

    for spec in model_specs:
        set_seed(cfg.get("seed"), device)

        print(f"\n--- {spec['stem']} ---")

        if spec.get("finetune"):
            cfg = {**cfg, "learning_rate": cfg["learning_rate_finetune"]}

        data_mgr = ABDataManager()
        data_mgr.init(data_root=data_root, model_type=spec["stem"] if spec["stem"] in ("alexnet", "mobilenetv3") else "lenet5",
                      val_ratio=cfg.get("val_ratio"), test_ratio=cfg.get("test_ratio"), seed=cfg.get("seed"))
        train_loader = data_mgr.train_loader(cfg["batch_size"], cfg.get("num_workers", 2))
        val_loader = data_mgr.val_loader(cfg["batch_size"], cfg.get("num_workers", 2))

        model = spec["fn"](**spec["kwargs"]).to(device)

        total_p, train_p = count_params(model)
        print(f"Params: {total_p:,}  Trainable: {train_p:,}")
        model, best_val_acc, history, total_time = train_model(
            model, train_loader, val_loader, cfg, device,
        )
        dummy = _make_dummy(spec["stem"]).to(device)
        export_onnx(model, dummy, onnx_dir / f"{spec['stem']}.onnx")
        save_log(onnx_dir / f"{spec['stem']}.log", spec["stem"], spec["variant"], "ants_bees",
                 history, total_time, best_val_acc,
                 history[-1]["epoch"] if history else 0, total_p)
        val_acc = validate(model, val_loader, device)
        print(f"  Val Acc: {val_acc:.2f}%\n")
