# Persistent readiness assistance from a finite external escrow

This test moves beyond separate one-phase endowments. Each paired world starts
with the same people, resources and independently cloned RNG streams. One has
no assistance; the other receives an outside escrow of 120 food units, releasing
at most 20 per tick for twelve ticks. These budget and release limits were
chosen before inspecting the outcomes, not optimized against them. The four
inherited cases are abundant/constrained environments and seeds 0 and 1 at one
fixed initial regime placement. Simulator defaults are unchanged.

Run `python3 -m institutional_lab.budgeted_migration_policy`. The retained report
contains each release and recipient, remaining escrow, journal hash, per-tick
population/meal/stock trajectories and final accounting/outcomes. It preserves
baseline observation hashes from the prior unassisted simulator audit.

## Exact allocation rule and budget boundary

Immediately before each migration phase, allocate up to the smaller of 20 and
the remaining escrow:

1. In ascending PID order, top living people's private food up to their arrival
   meal reserve plus one adult transport fee for adults. Partial top-ups are
   allowed when the release limit is exhausted. This prioritizes older IDs,
   including founders over later entrants; it is not an equal or random lottery.
2. Use any remaining release allowance to top public banks toward
   `treasury_reserve + governance_food + admission_meal_reserve × living_people`.
   Visit sites in cyclic tick-dependent order. A bank can absorb the remaining
   allowance before another gets any; the rule is not an optimized allocation.
3. Unallocated food stays in escrow. Never replenish the escrow, borrow future
   harvest, or restart the budget on a new tick.

Each release debits the actual finite external account in a separate exact
journal and credits only the listed food accounts. The world's conservation
initial inventory is rebased by **released** food, not the whole outside budget.
At every closing tick the runner checks:

`world food + cumulative outflows + unused escrow = original world food + cumulative growth + initial outside budget`.

The release journal reconciles every recipient and remaining source balance.
All ordinary world conservation checks also run. Escrow is outside the model's
usable food until released. Released but unspent food remains private/public
stock; transport spending is separately reported, not confused with grants.

The 120 units are a free exogenous resource. There is no self-financing,
repayment, crowd-out or opportunity-cost model. No claim is made that another
institution could supply these funds without a loss elsewhere. Budget0 is an
identity control; a short high-budget control verifies unused escrow remains,
and a one-unit control verifies exhaustion never triggers a refill.

## Persistent feedback, not matched future shocks

The actual migration rule still checks observed preference, funded governance,
capacity, household membership, transport and arrival readiness. Grants do not
retroactively fund a governance service or waive any check. They do not alter the observation rows copied into the current migration
decision snapshot, so they do not rewrite the current preference evidence. Final observations record actual end-of-tick private stock
changes, including subsidies and transport debits. These grant-induced stock
changes can enter **later** migration scores. They are not production receipts.

Both worlds continue through later politics, reproduction, deaths, production
and migration. The histories become endogenous and can diverge. All ten RNG
streams start identically but their closing states first differ at tick 2 in
all four retained pairs. This is continuous-stream pairing, not synchronized
person-level random shocks after divergence. Results describe these seeded
model trajectories, not statistical confidence or independent treatment samples.

## Retained outcomes: assisted minus baseline

| Environment / seed | Person-moves | Founder meals | Surviving founders | All-person meals | Final living people |
|---|---:|---:|---:|---:|---:|
| abundant / 0 | +11 | -33 | -5 | -16 | -6 |
| abundant / 1 | +27 | +93 | +13 | +124 | +21 |
| constrained / 0 | +16 | +51 | -2 | +51 | -4 |
| constrained / 1 | +4 | +27 | -1 | +45 | -2 |

All assisted arms spend the full 120-unit escrow, 20 each at ticks 1–6 and zero
thereafter. Private/public shares are respectively 92/28, 99/21, 93/27 and 103/17.
Unused escrow at tick 12 is zero. The baseline spends zero assistance.

More movement is not uniformly associated with more nutrition or survival.
In abundant seed 0, person-moves rise while founder meals and founder survival
fall. In both constrained cases founder meals rise while founder survival falls.
The intervention includes direct food assistance and all later state changes;
these differences do not identify migration as a mediator or prove the cause
of any particular death. No aggregate welfare sign is assigned.

Founder meals count actual consumption, including death-tick meals, for the
fixed initial cohort and twelve-tick denominator; post-death opportunities remain
in that denominator. Survivor-selected and exposed-person rates are separate
fields. All-person totals include later births, whose identities are not assumed
matched between arms. Final inventories differ with production, consumption and
outflows; stock alone is not welfare, and grants must not be mistaken for net
social gains.

## Verification and limits

Tests cover zero-budget ordinary-engine/report/RNG identity, identical-zero-arm
pairing, release caps, unused escrow, exhausted-budget no-refill behavior, actual
stock-change observation semantics, all release/account identities and retained
report reproduction. Every tick verifies combined world-plus-escrow conservation.

This is one predeclared deterministic assistance rule and one finite budget in
four synthetic seeded cases. It is not an optimal financing policy, an empirical
estimate, a household utility model, a causal decomposition of movement effects,
a welfare ranking or a test of ruler revenue losses. The earlier one-phase
factorial remains a different estimand and is not overwritten.

[A same-budget active allocation comparator](BUDGET_ALLOCATION_COMPARATOR.md)
now replaces readiness targeting with lowest-private-stock allocation, verifies
matched actual release dates, and compares persistent fixed-cohort outcomes
without treating the alternative as forced nutrition or a migration-only effect.
