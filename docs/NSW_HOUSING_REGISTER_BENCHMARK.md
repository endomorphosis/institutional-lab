# NSW housing: waiting, placement and removal are different flows

The NSW receiving-side benchmark reconciles published aggregates across
the [Families and Communities Statistics opening register](https://csi.nsw.gov.au/content/dam/dcj/dcj-website/documents/about-us/facsiar/research-seminars/past-seminars/2024/Peter-Reily-Slides-.pdf)
and the [NSW Auditor-General's social housing report](https://www.audit.nsw.gov.au/sites/default/files/documents/Final%20report%20-%20Social%20Housing.pdf),
sections 2.1 and 5. It is a published-data replay, not a linkage of
household histories.

## Reconcile the active stock before estimating conversion

| Group | June 2023 active | FY2023–24 additions | New tenancies | June 2024 active | Other net reductions (residual) |
| --- | ---: | ---: | ---: | ---: | ---: |
| General | 48,307 | 9,688 | 1,979 | 46,904 | 9,112 |
| Priority | 7,573 | 8,657 | 6,278 | 9,428 | 524 |
| All | 55,880 | 18,345 | 8,257 | 56,332 | 9,636 |

Opening stock plus entries minus new tenancies cannot explain the
closing stock: a **9,636-household net residual** remains when applying
this bridge to the published aggregates. The opening series excludes
suspended cases and the audit notes that applications can close, be
suspended, or change priority. The replay does not identify actual numbers
of these events, repeat entries, or other reporting or scope adjustments.
In particular, the residual is neither an observed number of closures
nor an estimate of migration.

If one assumes that the only other movements are nonnegative net
removals and a signed net transfer `r` from general to priority, the
category residuals equal `otherGeneral+r` and `otherPriority-r`.
Lean verifies that all and only `-524 <= r <= 9,112` are compatible
under those assumptions and that the two residuals still sum to 9,636.
That is a sharp accounting bound, not a feasible behavior range under
all the program's eligibility rules. Even assuming no net downgrades
would only raise the lower endpoint to zero. Assigning every category
residual to removals is a particular assumption, not a finding.

Using openings plus additions as the denominator reproduces audit
Figure 5's 3% general and 39% priority (unrounded 3.41% and 38.68%).
This counts annual placements relative to a mixed-period exposure
denominator; entrants do not each receive a full year of follow-up.
The audit excludes account closures and suspensions from that
calculation, and households can change priority. The resulting
ratios are not cohort conversion probabilities or causal effects
of priority.

## More priority placements even as total placements fell

Figure 12 reports 9,354 new tenancies in 2020–21 and 8,257 in 2023–24.
General placements fell by 1,740 while priority placements rose by
643. The general share fell from 39.76% to 23.97%. Holding the initial
share fixed, the lower total would account for about 436 of the general
decline; the changed share accounts arithmetically for the other
1,304. Reversing the decomposition order yields 263 and 1,477;
either ordering attributes more of the change to mix than volume.
These are identities, not causal displacement estimates.

## Realized waits and offer records have other denominators

- Among households newly housed in 2023–24, median waits were 20.1
  months for general and 3.5 months for priority. Among households
  still on the register in June 2024, more than 18,800 (over 33.37%)
  had already waited at least five years, more than 6,000 at least
  ten years, and more than 750 at least 20 years. A median among
  placements does not describe the remaining register or the
  placement-by-deadline rate among all applicants.
- From over 19,000 offer records, the audit reports about 60% accepted,
  4,478 refused and 3,280 withdrawn. Offers may be duplicated or
  repeated for one household. This is not a household-level acceptance
  or final settlement probability.
- In June 2024 the audit measured a 32.7-day mean from choosing an
  applicant through lease signing, versus a nine-day internal target.
  This clock starts at matching, not at registration.

The prior [deadline sensitivity](WAIT_DEADLINE_BOUNDS.md) assumes a
ceiling on time **conditional on eventually settling**. NSW's active
register ages show why an administrative window, a placement-conditioned
wait, and a true support ceiling must not be substituted for one
another. This does not test the illustrative ceiling for Cambridge or
directly calibrate jurisdictional migration. A proper cohort timing
benchmark would need dated entries, status changes, and terminal
outcomes including non-housing removals.

```sh
python -m empirical.nsw_housing_register.replay
python -m unittest empirical.tests.test_nsw_housing_register -v
bash lean/check.sh
```

The [California voucher funnel](CALIFORNIA_VOUCHER_FUNNEL.md) is a separate
nested-cohort replay: it distinguishes approval after evaluation from
observed housing after approval, but does not identify success from
initial waitlist entry.

The [median-to-deadline audit](NSW_PLACEMENT_DEADLINES.md) shows how much
timeliness remains unidentified even among the households who were housed.
