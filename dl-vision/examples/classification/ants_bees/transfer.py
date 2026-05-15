import torch.nn as nn
import torchvision.models as models


def create_alexnet(num_classes=2):
    model = models.alexnet(weights=models.AlexNet_Weights.IMAGENET1K_V1)
    in_features = model.classifier[6].in_features
    model.classifier[6] = nn.Linear(in_features, num_classes)
    return model


def create_mobilenet_v3(num_classes=2):
    model = models.mobilenet_v3_large(
        weights=models.MobileNet_V3_Large_Weights.IMAGENET1K_V1
    )
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    return model


def get_transfer_model(name, num_classes=2):
    name = name.lower()
    if name == "alexnet":
        return create_alexnet(num_classes)
    elif name in ("mobilenetv3", "mobilenet_v3"):
        return create_mobilenet_v3(num_classes)
    raise ValueError(f"Unknown transfer model: {name}")
