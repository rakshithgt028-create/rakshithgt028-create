
from pathlib import Path
from io import BytesIO

import torch
import timm
from PIL import Image
from torchvision import transforms
from fastapi import FastAPI, UploadFile, File, HTTPException

app = FastAPI(title="Arecanut Disease Detection API")

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "vit_base_clean_best.pth"

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load the trained checkpoint
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

checkpoint = torch.load(
    MODEL_PATH,
    map_location="cpu",
    weights_only=True
)

class_names = checkpoint.get("class_names")

if not class_names:
    raise ValueError("No class_names found in checkpoint.")

# Recreate the architecture used during training
model = timm.create_model(
    "vit_base_patch16_224",
    pretrained=False,
    num_classes=len(class_names)
)

model.load_state_dict(checkpoint["model_state_dict"])
model.to(device)
model.eval()

# Preprocessing used during training
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


@app.get("/")
def home():
    return {
        "message": "Arecanut Disease Detection API is running",
        "classes": class_names
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if file.content_type not in (
        "image/jpeg", "image/png", "image/webp"
    ):
        raise HTTPException(
            status_code=400,
            detail="Upload a JPEG, PNG, or WebP image."
        )

    try:
        contents = await file.read()
        image = Image.open(BytesIO(contents)).convert("RGB")
        image_tensor = transform(image).unsqueeze(0).to(device)

        with torch.inference_mode():
            outputs = model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)[0]
            confidence, index = probabilities.max(dim=0)

        return {
            "predicted_class": class_names[index.item()],
            "confidence": round(confidence.item() * 100, 2)
        }

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Prediction failed: {exc}"
        )
