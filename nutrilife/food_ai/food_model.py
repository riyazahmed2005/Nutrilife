from transformers import pipeline
from PIL import Image

# load model once
classifier = pipeline(
    "image-classification",
    model="nateraw/food"
)

def predict_food(image_path):

    image = Image.open(image_path)

    results = classifier(image)

    food = results[0]["label"]
    confidence = results[0]["score"]

    return {
        "food": food,
        "confidence": float(confidence)
    }