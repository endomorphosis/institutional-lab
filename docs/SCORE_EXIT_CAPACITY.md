# Can resident exit discipline a gameable score?

This is a three-jurisdiction mechanism check, following the
[retention-score experiment](ELIGIBILITY_RETENTION_FACTORIAL.md).
Office eligibility and the renewal rule are held fixed. Only the
residents' access to independent information and usable receiving
capacity change. The receiving jurisdictions do not set policies
strategically in this assay.

## Design

A focal incumbent in A chooses whether to idle, provide genuine
service, or invest in a visible display. Actual resident utility for
staying is 1, 4, or 0, respectively. The official signal is 1, 4, or 4.
Some residents learn the actual utility before choosing, so they do
not mistake display for service. This independent view is exact by
construction; the [empirical retest](DIGITAL_TESTING_AUDIT_BENCHMARK.md)
is not used as ground truth or to select parameters.

Two baseline movers value B and C at 6 and 5 net of moving costs.
Four contestable residents value them at 3 and 2 when both routes are
available. Two others have no attractive route in any scenario.
Treating C as inaccessible to the contestable group lowers its net
value for them to −1 while leaving its capacity and the baseline
group's access unchanged. Baseline residents have first priority
and every resident tries B before C if both strictly beat the
perceived stay value. A failed application has no direct cost here.

At a fixed private renewal prize of 8, the three score cutoffs and
effort costs from the [retention kernel](../validation/eligibility_retention/assay.py)
give scaled private payoffs 16, 40 and 44 before migration. Every
completed departure costs A's incumbent 3 units on that same
eight-times-payoff scale. Neither stated demand nor a rejected
application costs the incumbent. Payoff ties favor idle, then service.

## Results

| Independently informed | Slots in B, C | Contestable access to C | Chosen policy | Realized exits under the chosen policy | Resident utility sum |
| ---: | ---: | --- | --- | ---: | ---: |
| 4 | 1, 1 | Yes | Display | 2 | 11 |
| 4 | 2, 1 | Yes | Display | 3 | 14 |
| 0 | 2, 2 | Yes | Display | 2 | 12 |
| 4 | 2, 2 | Yes | Service | 2 | 36 |
| 4 | 2, 2 | No | Display | 2 | 12 |

Even with full information, two usable slots can be filled by people
who would leave under either policy. Demand is six under display and
two under service in that case, but realized exits are two under both.
With three usable slots the extra departure costs 3, less than the
4-unit display advantage. A fourth slot lets two residents respond
differentially, making service privately preferable. Observed exits
then **fall from three to two** because the incumbent changes policy.
Holding the incumbent to display would instead increase exits from
three to four. Slots in a jurisdiction a resident cannot use do not
have the same disciplining effect.

## Lean-verified residual-capacity condition

When baseline and informed residents can use either destination,
let `q` be unavoidable departure demand, `m` additional demand under
display, and `c` the sum of usable slots. Extra departures equal
`min(c, q+m) − min(c, q) = min(m, max(0, c−q))`.
[Lean](../lean/ScoreExitCapacity.lean) verifies this identity and
proves that the service-versus-display comparison reverses once
`3 × extra departures ≥ 4`, i.e. `m ≥ 2` and `c ≥ q+2` for the
chosen parameters. The Python assay separately checks all three
actions using the actual two-destination allocator; the theorem
does not cover restricted routes or compare idle. Exhaustive small
grids check both route profiles.

Use this as an identification check for the broader society model:
record policy-contingent demand, actual admissions by route, and
the net fiscal cost of each departure. Low aggregate exit can mean
residents are trapped or that the threat induces service. This static
example has no adverse information noise, relationship costs,
strategic destination responses, congestion prices or endogenous
investment in receiving capacity, and does not rank regime types.
The reported resident utility sum excludes incumbent payoff and
effects on existing residents of B and C. A [follow-up capacity game](STRATEGIC_RECEIVING_CAPACITY.md)
allows the two destinations to choose whether to add slots.

Replay: `python -m validation.score_exit_capacity.assay`.
[Exact cell results](../validation/score_exit_capacity/report.json)
include every action, even the ones not chosen.

The [noisy information follow-up](NOISY_EXIT_CAPACITY.md) holds reachable
capacity fixed and allows false alarms and dependent resident signals.
