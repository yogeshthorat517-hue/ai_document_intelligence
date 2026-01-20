import torch
from .model_loader import load_model
from .utils import load_image
from .ocr import extract_text


def run_ai_pipeline(image_path):
    """
    Runs:
    1️⃣ CNN document classification
    2️⃣ OCR text extraction
    """

    model, class_names = load_model()
    device = next(model.parameters()).device

    image = load_image(image_path).to(device)

    with torch.no_grad():
        outputs = model(image)
        _, pred = torch.max(outputs, 1)

    document_type = class_names[pred.item()]
    text = extract_text(image_path)

    return {
        "document_type": document_type,
        "text": text
    }
