# An in-region move can shrink the tax pool

The [fixed-share comparison](REGIONAL_TAX_BASE_EXIT.md) assumed all
reassigned capacity remained eligible for sharing at the receiving
municipality. The historical contribution floor makes that condition
explicit: the same gross base can reappear inside the region without
fully replacing the capacity eligible for the pool.

[Minnesota Statutes §§473F.06](https://www.revisor.mn.gov/statutes/2026/cite/473F.06)
[and 473F.07](https://www.revisor.mn.gov/statutes/2026/cite/473F.07)
separate the certified excess of eligible prior-year commercial and
industrial tax capacity over a historical base from the 40% areawide
pool calculation. The model isolates the positive-part rule and holds
adjustments, shares, historical bases and timing fixed within each
counterfactual. It does not implement the full statute.

## Matched internal move

A starts 100 units above its historical base and loses those 100.
B gains exactly the same capacity. B starts `d` units below its own
historical base; the other member and the weights (3/8, 1/8, 1/2)
are unchanged. A contributes 40 less, but B adds only
`(2/5) × max(100 − d, 0)`. The pool therefore loses
`(2/5) × min(d,100)` and A loses the local 60 plus 3/8 of that
pool loss.

| Recipient shortfall | Pool loss | Origin loss | Meets synthetic 70 threshold? |
|---:|---:|---:|:---|
| 0 | 0 | 60 | No |
| 50 | 20 | 67.50 | No |
| 66 | 26.40 | 69.90 | No |
| 67 | 26.80 | 70.05 | Yes |
| 100 or more | 40 | 75 | Yes |

At 100 or more, the internal and external moves have the same
origin and pool losses, but **not** the same total regional usable
capacity. The internal move preserves the sum of the three member
allocations: B gains more unpooled capacity when it contributes
less, while C loses part of its distribution. The outside move
reduces combined regional capacity by 100. Lean verifies the
clipped calculation, conservation and exact integer cutoff; Python
replays both allocations. These are constructed witnesses, not
measured changes or payouts.

## Auditor check: use the right year's denominator

[Payable-2026 auditor Table V, Ramsey County](https://www.lmc.org/wp-content/uploads/documents/Fiscal-Disparities-Pay-2026-Table-V-Contribution-Tax-Capacity-for-Metro-Cities.pdf#page=6)
reports White Bear Town's adjusted prior-year capacity of $5,507,522
and base of $40,931. Their difference is $5,466,591. Forty percent
is $2,186,636.40, consistent with the published $2,186,636 rounded
to dollars. The reported contribution is about 58.60% of its
$3,731,374 **current-year** capacity. That ratio does not violate
the 40% rule because it uses a different denominator. The auditor
row is observed tax capacity, not a tax rate, levy, cash transfer
or empirical relocation effect.

For an exit-discipline test, record the destination's eligibility
relative to its own base, not just whether it is inside the fiscal
region. Fixed shares and aligned assessment inputs are assumptions,
not evidence of timing or a causal effect on governance.

Replay: `python -m empirical.regional_tax_base.contribution_floor`.

The [recertification follow-up](REGIONAL_RECERTIFICATION.md) examines
a separate assumption: how changing distribution weights after
certification can offset local capacity loss.
