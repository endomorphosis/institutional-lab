# Which departures does accountability actually prevent?

Matching the average private cost of extracting does not necessarily
match resident outcomes, even when the executive extracts just as often.
In this three-jurisdiction experiment the difference is **where** the
institution deters extraction: in the world with few alternatives or
in the world where residents are better able to leave.

## Same residents, different accountability channels

Jurisdiction A has 1,000 normalized adult-equivalents. B and C are
passive destinations with 50 slots each in the tight world or 200 each
in the roomy world. The worlds are equally likely, and the executive
observes the world before choosing. The [existing exit
assay](../institutional_lab/empirical_exit_game.py) transports the
[Federal Reserve's 2024 savings-response bins, table 22](https://www.federalreserve.gov/publications/2025-economic-well-being-of-us-households-in-2024-savings-and-investments.htm)
into a conditional affordability envelope: at a $500 moving cost,
680–695 of the normalized adults can pay under the transport
assumption and the source's table rounding. That is not an observed
migration rate or a survey confidence interval. Both worlds exhaust
their assumed slots after extraction, and no one wants to move under
restraint. Allocation, valuation, and each state's probability are
common across institutions.

Residents get 1,200 utility units under restraint. Extraction leaves
a stayer at 800 and a mover at 1,000 net of moving cost. Each departure
costs the residual owner two modeled payoff units. Extraction pays
the executive an immediate 500 in both channels. The oversight
channel replaces the private residual claim with a nominal 1,000
penalty; it does not also charge the executive for forgone receipts.
Oversight detects extraction with probability .8, never penalizes
restraint, and implements a detected penalty with probability .25
or 1, depending on the stipulated world. Each oversight assignment
commits 20 resource units to monitoring and must reserve another 25
to be able to implement. A detection with no implementation funds
carries no penalty. All of these oversight inputs are synthetic.

## Same average deterrent, different residents left exposed

| Accountability channel | Tight / roomy private cost of extraction | Extraction rate | Mean loss per origin adult | Mean moves | Mean affordable applicants denied a slot |
| --- | ---: | ---: | ---: | ---: | ---: |
| Residual ownership | 200 / 800 | 50% | 190 | 50 | 290–297.5 |
| Oversight, same state assignment | 200 / 800 | 50% | 190 | 50 | 290–297.5 |
| Oversight, swapped state assignment | 800 / 200 | 50% | 160 | 200 | 140–147.5 |
| Swapped oversight, budget 44 instead of 45 | 0 / 0 | 100% | 350 | 250 | 430–445 |

The funded channels have the same mean private consequence (500)
*if extraction were attempted in both worlds*. They also deter
exactly one world each; none selects an action at a tie. State-aligned
oversight and ownership make identical strict choices. Swapping
implementation probabilities changes only which state is protected.
The two funded oversight designs even have the same expected resource
use at their chosen actions (22.5), because in either case the executive
extracts only where implementation is less likely. The funding
shortfall still allows detection but eliminates actual penalties.
Monitoring resource use is reported separately, not assigned to
residents or subtracted from the utility column.

Lean verifies that swapping the two costs preserves their sum while
switching the strict choices, that additional moves strictly reduce
origin-cohort harm when moving recovers utility, and that the budget
may cover monitoring without covering the response. Tests recount the
cohort from individual utility assignments and check the funding
rules separately. The comparison does not value effects on existing
residents of B or C, assume that observed audits cause removal,
identify a full equilibrium, or rank actual regimes. It shows why a
matched comparison needs joint evidence on *which* states have
credible oversight and affordable exit, not just marginal rates.

[Exact report](../validation/matched_exit_oversight/report.json):
`python -m validation.matched_exit_oversight.assay`.

[Receiving-side follow-up](RECEIVING_HEADROOM_WELFARE.md): the same
origin gains can coexist with greater combined resident loss when
service headroom is unevenly divided between B and C.

[Executive information follow-up](NOISY_EXECUTIVE_ACCOUNTABILITY.md): with
a fallible capacity label, the resident-harm gap shrinks and the executive's
strict choice can disappear even with the same state-contingent consequences.
