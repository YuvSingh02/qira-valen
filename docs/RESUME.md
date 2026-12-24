# Resume: Qira Valen

**Stage:** Step 3. Batch 1 done (7 PASS). Close-up tests D1-D6 done: the prompt wording causes the rough skin (`docs/audit/closeup_diagnostic_results.md`). The D3+D4 combination is the best close-up (conditional PASS, private HF `dataset/closeup_combo/`). **Gate:** owner accepts it before the six dependants are rerun. No dependants rerun, no captioning, no training.

1. `git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen`
2. `bash scripts/setup/setup_qira_krea.sh` (ends with `QIRA_SETUP_OK`)
3. `bash scripts/generation/run_candidates.sh` (ends with `QIRA_CANDIDATES_OK`)
4. Log in to Hugging Face yourself, then run `scripts/backup/hf_push_verify.py /workspace/qira-run/round1:candidates/round1`

The proven code comes from `YuvSingh02/AI-Character-Film-Studio` at `d07146c`, cloned with push disabled.
Images, evidence and later weights: private HF `yuvraj1205/qira-valen-private`. Nothing visual goes on GitHub.
