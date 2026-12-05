"""Shared paths and constants for the cassava ML project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Raw Kaggle data (kept in the Data_Duo folder so the 6 GB images are not copied).
DATA_DIR = Path(r"C:\Users\Cyiza\Desktop\Data_Duo\data\cassava")
IMAGE_DIR = DATA_DIR / "train_images"
LABELS_CSV = DATA_DIR / "train.csv"

OUT = ROOT / "outputs"
FIG_DIR = OUT / "figures"
TAB_DIR = OUT / "tables"
FEAT_DIR = OUT / "features"
MODEL_DIR = ROOT / "models"
for d in (FIG_DIR, TAB_DIR, FEAT_DIR, MODEL_DIR):
    d.mkdir(parents=True, exist_ok=True)

CLASS_SHORT = ["CBB", "CBSD", "CGM", "CMD", "Healthy"]
CLASS_NAMES = [
    "Cassava Bacterial Blight",
    "Cassava Brown Streak Disease",
    "Cassava Green Mottle",
    "Cassava Mosaic Disease",
    "Healthy",
]

SEED = 42
TEST_SIZE = 0.20  # 80/20 stratified train/test split
