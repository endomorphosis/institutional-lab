# Paired exit-toggle assay with fixed initial-person accounting

## What this adds

`institutional_lab.paired_exit_assay` compares two integrated-world trajectories
that start from the same initialized people, holdings, institutions, resources
and RNG state. One arm disables household exit; the other enables the existing
funded household migration mechanism. The engine's default behavior is unchanged.

The measurement gap is survival and composition: a higher average among current
residents can arise because hungry people died, people moved, or new people were
born. This assay follows the **same initial-person cohort** in both arms instead
of treating each arm's final residents as comparable samples.

`run_pair(seed=..., ticks=..., config_overrides=...)` constructs one tick-zero
`IntegratedSocietyWorld` and deep-copies all mutable state into two independent
arms. Frozen resource technology is shared as an immutable value. It then changes
only `exit_enabled`, in both runtime configuration references, before stepping.
Every completed tick must pass the world's accounting check, and final observation
rows must cover exactly the people alive at that tick's opening. The report records
the common **pre-intervention** initial-state hash and both actual configurations.
It does not mislabel that common hash as a hash of the post-intervention config.

The left/right arm settings can also be identical for a clone-identity test.
Equal initial RNG state does **not** guarantee synchronized person-level shocks:
a changed roster or control path can consume draws differently. The first closing
RNG-state divergence across all ten Random-valued world streams is retained,
along with each stream's first divergence. Every cloned stream is checked against
the base for identical initial state and independent mutable identity. In these development pairs the first divergence of any stream occurs at tick 2.
The main stream alone diverges later, at tick 4, for constrained seed 0; monitoring
only that stream would therefore miss earlier divergence. Pairing controls initial state, not all later
realized random events. Differences are total simulated path responses under this
coupling, not isolated direct effects of a particular move.

## Denominators and interpretation

For N initial people and T completed ticks:

- **Initial-cohort meals / (N × T)** counts actual observed meals, including meals
  on death ticks. After a person dies, later contributions are zero; the denominator
  stays fixed. This is an accounting convention, not a scalar utility assigning a
  value to death or a claim that nutrition captures all welfare.
- **Meals / observed initial-person ticks** conditions on being alive at tick
  opening. It can change through survival selection and is labeled separately.
- **Survivor-selected meals / (final initial survivors × T)** uses only the final
  survivors' cumulative meals. The selected people differ between arms. If nobody
  survives this quantity is undefined (`null`), not zero.
- Survival counts are reported separately. Death and consumption need not move in
  the same direction, so there is no combined welfare ranking.
- Entrant meals, their observed person-ticks and final living entrant counts are
  separate. Birth-tick newborns do not enter opening-person observation rows. Born
  person IDs are **not** matched across arms, even if numeric IDs happen to agree.

Fixed initial-site cohorts retain a founder's origin after migration. They are
not summaries of current residents, permanent political regimes, or destinations.
Migration totals distinguish household moves, person moves (repeat moves count
again), unique initial movers and actually paid food costs. Rejection reasons are
retained, so exit enabled does not imply everyone can leave. No current-stock
measure is silently treated as income or meals; estates are not counted as lost
system wealth.

## Fixed development grid and retained outcomes

The report uses seeds 0–3 in abundant and constrained environments, 12 ticks each,
30 initial people per arm, and the explicit settings in `evaluate()`. Initial food
is 24 per person in **both** environments. This is an eight-pair engineering grid,
not a representative distribution of societies, seed search or hypothesis test.
All cases are retained, including unfavorable results and conflicting metrics.

Each row is exit-enabled minus exit-disabled:

| Environment | Seed | Initial survivors | Initial-cohort meals | Enabled person moves |
|---|---:|---:|---:|---:|
| Abundant | 0 | +3 | +37 | 24 |
| Abundant | 1 | 0 | +18 | 13 |
| Abundant | 2 | −5 | −92 | 16 |
| Abundant | 3 | +4 | +120 | 25 |
| Constrained | 0 | +2 | −25 | 20 |
| Constrained | 1 | +1 | −12 | 26 |
| Constrained | 2 | +5 | +11 | 16 |
| Constrained | 3 | −3 | −66 | 32 |

Disabled arms have no committed moves. Enabled arms do move in every retained
case, so this is not a comparison of inactive toggles. There is no uniform benefit:
some paths have fewer survivors and fewer meals, while constrained seeds 0 and 1
have more survivors but fewer total founder meals. Dividing the meal differences
by 360 gives the fixed-initial-person-tick differences. These small synthetic
samples do not support a general claim that exit helps or harms human welfare.

## Reproduction and boundaries

Run `python3 -m institutional_lab.paired_exit_assay`; the retained result is
`validation/paired_exit_cohort/report.json`. Tests cover identical-toggle equality,
reproducibility, differing-arm config isolation, death-tick meals, extinction,
survivor selection, entrants, duplicate observations, full report reproduction and
initial-site sum identities. Reports retain trajectory summaries and observation
hashes, not a claim of formal Python verification.

No behavioral coefficients or migration hazards are empirically fitted here.
Abstract time, founder ages, food units, care, conflict, admission heuristics and
reproduction remain model assumptions. The assay does not compare fixed regimes,
establish institutional superiority, identify a causal effect in actual people,
prove evolutionary stability, or validate a high-fidelity human society model.

## Initial institutional placement

[The complete six-permutation sensitivity design](EXIT_PLACEMENT_SENSITIVITY.md)
retains all original seed/environment cases while varying the initial rule-to-site
assignment. Within-seed survival effects can change sign. This tests a previously
fixed design choice without turning origin labels into causal regime effects.

## Optional randomization protocol

[Tick/stream randomization](TICK_STREAM_RANDOMIZATION.md) optionally resets all
named RNG streams to matching seeds at each tick boundary. It preserves default
continuous behavior, does not promise within-tick person/event alignment, and
retains a fixed comparison showing sensitivity of some exit-effect signs.

See [horizon sensitivity](EXIT_HORIZON_SENSITIVITY.md) for repeated within-path
founder survival-time and meal contrasts beyond the 12-tick endpoint.

[Exit/barrier factorial](EXIT_BARRIER_FACTORIAL.md) separates permission from
persistent costly barrier requests using all four configurations and balanced
initial regime placements.

[Institutional boundary audit](INSTITUTIONAL_BOUNDARY_AUDIT.md) makes opening
versus closing site/rule labels explicit before attributing completed nutrition
rows to an institution.

[Delayed exit intervention](DELAYED_EXIT_INTERVENTION.md) clones a common
developed no-exit history and measures a pre-intervention cohort over equal
follow-up, distinguishing assigned permission from realized movement.
