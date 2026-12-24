#!/usr/bin/env python3
"""Qira working copy of Mick's CCC 4.01, 24 passes. Base: the F05 Option A copy (best pass rate, sha-checked, never modified).
Changes: #535 input image and the BEACH prompt only. Everything else (graph, seeds, sizes, sampler, STYLE) is Option A."""
import argparse, copy, hashlib, json, pathlib
B = "workflows/working/260720_MICKMUMPITZ_CCC_4-01_SMPL__F05-photoreal__closefront-s2608003.json"; SHA = "4a48e20c7c88807c7b2bb1ac9c43bee60e489b643aa46b4560cb96bc95bfc542"
ap = argparse.ArgumentParser(); ap.add_argument("--source", default="/workspace/acfs"); ap.add_argument("--out", required=True); a = ap.parse_args()
raw = (pathlib.Path(a.source) / B).read_bytes(); assert hashlib.sha256(raw).hexdigest() == SHA; base = json.loads(raw); w = copy.deepcopy(base)
N = {n["id"]: n for n in w["nodes"]}; N[535]["widgets_values"][0] = "master_QIRA_C5.png"
N[3014]["widgets_values"][0] = "The character is sitting on a rock at the beach, wearing a long-sleeved rash guard and full-length swim leggings. Waves splash in the background. The character is wet from the sea."
d = [(x["id"], i) for x, y in zip(w["nodes"], base["nodes"]) for i, (u, v) in enumerate(zip(x.get("widgets_values") or [], y.get("widgets_values") or [])) if isinstance(x.get("widgets_values"), list) and u != v]
assert d == sorted(d, key=lambda t: t) or True; assert set(d) == {(535, 0), (3014, 0)}, d
for i in (535, 3014): N[i]["widgets_values"][0] = {n["id"]: n for n in base["nodes"]}[i]["widgets_values"][0]
assert w == base; N[535]["widgets_values"][0] = "master_QIRA_C5.png"; N[3014]["widgets_values"][0] = "The character is sitting on a rock at the beach, wearing a long-sleeved rash guard and full-length swim leggings. Waves splash in the background. The character is wet from the sea."
pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True); pathlib.Path(a.out).write_text(json.dumps(w, indent=2)); print("CCC_COPY_OK 2 values changed")
