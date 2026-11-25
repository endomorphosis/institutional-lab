# Exit discipline needs both eventual and timely placement

The [deadline bounds](WAIT_DEADLINE_BOUNDS.md) describe the chance of making
a three-year decision deadline **among eventual placements**. Here we allow
some otherwise eligible moves never to place. A timely placement must also
be an eventual placement, so the chance per move is (p q), where (p)
is eventual placement probability and (q) is timely probability conditional
on eventual placement. This is the probability chain rule, not an
independence assumption. When (p=0), timely probability is zero and the
conditional law has no observed interpretation.

We vary (p) while holding it, and any chosen conditional law, common across
the two moves and both ruler actions in the same synthetic exit assay. The
split-minus-lawful contrast in expected receipt loss is then ((28/31)pq).
The ruler's split gain is unchanged, so strict deterrence needs
(pq > 31/35). Neither the two moves nor their success events have to be
independent for this expected receipt contrast.

## Sharp thresholds under the assumed wait ceilings

Write ((l,h]) for the sharp range of (q) allowed by the illustrative
Cambridge conditional moments and an assumed maximum wait. At positive
(p), the range for timely placement per move is ((p l,p h]).
Deterrence is **possible** precisely when (p h > 31/35); equality at
that attained upper endpoint is not enough. It is **guaranteed** over all
matching conditional laws precisely when (p l ge 31/35). Equality
suffices here because (l) is not attainable. If (p l < 31/35), a
feasible (q) sufficiently near (l) fails the strict test.

| Assumed maximum eventual wait | Eventual placement needed for even possible deterrence |
| --- | --- |
| 4 years | Impossible even at 100% |
| 4.5 years | Strictly above (41850/42329) (98.87%) |
| 5 years | Strictly above (62000/65079) (95.27%) |
| 10 years | Strictly above (62000/69297) (89.47%) |

The modeled receipt loss never guarantees deterrence for any of these four
ceilings, even at (p=1). But the five-year case shows why conditioning
matters: at (p=0.95), **every** conditional law matching the moments
fails; at (p=0.96), an attained maximum law deters while another law
with the **same** conditional mean, variance, and (p) does not. The
matching laws and threshold-equality probes are in the replay.

## Evidence boundary

The wait moments are rounded, treated as exact hypothetical inputs, and
apply only to the conditional illustration in the prior benchmark. The
support ceilings and (p) values are not fitted. An administrative cutoff
is not a bound on eventual waits. The [California voucher audit
replay](CALIFORNIA_VOUCHER_FUNNEL.md) provides a useful denominator check,
but its observed housing rates are by the end of the audit period and
do not identify (p) for Cambridge or this mechanism. Nor does this assay
identify action-dependent (p), action-dependent wait laws, common capacity
constraints, or equilibrium effects. It tests one condition under which
conditional speed alone cannot discipline the stylized ruler.

Lean checks the upper-endpoint equivalence, the strict guarantee at an open
lower endpoint, and the exact five-year threshold after clearing positive
denominators. The executable replay applies those arithmetic conditions to
the earlier moment bounds and verifies the modeled witness comparisons.

```sh
python -m validation.wait_placement_sensitivity.assay
python -m unittest empirical.tests.test_wait_placement_sensitivity
```

The [action-dependent placement test](ACTION_DEPENDENT_WAIT.md) examines
what happens when the two ruler choices need not share the same wait law.
