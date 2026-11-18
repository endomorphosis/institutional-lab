# Intervene after a common developed history

Most paired exit diagnostics intervene at initialization. This addition runs one
shared no-exit history, clones the developed state at a completed-tick boundary,
and only then assigns exit permission. It avoids giving arms different
pre-intervention histories or selecting their cohorts after the intervention.

Run `python3 -m institutional_lab.delayed_exit_assay` to reproduce
`validation/delayed_exit/report.json`. Onsets1,5 and9 are declared in advance;
each has eight follow-up ticks. Both environments, seeds0/1 and all six initial
regime placements remain:72 pairs,144 follow-up worlds. Earlier reports and
engine/default dynamics are unchanged.

## Timing and pairing contract

For onset k, exit is prohibited for ticks1..k−1. That prefix is executed once,
not separately conditioned on future treatment. The world is deep-cloned before
tick k, retaining people, banks, resources, politics, observations and RNG state.
Each clone must match the common reported prefix hash and every named RNG state;
RNG objects are independent. One arm keeps exit disabled; the other enables it.
No retrospective reassignment of prior events occurs.

The intervention cohort consists of everyone alive at this boundary, including
births during the prefix. This is a shared pre-treatment cohort within the pair.
Post-intervention births stay in the separate entrant accounting. Nutrition rows
are restricted to follow-up and reindexed1..8 before the existing cohort summary
is used, so prefix meals cannot leak into the treatment-period outcome. Death-tick
meals count; after-death potential slots contribute zero. An empty intervention
cohort returns null cohort summaries/contrast, not a manufactured denominator or
an observed zero effect.

All streams continue from the shared state without resets. After divergence,
stateful draw alignment need not remain common at person/event level. Full
prefix report/RNG hashes, intervention-cohort identity hash and composition,
follow-up observation hashes, closing RNG hashes, movement costs and rejection
counts are retained.

## Findings: availability is not realized exit

At onset1, each cohort has30 original founders. Across both environments and
placements, the enabled arms commit410 person moves over follow-up and show
mixed nutrition/survival contrasts. At onset5 and9, **no enabled arm commits a
move**, all24 cohort contrasts at each onset are zero, and paired follow-up
observation/closing-RNG hashes match.

This is not evidence that late exit never matters. The retained developed states
fail other movement conditions. Enabled-arm rejection logs show:

| Onset | `moving_food` rejections | `governance_unfunded` rejections | Committed person moves |
|---|---:|---:|---:|
|1|7,901|2,641|410|
|5|10,604|1,081|0|
|9|4,036|1,141|0|

Other retained reasons include absent strict advantage, current public liquidity
and arrival buffers. These are **attempt counts**, including repeated household
and destination attempts, not unique constrained people. A rejection records the
first failed check, not every binding condition. It does not establish that
removing that one constraint would produce a successful move. No affordability,
admission, capacity or governance condition was bypassed to force treatment use.

The onset5 cohorts contain45..54 people, including15..24 pre-intervention births.
Onset9 cohorts contain30..53 people, including9..26 pre-intervention births.
Thus timing comparisons do not share the same people, age mix, resources or
calendar end: they share **follow-up duration**, not cross-onset population or
state. Equal within-pair outcomes at later onsets are a useful negative diagnostic
of realized intervention use under these conditions, not a randomized estimate
of the effect of delaying permission.

## Interpretation and verification

Permission is an assigned configuration. Movement is an endogenous realized
response governed by funding, admission, scores and institutions. Distinguishing
them is necessary before comparing institutional mechanisms or transporting a
simulation contrast to an empirical treatment. The synthetic grid supplies no
observed institutional outcome data, calibrated uptake model, causal human effect,
welfare ranking, uncertainty interval or ESS proof.

Tests check onset1 parity with the original paired assay, same-treatment identity,
common-prefix invariance to arm assignment, input preservation, extinction and
null denominators, invalid controls, balanced placements, cohort counts and full
report reproduction. Independent review reinitializes every arm from scratch,
runs the prohibited-exit prefix and verifies prefix/follow-up/RNG records without
using the cloning implementation. Ordinary engine conservation checks remain on.
