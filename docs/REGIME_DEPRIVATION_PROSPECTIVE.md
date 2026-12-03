# Prospective replication of the founder-harm comparison

**Protocol only. No fresh worlds or results.** The [retrospective transfer
audit](REGIME_DEPRIVATION_TRANSFER.md) found that a stable training
direction can fail on omitted seed blocks. In particular, at equal death
and streak weights the comparison with hereditary rule disagreed or tied
in all 16 retrospective splits. This design fixes the next test before
looking at any new model outcomes. It is a versioned protocol informed by
past results, not an external preregistration or empirical validation.

## Fixed worlds and observations

Run eight deterministic seeds in both abundant and constrained ecologies,
all six assignments of the three regimes to physical sites, and both settings
of the system-wide exit toggle. There are 16 ecology/seed blocks, 96 paired
cells, and 192 future world runs. Eight ticks and all model settings are
inherited from the [placement design](../validation/regime_placement_exit/design.json).
The seeds use the first four bytes of SHA-256, interpreted as an unsigned
big-endian integer, of UTF-8 `institutional-lab/founder-deprivation-prospective/v1:`
followed by the decimal index 0 through 7. These values are deterministic,
not selected or replaced after scoring. Stop on an incomplete panel; do
not exclude a run based on outcome or add seeds to rescue a result.

Use the implementation and observer pinned in the design, including the
same founder labels and meal-phase rules as the
[development audit](REGIME_FOUNDER_DEPRIVATION.md). Preserve the original
ten founders per opening origin in each paired cell, even if they move
or die. Endpoints: death by closure and any two adjacent scheduled ticks
where the founder reached the meal phase and received zero units on
both. A missing phase breaks a streak; a recorded streak prior to death
remains recorded. Retain matched identities and closing evidence in the
future run, with opening equality checked across both arms and all six
placements in a block. Common initial seeds do not imply synchronized
person-level shocks after paths diverge.

## Decision rules fixed before execution

For each opening origin, calculate the exit-on minus exit-off change in
rates. Compare neo-monarchy with resident vote and with hereditary rule
separately by subtracting the corresponding comparator change. Negative
means lower relative harm change, not lower exit-on harm or an absolute
improvement. Pool equal-denominator cells with equal ecologies, and report
block signs separately. Each opening origin has 960 paired exposures in
the full design, 480 in each ecology, and 60 in a block.

The primary score gives death and the streak equal weight. The original
full panel is negative for both comparisons (−79/960 against resident
vote; −1/320 against hereditary). In the new panel, each comparison
separately retains that direction if strictly negative, contradicts
it if strictly positive, or is inconclusive at exactly zero. These are
descriptive replicability labels for a fixed model and score. They are
not hypothesis tests; the comparisons share model worlds and outcomes.

Report both individual endpoint contrasts and the fixed weight grid
(0, 1/4, 5/11, 1/2, 3/4, 1). A development tie (the hereditary
comparison at 5/11) is not a confirmed directional prediction.
Do not choose a different primary weight after seeing the results.
The grid is a sensitivity specification, not a welfare judgment.

## Preflight and result contract

```sh
python3 -m validation.regime_deprivation_prospective.assay preflight
python3 -m validation.regime_deprivation_prospective.assay score /path/to/future-panel.json
```

The [preflight receipt](../validation/regime_deprivation_prospective/preflight.json)
checks the seed derivation, exact design/source pins and size of the
future panel. The score command consumes a complete, separately produced
panel. Each pair carries the environment, seed, placement, off/on opening
digests and off-row/on-column founder matrices with the status order in
the [design](../validation/regime_deprivation_prospective/design.json).
The four statuses are alive without/with streak then dead without/with
streak. The three origin matrices must each sum to ten, and the all-founder
matrix must be their cellwise sum. The reducer checks shape, coverage and
receipt consistency; a digest someone supplies does not itself authenticate
an actual replay. A future execution still needs independent runner and
trace verification. The preflight does not instantiate the simulation.

[Lean 4](../lean/FounderReplicationScore.lean) verifies half-weight sign
arithmetic, the paired change identity, and one sufficient block-to-pooled
sign condition. A regression shows why the reverse implication fails.
This is not a proof of the reducer, observer, dynamics or external validity.

The primary inference remains a short-horizon outcome under a global
exit intervention within a stipulated model. No observational calibration
or causal regime effect follows. The [USDA household-day benchmark](CPS_FSS_DAILY_BENCHMARK.md) is separate: neither a coarse duration bin nor
an eight-tick simulation is a same-person nutritional or mortality measure.

The separate [execution receipt](REGIME_DEPRIVATION_PROSPECTIVE_RESULTS.md)
reports the scored panel while preserving this protocol unchanged.
