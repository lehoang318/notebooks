import argparse
from pathlib import Path

import torch

from mnist.lenet import LeNet5 as MnistLeNet5
from ants_bees.lenet import LeNet5 as ABLeNet5
from ants_bees.transfer import get_transfer_model
from mnist.train import train_mnist_models
from ants_bees.train import train_ab_models
from report import test_all, generate_html_report, check_onnx_available
from training import set_seed

CONFIG_PATH = Path(__file__).parent / "config.json"
ONNX_DIR = Path(__file__).parent / "onnx"
DATA_DIR = Path(__file__).parent / "data"
MNIST_DATA_DIR = DATA_DIR / "mnist"
AB_DATA_DIR = DATA_DIR / "ants_bees"

MNIST_MODELS = [
    {"stem": "lenet-5.mnist", "fn": MnistLeNet5, "kwargs": {"modern": False}, "variant": "Original"},
    {"stem": "lenet-5.mnist.modern", "fn": MnistLeNet5, "kwargs": {"modern": True}, "variant": "Modern"},
]

AB_MODELS = [
    {"stem": "lenet-5.ab", "fn": ABLeNet5, "kwargs": {"modern": False, "num_classes": 2}, "variant": "Original"},
    {"stem": "lenet-5.ab.modern", "fn": ABLeNet5, "kwargs": {"modern": True, "num_classes": 2}, "variant": "Modern"},
    {"stem": "alexnet", "fn": get_transfer_model, "kwargs": {"name": "alexnet", "num_classes": 2}, "variant": "Fine-tuned", "finetune": True},
    {"stem": "mobilenetv3", "fn": get_transfer_model, "kwargs": {"name": "mobilenetv3", "num_classes": 2}, "variant": "Fine-tuned", "finetune": True},
]


def load_config(section):
    import json
    with open(CONFIG_PATH) as f:
        data = json.load(f)
    defaults = data.get("defaults", {})
    return {**defaults, **data[section]}


def train_all(device, onnx_dir):
    Path(onnx_dir).mkdir(parents=True, exist_ok=True)

    cfg = load_config("mnist")
    set_seed(cfg.get("seed"), device)
    train_mnist_models(device, onnx_dir, MNIST_MODELS, cfg, str(MNIST_DATA_DIR))

    cfg = load_config("ants_bees")
    set_seed(cfg.get("seed"), device)
    train_ab_models(device, onnx_dir, AB_MODELS, cfg, str(AB_DATA_DIR))


def main():
    parser = argparse.ArgumentParser(description="Deep Learning Vision Examples")
    parser.add_argument(
        "--train", nargs="?", const=str(ONNX_DIR), default=None,
        help="Train all models and export ONNX to given directory (default: examples/onnx/)",
    )
    parser.add_argument(
        "--test", nargs="?", const=str(ONNX_DIR), default=None,
        help="Test ONNX models in given directory and generate HTML report (default: examples/onnx/)",
    )
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    if args.train is not None:
        train_all(device, args.train)
        return

    if args.test is not None:
        results = test_all(args.test)
        if results:
            generate_html_report(args.test, results)
        return

    if not check_onnx_available(str(ONNX_DIR)):
        print("ONNX files not found. Running training first...")
        train_all(device, str(ONNX_DIR))

    results = test_all(str(ONNX_DIR))
    if results:
        generate_html_report(str(ONNX_DIR), results)


if __name__ == "__main__":
    main()
