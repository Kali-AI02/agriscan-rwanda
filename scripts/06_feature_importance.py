"""Feature importance of the interpretable colour features (Random Forest, impurity-based)."""
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import FIG_DIR, MODEL_DIR, TAB_DIR

names = ([f"Hue {i * 22.5:.0f}-{(i + 1) * 22.5:.0f} deg" for i in range(16)]
         + [f"Saturation bin {i + 1}/16" for i in range(16)]
         + [f"Brightness bin {i + 1}/16" for i in range(16)]
         + ["Mean R", "Mean G", "Mean B", "Std R", "Std G", "Std B"])

rf = joblib.load(MODEL_DIR / "Colour__Random_Forest.joblib").named_steps["clf"]
imp = pd.DataFrame({"Feature": names, "Importance": rf.feature_importances_}).sort_values("Importance", ascending=False)
imp.round(4).to_csv(TAB_DIR / "colour_feature_importance.csv", index=False)
print(imp.head(10).to_string(index=False))

top = imp.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(7.5, 5))
ax.barh(top["Feature"], top["Importance"], color="#66c2a5")
ax.set_xlabel("Mean decrease in impurity")
ax.set_title("Top 15 colour features (Random Forest importance)")
fig.tight_layout()
fig.savefig(FIG_DIR / "07_colour_feature_importance.png", dpi=200)
