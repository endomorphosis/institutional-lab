# When a loss of tax capacity reaches the budget

An exit test should not treat a smaller tax base, a higher tax rate, an
unfunded budget, and a change in the ruler's incentives as the same
outcome. The [lagged local-rate test](LAGGED_LOCAL_RATE.md) holds the
target levy fixed. This assay asks when that target is no longer
supportable with a **hypothetical** local rate ceiling.

With retained taxable capacity B, distribution capacity D, prior local
rate r, and a maximum modeled local rate c, the supported levy cannot
exceed H = c × B + r × D. A target L is fully supported if H ≥ L.
Starting from baseline headroom H − L, a loss in the two bases lowers H
by c × local capacity lost + r × distribution capacity lost. The funding
gap is the amount by which this weighted loss exceeds headroom, or zero
if it does not. Lean verifies this threshold and the split between a
reserve draw and the remainder. The implementation uses exact rational
arithmetic and rejects combinations that would require a negative
local levy to hit the target.

## Matched results

[Minnesota's ordinary apportionment and tax-rate rules](https://www.revisor.mn.gov/statutes/2026/cite/473F.08)
supply the levy arithmetic. [House Research's hypothetical Pleasantville,
steps 7 and 10](https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=12)
supplies $8 million in targeted levy, $20 million in retained capacity,
$3.6 million in distribution capacity, and a 35% prior local rate.
The 35% (or 36%) **ceiling** in the cases below is a new model assumption,
not a Minnesota restriction and not an observed policy preference.

| Case | Supported target or shortfall |
| --- | --- |
| Starting case at a 35% ceiling | 33.7% local rate covers the target; $260,000 headroom. |
| Distribution capacity falls to $3m | The local rate can rise to 34.75% and preserve the full levy; $50,000 headroom. |
| Retained capacity also falls to $19.8m | At the same 35% ceiling, the maximum levy falls to $7.98m; $20,000 gap. |
| Same combined loss, but a 36% ceiling | The full $8m is supportable without reserves. |
| Same combined loss at 35%, with $30,000 in unrestricted reserves | First gap is fully covered, with $10,000 left. A second identical gap leaves $10,000 unfunded without replenishment. |

The last line repeats the same inputs to isolate reserve depletion; it
is not a second-year forecast. The prior rate would generally change
over time. The assay does not model actual cash collections or dates,
borrowing, external aid, or which services would be cut. An unfunded
target under this budget rule is not a prediction of an actual cut.
Nor is crossing the threshold enough to infer deterrence: that would
require evidence that a decision-maker expected the loss and valued
avoiding it. The test separates one fiscal pathway through which exit
could create pressure from cases in which taxes or reserves absorb it.

Replay: `python -m empirical.regional_tax_base.levy_ceiling_exit`.

An actual cap can apply at a finer level than the jurisdiction.
See [Oregon parcel compression](OREGON_PARCEL_COMPRESSION.md) for the result
of applying limits parcel by parcel when levies overlap.

[Fixed-target levy support under typed exit routing](ROUTED_LEVY_SUPPORT.md)
compares the supported levy across matched route assignments, including when
the restraint baseline already cannot meet the target.
