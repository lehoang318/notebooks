import torch.nn as nn


class LeNet5(nn.Module):
    INPUT_DIMS = [1, 32, 32]

    def __init__(self, modern=True, num_classes=2):
        super().__init__()
        self.modern = modern

        if modern:
            act = nn.ReLU
            pool = nn.MaxPool2d
        else:
            act = nn.Tanh
            pool = nn.AvgPool2d

        self.features = nn.Sequential(
            nn.Conv2d(1, 6, kernel_size=5),
            act(),
            pool(kernel_size=2, stride=2),
            nn.Conv2d(6, 16, kernel_size=5),
            act(),
            pool(kernel_size=2, stride=2),
            nn.Conv2d(16, 120, kernel_size=5),
            act(),
        )

        self.classifier = nn.Sequential(
            nn.Linear(120, 84),
            act(),
            nn.Linear(84, num_classes),
        )

    def forward(self, x):
        x = self.features(x)
        x = x.flatten(1)
        x = self.classifier(x)
        return x
