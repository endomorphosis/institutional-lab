# Verify a fiscal-exit archive without rerunning the experiment

The [execution contract](FISCAL_CHANNEL_EXIT_EXECUTION.md) writes an
exclusive start receipt and streamed records before final output. The
read-only archive audit checks that a retained copy obeys that order.
It does not activate the experiment, import the society model, restore
a world, or edit a file. This release adds no world observations.

Run from a checkout of the matching reviewed execution software, with
a **quiescent copy** of the archive (not a directory being written):

```sh
python3 -m validation.fiscal_channel_exit_prospective.archive /path/to/archive
python3 -m validation.fiscal_channel_exit_prospective.archive /path/to/archive \
  --expected-activation <full-commit-sha> --require-complete
```

- **Claimed without a receipt:** An existing empty claim directory
  records no recoverable measurements and does not authorize another
  attempt.
- **Incomplete:** A start receipt exists, but no verified completion
  receipt. Readable journal records must be the exact scheduled prefix,
  including the shared openings and ordered arms. Each retained arm's
  balance and movement records are checked; controls are checked for
  each finished eight-arm group. The audit hashes verified bytes
  separately from any final non-newline-terminated fragment. It does
  not repair either. It publishes no estimate from a partial panel.
- **Complete:** All 24 openings and 576 arms are present. The final
  trace is reconstructed from the journal and compared byte for byte;
  the frozen scorer's exact replay must match the retained score.
  Completion must bind the activation and both file hashes. A stored
  hash of an altered score cannot substitute for replay.
- **Refused:** Unexpected, mismatched or invalid records fail closed.
  Keep original bytes and diagnose; do not recreate a claim or rerun
  from a different location.

Ordinary inspection returns a status; `--require-complete` exits 2
for a valid incomplete archive and 1 for a refused archive. The
optional activation argument compares the recorded SHA with an
externally known SHA. This is an integrity check, not authentication of
who produced an archive or whether its storage is durable.
No report from this tool permits an execution, replacement, or inference
from a model comparison to empirical regime effects.
