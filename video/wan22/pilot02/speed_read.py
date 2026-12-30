#!/usr/bin/env python3
"""Read time per step from the training bar in the speed test logs (steps 10 to 39, so warm-up is left out). A swap between the two experts happens every 10 steps."""
import re
from pathlib import Path
sec = lambda t: sum(int(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
for f in sorted(Path("/workspace/qira-wan02_test").glob("*.log")):
    x = f.read_text(errors="ignore"); E = {}
    for n, t, r in re.findall(r"speed_\S+: +\d+%\|[^|]*\| (\d+)/40 \[([\d:]+)<[^,]*, +([\d.]+)s/it", x): E.setdefault(int(n), sec(t))
    k = sorted(E)
    if k and k[-1] > 12: a = min(i for i in k if i >= 10); print("STEPS", f.stem, "s/step", round((E[k[-1]] - E[a]) / (k[-1] - a), 2), "| gaps over a swap", [E[i + 1] - E[i - 1] for i in (10, 20, 30) if i + 1 in E and i - 1 in E], "| substituted", "shipped" in x, "| buckets", re.findall(r"(\d+x\d+): (\d+) files", x))
