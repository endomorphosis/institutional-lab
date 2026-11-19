# Actual integrated household admission requests

This read-only audit observes the integrated simulator's own migration phase,
not a new allocator or a static matching surrogate. Run
`python3 -m institutional_lab.migration_admission_audit` to reproduce the report.
It retains four continuous-RNG paths: abundant/constrained environments, seeds
0 and 1, 12 ticks, the inherited placement-assay settings and the single default
initial regime placement. No simulator defaults or admission decisions change.

## What is observed

For every actual destination attempt, the report retains the tick, within-tick
sequence, household IDs and size, adult count, private food, payment quote,
destination occupancy/capacity/bank, actual result and any matched-class
preference scores. A household may attempt multiple destinations, so attempts
are not unique households, unique people, or independent observations. A person
may move again at a later tick; person-moves are not unique migrants.

The instrument also calls the existing pure `admission_quote` twice: on a deep
copy of the migration-phase opening state, and immediately before the actual
request. These are conditional probes, not requests. They neither consume food
nor move anyone. All selection, scoring, atomic payment, membership checking,
admission and event logging remain delegated to the original engine.

The integrated engine overrides the older `MigrationMixin` harvest projection.
Its quote uses **current** funding only: transport payment, whole-household seat
capacity, each incoming person's meal buffer, and the public bank needed for
governance/reserve plus existing residents' buffer shortfalls. No future harvest
is credited. An accepted quote does not guarantee future survival or production.
It also does not establish origin/destination funded governance, an inactive
origin barrier, valid request membership, or a strict observed preference gain;
those are separately checked by the actual request path.

The actual preference rule compares trailing matched-class consumption plus
one-quarter stock change, multiplied by the twelve-tick decision horizon,
against a quarter of transport cost. It is a specified heuristic, not estimated
utility. Absence of comparable origin observations can prevent any application;
those no-application events are counted separately, not fabricated as rejections.

## Retained results

| Environment / seed | Attempts | Accepted households | Person-moves | Transport food | Conditional quote passes but request rejects |
|---|---:|---:|---:|---:|---:|
| abundant / 0 | 950 | 18 | 24 | 18 | 31 |
| abundant / 1 | 957 | 11 | 13 | 11 | 17 |
| constrained / 0 | 628 | 15 | 20 | 15 | 18 |
| constrained / 1 | 625 | 19 | 26 | 19 | 22 |

Requests include household sizes one through three. Actual first rejection
reasons include insufficient moving food, unavailable funded governance,
nonpositive strict preference advantage, aggregate arrival liquidity, and
admission failures for seats, individual buffers or current public liquidity.
These categories reflect **check order**, not independent or uniquely binding
constraints. A household can fail more than one condition. Counts cannot be
read as the effects of removing those conditions.

Only one request's conditional quote changes between phase opening and its
processing point: abundant seed 0, tick 2, sequence 54 (zero based). Destination
occupancy rises from 29 to 32 while its bank remains 16. The opening quote passes;
the current quote rejects for capacity. Yet the actual request rejects earlier
for `no_strict_advantage`. Thus this processing-state capacity change is not an
observed capacity-caused rejection. It illustrates why physical feasibility,
preference and actual decision logs must be kept distinct.

The two quote states bracket earlier processing, not a randomized order
intervention. They do not show what would happen under another ordering, with
rerouting, with split households, or after relaxing funding. The audit does not
assign owner-loss numbers to migrants or identify extraction incentives from
movement counts.

## Controls and limitations

Tests compare instrumented and ordinary engines tick by tick, including full
reports, people, observations, events and all named RNG streams. A controlled
integrated-world unit fixture gives a three-person household only two available
seats, then three, while retaining current funding. The quote changes from
capacity rejection to acceptance. Even after that physical pass, the unchanged
actual request rejects unfunded governance. This uses actual integrated quote
and request code, not the legacy harvest-projection harness. Test-only family
and seat assignments are controls, not observed demographics.

Additional checks reconcile every accepted request with its immediate quote,
transport payment and log, verify request sequence and report reproduction,
and check pure probes preserve people, resources, food accounts and RNG state.
The observer is opt-in and uses copied state only for diagnostics. It is not a
new migration rule and supplies no counterfactual forecast.

The four retained paths are a reproducible software/mechanism diagnostic, not a
balanced placement experiment, an empirical calibration, a welfare comparison,
a policy ranking or a causal estimate. Existing static joint-admission and
information-timing results remain conditional abstractions; no refinement proof
or equivalence to this household mechanism is claimed.

[Paired receiving-capacity intervention](MIGRATION_CAPACITY_INTERVENTION.md)
executes the actual migration phase on identical opening states with four extra
receiving seats, retaining substitutions and separate positive/nonbinding controls.
It goes beyond rejection labels without treating one-phase effects as a future
policy trajectory.
