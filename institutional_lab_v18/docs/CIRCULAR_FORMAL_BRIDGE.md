# Circular-resource arithmetic bridge

## Scope and verification boundary

`lean/CircularResources.lean` proves exact ledger and feasibility statements with
Lean 4.19.0 and `Std`. Rational runtime quantities are represented by integers
after clearing a common positive denominator; feasibility and nonnegativity are
checked in the runtime rather than inferred from unconstrained integer algebra.
The proof audit rejects extra axioms and proof escape hatches. Existing proof
sources are unchanged. This is **not a formal refinement proof of Python**, a
claim of human calibration, or a proof of ordinary stochastic population
persistence, institutional advantage, invasion resistance, or ESS.

The boundary is constant **delivered electricity**. Its generating equipment is
outside the model. No astronomical or stellar premise enters these results.
Industrial species have no modeled differences in chemical potential. Used
electricity is recorded once as heat; this is a declared abstraction, not a full
thermochemical proof. Ecological production remains a separate named influx.

## Theorems and executable correspondence

| Lean theorem | Runtime correspondence / interpretation |
|---|---|
| `transferConserves`, `yieldResidue` | `quote_plan` debits source stocks and credits products plus dispersed/inaccessible residues. Exact Fraction test uses input 7/9, yield 2/3, inaccessible share 3/5: outputs 14/27, 14/135 and 7/45 sum exactly to 7/9. |
| `storageDispatch` | `begin_tick`, accepted process debit, `end_tick`: initial storage + delivered = used + spilled + next storage. The runtime checks the cumulative identity after every accepted transaction and phase. |
| `heatDoesNotRequireMaterialLoss` | Positive process energy/heat is consistent with unchanged tracked material; heat must not be subtracted from material pools. |
| `losslessStationaryPools`, `stationaryForever` | Equal build, retirement and recycle flows at unit yields preserve the three pools, provided separately checked phase inventories, labor, food, energy and capacities suffice. Repeating a truly stationary transition preserves it at every horizon. |
| `cumulativeLeak`, `finiteStockServiceBound`, `excessiveLeakBlocksService`, `positiveLeakFinitePeriods` | Fixed irreversible loss per completed constant-service period accumulates. Finite stock then limits those periods or makes a declared minimum material service infeasible. This is conditional on positive fixed loss, finite initial stock and no replenishment/recovery of the inaccessible pool. It does not imply population extinction. |
| `foodBudget`, `sharedLabor`, `replacementBudget`, `uniformCohortFixed` | Matched food sinks, non-overlapping adult shifts, equal births/deaths, and a uniform finite age-vector shift are necessary bookkeeping ingredients of a constructed replacement control. Each alone is insufficient to establish joint feasibility. |

The finite-stock proof uses a **fixed absolute leak per fixed-service period**.
At constant throughput q with fixed inaccessible fraction ell > 0 this is
ell*q. It does not infer extinction from arbitrary positive time-varying losses.
Nor does it establish the geometric decay theorem for throughput proportional
to remaining stock; that is a different recurrence. Dispersed-but-recoverable
material is not interchangeable with the permanently inaccessible scenario pool.

## Resource-only fixed-point witness

`tests/test_circular_formal_bridge.py` executes the production transaction API
with one lifetime-one machine of mass 1, refined inventory 1 and scrap inventory
1. Each period operates and retires the old machine, builds its replacement and
recycles the pre-existing scrap. Thus no output is spent within its own phase.
Delivered energy 4 covers four energy-one activities; three labor shifts cover
build, collection and recycling (operation has zero extra industrial labor in
this synthetic fixture). Recipe capacity is 1 each, operation capacity 100;
one unit of equipment service is delivered. Incremental industrial food cost is
zero in this fixture, not a claim that workers need no baseline meals.

The full material stock vector, storage and equipment relative-age/owner/mass
signature return exactly after one period. Machine identifiers, absolute dates
and cumulative heat increase and are explicitly excluded from this physical
signature. All material pools remain bounded, virgin extraction is zero, and
heat grows by 4 each tick. Eight tested repetitions corroborate that executable
witness; the general Lean iteration lemma is conditional on a fixed transition
and does not certify all Python executions from this finite trace.

The resource-only witness does not supply food, births, maturation or care;
those must be verified jointly by the deterministic population control. No
claim about normal stochastic demography follows from this arithmetic witness.

## Commands

```sh
python3 -m unittest discover -s tests -p test_circular_formal_bridge.py -v
PATH=/tmp/lean-4.19.0-linux/bin:$PATH bash lean/check.sh
```

The `/tmp` prefix is the local pinned-toolchain location used during validation;
a normal installation can put the pinned Lean 4.19.0 binaries on `PATH` instead.

## Matched whole-worker reference bridge

`wholeWorkerReferenceBudget` and the bridge test independently check the
settled `validation.v14_controls.whole_worker_reference` arithmetic: one person
at each age 0–23, maturity 4, 20 adults partitioned into 14 harvesting shifts,
4 care shifts and 2 industrial shifts. Additional reproductive labor is
explicitly zero in this synthetic fixture. Gross harvest is 14×4 + 12 machine
service units = 68; its sinks are 14 effort + 48 maintenance meals + 4 birth
food + 2 fabrication food = 68. Growth 68 maintains biomass 144 and food 24.
Four unit-mass machines plus refined 1 and scrap 1 give bounded material 6;
recycling and fabrication consume 2 delivered electricity per period.
Equipment expiry offsets return to [1,2,3,4], and the uniform age-cohort
transition is stationary with one funded birth and one scheduled death.

The bridge invokes this reference for two actual periods and checks its
reported shifts, stocks, demographic counts, energy and relative machine ages.
The separate longer control record is not promoted to a proof of normal
`CircularRecruitmentWorld` births: its demographic events are separate
scheduled mechanisms. The separate actual-adapter check below now passes a
**bounded integrated replacement gate**, not an infinite-horizon stationarity
gate. The uniform-cohort theorem proves the abstract shift, not that ordinary
stochastic reproduction realizes an exact fixed point.

## Ecological production cap is not sustainable yield

For ordinary production constrained by G≤gcap, G≤K−B and G≤(a/b)B,
`ecologicalGrowthBound` proves (a+b)G≤aK after clearing denominators.
Consequently G≤min(gcap,aK/(a+b)); increasing the configured production cap
alone cannot overcome low stock or remaining-capacity constraints. The exact
control point K=500, B=400, a/b=1/5, gcap=120 produces **80**, not 120;
harvesting 80 leaves biomass 400. This is a production arithmetic fact, not
proof that an entire population budget can be funded at that point.

## Actual-adapter gate outcome (separate from the stationary reference)

The corrected, predeclared seed-0, 120-tick `coupled_control.run_case` cases
**pass the bounded integrated replacement and resource-coupling check**.
Both positive arms (fertility probability 1 or 0.65, delivered energy 2) retain
72 people on every tick, with 360 ordinary paid births, 360 age-only deaths
and all 360 site plans committed. Each positive arm charges industrial energy
720 and process food 720, with zero virgin extraction and conserved industrial
mass 18. Births, aging and mating use ordinary population mechanisms rather
than the separate reference's scheduled demographic events.

Initial aggregate edible food is 564; the positive arms finish at 675 and 693.
Across ticks 96 to 120, food increases by 18 and 24 while biomass decreases by
4, yielding combined food-plus-biomass increases of 14 and 20. These observed
windows are not funded solely by net drawdown of the initial combined buffer.
They do not establish an infinite-horizon invariant, exact periodic resource
recurrence, stationary distribution, or independence from favorable startup
conditions. **The strong fixed-point premise for ordinary demography remains
unproved**, so the abstract stationarity theorem must not be presented as a
proof of these stochastic trajectories.

With energy reduced to 1, all 120 tick plans reject for energy and no industrial
plans commit, yet population stays 72 with 360 births and 360 age deaths.
Rejected plans release industrial and care reservations, allowing base harvest
to sustain food production. This is a resource-feasibility negative control,
not a demographic-collapse negative or proof that machinery causes viability.
It is not evidence that energy scarcity helps in general.

The independent audit, `validation/v14_analysis/INDEPENDENT_ACTUAL_COUPLED_AUDIT.md`,
replays and verifies the bounded coupling, ordinary birth costs, named labor,
and exact food/material/energy ledgers. Important limits remain:

- The positive arms have 24 and 17 uncovered dependent child-ticks. Public food
  allocation supports survival, but the model does not enforce universal,
  indispensable child-level care time. Actual reserved parent-care shifts do
  not prove complete or biologically sufficient childcare.
- The former inherited ancestry `KeyError: 8` is resolved in the new adapter by a
  read-only, topologically validated initial-population ancestry boundary. Initial
  kin links remain unchanged; all three complete reports match an independent
  Fraction ancestry oracle without world/RNG mutation. Only `final_report` changes
  in same-case replays. This repairs reporting, not population dynamics. Prior
  source/logs and the failed-report evidence remain in
  `validation/v14_analysis/lineage_report_amendment/`.
- The probability-0.65 arm is a one-seed smoke case, not a survival-probability
  estimate. No ESS, empirical calibration or governance ranking follows. The
  128-world factorial remains unrun and needs separate review and freezing.

### Current versus superseded evidence

Earlier outcomes of 70 and 63 people came from an invalid controller read that
inserted empty care assignments into a `defaultdict`, reserving unintended
extra shifts. Those attempted sources and outputs are preserved as
`*_empty_care_attempt`; they are not the intended-fixture results or independent
replicates. The corrected controller uses a non-mutating lookup, with the same
parameters, seed and horizon. A separate initial-snapshot alias was corrected
by deep-copying groups and hashing before stepping; all non-initial outputs
were verified unchanged. The final empty-care adapter guard also leaves all
three corrected outputs byte-identical. Prior attempts and parity evidence
remain recorded in `validation/v14_controls/COUPLED_RESULTS.md` and the
independent audit. Current complete-report outputs are under
`validation/v14_controls/coupled_results_lineage_report/`; the earlier
`coupled_results/` and guard-era outputs remain preserved. Exact reporting-only
parity is recorded in `COUPLED_LINEAGE_PARITY_CHECK.json`.
