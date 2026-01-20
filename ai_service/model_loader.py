import torch
import torch.nn as nn
from torchvision.models import resnet18, ResNet18_Weights
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "doc_classifier.pth"

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

_model = None
_class_names = None


def load_model():
    global _model, _class_names

    if _model is not None:
        return _model, _class_names

    checkpoint = torch.load(MODEL_PATH, map_location=device)

    class_names = checkpoint["class_names"]

    model = resnet18(weights=ResNet18_Weights.DEFAULT)
    model.fc = nn.Linear(model.fc.in_features, len(class_names))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()

    _model = model
    _class_names = class_names

    return model, class_names
