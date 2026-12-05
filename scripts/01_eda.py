"""Step 1 - Exploratory data analysis of the Cassava Leaf Disease dataset.

Outputs (outputs/figures, outputs/tables):
  - dataset summary table, class distribution table + bar chart
  - sample image grid per class
  - image size check, duplicate check, corrupt-file check
  - colour statistics per class (mean RGB, brightness, greenness) + boxplots
"""
import hashlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from PIL import Image
from tqdm import tqdm

from config import CLASS_NAMES, CLASS_SHORT, FIG_DIR, IMAGE_DIR, LABELS_CSV, SEED, TAB_DIR

sns.set_theme(style="whitegrid")
rng = np.random.default_rng(SEED)

df = pd.read_csv(LABELS_CSV)
df["class"] = df["label"].map(dict(enumerate(CLASS_SHORT)))

# ---------------- Missing values / duplicates in labels ----------------
print("Rows:", len(df))
print("Missing values per column:\n", df.isna().sum())
print("Duplicate image ids:", df["image_id"].duplicated().sum())

# ---------------- Class distribution ----------------
dist = (df["class"].value_counts().reindex(CLASS_SHORT).rename("Images").to_frame())
dist["Disease"] = CLASS_NAMES
dist["Share (%)"] = (100 * dist["Images"] / dist["Images"].sum()).round(1)
dist = dist[["Disease", "Images", "Share (%)"]]
dist.to_csv(TAB_DIR / "class_distribution.csv")
print(dist)

fig, ax = plt.subplots(figsize=(8, 4.5))
colors = sns.color_palette("Set2", 5)
bars = ax.bar(CLASS_SHORT, dist["Images"], color=colors)
for b, s in zip(bars, dist["Share (%)"]):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 150, f"{s}%", ha="center")
ax.set_ylabel("Number of images")
ax.set_title("Class distribution of cassava leaf images (n = %d)" % len(df))
fig.tight_layout()
fig.savefig(FIG_DIR / "01_class_distribution.png", dpi=200)
plt.close(fig)

# ---------------- Sample images per class ----------------
n_per = 4
fig, axes = plt.subplots(5, n_per, figsize=(n_per * 2.6, 5 * 2.2))
for r, cls in enumerate(CLASS_SHORT):
    ids = df[df["class"] == cls]["image_id"].sample(n_per, random_state=SEED).tolist()
    for c, iid in enumerate(ids):
        ax = axes[r, c]
        with Image.open(IMAGE_DIR / iid) as im:
            ax.imshow(im.convert("RGB").resize((300, 225)))
        ax.set_xticks([]); ax.set_yticks([])
        if c == 0:
            ax.set_ylabel(cls, fontsize=12, fontweight="bold")
fig.suptitle("Example images from each class", fontsize=14)
fig.tight_layout()
fig.savefig(FIG_DIR / "02_sample_images.png", dpi=150)
plt.close(fig)

# ---------------- Per-image statistics (size, colour, duplicates) ----------------
rows = []
for iid, lab in tqdm(zip(df["image_id"], df["class"]), total=len(df), desc="Image stats"):
    path = IMAGE_DIR / iid
    try:
        raw = path.read_bytes()
        md5 = hashlib.md5(raw).hexdigest()
        with Image.open(path) as im:
            w, h = im.size
            small = np.asarray(im.convert("RGB").resize((64, 48)), dtype=np.float32) / 255.0
        r, g, b = small[..., 0].mean(), small[..., 1].mean(), small[..., 2].mean()
        hsv = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).convert("HSV"), dtype=np.float32) / 255
        rows.append(dict(image_id=iid, cls=lab, width=w, height=h, md5=md5,
                         mean_R=r, mean_G=g, mean_B=b,
                         brightness=hsv[..., 2].mean(), saturation=hsv[..., 1].mean(),
                         greenness=g - (r + b) / 2, size_kb=len(raw) / 1024, corrupt=False))
    except Exception:  # unreadable file
        rows.append(dict(image_id=iid, cls=lab, corrupt=True))
stats = pd.DataFrame(rows)
stats.to_csv(TAB_DIR / "image_stats.csv", index=False)

n_corrupt = int(stats["corrupt"].sum())
n_dup = int(stats["md5"].duplicated(keep=False).sum())
sizes = stats.groupby(["width", "height"]).size().rename("Images").reset_index()
print("Corrupt images:", n_corrupt)
print("Exact duplicate files (by MD5):", n_dup)
print("Image sizes:\n", sizes)
sizes.to_csv(TAB_DIR / "image_sizes.csv", index=False)

dups = stats[stats["md5"].duplicated(keep=False)].sort_values("md5")
dups[["image_id", "cls", "md5"]].to_csv(TAB_DIR / "duplicate_images.csv", index=False)

# Dataset summary table
summary = pd.DataFrame({
    "Characteristic": [
        "Source", "Collection", "Number of images", "Number of classes", "Image format",
        "Image resolution", "Missing labels", "Corrupt files", "Exact duplicate files",
        "Largest class", "Smallest class", "Imbalance ratio (largest/smallest)",
    ],
    "Value": [
        "Kaggle - Cassava Leaf Disease Classification (Makerere AI Lab)",
        "Farmer smartphone photos, Uganda; labelled by NaCRRI experts",
        f"{len(df):,}", "5 (4 diseases + healthy)", "JPEG, RGB",
        ", ".join(f"{w}x{h} ({n})" for w, h, n in sizes.values),
        int(df["label"].isna().sum()), n_corrupt, n_dup,
        f"CMD ({dist['Images'].max():,})", f"CBB ({dist['Images'].min():,})",
        f"{dist['Images'].max() / dist['Images'].min():.1f} : 1",
    ],
})
summary.to_csv(TAB_DIR / "dataset_summary.csv", index=False)
print(summary.to_string(index=False))

# Colour statistics per class
colour_cols = ["mean_R", "mean_G", "mean_B", "brightness", "saturation", "greenness"]
colour = stats.groupby("cls")[colour_cols].mean().reindex(CLASS_SHORT).round(3)
colour.to_csv(TAB_DIR / "colour_stats_by_class.csv")
print(colour)

fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
for ax, col, title in zip(axes, ["greenness", "brightness", "saturation"],
                          ["Greenness (G - mean(R,B))", "Brightness (HSV value)", "Saturation"]):
    sns.boxplot(data=stats, x="cls", y=col, order=CLASS_SHORT, palette="Set2",
                hue="cls", legend=False, ax=ax, fliersize=1)
    ax.set_title(title); ax.set_xlabel(""); ax.set_ylabel("")
fig.suptitle("Colour characteristics by class")
fig.tight_layout()
fig.savefig(FIG_DIR / "03_colour_boxplots.png", dpi=200)
plt.close(fig)

# Correlation of the simple hand-crafted colour features
fig, ax = plt.subplots(figsize=(6.5, 5.5))
sns.heatmap(stats[colour_cols].corr(), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
ax.set_title("Correlation between colour features")
fig.tight_layout()
fig.savefig(FIG_DIR / "04_colour_correlation.png", dpi=200)
plt.close(fig)

print("EDA done. Figures in", FIG_DIR)
