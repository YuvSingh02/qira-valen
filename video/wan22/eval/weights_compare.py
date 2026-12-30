#!/usr/bin/env python3
"""How far are Comfy's 8-bit WAN weights from the bf16 repo named in train.yaml, before and after the 4-bit step used in training? One bf16 shard of the low-noise expert, relative error per layer. Run from the toolkit folder with its Python."""
import json, os, sys
sys.path.insert(0, os.getcwd())
import torch
from huggingface_hub import hf_hub_download as get
from safetensors import safe_open
from toolkit.util.quantize import get_qtype, quantize
from optimum.quanto import freeze
R = "ai-toolkit/Wan2.2-T2V-A14B-Diffusers-bf16"; ix = json.load(open(get(R, "transformer_2/diffusion_pytorch_model.safetensors.index.json")))["weight_map"]; sh = ix["blocks.20.attn1.to_q.weight"]; bf = safe_open(get(R, f"transformer_2/{sh}"), "pt", "cuda"); q8 = safe_open("models/diffusion_models/wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors", "pt", "cuda"); K = set(q8.keys())
M = {"attn1.to_q": "self_attn.q", "attn1.to_v": "self_attn.v", "attn1.to_out.0": "self_attn.o", "attn2.to_k": "cross_attn.k", "ffn.net.0.proj": "ffn.0", "ffn.net.2": "ffn.2"}
def four(w):
    l = torch.nn.Linear(w.shape[1], w.shape[0], bias=False, device="cuda", dtype=torch.bfloat16); l.weight = torch.nn.Parameter(w.to(torch.bfloat16), requires_grad=False); m = torch.nn.Sequential(l); quantize(m, weights=get_qtype("uint4")); freeze(m); return m[0].weight.dequantize().float()
e = lambda a, b: float((a - b).norm() / b.norm()); out = []
for k in sorted(bf.keys()):
    for a, b in M.items():
        if k.endswith(f"{a}.weight") and k.startswith("blocks."):
            c = k.replace(a, b); w = bf.get_tensor(k).float(); x = q8.get_tensor(c); s = c.replace(".weight", ".scale_weight"); s = s if s in K else c.replace(".weight", ".weight_scale"); x = x.float() * (q8.get_tensor(s).float() if s in K else 1); out.append((k, e(x, w), e(four(w), w), e(four(x), w), e(four(x), four(w))))
m = lambda i: round(100 * sum(r[i] for r in out) / len(out), 2); print("WEIGHTS", sh, len(out), "layers | mean relative error to bf16, percent: 8-bit", m(1), "| bf16 then 4-bit", m(2), "| 8-bit then 4-bit", m(3), "| difference between the two 4-bit results", m(4))
