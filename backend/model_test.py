
import torch
from PIL import Image
from transformers import ViTImageProcessor, ViTForImageClassification

MODEL_NAME = "hamzenium/ViT-Deepfake-Classifier"

print("Loading AI model...")

processor = ViTImageProcessor.from_pretrained(MODEL_NAME)
model = ViTForImageClassification.from_pretrained(MODEL_NAME)

model.eval()

print("Opening test image...")

image = Image.open("backend/test.png").convert("RGB")

inputs = processor(images=image, return_tensors="pt")

print("Analysing image...")

with torch.no_grad():
    outputs = model(**inputs)

probabilities = torch.softmax(outputs.logits, dim=1)

predicted_class = probabilities.argmax(dim=1).item()

label = model.config.id2label[predicted_class]
confidence = probabilities[0][predicted_class].item() * 100

print("\n----- DEEPFAKE DETECTION RESULT -----")
print("Prediction:", label.upper())
print("Confidence:", round(confidence, 2), "%")
print("------------------------------------")
