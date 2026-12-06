# Native fiscal-exit capture and execution gates

The [frozen experiment](FISCAL_CHANNEL_EXIT_PROSPECTIVE.md) defines one
fiscal supplement at the tick-4 migration boundary. The [trace scorer](FISCAL_CHANNEL_EXIT_TRACE.md)
and this capture harness are separate. This release supplies executable
software and non-design controls, **not** activation or results.

The capture hook checks that all sites completed settlement, the current
decision observations are already in the native history, the migration
cache is still cold, and the closed baseline has the correct config
aliases. Each branch copies the same opening and sets only the phase's
exit flag and supplemental transfers. Actors are frozen before assigning
arm gates. The transfer code produces its own adapter journal from actual
bank debits and private credits; the scorer separately reconstructs the
transactions and movement from the captured data. Journal reconciliation
and inventory guards constrain the supplemental and native windows.
The branch runs the native migration method once and saves a complete
native event suffix (including any immediate contact expiration), live
people, banks, fees, observations digest and RNG digest. Branches do not
advance a further tick or rejoin the untreated baseline, which completes
its ordinary closed phase. Native food settlement, political rules, exit
scoring, and destination admission are not modified.

Separate tests use **four founders per site, seed 1701, and capacity 18**
to confirm that the capture wrapper leaves the closed baseline unchanged.
A second control intentionally funds that opening and fixes score
differences in a test subclass to force at least one native commit and
exercise fee/stock replay. These controls are not exploratory runs from
the frozen design and have no bearing on the regime comparisons.

## Activation is a later publication step, not part of this release

The read-only (no engine import) check prints candidate file pins:

```sh
python3 -m validation.fiscal_channel_exit_prospective.execute --check
python3 -m unittest discover -s empirical/tests -p 'test_fiscal_channel_exit*.py' -v
```

A separate reviewer must approve the exact runner, scorer and source
tree. Only then may a later publication add
`validation/fiscal_channel_exit_prospective/activation.json`
as the **only change** in a single-parent child of the reviewed release.
The manifest must have the following fields:

- `schema`: `institutional-lab/fiscal-channel-exit-activation/v1`
- `design_sha256`: exact raw frozen design pin shown by `--check`
- `reviewed_commit`: full Git hash of the reviewed parent release
- `independent_review`: nonempty receipt identifying the exact review
- `sha256`: exact set of named file hashes shown by `--check`
- `durable_parent`: pre-existing absolute artifact directory outside the
  checkout and temporary storage, selected and verified by the operator

The runner requires `--execute` with the full activation SHA, a clean
checkout at that SHA, and the published GitHub `main` at the same SHA.
A local-only or dirty activation, different parent or extra activation
changes, wrong pins, inaccessible main, or unavailable path stop before
any native world construction. The review receipt is provenance, not
signature authentication. Verifying storage durability is the operator's
responsibility. Before using this procedure, verify the designated path
survives executor restarts and is the same across wakes, and reserve the
experiment in the external run log. Never change the root to bypass a
previous claim.

The design-keyed run directory is created exclusively and synced before
simulation. An existing directory, even with no marker or only partial
data, means **do not launch or resume with a replacement**. Each emitted
opening/arm is appended to a synced journal. The final trace is written
before scoring, then the score and a hash receipt are written without
overwrites. A missing completion receipt means incomplete; preserve the
partial trace and diagnose without rerunning the frozen experiment.
Activation is not a result, and the scorer does not authenticate an
archive's origin. Lean statements apply to the algebra of the declared
contrast, not proof that this program or an empirical population follows
it.

Use the separate [cross-attach storage probe](FISCAL_CHANNEL_EXIT_STORAGE.md)
to retain and check an out-of-band checksum before activation. A probe
match does not waive the reviewed release, shared claim or run-log requirements.
