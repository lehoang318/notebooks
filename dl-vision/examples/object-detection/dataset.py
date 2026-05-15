from pathlib import Path
from typing import Callable, Optional

import torch
import torchvision
from PIL import Image
from torch.utils.data import Dataset


class DMSDataset(Dataset):
    def __init__(
        self,
        img_dir: Path,
        label_dir: Path,
        transforms: Optional[Callable] = None,
    ):
        self.img_dir = Path(img_dir)
        self.label_dir = Path(label_dir)
        self.transforms = transforms
        self.image_paths = sorted(self.img_dir.glob("*.jpg"))

    def __len__(self) -> int:
        return len(self.image_paths)

    def __getitem__(self, idx: int):
        img_path = self.image_paths[idx]
        image = Image.open(img_path).convert("RGB")

        label_path = self.label_dir / (img_path.stem + ".txt")
        boxes, labels = self._parse_yolo(label_path, image.size)

        target = {
            "boxes": boxes,
            "labels": labels,
            "image_id": torch.tensor([idx]),
            "area": (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1]),
            "iscrowd": torch.zeros((boxes.shape[0],), dtype=torch.int64),
        }

        if self.transforms is not None:
            image = self.transforms(image)

        return image, target

    def _parse_yolo(self, label_path: Path, image_size: tuple[int, int]):
        img_w, img_h = image_size
        boxes = []
        labels = []

        if not label_path.exists():
            return self._empty_target()

        with open(label_path, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) < 5:
                    continue

                class_id = int(parts[0]) + 1  # shift for background
                cx = float(parts[1])
                cy = float(parts[2])
                w = float(parts[3])
                h = float(parts[4])

                x1 = (cx - w / 2) * img_w
                y1 = (cy - h / 2) * img_h
                x2 = (cx + w / 2) * img_w
                y2 = (cy + h / 2) * img_h

                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(img_w, x2)
                y2 = min(img_h, y2)

                if (x2 - x1) > 0 and (y2 - y1) > 0:
                    boxes.append([x1, y1, x2, y2])
                    labels.append(class_id)

        if not boxes:
            return self._empty_target()

        boxes = torch.as_tensor(boxes, dtype=torch.float32)
        labels = torch.as_tensor(labels, dtype=torch.int64)
        return boxes, labels

    @staticmethod
    def _empty_target():
        return torch.empty((0, 4), dtype=torch.float32), torch.empty((0,), dtype=torch.int64)


def get_transform(train: bool = True):
    transforms_list = []
    if train:
        transforms_list.append(torchvision.transforms.RandomHorizontalFlip(p=0.5))
    transforms_list.append(torchvision.transforms.ToTensor())
    return torchvision.transforms.Compose(transforms_list)


def collate_fn(batch):
    return tuple(zip(*batch))

