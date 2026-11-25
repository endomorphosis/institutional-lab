# Exit discipline depends on who applies together

The [cohort-attention model](AUDIT_SILENCE_ATTENTION.md) turns the whole
application bundle on or off. Here three households in the same market can
respond differently. Even when every household's probability of applying
is held fixed, matching into available places can reverse the residents'
aggregate exit pressure on the ruler.

## Matched setup

Use the same one-half prior, committed favorable-only reporting, and
one vacancy each at destinations B and C. After a favorable report no
one applies. After silence, the three binary application decisions have a
joint distribution shared across lawful and split rounds; silence itself
still occurs with probabilities `12/31` and `19/31`, respectively.
The decisions can be viewed as crossing the prior assay's attention
cutoff, but the joint distribution is assumed, not estimated. There is a
fixed priority order and no later application round. Residents choose
among open places in their stated rank order.

Household `h1` prefers B then C, `h2` C then B, and `h3` will accept
only B. Every settled move transfers two receipt units. Let `m` be
expected settled moves conditional on silence. The lawful ruler loses
`(24/31)m`, the split ruler loses `(38/31)m`, and their loss difference
is `(14/31)m`. The private fragmentation gain is `4/5`, so strict
deterrence requires `m > 62/35`.

## Correlation and priority, same 80% application chances

With the original priority `h1,h2,h3`, settlement fills C iff `h2`
applies and fills B iff either `h1` or `h3` applies. If the three
households each apply with probability `q`, and `c` is the joint
application probability of `h1,h3`, then `m = 3q − c`. The feasible
overlap interval is `[max(0,2q−1), q]`. Both endpoints are attainable:
common decisions give the upper overlap; pair probabilities
`(both, left only, right only, neither) = (c,q−c,q−c,1−2q+c)`,
together with an independent `h2`, can attain the lower or any
intermediate overlap. Thus `m` ranges over `[2q,min(3q,1+q)]`.
Strict deterrence is possible iff `q > 27/35` (77.1%) and holds for
every possible dependence structure iff `q > 31/35` (88.6%). At
the respective boundaries the best or worst case is a payoff tie.

| Joint demand / settlement order | Expected moves after silence | Lawful receipt loss | Net gain from splitting |
| --- | ---: | ---: | ---: |
| Common decisions, original priority | 8/5 | 192/155 | +12/155 |
| Independent decisions, original priority | 44/25 | 1056/775 | +4/775 |
| Minimum B-applicant overlap, original priority | 9/5 | 216/155 | −2/155 |
| Same independent decisions, B-only household first | 236/125 | 5664/3875 | −204/3875 |

Prioritizing the B-only household lets the flexible B applicant fall
back to C when it is available. Any pair can then fill both places;
all three applications still produce only two moves. This improves
throughput in the example but changes who moves: under independent
applications, the probability of moving after silence rises for `h3`
from `4/25` to `4/5`, and falls for `h2` from `4/5` to `36/125`.
It is not a Pareto-improvement claim. With no vacancies even the
minimum-overlap case achieves zero moves and cannot deter.

The exact replay evaluates all eight application subsets with the
existing settlement function, preserving priority and reporting moves, blocks and unused vacancies in aggregate. Lean checks the two
settlement identities, feasible overlap and both threshold boundaries
as scaled integer inequalities. This is a synthetic matching
counterexample, not a calibration, migration estimate or claim about
which priority policy should be adopted. Observing marginal
application rates alone cannot settle the deterrence question in this
model; a corresponding empirical check would need joint application
records, receiving-side vacancies and successful placements.

```sh
python -m validation.audit_exit_joint_demand.assay
python -m unittest empirical.tests.test_audit_exit_joint_demand -v
bash lean/check.sh
```

The [Cambridge waitlist benchmark](CAMBRIDGE_WAITLIST_BENCHMARK.md) checks what published receiving-side aggregates say about the gap between applications, offers and timely placements.
