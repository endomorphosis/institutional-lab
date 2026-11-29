# Does the retained-stake result depend on which polities supply the clocks?

The [collection-delay comparison](SUCCESSOR_COLLECTION_DELAY.md) gave
each of the 716 accession reigns one vote in the average. That makes a
polity with 56 accession reigns count eight times as much as one with
seven. Check how the reported cutoff depends on that composition,
without changing the archive, eligibility, payments or fiscal model.

For each of the 27 contributing archival polity codes, retain all its
rows for successor matching and take its mean modeled margin over
accession reigns only. The margin is modeled loss minus the assumed
$1.6M immediate gain. Hold the 9% retained share, 45-bin cap, 0.99
discount, both link screens, and delay bins 0 through 8 from the prior
comparison fixed. Completion endpoints are constructed consistently
within each polity before they are averaged. Reign weights reproduce
every endpoint of the pinned prior result exactly.

There are two targets: a uniformly selected accession from this
archive, or a uniformly selected contributing polity followed by a
uniformly selected accession within that polity. Equal polity weight
does not imply equal confidence, independent observations, or a more
representative historical sample. Also recompute the reign-weighted
average with each polity removed in turn; this is a composition check,
not a bootstrap or cross-validation interval.

| Historical link screen | Reign-weighted lower margin, no delay | Equal-polity lower margin, no delay | One-polity omissions that erase the no-delay guarantee |
|---|---:|---:|---:|
| Same or next year | +$4,022 | +$91,201 | 12 of 27 |
| Same year only | +$1,567 | +$88,803 | 16 of 27 |

Across the omissions, the lower margin without delay ranges from
−$10,673 to +$32,153 under the broader screen, or −$13,240 to
+$29,586 under the stricter one. Every omission still has a positive
upper margin: losing the strict guarantee does not imply strict
deviation under every completion.

Under reign weights, forfeiture loses the strict guarantee after one
bin; conditional back pay retains it through five bins with the broader
screen or two with the stricter one. Under equal polity weights both
payment rules retain it through all eight tested bins in both frames.
That is a result about a different weighting of the same clock
observations, not evidence that eight-bin delays are generally safe.

[Lean](../lean/SuccessorPolityWeight.lean) verifies that an omission
removes both the omitted modeled loss and the corresponding count of
gain benchmarks, and that nonnegative weights preserve nonnegative
margins in the scaled-integer sum. It does not verify the archive,
historical joins or empirical representativeness. The reign timings
and terminal codes are observed; the payment, ownership, fiscal inputs
and resulting incentive margins are modeled. There is no change to the
default simulator or a causal conclusion about actual regimes.

```sh
python -m empirical.succession.successor_polity_sensitivity
python -m unittest empirical.tests.test_successor_polity_sensitivity -v
```
