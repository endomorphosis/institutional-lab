# Exit-policy sensitivity to initial institutional placement

The earlier paired exit assay used one fixed assignment of three initial rule
families to three physical sites. That assignment can confound an apparent
institutional pattern with site position, founder attributes, initialization or
later stochastic paths. This increment evaluates **all six permutations** of
`neo_monarchy`, `resident_vote` and `hereditary`, separately for each of seeds 0–3
and abundant/constrained environments. No original case is dropped.

## Design

`institutional_lab.exit_placement_assay.evaluate()` runs 48 pairs, or 96 complete
12-tick worlds. Each pair uses the prior assay's explicit settings and fixed
initial-person accounting. One initialized world is cloned, then exit is disabled
in the left arm and enabled in the right arm. Mutable state and all ten RNG
streams are paired at initialization. After divergence, the streams need not stay
aligned; per-stream first-divergence ticks are retained for every pair.

For every seed/environment, each rule occupies each site exactly twice. The
summaries weight the six placements equally. **Different placements are not
asserted to have identical founder attributes, resources or RNG states.** Each
pair has its own initial-state and RNG hashes; the controlled comparison is the
exit toggle within that pair. This is a complete finite sensitivity design, not a
permutation significance test, randomized sample of real societies, or proof
that initialization confounding has been eliminated.

The low-level `run_pair` accepts an explicit list/tuple of three supported initial
regimes. Explicit calls record that assignment. Calls omitting it preserve the
legacy default result exactly; the earlier retained report is unchanged. The
placement design itself includes only permutations, although the general runner
continues to support any valid three-rule assignment.

## Outcomes and composition

We retain the full initial-cohort meal/survival summaries, separate entrant
accounting, all initial-site cohorts, actual person moves, paid migration food and
observation hashes for every arm. Initial-regime-origin differences label the
**initial people assigned to that site's initial rule**. They are not comparisons
of people currently governed by that rule: people move, political office can
change, and interventions spill across all three sites. The exit toggle applies
to the entire mixed-rule world, not one institution at a time.

Food is not a welfare scalar. Initial-cohort meals retain meals on death ticks
and keep the initial-person denominator fixed afterward; mortality and selected
survivor averages are separately recorded. The [paired-cohort caveats](PAIRED_EXIT_COHORT.md)
apply throughout. No hazard, preference or policy coefficient is newly fitted.

## Retained synthetic results

Each entry below is enabled minus disabled, summarized over all 24 pairs in that
environment. Means are arithmetic averages of **case-level count differences**,
not pooled rates or population-weighted quantities. Every case has 30 initial
people and 12 ticks; divide meal differences by 360 for the corresponding
fixed-initial-person-tick comparison.

| Environment / outcome | Mean difference | Minimum | Maximum | Positive / zero / negative cases |
|---|---:|---:|---:|---:|
| Abundant: initial survivors | 23/8 | −5 | +10 | 17 / 1 / 6 |
| Abundant: initial-cohort meals | 421/12 | −92 | +156 | 18 / 0 / 6 |
| Constrained: initial survivors | 2/3 | −4 | +5 | 13 / 3 / 8 |
| Constrained: initial-cohort meals | −91/6 | −66 | +29 | 7 / 1 / 16 |

Placement matters even within a fixed seed. For abundant seed 2, survivor
differences range from −5 to +10 and meal differences from −92 to +137. For
constrained seed 1, survivor differences range from −2 to +5 and meals from −44
to +29. All eight seed/environment combinations contain both positive and
negative survivor differences across placements. Thus a favorable result from
one arbitrary assignment is not a placement-robust result.

The averages do not justify an institutional or human-welfare ranking. The
constrained environment again illustrates disagreement between survival and
nutrition measures. The report retains per-placement and initial-regime-origin
summaries, but those labels are not estimates of a regime's isolated causal effect.

## Verification and reproduction

Run `python3 -m institutional_lab.exit_placement_assay`. The retained result is
`validation/exit_placement/report.json`. Tests verify exact full-factorial coverage,
site balance, all origin-cohort sum identities, aggregate recomputation, full
reproduction, input validation, and identity with all eight previous default-
placement pairs. No old report, historical assay or engine default is rewritten.

These are deterministic reproductions of a fixed seed manifest with stochastic
model paths, not independent empirical observations. There are no confidence
intervals, p-values, calibrated human outcomes, ESS theorem or high-fidelity
society validation claims.
