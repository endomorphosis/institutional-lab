# A response clock needs both the filing version and valid service

A right to contest a claim is not the same as an open window to exercise it.
Institutional comparisons that treat review as an always-available switch can
miss this distinction. This fixture separates the law that governs the window
from the event that starts the clock. It does not evaluate court outcomes.

## Source evidence

[Oregon Laws 2025, chapter 197](https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2025orLaw0197.pdf)
§1 amends the baseline period in ORS 46.455 from 14 to 30 days after
qualifying service under ORS 46.445. Section 6 selects the amendment by
the date a claim is filed, on or after the Act's January 1, 2026 effective
date. Service, form publication and the date someone checks the status are
not substitutes for filing in this transition rule. Service is stipulated
valid in the examples, not established by a notice's existence.

The [statewide notice](https://www.courts.oregon.gov/forms/Documents/SC-ClmNotice.pdf)
(January 2026, page 3) shows 30 days. The
[Clackamas circuit court help page](https://www.courts.oregon.gov/courts/clackamas/programs-services/Pages/smallclaims-fed.aspx)
snapshot shows 14 days without the filing boundary. The 14-day statement
conflicts with the amended baseline but is not inherently wrong for a
pre-cutoff case. The official domain of the two guidance sources cannot
decide which period applies; neither displaces the enacted transition.
The [source pins](../empirical/oregon_small_claims_clock/sources.json)
distinguish the enacted chapter from those two guidance artifacts.

## Exact synthetic examples

Hold qualifying service fixed at January 6, 2026. A claim filed on
December 31, 2025 has a 14-day baseline. One filed on January 1 or 2
has a 30-day baseline. In these examples, the last included days are
January 20 (Tuesday) and February 5 (Thursday), respectively. Thus at
elapsed day 20, the first window has closed but the latter two remain
open. The January 1 filing date is a stipulated boundary test, not a
claim about filing access or acceptance on a holiday. Neither timing
classification implies a default or an actual court decision.

The 18 complete-record scenarios pair three filing dates with six
elapsed days (0, 14, 15, 20, 30 and 31). An always-14-day shortcut
misclassifies six of them; always 30 and choosing the version by
service date each misclassify three; choosing the right rule but
starting the clock at filing also misclassifies three. These counts
measure error on the constructed grid only, not a population rate.

If filing is unavailable and January 6 service is known, both filing
cohorts are possible. They disagree for days 15 through 30 inclusive;
outside that range the status can agree without identifying the governing
version or absolute end date. Known pre-cutoff service rules out a
post-cutoff filing, without filling in the missing filing date. If
service is unavailable, the selected
duration can still be known, but there is no started or assessable clock
in the receipt. An invalid date order is rejected rather than treated
as a failed or successful response.

## Reproduce and interpret

```sh
python -m empirical.oregon_small_claims_clock.benchmark --source-dir /path/to/pinned/sources > /tmp/oregon-clock.json
cmp /tmp/oregon-clock.json empirical/oregon_small_claims_clock/report.json
python -m unittest discover -s empirical/tests -p test_oregon_small_claims_clock.py
```

[Lean](../lean/OregonSmallClaimsClock.lean) checks a pure cutoff and
elapsed-day abstraction, including why a classifier using only the two
shared clock dates cannot be right for both filing cohorts in the
disagreement interval. That proof is not statutory interpretation,
source authentication, court-calendar software, or a correctness proof
of the Python implementation.

Scope is a hypothetical ordinary private-party Oregon circuit-court
small claim with qualifying service and the specified weekday deadlines.
No holiday/extension computations outside the fixed cases, contested
service, remedies, disabilities, military protections, public-body or
adult-in-custody provisions, default practice, docket evidence, or
observed legal access are modeled. This is not advice about any live
case. The enacted rule and conflicting published guidance are documentary
evidence; the trial dates, error counts, and comparisons are constructed.
Neither regime performance nor any empirical rate is inferred. No
simulation worlds or model parameters change.
