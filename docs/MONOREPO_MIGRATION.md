# Monorepo consolidation: software 0.18.1

## What changed

The previously published layout exposed separate v17/v18 compact release trees. The development entry point is now the repository root: one `institutional_lab` package, one root CLI, one current test suite, and common native/formal/empirical workspaces.

Original source/evidence graphs move intact to `history/frozen/`, retaining their original sibling names and byte hashes. Historical verifiers resolve this explicit frozen root. They do not certify modified current source by reusing an old hash claim.

The migration preserves the prior repository history. It does not manufacture old Git commits, delete previous evidence, extract releases over one another, or reinterpret superseded trials as new data.

## Path map

- Old active `institutional_lab_v18/institutional_lab/` → current `institutional_lab/`.
- Old active v18 test, native, Lean, empirical, example and documentation directories → corresponding root directories.
- Original `institutional_lab_v14`, `institutional_lab_v17`, `institutional_lab_v18`, and v18 audit/recovery/postrun sibling roots → `history/frozen/` with original relative layout.
- Historical release metadata remains under `history/`; current verification helpers remain under `tools/`.

Frozen models are importable only where a parity/reference test deliberately selects them. The package installer selects `institutional_lab*` at the root, not historical snapshots.

## Safe new experiments

Current source and historical frozen source serve different purposes. Historical freeze hashes attest the original bytes, not this packaging update. Current runners must generate fresh source bindings and fresh outputs for genuinely new experiments. Do not delete consumption markers, overwrite old results, or reuse exposed seeds while describing them as fresh held-out evidence.

Active validation workspaces contain code and explicitly retained input/reference metadata; committed scientific results and consumed freeze graphs live under `history/frozen/`. Some historical study tools need separate large input-state/raw-data artifacts. Their presence as browsable source is not a claim that omitted datasets are bundled or that the old study was rerun.

## Compatibility and remaining work

Capability retention is separate from model interoperability. The institutional-mechanism world's explicit conflict/resistance/social-genetics exclusions remain. Native and formal coverage are bounded as documented. Published empirical checks are separate from calibration. See `FEATURES.md` and the feature audit for exact paths, tests and limitations.

The software version is 0.18.1; the latest completed scientific assay remains v0.18. No new political, genetic or ESS conclusion follows from this repository reorganization.

### Legacy experiment launchers are not new-study attestations

The retained v11–v14-era launchers (`viable_invasion_experiments.py`,
`recruitment_experiments.py`, and `full_stress_experiments.py`) use fixed historical
seed sets. Their fresh-output-directory checks do not establish that seeds or
outcomes have never been observed. The v11 design's correction narrative describes
the original historical correction; running it again does not make that narrative
a new chronology or preregistration. Treat these launchers as historical replay
or exploratory tools unless a separately reviewed new protocol establishes new
conditions, streams, controls and exposure records. No historical held-out study
was rerun during this consolidation.

## Reviewed execution guards

The current v16 launcher refuses its retired fixed seed design. The current v17
freeze requires explicit plan/audit inputs and screens included historical records.
The current v18 freeze requires an explicit nonlegacy `--rng-domain`, binds the
derived stream maps to schema v2, and screens included JSON exposure records. It
reuses known starting contexts; a new stream is not an unseen population or an
independent replication. Old schema-v1 freezes remain reference-only in frozen
history. These checks are not a global anti-copy/freshness registry: compressed,
external or omitted records still require protocol-level review.

See [independent review](research/INDEPENDENT_REVIEW.md).
