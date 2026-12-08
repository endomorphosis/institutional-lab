# A shared queue can favor the resident who can leave

A favorable order does not confer unlimited capacity to implement it.
The [single-claimant assay](APPEAL_DELIVERY_CLOCK.md) varies when that
resident learns whether implementation succeeds. This follow-up holds
total review capacity fixed and asks who can use it in time. Unlike the
[exit-seat experiment](EXIT_HOLD_DISPLACEMENT.md), the scarce resource
here is the capacity to provide **internal correction**, not a
destination place.

## Matched model

After the same extraction, A and B have equally meritorious orders and
value usable local relief at eight each. At most one resident's order
can be tried per tick, with one slot each at ticks 0 and 1. A alone has
an outside offer worth four which expires after tick 0. If first, A
takes local relief on success and otherwise leaves. If second, A
chooses before knowing the local result: it waits when eight times the
chance of delivery is above four, leaves when below, and follows a
specified tie convention at equality. B has no outside offer. B's
deadline is either tick 0 or tick 1, inclusive. Failure, late review and
a cancelled slot are not counted as relief. Slots cannot be reassigned.
The other resident's delivery is not an information signal at A's
decision. The priority order and both deadlines are fixed before the
incumbent decides.

A-first and B-first share the same latent delivery draws. The owner's
private extraction gain is reduced by the actual costs of remedies
and by the signed net loss if A leaves; these are distinct from
resident utility. Zero margin records a tie, not a behavior. The
restraint baseline does not charge any of these incremental remedies
or exits.

## Exact model results

When both potential delivery chances are one-half and B has to receive
relief at tick 0, the following cases use the same draw distribution
within each comparison. The displayed outcomes are conditional on
extraction, not predictions of outcomes under restraint.

| A's late tie choice; owner costs A, B; exit loss; private gain | Local remedies: B first → A first | A exit: B first → A first | Owner margin: B first → A first |
| --- | ---: | ---: | ---: |
| Exit; 6, 6; 5; 6 | 1/2 → 1/2 | 1 → 1/2 | −2 → +1/2 |
| Wait; 2, 2; 5; 3 | 1 → 1/2 | 0 → 1/2 | +1 → −1/2 |

In row one the same expected count of local remedies changes hands
from B to A. A's conditional expected utility rises from four to six;
B's falls from four to zero. The owner now strictly prefers extraction,
even though an aggregate remedy count would see no change. In row two
A stays under B-first and A-first creates fallback exits on failed
attempts. Those exits cost enough to reverse the owner's incentive in
the other direction. Neither case ranks institutions by counting
departures alone.

With B-first in row two, the probability neither resident gets any
relief, including A's exit as a form of relief, is zero, one-quarter
or one-half for the low, independent and high couplings. Both marginal
delivery chances and the owner's expected cost are unchanged across
those couplings. Under A-first that particular joint outcome is ruled
out by the stipulated fallback. Zero joint exposure does not mean
nobody is left without relief. If B can wait through tick 1 instead,
giving A the first slot no longer removes B's chance at relief.

Across 576 predeclared matched pairs, A-first improves A's expected
utility in every pair. B's utility falls in 288 and is unchanged in
288; the sum falls in 288 and rises in 288. The owner's decision
strictly switches from extract to restrain in 27 pairs and from
restrain to extract in 51. The grid includes matched coupling and tie
sensitivities; these counts are not independent observations, a
population weighting or a welfare comparison of realized paths.

## What was verified

- **Formal:** Five Lean declarations check the inclusive deadline,
  A's strict early option value at interior probabilities, two
  signed private-margin identities, and the change in paired exposure
  on a common integer scale. Three numeric examples check the two
  reversals and the coupling values. These do not prove the Python
  implementation equivalent to Lean.
- **Model:** The [frozen design](../validation/appeal_review_priority/design.md)
  and [report](../validation/appeal_review_priority/report.json.gz)
  preserve every pair, including zero-weight branches.
  The [independent chronological replay](../validation/appeal_review_priority/independent.py)
  checks all 4,608 arm-events and the summaries.
- **Evidence:** No new observed rates. The
  [Medicaid](MEDICAID_APPEAL_REMEDY.md) and [MSPB](MSPB_APPEAL_CASE_MIX.md)
  audits do not track paired implementation and outside options. A
  linked benchmark needs equivalent claims, arrival and queue times,
  service and exit deadlines, actual implementation, cancellation,
  departures, and costs borne by the decision maker. A common order
  outcome does not establish common timely remedies, and prioritizing
  exit cannot be equated to prioritizing harm. This does not assign
  either queue to a regime, change defaults or run any worlds.

```sh
python -m validation.appeal_review_priority.assay > /tmp/appeal-priority.json
gzip -dc validation/appeal_review_priority/report.json.gz | cmp /tmp/appeal-priority.json -
python validation/appeal_review_priority/independent.py
python -m unittest tests.test_appeal_review_priority -v
```
