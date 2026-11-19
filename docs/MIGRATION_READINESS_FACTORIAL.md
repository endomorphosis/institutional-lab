# Capacity and funded readiness: a same-phase factorial

The prior capacity-only intervention changed no completed moves. This experiment
separately varies receiving seats, public treasury stock and private readiness
using the actual integrated migration phase. It is an eight-arm (2×2×2) test on
each of 48 identical baseline-path phase openings, not a change to defaults or a
new forecast of future migration.

Run `python3 -m institutional_lab.migration_readiness_factorial`. The retained
report is compact: actual move lists, counts, first-rejection counts, grant lists,
factorial differences and hashes of full request/closing-state traces. Full
request rows are generated in memory and hashed, not duplicated in the report.

## Three explicit interventions

1. **Capacity:** 32 versus 36 seats at every receiving site, during this migration
   phase only. No costs of constructing seats or later population effects are
   modeled.
2. **Public readiness:** top each of the three treasury accounts up to
   `treasury_reserve + governance_food + admission_meal_reserve × living_people`.
   The global living count is fixed at phase opening. This conservative common
   floor can cover all currently living people's buffer shortfalls at a site;
   it is deliberately not a minimal applicant-specific subsidy. It is fixed
   across the private-grant toggle, so public grant amounts are identical across
   private arms and across capacity arms at the same opening state.
3. **Private readiness:** top every living person's food up to their own arrival
   meal reserve, plus one adult transport fee for adults. This includes people
   who never apply and dependent/orphan children; it is not targeted using future
   acceptance. It changes actual owned food, not the payment or admission rules.

These are **exogenous free endowments**, not a funded policy selected by an
agent, an internally feasible redistribution, a loan or a production increase.
For each branch, `fund` computes the grant amounts before mutation, endows an
explicit outside-source account by that total, and records every source-to-bank
or source-to-person transfer in a separate balanced adapter journal. Its hash,
recipient amounts, inventory before/after and conservation baseline before/after
are retained. The outside source ends at zero. The world conservation
`initial_inventory` is rebased upward by exactly the declared endowment; this
is explicit intervention accounting, not a claim the funds existed at simulation
initialization. Growth, harvest, equipment and historical receipts are unchanged.

The engine's stock conservation checks run after the grant and after migration.
Within the phase, total food loss must equal actual transport expenditure. Grants
are not transport expenses: unspent balances remain private or public stock.
No social opportunity cost, debt repayment or financing tax is modeled.

## What remains fixed and what can respond

All arms share people, households, observed preferences, governance history,
processing order and RNG state before the intervention. Preference observations
are not rewritten to make grants look like prior earnings. A new bank balance
does **not** retroactively fund the already-recorded governance service; an
unfunded origin/destination can still block a request. Barriers, household
membership, strict preference advantage, fees and arrival checks still execute.

Earlier successful moves can change later requests, available seats, authority
or destinations. These endogenous within-phase consequences are part of the
intervention, not held fixed after assignment. Added movers, lost movers and
changed destinations are retained separately; extra aggregate moves do not mean
every original mover benefits. Both branches consume no RNG draws during this
phase, which is checked for every arm.

Only the unmodified baseline world continues to the next tick. All grant/capacity
branches terminate after migration. Thus sums below collect effects and grants
across separate baseline-conditioned experiments; they are **not** a persistent
policy trajectory, its cumulative budget, unique migrants or independent samples.

## Retained results across the 48 phase openings

| Extra seats | Public grant | Private grant | Household moves | Person-moves | Public food injected | Private food injected |
|---|---|---|---:|---:|---:|---:|
| no | no | no | 63 | 83 | 0 | 0 |
| no | no | yes | 161 | 212 | 0 | 2,964 |
| no | yes | no | 136 | 167 | 11,011 | 0 |
| no | yes | yes | 451 | 524 | 11,011 | 2,964 |
| yes | no | no | 63 | 83 | 0 | 0 |
| yes | no | yes | 216 | 282 | 0 | 2,964 |
| yes | yes | no | 143 | 174 | 11,011 | 0 |
| yes | yes | yes | 503 | 585 | 11,011 | 2,964 |

Each accepted household pays one unit in these retained paths, so transport
expenditure equals the household-move column. Capacity's person-move difference
is 0 without either grant, 70 with private readiness only, 7 with public readiness
only, and 61 with both. This establishes complementarity in some conditional
comparisons, not universal superadditivity: the three-way finite difference is
61 - 70 - 7 + 0 = -16. The report provides every conditional main difference and
the alternating-sum three-way interaction separately for household moves,
person-moves and transport food.

Substitutions are real: the private-only, baseline-capacity arms add moves but
lose eight baseline mover events and switch sixteen common movers' destinations.
With both grants and extra seats, four baseline mover events are lost and
twenty-six common movers change destination. These event counts can include the
same person at different baseline-conditioned phases. No welfare sign follows
from receiving or losing a move in this model.

## Verification and boundaries

Tests check that only the listed food accounts change during grants, inventory
and declared source totals reconcile, observations/resources/RNG and prior funded
governance remain unchanged, baseline tick reports match the ordinary engine,
and both no-grant arms exactly reproduce the earlier capacity experiment.
An independent arithmetic fixture checks all conditional contrasts and the
three-way sign convention. The retained report is reproduced in full.

This is a within-model intervention on explicitly supplied endowments, not an
empirical estimate of migration finance or evidence for a ruler's revenue-loss
threshold. It does not identify minimum assistance, optimal targeting, financing
costs, general-equilibrium effects, persistent demographics or institutional
superiority. No conditions are silently waived, and no static matching/Lean
refinement claim is made.

[A persistent finite-escrow policy](BUDGETED_MIGRATION_POLICY.md) now follows
baseline and assisted worlds across twelve ticks, with a fixed outside budget,
release caps, unused-balance accounting and endogenous future trajectories.
It does not reinterpret these separate phase interventions as a persistent path.
