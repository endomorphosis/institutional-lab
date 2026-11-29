# Can back pay preserve post-office incentives when collection is delayed?

The [claim survival sensitivity](SUCCESSOR_CLAIM_PERSISTENCE.md) asks
whether a retained financial stake survives an assumed risk of
extinguishment. This version asks a different question: even with
full eventual enforcement when a window lasts long enough, does the
time and treatment of early payments change modeled incentives?

Use the same 716 accession reigns, both historical link screens,
45-bin fiscal cap, 0.99 fiscal discount, hypothetical 9% retained
stake across both observed terminal-code groups, and $1.6M immediate
gain benchmark. Preserve the same uncertain completion intervals, no
stake for missing outgoing end records, and the same in-office
component. The archived calendar years map to fiscal bins in this
exercise; neither the payout terms nor the amounts are observed.

For a post-office window beginning at fiscal index `h`, with a delay
of `d` complete bins, first collection is at `h+d`, if that date is
inside the eligible window. Compare two payment rules across the
same endpoint completions:

- **Early payments forfeited:** no claim is payable during the first
  `d` post-office bins; remaining bins pay at their original dates.
- **Conditional back pay:** if first collection is reached, all early
  payments are added without interest to that date's regular bill.
  If the window ends before that date, neither early payments nor
  any later payments are collected. This is not a funded escrow
  enforceable after eligibility ends.

The neutral `d=0` case reproduces the earlier matched-clock loss, for
each successor code as well as for both together. For either payment
rule a longer completed window cannot reduce loss, so the lower and
upper completion endpoints still apply. The paired back-pay gain is
exactly the added lump sum **at the same completion**, not the
difference between independently chosen interval endpoints.

| Link screen | No delay: lower margin | One bin, early payments forfeited | Latest tested delay with conditional back pay and strict restraint | First longer delay: lower margin |
|---|---:|---:|---:|---:|
| Same or next year | +$4,022 | −$646 | 5 bins (+$274) | 6 bins (−$1,079) |
| Same year only | +$1,567 | −$2,877 | 2 bins (+$689) | 3 bins (−$188) |

The margin is modeled loss minus the immediate gain, per accession
reign, rounded to the nearest dollar. Strict restraint across all
allowed completions requires the lower margin to be strictly positive.
One bin without back pay already loses that guarantee under both
screens. Conditional back pay extends it, but the stricter historical
link screen shortens the delay it can tolerate. A negative lower
margin does not on its own guarantee deviation; all upper margins remain
positive over the tested delays. The exact report
retains both endpoints, decision labels, the count of windows reaching
collection, and the share at which the lower margin equals zero.

The [Lean proof](../lean/SuccessorCollectionDelay.lean) checks that
the matched catch-up value lies between forfeiture and immediate
receipt when the discounted lump sum cannot exceed the value of the
original early bills, and that the difference from forfeiture is the
lump sum only when first collection is reached. It does not verify
archival links, payment clauses, the discount, the fiscal units or
the outputs of the Python sensitivity.

The retained stake and comparative payouts are model assumptions,
not observed ownership, delay, enforcement, ruler behavior or regime
effects. The records provide clock counts and terminal codes only.
The experiment has no default simulator effect. A [composition check](SUCCESSOR_POLITY_SENSITIVITY.md) tests whether the cutoffs survive changes in polity weighting.

```sh
python -m empirical.succession.successor_collection_delay
python -m unittest empirical.tests.test_successor_collection_delay -v
```
