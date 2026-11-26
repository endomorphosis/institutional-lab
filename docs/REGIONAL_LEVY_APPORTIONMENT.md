# Regional levy apportionment: tax capacity is not cash

The [recertification example](REGIONAL_RECERTIFICATION.md) changes the capacity
allocated to a place. To interpret this as an exit penalty, keep four quantities
separate: distribution tax capacity, the preceding local tax rate, the current
certified levy, and subsequent collections/settlement. Under the standard rule in
[Minnesota Statutes §473F.08 subd. 3(a)–(b)](https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.3),
the first two multiply to the areawide component; the local component is the
current certified levy less that amount. Use the previous year's **local** rate,
not the regionwide rate and not the current local rate.

## Controlled comparison

[Minnesota House Research's hypothetical Pleasantville, steps 7 and 10](https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=11)
uses $3.6 million in distribution capacity and a prior local rate of 35%:
$1.26 million areawide and $6.74 million local from an $8 million certified levy.
Reducing capacity to $3 million at the same rate and certified levy shifts
$210,000 **from the areawide component to the local component**; it does not
reduce the certified levy by $210,000. It does not follow that who pays, actual
collections, or service capacity stay the same. Substituting the example's
current-year 33.7% rate at the original capacity would understate the areawide
component by $46,800. This is a negative control, not a solved rate under the
counterfactual.

Lean proves exact component conservation, the offset under a fixed certified
levy, rank preservation under a shared strictly positive rate, and the signed
error from substituting another rate. It works in integer units scaled by a
common denominator, before rounding. These are accounting identities and
conditional statements, not proofs about policy adjustment, collections, or
leadership. The replay does not clamp the residual, infer rate-setting behavior,
handle special adjustments or multi-part rows, or imply a negative residual is
legally or administratively permitted.

## Preliminary payable 2027 check

In [Dakota County's municipal Table VIII, PDF page 4](https://www.lmc.org/wp-content/uploads/documents/Fiscal-Disparities-Pay-2027-Table-VIII-Distribution-Levy-for-Metro-Cities.pdf#page=4),
Farmington has 43,087 more distribution capacity than Hastings, but
Hastings has $447,214 more preliminary areawide levy. Their printed prior local
rates are 51.62847% and 60.13581%, respectively. The exact products from the
printed rates round to the three published levies (including Hampton City);
the report retains each sub-dollar residual rather than claiming the published
numbers are unrounded. It does not infer the source's universal rounding rule
from three rows or use county/special-district entries as municipal rates.
The table does not supply these municipalities' total certified levies or
actual cash receipts. This is a descriptive rank reversal and check of the
accounting method, not evidence that relocation caused a revenue change or that
one regime reacts more strongly to exit.

Replay: `python -m empirical.regional_tax_base.levy_apportionment`.

See [regional rate spillovers](REGIONAL_RATE_SPILLOVER.md) for how changes
in distribution levies feed back into the shared tax rate even when the
regional pool of capacity stays fixed.
