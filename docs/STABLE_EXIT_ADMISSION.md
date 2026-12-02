# Destination preferences can make feasible exit unstable

The [joint admission frontier](JOINT_EXIT_ALLOCATION.md) certifies which
sets of residents **can** leave. [Serial priority and lottery rules](JOINT_ADMISSION_POLICIES.md)
allocate by a common resident order. The new assay asks a different question:
if residents can choose among accepting jurisdictions and each jurisdiction
has its own admission priorities, is a maximum-count allocation stable?

## Model and result

Each resident lists acceptable destinations in strict order, all above
staying. Each destination has a fixed quota, ranks every eligible resident
in strict order, prefers filling a vacancy with an eligible resident to
leaving it vacant, and will replace a lower-ranked occupant with a
higher-ranked one. An assignment is stable if no eligible resident would
rather use another destination that has a vacancy or would make that
replacement. This is the college-admissions form of pairwise stability
([Gale and Shapley, 1962](https://www.jstor.org/stable/2312726)). It does not
assume a resident can unilaterally swap someone into another jurisdiction.

The same two residents and two one-place destinations give both results
below. The flexible resident prefers A then B, and the restricted resident
accepts only A. If both go, the only feasible allocation is flexible → B,
restricted → A. With owner losses 4 and 7 and extraction gain 10, that
allocation favors restraint by 1.

| A's priority | Unique stable assignment | Exits | Extraction minus restraint |
|---|---|---:|---:|
| Flexible first | Flexible → A; restricted stays; B vacant | 1 | +6 |
| Restricted first | Restricted → A; flexible → B | 2 | −1 |

In the first case, flexible → B and restricted → A is feasible, but
flexible and A would both prefer to match with each other. The model's
exit discipline fails even with unused total capacity, without changing
eligible routes, the owner's stake, or the feasibility frontier. In the
second case it works. A third fixture has two different stable routings
of the same two departures and the same loss; stability alone does not
pick a route.

## Executable and formal checks

The Python assay enumerates choices for up to six residents and four
destinations (at most 15,625 assignments before quota filtering).
It tests each feasible assignment for blocking pairs and checks the
signed loss at the matching's exact count against the existing certified
feasibility frontier. The report records all stable assignments, not a
draw or a guessed selection rule. Tests include an independent slot-based
enumerator across empty/partial/full preferences and quotas 0–2.

Lean 4 proves the unique full feasible assignment and the unique
stable assignment under each A priority **for the two-resident,
unit-quota fixture**. It proves strict opposite payoff signs for any
integer losses and gain with flexible loss < gain < sum of losses.
Lean does not verify the general Python procedure, prove a general
result about matching models, or assert stability of an actual regime.

```sh
python3 -m institutional_lab.stable_exit_admission
python3 -m unittest discover -s tests -p test_stable_exit_admission.py
```

## Evidence and interpretation

All inputs and payoffs are constructed. Loss is an additive signed
*incremental* owner present value relative to restraint, conditional on the
stipulated exit response, not a resident welfare score. There are no new
society-world runs or measured departure rates. Fixed rankings treated as preferences,
responsive quotas, arrival within one round and effective ability to form
a blocking pair are modeling assumptions. There are no households, ties,
priority changes in response to extraction, binding relocations that
preclude rematching, or multilateral stability notions. This fixture does
not select a real mechanism or rank neomonarchy, elections, or heredity.
An empirical bridge would need eligible alternatives including refused
applications, destination-specific priorities/quotas, resident preference
information, actual offers and accepted departures, and independently
measured net owner losses under the relevant policy comparison.

With destination stakes, even the same two leavers can produce opposite
owner incentives; see [stable exit portfolio valuation](STABLE_EXIT_PORTFOLIO.md).
