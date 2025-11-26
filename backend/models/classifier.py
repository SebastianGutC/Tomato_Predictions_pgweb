
import json, numpy as np, cv2
from tensorflow.keras.models import load_model
from backend.config import CLASSIFIER_PATH, LABELS_PATH

# Cargar modelo (se hace una vez al importar módulo)
classifier = load_model(CLASSIFIER_PATH)

with open(LABELS_PATH, "r", encoding="utf-8") as f:
    label_map = json.load(f)   # e.g. {"damaged":0, "old":1, "ripe":2, "unripe":3}

# convertir a idx->label
if all(isinstance(v, int) for v in label_map.values()):
    idx2label = {int(v): k for k, v in label_map.items()}
else:
    idx2label = {int(k): v for k, v in label_map.items()}

def preprocess_for_classifier(np_img, target=(224,224)):
    img = cv2.resize(np_img, target)
    img = img.astype("float32") / 255.0
    return np.expand_dims(img, axis=0)

def predict_class(np_img):
    """np_img: HxWx3 uint8 RGB"""
    x = preprocess_for_classifier(np_img)
    preds = classifier.predict(x)[0]
    top_idx = int(np.argmax(preds))
    return {"label": idx2label[top_idx], "probability": float(preds[top_idx]), "probs": preds.tolist()}


