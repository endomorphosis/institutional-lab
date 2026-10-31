# v15 reference study tools — not the active engine

This isolated source workspace restores the final resource-envelope holdout runner,
independent audits, final dispatcher and their tests, which were absent from the
v18 source tree. It is **not a v18 engine port**, a new scientific run, or evidence
that historical mechanisms interoperate with every current mechanism.

## Exact recovery and dependency boundary

`SOURCE_INVENTORY.json` maps every recovered file to its canonical
`institutional_lab_v0_15_update.zip` member, byte size and SHA-256. All 51 files
were copied individually, unchanged; no archive was overlaid on current sources.
The 47 entries in the original `freeze.json` source map are restored in full.
This includes the historical engine package, two v14 controller modules and four
supporting documents: the original source-verification function hashes that whole
set, so retaining only directly imported modules would break its contract.
The four additional files are the original freeze manifest, final dispatcher,
dispatch tests and post-freeze functional-event audit. Superseded `prefreeze_*`
and `dispatch_pre_audit*` variants are not presented as supported tools.

The nested `institutional_lab` package belongs only to this frozen workspace.
Do not install it over the current package, prepend it to a current-engine test
process, edit its source, or import it as a current v18 feature. Run any checks
in a **fresh process whose working directory is this directory**. There is no
import-time study execution in the restored runner or dispatcher.

## Safe verification (no held-out study runs)

From this directory:

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest \
  validation.v15_resource_audit.check_preflight \
  validation.v15_execution.test_dispatch -v
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
from validation.v15_execution import dispatch
manifest = dispatch.verified_science('validation/v15_resource_holdout/freeze.json')
print(len(manifest['sources']), 'source hashes verified')
PY
```

Verified during restoration: **10 development tests + 12 independent preflight /
synthetic dispatcher tests passed**. The development tests use seed 0, including
24-step historical trajectory parity and compact-shard corruption checks; they
do not execute the held-out seeds 1–32. The dispatcher tests use temporary
synthetic admission records, not real study jobs. Original freeze digest,
all 47 source hashes and all 160 matrix descriptors match. These checks do not
establish fresh scientific outcomes or a full retained-result audit.

## Evidence intentionally unavailable here

The compact `freeze.json` retains references to ten compressed initial-state
shards (~9.5 MB); those shards remain in the canonical v0.15 update release asset
and are listed as excluded in `SOURCE_INVENTORY.json`. Completed-cell tick,
cohort and result evidence remains in the v0.15 raw release assets, indexed by the
monorepo's release provenance. No raw run directories or generated summaries
were fabricated or substituted. Consequently the full retained-data audit,
initial-shard verification, result aggregation and historical run reproduction
are **not tested and cannot be completed from this source-only workspace**.

Treat the original protocol and freeze as read-only historical evidence. Do not
invoke runner freeze/compact/run modes, dispatcher prepare/run modes, regenerate
initial states, or rerun held-out studies as part of ordinary verification.
Original CLIs and scientific guards are preserved byte-for-byte, not rewritten
into a sandbox: explicit new research authorization and an evidence-preservation
plan are prerequisites for any future scientific execution. No main study,
held-out experiment, or raw-data download was performed during restoration.
