"""Save every trained model's test-set predictions to one CSV (used by the dashboard)."""
import joblib
import numpy as np
import pandas as pd

from config import FEAT_DIR, MODEL_DIR, TAB_DIR

d = np.load(FEAT_DIR / "features.npz", allow_pickle=True)
split = pd.read_csv(TAB_DIR / "train_test_split.csv")
te = (split["split"] == "test").to_numpy()
out = pd.DataFrame({"image_id": d["image_ids"][te], "label": d["labels"][te]})
for f in sorted(MODEL_DIR.glob("*.joblib")):
    if f.stem == "best_classical_model":
        continue
    name = f.stem.replace("__", " + ").replace("_", " ")
    X = d["colour"][te] if f.stem.startswith("Colour") else d["deep"][te]
    out[name] = joblib.load(f).predict(X)
    print("done", name)
out.to_csv(TAB_DIR / "test_predictions.csv", index=False)
