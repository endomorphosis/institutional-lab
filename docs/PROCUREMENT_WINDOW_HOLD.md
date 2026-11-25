# A longer application window does not reserve a place

The [review-window experiment](PROCUREMENT_REVIEW_WINDOW.md) treated the
departure window as fixed. Here its administrative deadline can be
extended while a finding is under review. Physical places in receiving
jurisdictions B and C can also be held, but that is a different choice.
Neither action creates a new vacancy.

## Match the review, vary what is preserved

A's fragmentation gain is 2.5. The initial finding rates are 5% for
lawful procurement and 40% for fragmentation. Review confirms those
findings at rates of 20% and 90%, respectively. Three out of four flagged
reviews complete before the deadline, independent of their eventual
decision in this fixture. A confirmation still triggers a fine of 4
regardless of timing. Residence changes shift 2 receipts from A per
completed move. Confirmed early findings use the two initial vacancies
under the same rank and fallback rules as before.

At the ordinary deadline, an outside applicant can take each still
vacant slot. The applicants each have just one possible destination
and cannot wait. If review is still pending, a destination can
protect that slot until the result. Holds apply to slow reversals
as well as confirmations: at the deadline, neither outcome is
known to the destinations. A late confirmation produces a move
only if A's residents remain eligible and a real slot remains.
Outside moves are counted separately; their receipts never accrue
to or leave A.

| Policy | Outside applicants seek both slots | Outside applicant seeks B only | No outside applicants |
| --- | ---: | ---: | ---: |
| Neither deadline extension nor hold | +0.050 | +0.050 | +0.050 |
| Extend eligibility only | +0.050 | −0.125 | −0.300 |
| Hold B only, no extension | +0.050 | +0.050 | +0.050 |
| Extend eligibility and hold B | −0.125 | −0.300 | −0.300 |
| Extend eligibility and hold both | −0.300 | −0.300 | −0.300 |

Entries are the ruler's advantage from fragmentation; negative values
mean lawful procurement is preferred. With demand at both receiving
jurisdictions, the smallest intervention that reverses the choice in
this example preserves **both eligibility and one physical place**.
In the quieter market an extension alone can be enough. If only B
faces competition, reserving C instead of B adds nothing to deterrence.
These are conditional mechanisms, not estimates of how often vacancies
are contested.

A hold can block an outside move before anyone knows whether an A
resident will need the slot. Under lawful procurement with both places
contested and one held, 1.25% of rounds block an outside applicant
because of that hold. In 1.00% of rounds the hold blocks the applicant
and the place remains unused because the slow review reverses.
This is a measured count **within the fixture**, not a welfare estimate:
the model does not price a foregone move, allow outside applicants to
return, estimate a subsidy, or choose the hold policy strategically.

## Evidence and verification

A real procurement process can preserve a deadline during adjudication
without changing material capacity. As a narrowly scoped analogy,
[Kenya's Public Procurement Administrative Review Board, paras. 132–136](https://ppra.go.ke/?mdocs-file=15574#page=65)
recomputed tender validity after suspensions. Counting endpoints in the
five active intervals it describes (Dec 29, 2025 alone; Jan 20–Feb 23;
Mar 17–Apr 22; May 14–May 26; and Jul 17–Oct 8, all in 2026), the sum is
1 + 35 + 37 + 13 + 84 = 170 days, matching the Board's reported
40 days remaining out of 210. This reconstructs one published case's
clock, not general counting guidance, a housing reservation, or a
calibration of the rates above.

Lean checks the per-slot distinction between eligibility and a hold,
and the exact threshold of one usable late slot in this parameter
case. Python reuses the prior A resident allocation and checks that
each place ends with one resident of A, one outside arrival, or a
vacancy. The tests also compare exact averages against a separate
closed form across conditional probabilities and demand patterns.
No regime ranking or general social benefit follows from the result.

```sh
python -m validation.procurement_window_hold.assay
python -m unittest empirical.tests.test_procurement_window_hold -v
bash lean/check.sh
```
