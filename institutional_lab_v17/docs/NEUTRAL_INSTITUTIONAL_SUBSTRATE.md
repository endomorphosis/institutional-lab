# v0.17 neutral institutional-mechanism substrate

**Preparation and neutral controls only. No political comparison, branch search,
held-out mechanism run, or Yarvin verdict.** This separate tree starts from the
frozen v16 source. The v16 physical-headroom gate does not validate these new
allocation, birth, ownership or migration rules. Historical engines are unchanged;
only the new opt-in subclass uses these mechanisms.

## Implemented boundary

`institutional_mechanisms.py` supplies `InstitutionalMechanismWorld`,
`MechanismConfig`, the disabled-path `institutional_world` factory, and bank-first
opening funding. `claims_finance.py` supplies exact claim/settlement/objective
helpers; `household_migration.py` supplies actual funded movement and admission.
`validation/v17_mechanisms/common_fixture.py` initializes three identical neutral
sites with the same service5 machinery, delivered energy4, initial72 people, food,
biomass and material as v16. Local capacity26 adds seats, not physical resources.
The optional global ordinary-birth ceiling72 is an explicit population-control
constraint; `None` selects natural local-capacity limits. Neither is calibrated
human fertility. Scope N nutrition-only child survival remains unchanged.

Only common announced actions `rebate in {0,1,2}` and boolean first-action diversion
are executed. There is no policy selector, optimization, branch cache, subjective
regime honesty probability, political productivity bonus or institutional copying.
The substrate is restricted to the declared fixed-cooperation fixture. Private
defection and its ownership/tax revenue attribution require a separate extension.

## Real timing and ledgers

The subclass replaces the inherited `_govern`, automatic legacy share estates and
institutional-copying hook. Legacy exit and monitoring are explicitly disabled in
configuration. Old controller/holdings/proxy-score report fields are inert historical
fields, **not** current ownership or owner return.

1. Opening physical orders pay actual governance/industry food before harvest.
   The physical candidate menu is unchanged; finance is explicitly changed to
   bank first, then actual local above-meal private funds. Private fallback payers
   and issuer contributions are recorded. No food escrow can fund these orders.
2. Actual net harvest enters the bank. A common rotating allocator transfers only
   each person's shortfall to meal2. Actual costed parental care then runs.
3. Normal meals, aging and death run unchanged. The normal dead person's residual
   food still goes to the bank; an explicit estate receipt is **not operating income**.
   Claim succession runs separately after mortality, before birth funding.
4. Ordinary matching/bond eligibility remains inherited. Eligible formed pairs
   receive a fixed rotating site/pair opportunity order. At most one allowance
   opportunity per available local/global birth slot is funded: only each selected
   parent's actual shortfall to contribution2, at most4 total, from the real bank.
   Ordinary fertility draws, parent debits, inheritance and capacity checks still
   determine births. Failed grants remain actual personal food; they are not
   silently reclaimed as bank residual. The copied ordinary birth body is tested
   against its inherited source after removing only declared hooks/order/quota.
5. After actual births, accrue the signed physical resource-surplus allowance
   below, then execute funded stipend, optional diversion, rebate and claim payout.
6. Migration occurs last. It changes next-tick labor/population and never reopens
   this tick's births. Actual movement outflows debit the origin allowance after
   settlement and may leave a signed loss carried forward.

Every actual personal credit/debit has a receipt: process/governance donations,
basic allocation, private food care, meals, estates, grants/births, transfers and
movement. Each completed tick reconciles each person's starting food plus credits
minus debits to ending food. Site-class observations use **opening-of-tick** group,
claimholder and executive status, not a retrospective label after succession or
migration. Stocks are not inferred by dividing aggregate wealth by a moving roster.

### No-capital-liquidation menu restriction

Available bank cash is not necessarily recurrent surplus. An uncapped first-tick
neutral diagnostic paid64 dividends/site because initial private food financed
meals and deceased people's food returned to the bank. That result is preserved
under `superseded_uncapped_development/`, with source hashes. It is not profit or
new food, and it is not pooled with the corrected controls.

The current common menu excludes capital liquidation through a **net physical
resource-surplus allowance**, not a claim of unrestricted corporate accounting:

```
A_i(0) = 0
pre-settlement A_i += actual net harvest_i
                      - actual resident meals_i - actual ordinary birth cost_i
                      - actual industrial food_i - actual governance food_i
payable = min(max(A_i, 0), max(bank_i - 4, 0))
A_i -= stipend + diversion + rebate + dividend block
post-settlement A_origin -= actual movement food
```

Net harvest already subtracts harvest effort: effort is never charged twice.
Opening stocks, physical estates, basic allocations, grants and other internal
transfers create no allowance. Actual resident consumption is charged regardless
of payer. Negative balances are not clipped; they must be recovered before more
discretionary allocation. The allowance is neither physical food, debt, a claim
payable, nor an asset added to inventory. Each ledger is independently reconciled.
The next-opening bank reserve4 and actual current liquidity independently constrain
payment. Root-approved initial parameter defaults are common to every future arm.

## Claims, distributions and objectives

Four immutable quarter-share slots start with four designated living local adults.
Slot identities/fractions persist when heirs merge. Succession is the nearest
living descendant generation, then lowest PID; **no unrelated local fallback**.
If no living descendant exists, the slot is dormant. A claim's departure does not
erase it and public equipment access is unaffected.

Food is integer. Only complete common-denominator proportional payout blocks are
allocated; a small rounding remainder stays uncommitted in the bank, not debt or
paid return. A dormant slot's part of an allocated block moves from bank into a
separate real-food escrow included exactly once in physical inventory. It cannot
be used for meals/industry or redistributed to other owners. Later valid succession
releases it to a living person's food; release is not charged to the allowance
again. Nonlocal beneficiaries receive actual cross-site bank-to-person transfers;
carrying cost is explicitly zero for everyone, not modeled transport infrastructure.

One executive stipend unit is paid first from both affordable cash and allowance.
A requested diversion takes at most one further real unit. Rebate is a TOTAL site
budget0/1/2, rotating equally by unit among nonexecutive custody households. Remaining
funded allowance/cash pays proportional claim blocks. Unfunded governance disables
discretionary settlement and observation/removal; it does not create free service.
The governance package remains one actual staff shift and2 extra activity food,
with direct governance energy/material0. Executive decision time is idealized
zero separately; paying overhead is not evidence of real institutional competence.

Effective detection is a declared boolean favorable-case assumption. Detected
actual diversion schedules removal next tick, not immediate death/confiscation.
A different eligible adult is selected by the common rotation; if none exists,
the office is vacant rather than immediately reappointing the removed person.
There is no lifetime ban or extra punishment: a later vacant-office selection can
again consider eligible former executives. This bounded rule is part of the
future incentive transitions, not an assumed honesty benefit.

Pure risk-neutral value helpers consume the SAME canonical receipts; they never
run forecasts. Defaults are horizon12 and discount19/20. Resident utility is actual
discounted consumption plus discounted terminal living personal food weighted1/4;
a dead person's terminal personal food is0. Stock weight0 is a no-new-transition
diagnostic. Owner asset return is actual issuer dividends/released escrow minus
that owner's explicit financing contribution to THAT issuer once. Slot cost
attribution is proportional only over the payer's slots in that issuer. Personal
meal/movement costs are not replicated over assets. Gross owner distributions,
issuer-net return and beneficiary consumption/stock change remain distinct.
Executive value counts actual stipend/diversion, not consumption again.

A designated dynastic SLOT's value is exactly one quarter of aggregate owner value
only under the stated equal receipt/cost/survival conditions. Merged heirs, dormant
slots or unequal actual financing can break that relation. Tests and formal lemmas
prove the conditional tie and a cost counterexample; no artificial three-way
political difference is created.

## Exit is an actual constrained mechanism

Custody is uniquely assigned each phase: each dependent's lowest-PID living adult
co-resident parent is guardian. The default household is that adult plus assigned
dependents; the other parent is **not** forced to move. This is not automatically
joint-parent family exit. Orphan children cannot apply alone. Custody and information
are snapshotted for the whole migration phase; moved IDs cannot move twice.

Trailing12 receipt observations estimate consumption and net stock accumulation
for matched claimholder/executive classes. For mixed households, sum each member's
own matched-class destination-minus-origin score, where score=consumption+stock
accumulation/4. Apply only if twelve times that sum exceeds movement food/4.
Missing comparable data gives no inferred advantage. No household rollout occurs.

`movement_fee_per_adult` is a nonnegative integer: default1, explicit0 supported.
At zero fee, arrival meal liquidity, funded governance, actual vacancies and the
physical admission check still apply, and observed advantage must remain strictly
positive. An actual move debits real household above-meal food, lists every person
and portable holding once, and leaves public biomass/equipment/treasuries in place.

Admission separates actual arrival liquidity and opening bank funding from a
conditional one-tick forecast. It quotes the real next resource snapshot, finite
public service/energy/material, care/governance/industry shifts and biomass-limited
cooperative net harvest. It reserves current vacancy and known next-tick age-expiry
birth allowances, without crediting their estates or removing their meals/work
from the conservative budget. The destination must still retain reserve4. This
is a bounded observed-cooperation check, not guaranteed future prosperity. All
capacity, labor, funding, access and matched-information rejections are retained.
Six nominal vacant seats do not imply a funded destination for every family.

## Neutral evidence and remaining work

Corrected seed0 controls use the identical rebate0/honest policy for12 ticks:

| Neutral condition | Final population | Real moves | Final signed allowances |
|---|---:|---:|---|
| Ceiling72, exit closed |72 (24/site)|0|2,2,2|
| No global ceiling, local26 |78 (26/site)|0|2,2,2|
| Ceiling72, exit enabled, fee1 |72 (24/site)|4 singleton moves,4 food cost|3,-6,3|

All36 site-ticks in each control fund governance and reconcile exact food,
material, energy, person-flow and allowance ledgers. The negative6 is retained,
not a successful positive-surplus result. Most attempted moves fail actual food or
capacity checks. A separate integrated unit control moves a funded guardian+child
using a declared conserved initial food reallocation; it does not prove that the
unmodified neutral trajectory supports broad family exit. Mandatory childcare and
long-run replacement under the new allocator are not established by12 ticks.

Full tests, independent audit and narrowly conditional Lean arithmetic are
engineering checks, not a mechanism outcome. The next shared first-decision branch
runner/cache, policy authorization, executive optimization, planning-stream freeze
and paired evaluation are separate work after parent gate review. Neither this
substrate nor the old v16 gate alone licenses a political conclusion.

### Root-requested120-tick development extension

After preserving the12-tick witnesses, six seed0 neutral120-tick cases were run:
fertility1/.65 crossed with closed ceiling72, open ceiling72, and natural local26.
[The retained results](../validation/v17_mechanisms/DEVELOPMENT_120TICK_RESULTS.md)
show actual post-initial harvesting and parenthood, all360/360 site-tick obligations
paid in each case, no starvation and exact ledgers. They also expose a genuine
limit: fertility.65/closed ceiling72 ends[26,25,20], and open.65 ends[22,24,24]
with signed allowances[-8,-88,-36]. The new allocator therefore does not inherit
the old per-site gate. These losses and local demographic competition are retained,
not tuned away. Escrow and failed migration remain separate from usable resources.
No held-out or political interpretation is licensed by these development cases.
