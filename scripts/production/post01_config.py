#!/usr/bin/env python3
"""Post 01 Malibu. Short prompts written per slide from the owner's brief. New attempts are added at the end of A, never edited."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[2]; ID = "Q1r4V4l3n, a 25-year-old woman with long dark brown naturally wavy hair and parted curtain bangs"
OUT = "wearing an open oversized pale powder-blue linen shirt over a white ribbed triangle bikini, small gold hoop earrings"
A = [
("S01_a1", 610101, 1, f"{ID}, {OUT}. Waist-up fashion portrait from slightly below eye level, slightly off-centre, one hand loosely holding the edge of her shirt. Direct gaze, chin gently lowered, lips closed, serious and calm, no smile. Loose strands cross her cheek. Pale ocean and golden sandstone cliffs behind her, warm low morning sun on one side of her face, visible skin pores."),
]
if __name__ == "__main__":
    x = [dict(id=i, slide=int(i[1:3]), attempt=int(i[-1]), seed=s, character=bool(ch), prompt=p) for i, s, ch, p in A]; assert len({q["seed"] for q in x}) == len(x) <= 24 and len({q["id"] for q in x}) == len(x) and max(q["attempt"] for q in x) <= 3
    json.dump(dict(post="Post 01 Malibu beach morning", work="/workspace/production/post01_malibu", tag="post01", identity=ID, lora="qira/Q1r4V4l3n_krea2_v2_000001500.safetensors", strength=.8, style_lora=None, model="krea2_turbo_fp8_scaled.safetensors", steps=8, cfg=1, sampler="er_sde", scheduler="simple", grain=.02, size=[1024, 1280], negative_prompt="not supported (cfg 1, zeroed)", budget=24, attempts=x), open(R / "configs/post01_malibu.json", "w"), indent=1)
    print("CONFIG_OK", [(q["id"], len(q["prompt"].split())) for q in x])
