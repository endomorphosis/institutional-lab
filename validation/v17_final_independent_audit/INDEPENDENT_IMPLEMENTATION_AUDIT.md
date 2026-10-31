# Independent v17 neutral substrate audit

## Status

The frozen four-file implementation checkpoint passes **19 independent tests in
normal and optimized Python**. This is a narrow accounting/API/neutral-transition
result, not a political assay authorization, an equilibrium result, or validation
of a new institution. Root subsequently requested six seed0 120-tick neutral
development checks; their replacement/shortfall review remains a separate pending
item. Existing 12-tick outputs are preserved.

Source/test hashes: `FINAL_TEST_FREEZE_WITH_FAMILY.json`; preceding 18-test freeze
is retained. Logs: `final19_normal.log`, `final19_optimized.log`. No v16 or earlier
source edits. The 35 inherited engine modules are unchanged; only inherited
`__init__.py` package version changes from0.16 to0.17. New implementation resides
in separate claims, migration and institutional-mechanism modules.

## Independent verification

- Disabled factory returns actual old CircularRecruitmentWorld and preserves
  complete instance/RNG state through five transitions. Enabled neutral allocation
  is deliberately different from old governance; it does not claim old parity.
- With the same implemented policy and seed0, political labels alone can be
  permuted without changing any state/RNG trajectory through six transitions,
  normalizing only the explicit regime labels. No different political objective
  was run.
- Twenty-four seed0 neutral ticks pass independently recomputed global food,
  individual transfer receipts, industrial mass, claim fractions, actual birth-ID
  events, worker exclusion and read-only report checks.
- Cumulative signed allowance obeys exactly:

  `sum(site balances) = gross harvest - all physical food outflows - discretionary allocations`.

  Net-harvest bookkeeping subtracts effort once. Initial food, mortality estates,
  ordinary transfers and escrow release do not become new earnings. Negative
  balances persist; liquid bank capital cannot erase them or authorize payouts.
  This is a synthetic net resource-surplus spending allowance, not corporate
  accounting profit or food inventory.
- Stipend, rebate, diversion, paid dividends and newly earmarked escrow consume
  allowance once. Escrow release consumes no second allowance. Bank liquidity and
  next-opening reserve4 constrain settlement separately.
- Ordinary matching/kin/nutrition/interval/fertility rules remain; the enabled path
  explicitly adds rotating opportunities, a ceiling and shortfall-only grants.
  A fertility0 unit has actual unused grants retained in private food, with no
  forced birth or recovery of that money as fictitious bank surplus.
- Claims preserve exact fractions and immutable slots, including merged heirs.
  Succession selects nearest-generation living descendants then PID, never an
  unrelated replacement. No heir creates a dormant slot and real separate food
  escrow; repeated settlement/release cannot spend it twice.
- Initial owner/dynast equal-share ordering is conditional, not a required result.
  Dormant payability can break gross proportionality; actual financing costs can
  break net proportionality. A moved multi-slot payer's actual financing debit is
  attributed once to its target issuer, then divided across that issuer's slots.
  Personal migration/meal costs do not reduce unrelated issuer asset returns.
- Actual canonical events feed utility helpers once. Personal-flow wrappers are
  not a second dividend or consumption receipt. Resident utility uses consumption
  plus terminal stock, not intermediate receipts again. Gross distributions,
  issuer-net asset returns and beneficiary welfare are distinct estimands.
- Funded detection removes an executive's role next tick, not their life or meal
  eligibility. A singleton candidate is not silently reappointed as its own
  successful removal replacement; the office can remain vacant.
- Custody uses one lowest-PID co-resident parent plus uniquely assigned dependents;
  no adult kin closure or forced second-parent move. An actual guardian+child unit
  moves with its real fee funded from existing holdings; the other parent,
  public biomass/equipment and ownership claims remain unchanged.
- Capacity and current arrival liquidity are real independent gates. A three-seat
  household cannot use two vacancies. The pure one-tick admission quote includes
  known next-tick age expiries as birth-cost liabilities without crediting their
  estates or dropping their meals. No projected harvest funds opening bills.
- Moving costs debit actual food and the origin's signed allowance after settlement,
  carrying any deficit forward. Fee0 is an explicit prospective assumption; it
  does not waive arrival food, capacity, administrative funding, or physical
  admission checks and does not create food. Duplicate moves are rejected.

## Replayed 12-tick neutral development evidence

`recheck_neutral_controls.py` independently replayed exactly the three existing
seed0 controls under optimized Python. Every tick's personal/global/surplus
identities and retained population, banks, private food, biomass and allowances
match (`neutral_controls_recheck.json`).

| Common policy case | Final population | Births / deaths | Actual moves | Final signed balances |
|---|---:|---:|---:|---|
| Closed, global72 ceiling |72|36 /36|0|2,2,2|
| Closed, no global ceiling |78|42 /36|0|2,2,2|
| Open, global72 ceiling |72|36 /36|4 singleton moves|3,-6,3|

All policies are the same rebate0/honest policy. Four real single-person moves are
not evidence of proprietor discipline or general family mobility. The family
movement unit uses explicit existing-food funding and a direct neutral application;
it establishes execution capability, not naturally occurring family exit. The
negative signed balance remains reported rather than clipped away.

## Findings fixed during development; prior evidence retained

1. Duplicate transfer metadata and inconsistent pending-removal representations
   were identified at the core/module boundary and corrected.
2. Actual receipt wrappers caused `owner_value(mechanism_events)` to raise
   `KeyError: amount` and could hide financing costs. The observed traceback and
   failed independent test remain retained. Canonical event-first classification
   now counts each actual event once, including a two-tick actual dividend stream.
3. Admission originally budgeted births from current vacancies only, missing
   known age-limit replacement opportunities. It now reserves those liabilities.
4. Singleton removal originally risked immediate reappointment; now a real vacancy
   remains if no distinct eligible successor exists.
5. Startup cash/estate availability was not operating surplus. Root authorized a
   signed spending cap; old uncapped startup payouts remain development provenance,
   not recurrent-profit evidence. No attempt was erased or relabeled a success.
6. One audit test initially demanded a specific rejection-code priority for a
   repeat move. Both custody and moved-ID gates correctly reject; the assertion
   now checks rejection and no state mutation. Its earlier failure is retained.

## Remaining scope/gates

- No shared branch table, optimal policy choice, owner-versus-resident contest,
  stochastic holdout, adoption process or ESS claim is implemented/authorized by
  these tests. Root owns any subsequent freeze and interpretation.
- Current surplus attribution requires observed cooperative production and fails
  closed on private harvest; it is not a general private-property/tax framework.
- Child survival remains nutrition-based Scope N, not mandatory childcare-time
  biology. One-tick admission and trailing class observations are bounded common
  heuristics, not guaranteed future household welfare or perfect forecasts.
- Historical private-food estates still go to the bank; claim succession does not
  introduce private inheritance of those food holdings. Movement and observed
  accumulation follow actual person receipts, with opening-of-tick class labels.
- The 120-tick generation/shortfall review must be reported before declaring
  neutral replacement feasibility. A later political first-decision assay still
  requires root review and a separate immutable matrix/source freeze.

## Completed 120-tick follow-up

See `DEVELOPMENT120_AUDIT.md`: all six development cells,720 retained ticks, independently audited. The previously pending bounded neutral replacement gate is now satisfied within the stated nutrition-based biology and seed0 scope; no political/holdout freeze is implied.
