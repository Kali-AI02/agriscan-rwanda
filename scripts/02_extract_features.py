"""Step 2 - Feature engineering.

Turns every image into two numeric feature sets:
  A) Hand-crafted colour features: 16-bin histograms of H, S and V channels + mean/std
     of R, G, B  (54 features). A "traditional" computer-vision baseline.
  B) Deep features: the 1280-dim global-average-pooled output of an EfficientNet-B0
     pretrained on ImageNet (transfer learning; the network is NOT retrained here).

Saved to outputs/features/features.npz so the slow step runs only once.
Run time on a laptop CPU: roughly 15-30 minutes for 21,397 images.
"""
import time

import numpy as np
import pandas as pd
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

from config import FEAT_DIR, IMAGE_DIR, LABELS_CSV

H, W = 240, 320  # keep the 3:4 aspect ratio of the 600x800 photos

cnn_tf = transforms.Compose([
    transforms.Resize((H, W)),
    transforms.ToTensor(),
    transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225)),
])


def colour_features(img: Image.Image) -> np.ndarray:
    small = img.resize((160, 120))
    rgb = np.asarray(small, dtype=np.float32) / 255.0
    hsv = np.asarray(small.convert("HSV"))
    hists = [np.histogram(hsv[..., c], bins=16, range=(0, 256))[0] / hsv[..., c].size for c in range(3)]
    stats = np.concatenate([rgb.reshape(-1, 3).mean(0), rgb.reshape(-1, 3).std(0)])
    return np.concatenate(hists + [stats]).astype(np.float32)


class Images(Dataset):
    def __init__(self, ids):
        self.ids = ids

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        with Image.open(IMAGE_DIR / self.ids[i]) as im:
            im = im.convert("RGB")
            return cnn_tf(im), torch.from_numpy(colour_features(im))


def main():
    df = pd.read_csv(LABELS_CSV)
    torch.set_num_threads(max(1, torch.get_num_threads()))
    net = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    net.classifier = torch.nn.Identity()
    net.eval()

    loader = DataLoader(Images(df["image_id"].tolist()), batch_size=32, num_workers=4)
    deep, colour = [], []
    t0 = time.time()
    with torch.inference_mode():
        for b, (x, c) in enumerate(loader):
            deep.append(net(x).numpy().astype(np.float32))
            colour.append(c.numpy())
            if b % 50 == 0:
                done = (b + 1) * loader.batch_size
                rate = done / (time.time() - t0)
                print(f"{done:>6}/{len(df)} images  {rate:5.1f} img/s  "
                      f"ETA {(len(df) - done) / rate / 60:5.1f} min", flush=True)

    np.savez_compressed(
        FEAT_DIR / "features.npz",
        deep=np.concatenate(deep), colour=np.concatenate(colour),
        labels=df["label"].to_numpy(), image_ids=df["image_id"].to_numpy(),
    )
    print(f"Saved features in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
