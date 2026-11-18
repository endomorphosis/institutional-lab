# Exit effects depend on the evaluation horizon

The earlier paired exit assay reports a 12-tick endpoint. This diagnostic retains
one 24-tick path for each exit arm in each of eight fixed seed/environment
scenarios, under both continuous and tick-stream-keyed randomization. It evaluates
the predeclared prefixes 2, 4, 8, 12, 18 and 24. These are repeated measurements of
the same paths, not six independent experiments or six differently optimized
policies. No engine parameters, default randomization, or earlier reports change.

Run `python3 -m institutional_lab.exit_horizon_assay` to reproduce
`validation/exit_horizon/report.json`. All 32 arm trajectories are retained,
including fixed founder survival and cumulative meals at every tick. Observation
hashes provide reproducibility checks, not independent empirical evidence.

## Three distinct outcomes

For initial cohort size N and closing founder survivors S(t), with S(0)=N:

* Terminal survival is S(T). It ignores when earlier deaths occurred.
* Opening-alive exposure is sum S(t-1), t=1..T. A person contributes on their death
  tick because that tick's nutrition observation was recorded while initially alive.
* Closing-alive survival-time is sum S(t), t=1..T. It excludes the death tick.

Opening minus closing exposure equals N minus S(T). This identity is checked
against the independently accumulated founder observation count at the final
horizon. Dividing either sum by N gives discrete restricted survival ticks per
initial person, not a continuous lifetime estimate. Meals include the death tick;
post-death meals are zero. Meals/(N*T) uses a fixed denominator, whereas
meals/opening exposure conditions on realized survival. Neither rate is a welfare
scalar. Entrants never join this founder cohort.

## Retained findings

All founders are dead by tick 18 in every retained arm, given this deliberately
short-lived synthetic configuration (maximum age 18). Thus every terminal founder
survival contrast at ticks 18 and 24 is zero. This does not erase path differences:

| Environment, seed, protocol | Survival contrast at 8 / 12 | Closing-alive time contrast at 24 | Cumulative meal contrast at 24 |
|---|---:|---:|---:|
| Abundant, 2, continuous | -6 / -5 | -42 | -149 |
| Abundant, 2, keyed | -2 / +2 | -13 | -72 |
| Constrained, 2, continuous | -8 / +5 | +17 | +19 |
| Abundant, 1, continuous | +5 / 0 | +8 | -10 |

Contrasts are exit enabled minus disabled. These illustrative rows are not a
selected analysis set: all 16 cases and every declared horizon remain in the
report. Strict sign reversal flags require both a positive and negative contrast;
a tie is not counted as a reversal. The abundant seed 2 keyed case illustrates
why positive survival at tick 12 alone does not imply greater cumulative survival
time or more meals. The abundant seed 1 continuous case has +18 meals at tick 12
but -10 after the founders' lifetimes have ended.

Once founders are extinct, cumulative founder meals and survival-time stay fixed,
but meals/(N*T) continues shrinking as T grows. Extending that denominator is an
accounting convention, not additional deterioration of extinct persons or an
estimate of entrant outcomes. A whole-population or descendant outcome requires a
different estimand; this assay does not substitute founders for society.

## Limits and checks

The initial site placement stays fixed. These two pseudorandom protocols do not
represent uncertainty intervals, and keyed streams align at tick boundaries, not
person/event boundaries. Four seeds per environment are a development grid, not
a representative sample or human causal evidence. Horizon sensitivity is not a
proof that either policy is better, a welfare ranking, or an ESS result.

Tests cover death-tick inclusion, extinction, exact telescoping, terminal ties
with nonzero path effects, strict sign reversal, malformed trajectories and
controls, independently run short-versus-long path prefixes under both protocols,
and full retained report reproduction. Discrete accounting identities are tested
in Python; this addition contains no new Lean theorem or pipeline refinement proof.

[Whole-population entry cohorts](EXIT_POPULATION_COHORTS.md) extend accounting
to policy-dependent entrants without treating them as matched people across arms.
