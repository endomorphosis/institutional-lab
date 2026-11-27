# Who bears the cost when exit works?

The [matched exit and oversight test](MATCHED_EXIT_OVERSIGHT.md)
found that directing credible oversight at the tight-exit state
reduces average harm to the origin cohort. It did not count effects
on people already living in the receiving jurisdictions. This follow-up
adds a transparent receiving-side burden and asks whether the conclusion
survives without raising total service capacity.

## Same admissions, two service-capacity maps

The original oversight assignment induces extraction only when B and C
can each accept 50 arrivals. The swapped assignment induces extraction
only when they can each accept 200. The states are equally likely.
Origin residents' expected total loss falls from 190,000 to 160,000
utility units under the swap. The two designs still have the same
extraction frequency and expected oversight resource cost.

A destination can admit someone without having ample service resources.
Give B and C a fixed combined 300 units of service headroom, distinct
from admission slots. Each destination's arrivals above its own
headroom impose a loss on its incumbent residents. An overload unit
costs a common, stipulated number of utility units on the same scale
as origin losses; below headroom, this added loss is zero. The already
counted movers remain in the origin cohort. No new destination loss
is assigned to them, and there is no double-counting of the separate
oversight resource ledger.

Hold the admissions and action choices fixed. In particular these new
costs do not alter residents' willingness to move, enforcement, or
the timing of an executive's choice. These are receiving-side incidence
assumptions, not estimated housing or public-service effects.

## The welfare ranking can flip

| Split of the same 300 headroom units | Additional expected overload under the swap | Combined resident loss, original → swapped at 500 per overload unit |
| --- | ---: | ---: |
| B 150, C 150 | 50 | 190,000 → 185,000 (5,000 less) |
| B 50, C 250 | 75 | 190,000 → 197,500 (7,500 more) |

Across all 301 integer splits, the swap increases expected receiving
overload by 50–75. Both endpoints are attainable. The swap saves
30,000 origin utility units, so an overload burden **below 400**
guarantees a strict reduction in combined resident loss, whatever the
split. A burden **above 600** guarantees a strict increase. The
endpoint burdens admit ties. At 500, the swap lowers combined loss
exactly when B has strictly more than 80 and less than 220 units of
headroom. There are 139 favorable splits, two ties and 160 unfavorable
splits; the counts do not assume a probability distribution over splits.

Lean proves the sharp headroom envelope, the split condition at 500,
and that pooling service capacity cannot increase excess load in the
absence of sharing frictions. The Python check independently accounts
for arrivals one by one for every split across six burden values.
This is not a proof that pooling is feasible, that summed welfare is
the only criterion, or that a favorable combined total makes host
residents better off. The original affordability anchor only measures
emergency savings. It supplies no evidence on these headroom or
burden assumptions, and neither comparison ranks actual regimes.

[Exact report](../validation/receiving_headroom_welfare/report.json):
`python -m validation.receiving_headroom_welfare.assay`.

[Partial-sharing follow-up](PARTIAL_SERVICE_SHARING.md): allow
bounded transfers of unused capacity and charge their actual cost.
