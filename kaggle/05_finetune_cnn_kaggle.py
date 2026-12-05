"""Step 4 - Fine-tune EfficientNet-B0 end-to-end on a Kaggle GPU.

HOW TO RUN ON KAGGLE
  1. kaggle.com -> Create -> New Notebook.
  2. Right panel: "Add Input" -> search "cassava-leaf-disease-classification" (competition) -> Add.
  3. Settings: Accelerator = GPU T4 x2 (or P100); Internet = On (to download ImageNet weights).
  4. Paste this whole file into one cell and run (about 40-60 minutes).
  5. Output tab -> download:  cnn_effnet_b0.pt, cnn_test_predictions.csv,
     cnn_history.csv, cnn_test_metrics.json  -> put them in  cassava_ml/models/

The 80/20 train/test split is re-created exactly as in 03_train_models.py
(same order of train.csv, stratified, random_state=42), so the CNN is evaluated
on the same 4,280 test images as the classical models. 10% of the training part
is held out for choosing the best epoch (early stopping); the test set is used once.
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

SEED = 42
IMG = 384
EPOCHS = 12
BATCH = 32
LR = 3e-4
DATA = Path("/kaggle/input/cassava-leaf-disease-classification")
OUT = Path("/kaggle/working")
torch.manual_seed(SEED); np.random.seed(SEED)
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Device:", dev)

df = pd.read_csv(DATA / "train.csv")
y = df["label"].to_numpy()
idx_tr, idx_te = train_test_split(np.arange(len(y)), test_size=0.20, stratify=y, random_state=SEED)
idx_fit, idx_val = train_test_split(idx_tr, test_size=0.10, stratify=y[idx_tr], random_state=SEED)
print(f"fit {len(idx_fit)}  val {len(idx_val)}  test {len(idx_te)}")

MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
train_tf = transforms.Compose([
    transforms.RandomResizedCrop(IMG, scale=(0.5, 1.0)),
    transforms.RandomHorizontalFlip(), transforms.RandomVerticalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(0.2, 0.2, 0.2, 0.02),
    transforms.ToTensor(), transforms.Normalize(MEAN, STD),
])
eval_tf = transforms.Compose([transforms.Resize((IMG, IMG)), transforms.ToTensor(),
                              transforms.Normalize(MEAN, STD)])


class DS(Dataset):
    def __init__(self, idx, tf):
        self.idx, self.tf = idx, tf

    def __len__(self):
        return len(self.idx)

    def __getitem__(self, i):
        j = self.idx[i]
        with Image.open(DATA / "train_images" / df.image_id[j]) as im:
            return self.tf(im.convert("RGB")), int(y[j])


mk = lambda idx, tf, sh: DataLoader(DS(idx, tf), batch_size=BATCH, shuffle=sh, num_workers=4,
                                    pin_memory=True, drop_last=sh)
dl_fit, dl_val, dl_te = mk(idx_fit, train_tf, True), mk(idx_val, eval_tf, False), mk(idx_te, eval_tf, False)

net = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
net.classifier = nn.Sequential(nn.Dropout(0.3), nn.Linear(1280, 5))
net = net.to(dev)

# Class-weighted, label-smoothed cross-entropy (labels in this dataset are known to be noisy)
w = torch.tensor(len(idx_fit) / (5 * np.bincount(y[idx_fit])), dtype=torch.float32, device=dev)
crit = nn.CrossEntropyLoss(weight=w.sqrt(), label_smoothing=0.1)
opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=1e-4)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=EPOCHS * len(dl_fit), pct_start=0.15)
scaler = torch.amp.GradScaler("cuda")


@torch.no_grad()
def predict(dl, tta=False):
    net.eval(); P = []
    for x, _ in dl:
        x = x.to(dev)
        with torch.autocast("cuda"):
            p = net(x).float().softmax(1)
            if tta:
                p = (p + net(x.flip(3)).float().softmax(1) + net(x.flip(2)).float().softmax(1)) / 3
        P.append(p.cpu().numpy())
    return np.concatenate(P)


hist, best = [], -1
for ep in range(1, EPOCHS + 1):
    net.train(); t0 = time.time(); tot = 0.0
    for x, t in dl_fit:
        x, t = x.to(dev), t.to(dev)
        opt.zero_grad(set_to_none=True)
        with torch.autocast("cuda"):
            loss = crit(net(x), t)
        scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sched.step()
        tot += loss.item() * len(t)
    pv = predict(dl_val)
    yv = y[idx_val]
    row = dict(epoch=ep, train_loss=tot / len(dl_fit.dataset),
               val_accuracy=accuracy_score(yv, pv.argmax(1)), val_macro_f1=f1_score(yv, pv.argmax(1), average="macro"),
               minutes=(time.time() - t0) / 60)
    hist.append(row); print(row, flush=True)
    if row["val_macro_f1"] > best:
        best = row["val_macro_f1"]
        torch.save(net.state_dict(), OUT / "cnn_effnet_b0.pt")
pd.DataFrame(hist).to_csv(OUT / "cnn_history.csv", index=False)

net.load_state_dict(torch.load(OUT / "cnn_effnet_b0.pt"))
pt = predict(dl_te, tta=True)
yt = y[idx_te]
metrics = {
    "model": "EfficientNet-B0 fine-tuned", "image_size": IMG, "epochs": EPOCHS,
    "best_val_macro_f1": best,
    "test_accuracy": accuracy_score(yt, pt.argmax(1)),
    "test_balanced_accuracy": balanced_accuracy_score(yt, pt.argmax(1)),
    "test_macro_f1": f1_score(yt, pt.argmax(1), average="macro"),
    "test_roc_auc_macro_ovr": roc_auc_score(yt, pt, multi_class="ovr", average="macro"),
}
print(metrics)
json.dump(metrics, open(OUT / "cnn_test_metrics.json", "w"), indent=2)
pd.DataFrame(pt, columns=[f"p{k}" for k in range(5)]).assign(
    image_id=df.image_id.values[idx_te], label=yt).to_csv(OUT / "cnn_test_predictions.csv", index=False)
print("Saved outputs in /kaggle/working")
