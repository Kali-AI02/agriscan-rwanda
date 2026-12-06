"""Out-of-distribution (OOD) check: is the uploaded photo a cassava leaf at all?

The classifiers only know 5 classes, so they must assign *any* photo (a person, a car)
to one of them. This script fits a deep k-nearest-neighbour OOD detector (Sun et al., 2022)
on the EfficientNet-B0 features of the training images:

  * a memory bank of 5,000 L2-normalised training feature vectors (stratified by class);
  * score = cosine distance from a new photo to its 10th nearest neighbour in the bank;
  * threshold = 99th percentile of the scores of 3,000 other training images,
    so about 1% of genuine cassava photos are flagged.

(A Mahalanobis-distance detector was tried first and rejected: it let 60% of the
non-cassava photos through.)

Outputs: models/ood_detector.joblib, outputs/tables/ood_evaluation.csv
Optional: pass folders of non-cassava images as arguments to measure rejection.
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from config import FEAT_DIR, MODEL_DIR, TAB_DIR, SEED

BANK, CAL, K, PCTL = 5000, 3000, 10, 99.0

d = np.load(FEAT_DIR / "features.npz", allow_pickle=True)
X, y, ids = d["deep"], d["labels"], d["image_ids"]
split = pd.read_csv(TAB_DIR / "train_test_split.csv").set_index("image_id").loc[ids, "split"].values
tr, te = np.where(split == "train")[0], np.where(split == "test")[0]


def l2(a):
    return a / np.linalg.norm(a, axis=1, keepdims=True)


bank_idx, rest = train_test_split(tr, train_size=BANK, stratify=y[tr], random_state=SEED)
cal_idx = np.random.default_rng(SEED).choice(rest, CAL, replace=False)
bank = l2(X[bank_idx]).astype(np.float16)


def score(feats):
    sims = l2(feats) @ bank.T.astype(np.float32)
    return 1 - np.sort(sims, 1)[:, -K]


s_cal, s_te = score(X[cal_idx]), score(X[te])
thr = float(np.percentile(s_cal, PCTL))
joblib.dump({"bank": bank, "k": K, "threshold": thr, "percentile": PCTL}, MODEL_DIR / "ood_detector.joblib",
            compress=3)

rows = [{"Image set": "Cassava train (calibration)", "Images": CAL, "Accepted as cassava": (s_cal <= thr).mean()},
        {"Image set": "Cassava test (held out)", "Images": len(te), "Accepted as cassava": (s_te <= thr).mean()}]

if len(sys.argv) > 1:
    import torch
    from PIL import Image
    from torchvision import models, transforms

    net = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    net.classifier = torch.nn.Identity()
    net.eval()
    tf = transforms.Compose([transforms.Resize((240, 320)), transforms.ToTensor(),
                             transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
    files = [f for a in sys.argv[1:] for f in sorted(Path(a).rglob("*"))
             if f.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    with torch.no_grad():
        F = np.concatenate([net(tf(Image.open(f).convert("RGB")).unsqueeze(0)).numpy() for f in files])
    s_ood = score(F)
    print(f"non-cassava scores: min {s_ood.min():.3f}, median {np.median(s_ood):.3f}")
    rows.append({"Image set": "Non-cassava photos", "Images": len(files), "Accepted as cassava": (s_ood <= thr).mean()})

res = pd.DataFrame(rows)
res["Accepted as cassava"] = (100 * res["Accepted as cassava"]).round(1)
res.to_csv(TAB_DIR / "ood_evaluation.csv", index=False)
print(f"threshold = {thr:.3f}; cassava test scores: median {np.median(s_te):.3f}, max {s_te.max():.3f}")
print(res.to_string(index=False))
