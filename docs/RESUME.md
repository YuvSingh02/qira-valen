# Resume: Qira Valen

**Stage:** Step 2. Provisional master: Q05 (`configs/provisional_master.json`), not to be edited. Round 2 (Q13-Q24) and body edits B1-B6 are done and backed up. **Gate:** the owner selects the master. No dataset, captioning or training before that. Rerun a round: `run_candidates.sh 2`.

1. `git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen`
2. `bash scripts/setup/setup_qira_krea.sh` (ends with `QIRA_SETUP_OK`)
3. `bash scripts/generation/run_candidates.sh` (ends with `QIRA_CANDIDATES_OK`)
4. Log in to Hugging Face yourself, then run `scripts/backup/hf_push_verify.py /workspace/qira-run/round1:candidates/round1`

The proven code comes from `YuvSingh02/AI-Character-Film-Studio` at `d07146c`, cloned with push disabled.
Images, evidence and later weights: private HF `yuvraj1205/qira-valen-private`. Nothing visual goes on GitHub.
