# Path-only packaging amendment

The genesis scripts and original evidence under the external workspace `v14_analysis` remain unchanged. The two **copied** scripts in this project's `validation/v14_analysis` were amended only for package/data/output path resolution and command-line destination options. The model, parameter settings, random streams, observer computations and summary arithmetic were not changed. `path_only.patch` records the complete difference from the genesis scripts.

`audit_replays.py` imports this project's package and reads this project's retained `validation/v13_full_stress/raw_part*.jsonl.gz`, independent of the current working directory. It accepts `--output-dir`; the summarizer accepts `--input-dir` and `--output-dir`. Their default analysis directory is their own script directory. Use a fresh output directory to preserve the retained evidence.

Reproduce from any working directory, substituting the extracted project location:

```sh
PROJECT=/path/to/institutional_lab_v14
OUT=/tmp/v14-observer-portability-check
PYTHONDONTWRITEBYTECODE=1 python "$PROJECT/validation/v14_analysis/audit_replays.py" --output-dir "$OUT"
PYTHONDONTWRITEBYTECODE=1 python "$PROJECT/validation/v14_analysis/summarize_observer.py" --input-dir "$OUT" --output-dir "$OUT"
```

The packaging verification was launched with `/tmp` as its working directory, using this packaged project's modules and retained raw worlds. Output is isolated in `replayed/`; the original retained observer evidence is not overwritten. `verification.json` records complete parsed-output comparison, the 432-world exact report/state/cohort parity check and artifact hashes. Compressed gzip bytes need not match because compression headers contain run metadata; parsed observer records must match exactly.

This is a reproducibility/packaging correction only, not the separate broader physics-validation stage and not a society-comparison experiment.
