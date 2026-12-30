"""merge_keys.py OUT.json KEYS_A.json KEYS_B.json ... : later files win for the same picture."""
import json,sys
O={};K=None
for f in sys.argv[2:]:
    d=json.load(open(f));K={**(K or {}),**{a:b for a,b in d.items() if a!='frames'}}
    for q in d['frames']: O[q['frame']]=q
K['frames']=[O[k] for k in sorted(O)];json.dump(K,open(sys.argv[1],'w'));print('keys',sorted(O))
