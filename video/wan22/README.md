# Qira V2 · Wan 2.2 T2V A14B

**Pilot 02 is trained, recommended checkpoint 1,500: [report](pilot02/2026-12-30_pilot02_report.md).** **Status — pilot 01 trained to 1,000 steps on 2026-12-30; likeness partial, motion stable. See [the report](2026-12-30_pilot01_report.md) and [the checkpoint test](2026-12-30_pilot01_checkpoint_test.md).** The Krea image pipeline stays separate. This pilot trains identity from the frozen 36 stills. Motion quality needs a separate video test.

## Pilot 01

[AI Toolkit example at 5686b55](https://github.com/ostris/ai-toolkit/blob/5686b55/config/examples/train_lora_wan22_14b_24gb.yaml) supplies the quantization and optimizer settings. Our trial uses 512 resolution, rank and alpha 32, LR 0.0001, batch 1, and 1,000 total steps alternating high and low noise every 10 steps. These are experimental settings. Mick's exact training recipe is unverified.

## Launch on the existing RTX 6000 Ada

Check GPU occupancy and available disk for uncached weights, caches and checkpoints before launch. Use the existing AI Toolkit environment. Restore only the V2 dataset from [recovery section B](../../docs/RECOVERY.md) if needed. The launcher copies the fingerprint-verified pairs into an isolated directory so WAN caches stay separate. Captions already contain Q1r4V4l3n.

From the repository root in a persistent terminal run

```bash
bash video/wan22/launch.sh /workspace/qira-run/dataset/training_final36
```

The launcher runs run_wan.py, which works around a toolkit memory fault without editing the toolkit. Start backup.py in a second terminal for private checkpoint copies. Override AITK or PYTHON_BIN if the toolkit checkout or its Python interpreter lives elsewhere. Append --check-data for a fingerprint check only. The first launch refuses to overwrite existing data or resume silently. After a failure inspect /workspace/qira-wan/pilot01.log and preserve partial outputs before deciding how to resume.

## Review and record

- Confirm finite loss and step progress across both noise stages. Measure time per step after warmup. Check previews every 250 steps for facial consistency, expression and hairstyle control.
- Test the strongest checkpoint on a head turn and a walking shot with fixed seeds. Compare against base WAN. Check the first, middle and final frames for identity drift and watch the full clip for motion artifacts. Match split adapters to their respective high and low branches at the same step.
- Back up weights, optimizer state if available, config, samples and logs privately under qira_v2/video/wan22/pilot01 and verify hashes. Keep media, weights and credentials out of Git.
- Record the actual toolkit and model revisions, runtime, cost, checkpoint hashes, video review and any failures in a dated Markdown report here. Update status only with run evidence.
