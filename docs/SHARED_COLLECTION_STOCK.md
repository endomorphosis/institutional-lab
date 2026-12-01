# Two enforcement channels can draw from the same collectible stock

The [accountability model](ACCOUNTABILITY.md) puts one effective
enforcement event into the private payoff. Realizing two notices need
not realize two full penalties: both can be limited by one escrow or
other collectible balance. This finite synthetic fixture tests whether
identical notice rates can sustain opposite incentive rankings when
their overlap is unknown. It uses the same actor, cash and commitment
rules in every comparison. It assigns no benefit or loss to a political
label and does not change the integrated engine.

## Fixed setup

An actor chooses compliance or diversion, with immediate net private
gain 2 from diversion before subsequent collection. Two enforcement
channels can each activate a six-unit claim. A channel's notice is
not itself cash. The actor has the same initial collectible balance
`K` under both actions, separate from the immediate gain. When both
notices arrive, the total paid is `min(K, 12)`, not twice the
single-notice payment. There is one settlement, no rollover or
replenishment, and all payable cash is collected. Priority would
determine recipients' shares but does not affect the actor's total in
this fixture. The actor is risk neutral. No compliance legitimacy,
collection cost, exit behavior or resident welfare is inferred.

Each channel issues a notice with probability 1/4 under compliance
and 1/2 under diversion. Treat both margins as known and do not infer
independence from them. Let `qC` and `qD` be the probabilities of
both notices under the respective actions. The four probabilities
for margins `a,b` and overlap `q` are
`(1-a-b+q, a-q, b-q, q)`. Nonnegativity gives
`max(0,a+b-1) ≤ q ≤ min(a,b)`. Thus `qC∈[0,1/4]` and
`qD∈[0,1/2]`.

With isolated collections `u,v` and simultaneous collection `w`,
expected cash is `a*u+b*v-q*(u+v-w)`. The diversion advantage is
the private gain minus the increase in expected **actual** collection
relative to compliance. The overlap correction is nonnegative, so the
largest advantage uses low compliance and high diversion overlap.
The smallest reverses those endpoints. Both extrema can be attained
absent additional matching constraints between the two potential actions.
Zero advantage is indifference, not strict deterrence.

## Exact model results

| Collectible stock | Advantage range from margins alone | Assuming independence within each action |
| --- | ---: | ---: |
| 4 | −1 to +2 | +3/4 |
| 6 | −5/2 to +2 | +1/8 |
| 8 | −2 to +1 | −1/4 |
| 10 | −3/2 to 0 | −5/8 |
| 11 | −5/4 to −1/2 | −13/16 |
| 12 | −1 | −1 |

At stock 8 ignoring simultaneous shortfall would give −1, and an
independence assumption gives −1/4. Yet the same marginal notice rates
permit +1, so neither assumption establishes robust deterrence. For stocks
6 through 12, the worst-case advantage is `−1+(12−K)/2`; it is strictly
negative above 10, and exactly tied at 10 in the worst case. Above 12
the full claims are already collectible and overlap no longer matters
for this cash objective.

The sign ambiguity at stock 8 survives a stronger restriction: in a
paired thought experiment no notice that would issue on compliance
can disappear on diversion. Then `qD≥qC`; the worst-case bound is still
attained. In four equally likely worlds, issue A only on compliance
in the first world, B only in the second, and neither otherwise.
For diversion, issue both notices in those first two worlds, giving
an advantage of +1. Alternatively, issue A only in the first and third
worlds and B only in the second and fourth, giving −1. Both constructions
preserve margins and monotonicity; they attain both paired endpoints.
No actual counterfactual matches or notice probabilities are measured.

## Verification and empirical boundary

[Lean 4](../lean/SharedCollectionStock.lean) proves the overlap
feasibility inequalities, the nonnegative joint shortfall for
nonnegative stocks and demands, the expected collection identity,
the upper advantage direction and the scaled threshold arithmetic.
The deterministic fixture retains exact rational values and concrete
paired schedules; tests also enumerate notice profiles independently.
These are statements about a one-step stipulated collection model.
They do not validate actual escrow recoverability, causal effects, or
the ranking of governance regimes.

To discipline executive-diversion comparisons empirically, record
which channels refer the **same episode** against the **same balance**,
the amounts actually collected, and the settlement time of later
collections. Separate notice rates and nominal penalties are not
sufficient. This fixture makes no empirical estimate and runs no
scientific worlds.

```sh
python -m validation.shared_collection_stock.assay
python -m unittest discover -s tests -p test_shared_collection_stock.py -v
```
