import torch
from torchvision import datasets, transforms

class DatasetManager:
    def __init__(self):
        self._train_set = None
        self._val_set = None
        self._sample_dimensions = None

    def init(self, dimensions: list=None, root: str="./data", val_ratio: float=0.10, test_ratio: float=0.10, seed: int=None):
        if dimensions:
            self._sample_dimensions = dimensions
            if dimensions[1] < dimensions[2]:
                min_dim = dimensions[1]
            else:
                min_dim = dimensions[2]
            pipeline = [
                transforms.Resize(min_dim),
                transforms.CenterCrop(self._sample_dimensions[1:])
            ]
        else:
            pipeline = []

        pipeline.append(transforms.ToTensor())

        full_dataset = datasets.MNIST(
            root=root,
            train=True,
            download=True,
            transform=transforms.Compose(pipeline),
        )

        total_len = len(full_dataset)
        val_len = int(total_len * val_ratio)
        test_len = int(total_len * test_ratio)
        train_len = total_len - val_len - test_len

        gen = torch.Generator().manual_seed(seed) if seed is not None else None
        self._train_set, self._val_set, _ = torch.utils.data.random_split(
            full_dataset,
            [train_len, val_len, test_len],
            generator=gen,
        )

    @property
    def train_set(self):
        return self._train_set

    @property
    def val_set(self):
        return self._val_set
