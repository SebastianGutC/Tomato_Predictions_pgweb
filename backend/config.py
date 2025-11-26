
import os
from dotenv import load_dotenv
load_dotenv()

# Base directory of backend/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/tomatoes_db"
)

# Absolute paths to model files
CLASSIFIER_PATH = os.path.join(BASE_DIR, "ml_models", "classifier", "best_classifier.h5")
LABELS_PATH = os.path.join(BASE_DIR, "ml_models", "classifier", "labels.json")
SEGMENTER_PATH = os.path.join(BASE_DIR, "ml_models", "segmenter", "best_segmenter.pt")

# Uploads folder
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


