#!/usr/bin/env python3
"""run_wan.py CONFIG : AI Toolkit's own run.py with one constant changed in memory. The toolkit (5686b55) encodes 16 captions per pass; UMT5 pads each to 512 tokens and that ran out of 48 GB (attempt 0, 2026-12-29). One caption per pass gives the same embeddings. The toolkit files, shared with the Krea pipeline, are not edited. Start it from the toolkit folder."""
import os, runpy, sys
sys.path.insert(0, os.getcwd())
import toolkit.dataloader_mixins as m
assert m.TEXT_EMBED_CACHE_BATCH == 16, "toolkit changed, check again"
m.TEXT_EMBED_CACHE_BATCH = 1
print("Caption batch set to 1 (toolkit default 16)", flush=True)
sys.argv = ["run.py"] + sys.argv[1:]; runpy.run_path("run.py", run_name="__main__")
