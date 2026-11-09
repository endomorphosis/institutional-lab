# Two owners competing for one shared exit destination

Earlier institutional scenarios held each owner's external exit capacity fixed.
This separate finite game instead clears one destination capacity simultaneously
across both owners. It does not force the resulting asymmetric game into the
symmetric Moran model, nor change prior defaults or reports.

## Exact API

`evaluate_shared_exit(residents, capacity=1, extraction_gains=(40,40))` takes
1..12 records, with both owners represented. Each record has exactly:

- `id`: unique ASCII alphanumeric/underscore/hyphen identifier, length 1..64;
- `owner`: integer 0 or 1;
- `owner_pv`: nonnegative exact integer/Fraction;
- `affordable`, `demand_H`, `demand_D`: booleans, with H demand nested in D;
- `priority`: unique integer 0..1000000; smaller means higher priority.

Capacity is an integer 0..12, not a separately reusable allotment per owner.
All four joint policy profiles HH/HD/DH/DD are evaluated. Affordable willing
requests from both cohorts are ranked globally once. The first `capacity`
residents leave, each at most once. Input iteration order has no effect. The
same resident values, priorities and affordability apply in every counterfactual.

Policies are simultaneous. Exits precede future receipts. Owner i's payoff is
`baseline cohort expected PV − selected own residents' PV + gain_i if D`.
Baseline includes affordable and unaffordable residents. Immediate gain is
separate from retained future NET receipts; there is no second discount,
replacement receipt or resident-welfare inference from owner PV.

Best responses and pure Nash profiles use actual unilateral counterfactual
payoff comparisons, not raw lost PV. All ties are retained; there may be multiple
or no pure equilibria. Per-profile unilateral switch gains show these comparisons.
H-willing residents are supported, so common low-policy losses need not be zero.
Input fractions are capped at 2048 bits, derived results at 12000 bits; work is
bounded by twelve residents and four policy profiles. Invalid schemas, bool-as-
integer inputs, negative values, duplicate IDs/priorities and nonnested demand
are rejected before allocation. Inputs are detached and unmodified.

## Transparent synthetic competition example

The runner uses the existing exact January 2022–December 2023 pooled CPS core to calculate
12-period discounted expected owner receipts (net state rewards 6/1/2, discount
19/20). There are **two indivisible synthetic residents**, not a normalized
1000-person cohort:

| Resident | Owner | State PV | Priority | Demand |
|---|---:|---:|---:|---|
|o0_U|0|about 34.169|0|D only|
|o1_E|1|about 46.622|1|D only|

Both are affordable by explicit assumption; each owner has immediate gain 40.
These fiscal rewards, gains, ownership, affordability, demand and priority are
**not estimated**. SHED is not used and no SHED-margin calibration is implied.
Only the labor transition fit has the retained empirical-source provenance.
The same matrix is transported to this synthetic cohort as an explicit assumption.

With one shared slot, owner 0's D request crowds out owner 1's D request. Under DD,
only o0_U leaves. Owner 1 can extract without losing its resident because another
owner has consumed the common destination slot. The unique pure Nash profile
is DD. With two shared slots, owner 1's own D action loses a resident valued above
its gain 40, while owner 0's loss is below 40: the unique pure profile becomes DH.
The contrast isolates cross-owner crowding, not repeated use of a slot or a
change in individual preferences. This is a conditional game result, not a
recommendation or causal claim about real institutions.

Units are stipulated currency PV/gains and integer-person slots. The labor PV
is an expected receipt, not a realized fiscal trajectory. Affordable willing
exits are assumed permitted, with no additional legal/informational barriers.
There is no jointly observed CPS/SHED/ownership distribution, destination welfare,
arrival fiscal value, endogenous priority, calendar-time calibration or
whole-society validation.

## Reproduction

```
python -m empirical.v24.shared_exit_game --output /tmp/shared-exit.json
python -m unittest discover -s tests -p test_shared_exit_game.py
```

Retained report: `validation/shared_exit_game/stress_assessment.json`.
The runner verifies retained CPS sources, records exact fit/PV/fixture hashes,
refuses overwrite and input-tree output paths. Tests independently enumerate
eligible subsets and counterfactual best responses, check shared-capacity
conservation, H-demand/unaffordable baselines, ties, permutation invariance,
immutable inputs, malformed/bounded inputs and report/CLI reproduction. No
historical defaults, sources, reports or Lean results are changed.
