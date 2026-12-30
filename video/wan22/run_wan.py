#!/usr/bin/env python3
"""run_wan.py CONFIG : AI Toolkit's own run.py with two changes made in memory only. The toolkit files, shared with the Krea pipeline, are not edited. Start it from the toolkit folder.
1. Captions are encoded without gradient tracking. The toolkit (5686b55) tracks gradients for WAN's text encoder while caching captions, although it is not trained. That filled 48 GB (attempt 0) and then stopped with "Couldn't swap QLinear.weight" (attempt 1). Reproduced and fixed on the text encoder alone on 2026-12-30.
2. One caption per pass instead of 16, for the same memory reason."""
import os, runpy, sys
sys.path.insert(0, os.getcwd())
import torch
import toolkit.dataloader_mixins as m
from toolkit.models.wan21.wan21 import Wan21
assert m.TEXT_EMBED_CACHE_BATCH == 16, "toolkit changed, check again"
m.TEXT_EMBED_CACHE_BATCH = 1; Wan21.get_prompt_embeds = torch.no_grad()(Wan21.get_prompt_embeds)
print("WAN wrapper: captions without gradients, one per pass", flush=True)
sys.argv = ["run.py"] + sys.argv[1:]; runpy.run_path("run.py", run_name="__main__")
