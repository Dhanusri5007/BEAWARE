
from flask import Flask, send_from_directory, request, jsonify
from transformers import ViTImageProcessor, ViTForImageClassification
from PIL import Image
import torch
import os
import cv2
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "frontend", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

MODEL_NAME = "hamzenium/ViT-Deepfake-Classifier"

processor = None
model = None

def load_model():
    global processor, model

    if model is None:
        print("Loading AI model...")

        processor = ViTImageProcessor.from_pretrained(MODEL_NAME)
        model = ViTForImageClassification.from_pretrained(MODEL_NAME)
        model.eval()

        print("AI model ready!")

    return processor, model

@app.route("/")
def home():
    return send_from_directory(
        os.path.join(BASE_DIR, "frontend"),
        "index.html"
    )


@app.route("/frontend/<path:filename>")
def frontend_files(filename):
    return send_from_directory(
        os.path.join(BASE_DIR, "frontend"),
        filename
    )


@app.route("/analyse", methods=["POST"])
def analyse():

    if "media" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["media"]

    if file.filename == "":
        return jsonify({"error": "Please select an image"}), 400

    try:
        image = Image.open(file.stream).convert("RGB")
        processor, model = load_model()

        inputs = processor(images=image, return_tensors="pt")

        with torch.no_grad():
            outputs = model(**inputs)

        probabilities = torch.softmax(outputs.logits, dim=1)

        predicted_class = probabilities.argmax(dim=1).item()

        label = model.config.id2label[predicted_class]

        confidence = probabilities[0][predicted_class].item() * 100

        return jsonify({
            "prediction": label.upper(),
            "confidence": round(confidence, 2)
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 400

@app.route("/analyse-video", methods=["POST"])
def analyse_video():

    if "media" not in request.files:
        return jsonify({"error": "No video uploaded"}), 400

    file = request.files["media"]

    if file.filename == "":
        return jsonify({"error": "Please select a video"}), 400

    video_path = None
    cap = None

    try:
        suffix = os.path.splitext(file.filename)[1] or ".mp4"

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            file.save(temp)
            video_path = temp.name

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            return jsonify({"error": "Cannot open video"}), 400

        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = max(1, int(fps)) if fps > 0 else 1

        real_scores = []
        fake_scores = []
        frame_number = 0
        saved_frames = 0

        processor, model = load_model()

        while saved_frames < 10:
            success, frame = cap.read()

            if not success:
                break

            if frame_number % frame_interval == 0:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(rgb_frame)

                inputs = processor(images=image, return_tensors="pt")

                with torch.no_grad():
                    outputs = model(**inputs)

                probabilities = torch.softmax(outputs.logits, dim=1)[0]

                for index, label in model.config.id2label.items():
                    if "real" in label.lower():
                        real_scores.append(probabilities[int(index)].item())
                    elif "fake" in label.lower():
                        fake_scores.append(probabilities[int(index)].item())

                saved_frames += 1

            frame_number += 1

        if not real_scores or not fake_scores:
            return jsonify({"error": "Could not analyse video frames"}), 400

        avg_real = sum(real_scores) / len(real_scores) * 100
        avg_fake = sum(fake_scores) / len(fake_scores) * 100

        prediction = "FAKE" if avg_fake > avg_real else "REAL"

        return jsonify({
            "prediction": prediction,
            "real_confidence": round(avg_real, 2),
            "fake_confidence": round(avg_fake, 2),
            "frames_analysed": saved_frames
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 400

    finally:
        if cap is not None:
            cap.release()

        if video_path and os.path.exists(video_path):
            os.remove(video_path)


if __name__ == "__main__":
    app.run(debug=True)
