import os
import urllib.request
import zipfile
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

HYP_URL = "https://download.pytorch.org/tutorial/hymenoptera_data.zip"
HYP_DIR = "hymenoptera_data"
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
MNIST_MEAN = [0.1307]
MNIST_STD = [0.3081]


def download_if_needed(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    data_dir = root / HYP_DIR
    if data_dir.exists():
        return str(data_dir)

    zip_path = root / "hymenoptera_data.zip"
    if not zip_path.exists():
        print(f"Downloading {HYP_URL} ...")
        urllib.request.urlretrieve(HYP_URL, zip_path)
        print("Download complete.")
    print("Extracting...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(root)
    print(f"Extracted to {data_dir}")
    return str(data_dir)


def get_transforms(model_type):
    if model_type == "lenet5":
        tf = transforms.Compose([
            transforms.Resize((32, 32)),
            transforms.Grayscale(1),
            transforms.ToTensor(),
            transforms.Normalize(MNIST_MEAN, MNIST_STD),
        ])
        return tf, tf
    elif model_type in ("alexnet", "mobilenetv3"):
        train_tf = transforms.Compose([
            transforms.RandomResizedCrop(224),
            transforms.RandomHorizontalFlip(),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ])
        val_tf = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ])
        return train_tf, val_tf
    raise ValueError(f"Unknown model_type: {model_type}")


class DatasetManager:
    def __init__(self):
        self._datasets = {}

    def init(self, data_root="./data", model_type="alexnet",
             val_ratio=None, test_ratio=None, seed=None):
        data_dir = download_if_needed(data_root)
        train_tf, val_tf = get_transforms(model_type)
        self._datasets["train"] = datasets.ImageFolder(
            os.path.join(data_dir, "train"), transform=train_tf,
        )
        val_full = datasets.ImageFolder(
            os.path.join(data_dir, "val"), transform=val_tf,
        )
        if val_ratio is not None and test_ratio is not None:
            total = len(val_full)
            val_prop = val_ratio / (val_ratio + test_ratio)
            val_len = int(total * val_prop)
            test_len = total - val_len
            gen = torch.Generator().manual_seed(seed) if seed is not None else None
            self._datasets["val"], self._datasets["test"] = torch.utils.data.random_split(
                val_full, [val_len, test_len], generator=gen,
            )
        else:
            self._datasets["val"] = val_full

    def train_loader(self, batch_size=16, num_workers=2):
        return DataLoader(
            self._datasets["train"], batch_size=batch_size,
            shuffle=True, num_workers=num_workers,
        )

    def val_loader(self, batch_size=16, num_workers=2):
        return DataLoader(
            self._datasets["val"], batch_size=batch_size,
            shuffle=False, num_workers=num_workers,
        )

    def test_loader(self, batch_size=16, num_workers=2):
        return DataLoader(
            self._datasets.get("test", self._datasets["val"]), batch_size=batch_size,
            shuffle=False, num_workers=num_workers,
        )


