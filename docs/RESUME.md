# Resume: Qira Valen

**Stage:** Step 3. Batch 1 done (7 PASS). Seed is not the cause of the aged close-up; six one-variable tests are prepared (`docs/audit/closeup_diagnosis.md`). **Gate:** owner approval, then `python scripts/generation/run_closeup_diagnostic.py --run`. No dependants rerun, no captioning, no training.

1. `git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen`
2. `bash scripts/setup/setup_qira_krea.sh` (ends with `QIRA_SETUP_OK`)
3. `bash scripts/generation/run_candidates.sh` (ends with `QIRA_CANDIDATES_OK`)
4. Log in to Hugging Face yourself, then run `scripts/backup/hf_push_verify.py /workspace/qira-run/round1:candidates/round1`

The proven code comes from `YuvSingh02/AI-Character-Film-Studio` at `d07146c`, cloned with push disabled.
Images, evidence and later weights: private HF `yuvraj1205/qira-valen-private`. Nothing visual goes on GitHub.
