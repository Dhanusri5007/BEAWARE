
import torch
from PIL import Image
from transformers import ViTImageProcessor, ViTForImageClassification
import os

MODEL_NAME = "hamzenium/ViT-Deepfake-Classifier"

print("Loading AI model...")

processor = ViTImageProcessor.from_pretrained(MODEL_NAME)
model = ViTForImageClassification.from_pretrained(MODEL_NAME)
model.eval()

print("AI model loaded!")

folder = "backend/extracted_frames"

real_scores = []
fake_scores = []

for filename in os.listdir(folder):

    if filename.endswith(".jpg"):
        image_path = os.path.join(folder, filename)

        image = Image.open(image_path).convert("RGB")
        inputs = processor(images=image, return_tensors="pt")

        with torch.no_grad():
            outputs = model(**inputs)

        probabilities = torch.softmax(outputs.logits, dim=1)[0]

        for index, label in model.config.id2label.items():
            if "real" in label.lower():
                real_scores.append(probabilities[int(index)].item())
            elif "fake" in label.lower():
                fake_scores.append(probabilities[int(index)].item())

if real_scores and fake_scores:
    avg_real = sum(real_scores) / len(real_scores) * 100
    avg_fake = sum(fake_scores) / len(fake_scores) * 100

    print("\nVIDEO DETECTION RESULT")
    print("Real:", round(avg_real, 2), "%")
    print("Fake:", round(avg_fake, 2), "%")

    if avg_fake > avg_real:
        print("Prediction: FAKE")
    else:
        print("Prediction: REAL")
else:
    print("Could not identify REAL and FAKE labels.")
