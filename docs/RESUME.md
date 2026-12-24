# Resume: Qira Valen

**Stage:** Step 2. Character selected: Q05 (`configs/provisional_master.json`). Body variations B1-B6 (original outfit) and C1-C6 (activewear, same body settings) are done and backed up. **Gate:** the owner approves one body as the master. No dataset, captioning or training before that. Rerun: `run_body_edit_q05.py --config configs/body_edit_round2.json`.

1. `git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen`
2. `bash scripts/setup/setup_qira_krea.sh` (ends with `QIRA_SETUP_OK`)
3. `bash scripts/generation/run_candidates.sh` (ends with `QIRA_CANDIDATES_OK`)
4. Log in to Hugging Face yourself, then run `scripts/backup/hf_push_verify.py /workspace/qira-run/round1:candidates/round1`

The proven code comes from `YuvSingh02/AI-Character-Film-Studio` at `d07146c`, cloned with push disabled.
Images, evidence and later weights: private HF `yuvraj1205/qira-valen-private`. Nothing visual goes on GitHub.
