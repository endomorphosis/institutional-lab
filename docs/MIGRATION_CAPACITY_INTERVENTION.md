# Paired receiving-capacity intervention inside the simulator

The admission audit described which checks rejected actual requests. This
addition intervenes on one condition rather than interpreting those labels as
causes. At the opening of each migration phase, it clones the same integrated
world twice and executes the original migration phase with 32 versus 36 seats
at each receiving site. Both copies retain identical people, private food,
public bank balances, governance funding, preference observations, custody,
processing order and all RNG states. No transport, preference or funding check
is waived. The existing defaults remain unchanged.

Run `python3 -m institutional_lab.migration_capacity_intervention`. The report
contains 48 paired phases from four inherited paths (abundant/constrained,
seeds 0 and 1, twelve ticks, one fixed initial regime placement). The intervention
is a configuration replacement on the copied world for the duration of the
migration phase only. Within this phase, capacity enters receiving admission;
there is no reproduction, harvesting or future planning step. The original
world continues at baseline capacity and must match its baseline clone.

## What the contrast identifies

The comparison measures the within-model effect of four extra receiving seats
per site on **completed moves in this one phase**, conditional on the realized
baseline-path opening state. It includes downstream processing and destination
substitution during that phase, not merely the previously capacity-rejected
requests. Each arm retains its actual attempts, committed household moves,
person-moves, transport costs, closing locations/food and RNG hash. Differences
separately list added movers, lost movers and movers changing destination.

Expanded branches end immediately after migration. They do not generate the
next tick's preferences, births, politics, resources or migration. Summing the
phase contrasts describes many interventions conditional on baseline states;
it is not a persistent-capacity trajectory, a cumulative policy effect or an
average over independent replicates. No cross-world entrant matching is needed:
both branches begin with the same people and migration creates no births/deaths.

## Retained negative result

All 48 pairs have identical completed household moves, person-moves and fees.
The baseline reproduces the prior admission audit: 63 household moves,
83 person-moves and 63 transport-food units across the four paths. These are
repeated movement events, not unique migrants.

Actual rejection labels nevertheless change on 23 otherwise matched attempts:
19 change from `admission:capacity` to `admission:current_public_liquidity`, and
four to `admission:arrival_individual_liquidity`. Thus removing the seat screen
alone exposes a later funding failure in these states, rather than completing
the move. The result is not inferred from labels: it comes from executing both
actual request-processing branches. This is a retained-state negative result,
not proof that capacity never matters or that the other constraints have an
identified effect. Relaxing several constraints together could give different
results and has not been done here.

## Positive and nonbinding controls

A separate control executes one explicit household request, not an entire
migration phase. Its base is a real integrated-engine tick with ten people per
site, no exit during that tick, no births or conflict, and funded governance.
The destination has bank 44; the selected adult has enough actual private food
to pay the one-unit transport charge and retain the arrival buffer.

For this control only, matched-class preference observations are deliberately
constructed to favor destination 1 over origin 0: consumption 2 at both sites,
stock change 0 versus 4. Those observations are identical in all control arms.
They are neither empirical evidence nor receipts asserted to arise from the
physical tick. The preference check remains enabled and the request uses the
normal integrated engine, including funded governance and ledger reconciliation.

| Destination capacity | Occupied before | Result | Person-moves | Transport food |
|---|---:|---|---:|---:|
| 10 | 10 | capacity rejection | 0 | 0 |
| 11 | 10 | accepted | 1 | 1 |
| 12 | 10 | accepted | 1 | 1 |

The 10-to-11 comparison is a capacity-binding positive control. The 11-to-12
comparison is a nonbinding negative control with identical request results.
All arms have identical preference scores and starting funding. Physical food
loss equals actual transport cost; RNG states do not change. The single-request
controls validate the mechanism being manipulated, not the prevalence of
capacity effects in the inherited multi-household paths.

## Verification and limits

Tests check both controls, zero-intervention identity, ordinary-engine baseline
parity, all named RNG streams, full report reproduction, prior baseline hashes,
and added/lost/switched accounting (including a nonzero substitution fixture).
Every branch runs the existing engine integrity checks. The paired phase runner
also asserts baseline-clone/actual-continuation equality and no RNG consumption.
Independent review reconstructed the phase comparison using ordinary engines
with capacity changed only inside `admission_quote`, rather than the new runner's
phase-wide configuration replacement; every retained request and outcome matched.

No new simulator rule is introduced. The result does not estimate real migration,
owner revenue, extraction incentives, welfare or institutional superiority, and
it does not connect the static matching certificates to household movement by
a refinement proof. It is a controlled mechanism test inside the existing model.

[Capacity/public/private readiness factorial](MIGRATION_READINESS_FACTORIAL.md)
now separates the seat intervention from explicit exogenous treasury and private
buffer endowments, with source accounting and actual within-phase substitutions.
It retains the same limits on baseline-conditioned rather than persistent effects.

The [prospective shared-capacity protocol](REGIME_CAPACITY_EXIT_PROSPECTIVE.md)
instead plans to vary the persistent cap across all ticks, crossed with
exit on/off. It is a different intervention and has not yet been run.
