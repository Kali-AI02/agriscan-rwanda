"""Collect the numbers the slides need into deck_data.json (run before build_deck.js)."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TAB, MOD = ROOT / "outputs" / "tables", ROOT / "models"

test = pd.read_csv(TAB / "test_results.csv").sort_values("Test macro-F1", ascending=False)
per = pd.read_csv(TAB / "per_class_metrics.csv")
dist = pd.read_csv(TAB / "class_distribution.csv")
cvf = pd.read_csv(TAB / "cv_folds.csv").groupby("Model")["Macro-F1"].agg(["mean", "std"])
best = test.iloc[0]["Model"]
cnn_file = MOD / "cnn_test_metrics.json"

data = {
    "models": test[["Model", "Features", "Best hyper-parameters", "CV macro-F1", "Test accuracy",
                    "Test balanced accuracy", "Test macro-F1", "Test ROC-AUC (macro OvR)"]].to_dict("records"),
    "best": best,
    "best_cv_sd": float(cvf.loc[best, "std"]),
    "best_perclass": per[per["Model"] == best].to_dict("records"),
    "classes": dist.rename(columns={"class": "code"}).to_dict("records"),
    "cnn": json.load(open(cnn_file)) if cnn_file.exists() else None,
    "app_url": (ROOT / "presentation" / "app_url.txt").read_text().strip()
    if (ROOT / "presentation" / "app_url.txt").exists() else None,
}
json.dump(data, open(Path(__file__).parent / "deck_data.json", "w"), indent=1)
print("best:", best, "| cnn:", bool(data["cnn"]), "| url:", data["app_url"])
