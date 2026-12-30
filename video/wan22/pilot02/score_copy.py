#!/usr/bin/env python3
"""Overfitting test, copying part (toolkit Python). DINOv2 similarity of every test picture to its closest training photo, 1 = the same picture. Judge the change against base and between checkpoints, not the bare number. The training set's own level (each photo to its closest neighbour) is printed for scale."""
import json, torch
from pathlib import Path
from PIL import Image
from transformers import AutoImageProcessor, AutoModel
W = Path("/workspace/wan02_eval"); M = "facebook/dinov2-base"; pr = AutoImageProcessor.from_pretrained(M); m = AutoModel.from_pretrained(M).cuda().eval()
@torch.no_grad()
def emb(p): return torch.nn.functional.normalize(m(**pr(Image.open(p).convert("RGB"), return_tensors="pt").to("cuda")).last_hidden_state[:, 0], dim=-1)[0]
tr = sorted(Path("/workspace/qira-run/dataset/training_final36").glob("*.png")); T = torch.stack([emb(p) for p in tr]); own = (T @ T.T).fill_diagonal_(0).max(1).values; out = {}
for d in sorted((W / "out").glob("*__*")):
    s = T @ emb(next(d.glob("*.png"))); k = int(s.argmax()); out[d.name] = [round(float(s[k]), 3), tr[k].stem]
json.dump(dict(train_level=[round(float(own.median()), 3), round(float(own.max()), 3)], pictures=out), open(W / "copy.json", "w"), indent=1); print("COPY_OK training photos to each other, median and highest:", round(float(own.median()), 3), round(float(own.max()), 3))
