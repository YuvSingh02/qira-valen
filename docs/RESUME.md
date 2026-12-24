# Resume: Qira Valen

**Stage:** Step 3. Batch 1 is done and audited (7 PASS, `docs/audit/batch1_audit.md`), klein 9B, private only. **Gate:** owner review; proposed next: new CLOSE-FRONT seed for Qira, then rerun its dependants. On a new box: `setup_qira_krea.sh`, `add_body_edit.sh`, fetch `master/` from private HF, `prep_ccc.sh`, `run_ccc_batch.sh batch1`. No captioning or training before the curated dataset is approved.

1. `git clone https://github.com/YuvSingh02/Qira-Valen.git /workspace/qira-valen`
2. `bash scripts/setup/setup_qira_krea.sh` (ends with `QIRA_SETUP_OK`)
3. `bash scripts/generation/run_candidates.sh` (ends with `QIRA_CANDIDATES_OK`)
4. Log in to Hugging Face yourself, then run `scripts/backup/hf_push_verify.py /workspace/qira-run/round1:candidates/round1`

The proven code comes from `YuvSingh02/AI-Character-Film-Studio` at `d07146c`, cloned with push disabled.
Images, evidence and later weights: private HF `yuvraj1205/qira-valen-private`. Nothing visual goes on GitHub.
