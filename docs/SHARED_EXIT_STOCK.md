# Actual relocation into a persistent destination stock

This separate ledger addresses a limitation of the earlier counterfactual game
and noisy revision model: they reused a fixed resident fixture. Here each selected
resident really leaves its origin roster once, occupies one destination slot,
and cannot return, reapply or be replaced. Existing models remain unchanged.

`simulate_stock(residents, destination_capacity=..., policies=[...])` accepts the
same exact resident schema as the shared game: unique ID, owner 0/1, fixed
nonnegative owner PV, boolean affordability and nested H/D demand, unique strict
priority. Empty initial populations, one-owner populations and depleted owner
rosters are valid. Up to 12 residents, capacity 0..12 and 100 explicit joint-policy
ticks are supported. Numeric booleans, malformed schedules, duplicate IDs or
priorities, nonnested demand and oversized exact fractions are rejected.

At each tick, both policies apply simultaneously to remaining origin residents.
Affordable willing applicants compete by global priority for **currently free**
slots. Destination occupants persist. Priority concerns contemporaneous
applicants only: a later higher-priority applicant cannot evict an existing
occupant. Input order has no effect and no owner can reuse another owner's slot.

The ledger retains new departure IDs, per-owner newly lost PV, cumulative lost
PV, remaining origin IDs and PV, occupied destination IDs and slot counts.
Initial resident count equals remaining origin residents plus destination
occupants. For each original owner, initial PV labels equal remaining plus
cumulative departed PV labels. This is an accounting identity over fixed labels,
**not destination benefit or actual cash-flow conservation**. Each departed
resident's label is debited once. PVs do not decay between ticks, no rewards
accrue, and extraction gains are neither paid nor repeatedly charged here.

## Irreversibility and path dependence

The runner reuses verified CPS-derived U/E expected owner PVs for two synthetic
residents, with the prior ownership/affordability/demand/priority assumptions.
SHED is not used. Compare destination capacities 1 and 2 under each identical
exogenous schedule:

- HH→DD→DD→HD→DD: with one slot, higher-priority owner 0 U occupies it.
- HD→DD→DD→HD→DD: owner 1 E requests earlier, so it occupies the single slot
  before owner 0 requests; subsequent DD cannot evict it or reuse the slot.
- With two slots both eventually relocate under either schedule.

Both schedules end DD yet can leave different origin populations and different
one-time owner PV losses. Repeated DD after filling creates no further losses.
This is a consequence of persistent capacity, not an endogenous equilibrium or
optimized policy. Affordability/demand/priority/ownership remain synthetic, not
identified joint CPS/SHED observations. Owner PV is not resident welfare.

## Bounds, provenance and tests

Individual exact values use the previous 2048-bit budget; aggregate results use
12000 bits. All inputs are validated before the trajectory. Snapshots are detached,
inputs immutable, and extending a schedule preserves its prior ledger prefix.
No replacements, arrivals, releases, fiscal destination process or time-calibrated
behavior is inferred. Ticks are abstract exogenous decision boundaries, not
calendar months. No causal regime or whole-society validity is claimed.

```
python -m empirical.v24.shared_exit_stock --output /tmp/stock.json
python -m unittest discover -s tests -p test_shared_exit_stock.py
```

Retained report: `validation/shared_exit_stock/stress_assessment.json`.
Verified source and upstream-game hashes link the fixed labor values. The CLI
refuses overwrite and empirical input-tree output. Tests independently replay
allocation and losses, verify conservation, no repeated resident/charge, capacity
competition, permutation/prefix invariance, empty/full/zero-tick cases, detached
history, input and aggregate bit budgets, and report reproduction. Historical
artifacts/defaults remain unchanged; no new empirical calibration or Lean proof.
