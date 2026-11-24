# Dwelling compatibility can reverse the ranking of exit destinations

**Finding.** A destination with more vacant dwellings can accommodate fewer
households. This is a fixed one-phase mechanism test, not an empirical estimate
or a change to the simulation's existing person-capacity or admission rules.

## Test

Hold the requested moves fixed: 6 households need at least a small unit, 6 at
least a medium unit, and 12 a large unit. One vacant unit serves one household;
smaller requirements can be met by larger units. Every household can afford and
accept any compatible slot at the destination for this exercise.

| Destination | Small / medium / large stock | Pooled ceiling | Attainable with compatibility | FIFO, largest suitable first |
|---|---:|---:|---:|---:|
| A: more units, few large | 12 / 8 / 4 | 24 | 16 | 12 |
| B: fewer units, more large | 3 / 5 / 12 | 20 | 20 | 12 |
| C: same total as A, more large | 4 / 8 / 12 | 24 | 24 | 12 |

The pooled ceiling ranks A above B (24 vs. 20); enforcing compatibility
reverses that ranking (16 vs. 20). A and C have equal total stock; reallocating
eight units from small to large removes A's shortage in this constructed case.
Keeping FIFO arrival order fixed (small, then medium, then large), taking the
smallest suitable unit instead of the largest reaches 16, 20 and 24, respectively.
The largest-fit rule wastes suitable large stock on less constrained households.
These are counts, not measures of who deserves priority, household welfare,
resident retention, or a claim that either assignment rule is used in practice.

## Bound and checks

At tier `k`, let `D[k]` count households requiring at least that tier, and
`S[k]` count dwellings at or above it. At least
`max(0, max_k(D[k] - S[k]))` households must go unmatched. Do not sum the
shortfalls: the groups already overlap. The bound is sharp under nested fit.
Process the highest tier first; when descending to tier `k`, let `U` be the
unmatched count above it. The previous matches used `D[k+1] - U` units from
the current eligible pool. Matching as many new requests as possible therefore
leaves `max(U, D[k] - S[k])` unmatched at and above `k`. The executable assay
returns both the cut bounds and a feasible allocation.

Smallest-fit FIFO attains the same cardinality optimum under this restricted
compatibility rule, for any queue order. An optimal allocation on the remaining
queue can be made to give the current household its smallest available suitable
unit. If the household was assigned a larger unit and the smaller unit was
used, swap the other household into the larger unit. If the current household
was unmatched and the smallest unit was used, give it to the current household
instead for the same total. If the current household and a fitting unit were
both unmatched, adding the match would contradict optimality. Removing the
chosen pair preserves the same argument for the rest of the queue. This says
nothing about which households are matched when some must be refused.

Lean proves the closed-form two-tier optimum, its attainability, and the
large-unit shortage bound. The Python test independently enumerates all
compatible assignments on 3,267 short three-tier queue/stock instances, checks
the exact maximum and validates each reported allocation against stock and
demand. The general-tier reasoning above is not a Lean theorem.

```sh
python -m validation.typed_rental_capacity.assay
python -m unittest discover -s empirical/tests -p test_typed_rental_capacity.py
```

## What this changes in an exit test

Distinguish the stock ceiling from completion: abundant total stock does not
imply actionable exit for every household, and a jurisdiction can improve
realized exit through compatible supply or assignment without adding units.
The [ACS stock analysis](ACS_RENTAL_CAPACITY.md) motivates the distinction,
but neither its national bedroom marginals nor this toy queue identifies the
stock that a particular group can rent. Bedroom needs, cost, accessibility,
location, timing, incumbent claims and information can all break the nested
assumption. A calibration would need local joint supply and demand, with
households, availability windows and feasible alternatives measured separately.
The test does not model simultaneous demand across destinations, rationing
discretion, bargaining, new construction, rents, or the causal effect of exit
on governance.
