# Prospective runner/execution contract — draft, no execution approval

The controlling scientific criteria and matrix are in PROTOCOL_DRAFT.md. This
appendix fixes implementation/retention choices before any heldout transition.
Fresh seeds16001..16008 are constructed with the effective configuration; seed0
alone is used for development. No demographic or resource parameters are tuned
from the panel. All36 worlds run480 ticks, except a correctness failure quarantines
the panel. Boundary scarcity is a retained scientific outcome, not a crash.

## Representation and observability

The manifest contains effective config, hypothetical technology, scenario flags,
initial allocations, source hashes and references to six-state gzip shards.
Every full initial typed object, RNG and declared global configuration is retained;
shards and objects have separate digests, verified at load. Unknown types fail
closed; mapping order, Fraction, tuple/set/list distinctions, dataclass fields,
Random state and named closure-free controller source identity are preserved.
The explicit global scope is eleven engine modules' uppercase configuration plus
fixture uppercase configuration (excluding imported Fraction alias F, a type,
not mutable scenario state). This is not a claim to hash all Python interpreter
state. Source hashes include all engine modules, v16 headroom implementation and
execution .py, independent headroom audit .py, applicable tests and both protocol
files. Adding/changing such a file requires a new freeze.

All36 cases retain initial typed state and full report, exact per-tick JSONL ledger
rows with complete reproductive/circular/conflict events and planner decisions,
full reports at ticks24,48,...480, endpoint cohort histories and summary. Report
calls at these21 checkpoints are bracketed by complete state/RNG/global hashes.
Per-tick ledger verification does not call/store a huge full report. A prospectively
selected subset, seed16001 at both fertilities in all six conditions (12worlds),
also retains complete typed state/RNG checkpoints at0,24,...480 (252checkpoints).
These are replay-ready evidence, not claims that another trajectory was executed.
Every attempt, exception and partial artifact is retained; none is silently retried.

Per-site headroom rows record required vs funded governance shifts and consumption,
actual disjoint care/industry/governance/harvest PID sets, preharvest banks and all
living personal food plus each living PID age/hunger/displacement/exclusion flags,
named gross harvest and maintenance/effort/birth/fabrication/
activity outflows. The frozen conflict-disabled fixture requires empty exclusion/displacement sets
both before and after the tick; a changed exclusion regime fails this extractor
instead of silently using stale eligibility. Site edible change equals gross harvest minus these outflows;
biomass change equals named regrowth minus gross harvest. All site outflows sum to
the global exact ledger. Food in owned escrow and nonliving holdings is attributed
physically but is not spendable liquidity. The liquid funding slack statistic is
preharvest bank plus living holdings above the reserved meal2 minus the REQUIRED
activity food and replacement-build food when replacement is due, whether selected
or omitted. Selected-plan funding slack is retained separately. Labor shortages
can coexist with positive liquidity; required/funded governance and omissions remain
separate.

Service paid/allocated/unallocated/allocated-not-used/total-unused is from actual execution. `service_used` is the
realized increment of harvested amount above that worker's request without their
allocated service (clamped to their allocation); it is an accounting attribution,
not an identified causal effect. Harvest can remain manual. Required-governance plus selected-industry slack is also explicitly retained and summarized.
No token is food until
actually harvested. Planned full-replacement acceptance is separately tested from
four-machine next-tick capacity. No-overhead coverage is N/A, not division by zero.
Coverage/slack/net-food summaries use exact fractions and nearest-rank p05/median.
Site productive+reproductive requires a post-initial person with both observed
positive harvest and ordinary parenthood. Strictly later parenthood is a separate
frozen diagnostic: an actual child birth tick strictly greater than first positive
harvest tick, retaining qualifying PID sets; it does not alter the gate. First sustained decline is24consecutive
observations strictly below initial72global or24site, not monotonic decrease.

## Admission and failure contract

The frozen CLI requires an explicit matching root-approved digest, validates source
hashes/matrix, and uses1..4 spawned independent processes (default4). Deterministic
round-robin index partitions are disjoint. Each admission under a POSIX file lock
checks STOP presence, exact sources and no existing attempt; it exclusively publishes
an admission record. File locks release on process death. RNG/state are process-local.
STOP metadata is fully written/fsynced to a private temporary file then published
with atomic hardlink no-overwrite. Any existing STOP path fails closed, including
malformed metadata. Abnormal worker death is observed by supervisor, which publishes
STOP. No admission follows observed STOP; admitted work can finish as quarantined
diagnostics, with explicit sidecars, not valid panel outcomes. Sources never change
in running workers. No automatic resume/removal, partial-cell kill or trajectory
retry. A final malformed/missing worker status also quarantines, never aggregates.
Normal aggregation requires all36 unique completions at480ticks, all workers exit0,
source equality and no STOP. Independent audit must still reconcile retained outputs.
