# California HCV funnel: equal downstream rates can hide unequal access

**Observed benchmark, not a causal study.** The [California State Auditor's
Report 2024-104, Figure 9](https://www.auditor.ca.gov/reports/2024-104/)
gives counts of Housing Choice Voucher applications evaluated after
waitlist selection in 2022–2024 and counts approved. Its
[Table A.5](https://www.auditor.ca.gov/wp-content/uploads/2026/03/2024-104-WP-table-A5.pdf)
and [Table B.1](https://www.auditor.ca.gov/wp-content/uploads/2026/03/2024-104-WP-table-B1.pdf)
give the exact observed housing counts. Rounding Figure 9's published
percentages would not recover those counts.

| Agency | Evaluated | Approved | Housed by audit cutoff | Approved/evaluated | Housed/approved | Housed/evaluated |
|---|---:|---:|---:|---:|---:|---:|
| Orange | 1,491 | 999 | 721 | 67.00% | 72.17% | 48.36% |
| Riverside | 15,487 | 2,125 | 1,532 | 13.72% | 72.09% | 9.89% |

Riverside had more observed placements in absolute numbers but a lower
observed placement rate among its evaluated applicants. Neither rate is
a success rate for a new waitlist entrant. The audit does not establish
that an approved applicant not observed housed by December 31, 2024
never obtained housing; time available to observe placement can vary.

## What the arithmetic identifies

Let (a) denote approved/evaluated and (q) denote housed/approved.
For nested outcomes, housed/evaluated equals (a q) when approvals are
positive, with no independence assumption. When approvals are zero,
the end-to-end rate is zero, but (q) is undefined.

Orange's evaluated-cohort rate exceeds Riverside's by **38.465 percentage
points**. Swapping approval first or placement first gives the following
exact decompositions (shown rounded):

| Substitution order | Approval component (pp) | Placement-given-approval component (pp) |
|---|---:|---:|
| Approval first | 38.412 | 0.052 |
| Placement first | 38.454 | 0.011 |
| Mean of the two orders | 38.433 | 0.032 |

For example, moving from Riverside to Orange, the approval-first
components are ((a_O-a_R)q_R) and (a_O(q_O-q_R)). The
placement-first components use (q_O) and (a_R), respectively.
These are accounting components, not the effect of changing an agency
rule or moving an applicant between agencies.

At **Riverside's observed approval rate**, even (q=1) allows at most
13.72% housed among evaluated applicants, still 34.64 points below
Orange's observed 48.36%. If both agencies are assigned a common
(q=0.72) instead, the evaluated-cohort rates are 48.24% and 9.88%.
Neither calculation assumes approval rates would remain fixed under any
actual policy change.

## Implication for the jurisdiction model

Represent selection from the waitlist, approval after evaluation, and
housing after approval as distinct stages. A model that matches only the
last-stage rate would match both agencies at whole-percent precision
while missing most of this observed evaluated-cohort difference. Do not
use these two agencies to estimate a regime effect, a waitlist-entry
exit probability, an independent transition law, or universal parameters.
Differences in which applicants were selected or responded, how long they
had waited, and how much follow-up the audit affords them all matter.

Separately, [Table 6](https://www.auditor.ca.gov/wp-content/uploads/2026/03/2024-104-WP-table-6.pdf)
reports evaluation medians of 185 and 92 days and housing placement
medians of 67 and 58 days, for Orange and Riverside respectively. These
are distinct stage summaries; adding the medians does not give a
median end-to-end wait. The auditor rated Orange and Riverside's
application and outcome data of undetermined reliability. Sacramento
does not appear in Figure 9 because evaluation outcomes were not
consistently recorded.

## Reproduce

```sh
python -m empirical.california_voucher_funnel.replay
python -m unittest empirical.tests.test_california_voucher_funnel
```

The replay uses exact fractions. `lean/VoucherFunnel.lean` checks the
denominator-free stage identity, the fixed-approval ceiling, and the
specific Riverside-versus-Orange inequality. Lean proves properties of
the stated counts and assumptions; it neither verifies the source data
nor identifies policy effects.

The [CMTO destination benchmark](CMTO_DESTINATION_BENCHMARK.md) distinguishes
where issued vouchers are used from whether they are used at all.
