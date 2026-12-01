# When issued unemployment payments arrive after the compensable week

A safety net can exist on paper without issuing a benefit in time to cover
a cash shortfall. This descriptive benchmark keeps the payment clock separate
from unemployment onset, eligibility adjudication, denial and exit. It adds
no household or regime parameters to the simulator.

## What is observed

The U.S. Department of Labor's [monthly ETA 9050 download](https://oui.doleta.gov/unemploy/DataDownloads.asp)
and [data map, p. 74](https://oui.doleta.gov/dmstree/handbooks/402/402_4/4024c6/4024c6.pdf#page=74)
give aggregate first-payment counts in 11 delay bins. We use only the state UI
columns (intrastate c2, interstate c6, and their corresponding duration
columns at steps of eight). We do not use the columns that also include
federal civilian or military claims. This report excludes Workshare. We
retain all 2,448 state-months for the 50 states and DC across 2019, 2020, 2024
and 2025, require a complete reporting frame, and reconcile every selected
state-month/class total to its histogram. This is a revised retrospective
vintage, not a prospective record of what was known in any earlier year.

The [ETA 401 reporting instructions](https://oui.doleta.gov/dmstree/handbooks/401/5th/hb401_5.pdf)
define the clock from the week-end date of the first compensable week to
issuance (which includes release for deposit, mail, payment in person, offset
or intercept). A reporting year groups payments when issued, not when the
claim, compensated week, or spell began. The population consists of reported
first payment events, not all applicants or unemployed people, and not
necessarily distinct people across years. An issue date is not receipt of
spendable funds. Interstate is a reporting class, not observed migration or
a counterfactual treatment. No statutory timeliness standard is evaluated.

## Strict deadlines: exact at bin edges, bounded between them

For a cutoff d, count all mass definitely greater than d for the lower
bound and all mass that could be greater than d for the upper. At day 30 the
29–35 bin is unresolved; its mass could lie entirely on either side of the
cutoff. These endpoints are sharp from the disjoint reported bins, with no
within-bin hazard assumptions. Day 70 has an exact >70 share without assigning
any numerical duration to the open-ended tail. Each estimate has its own
cutoff; interval extremizers need not be the same across cutoffs.

The report includes both actual payment-weighted shares and common
2019 state weights, using the 2019 count of both claim classes combined in
each state. The latter applies the same positive weights to both classes
and every year. Differences subtract opposite endpoints; these are
identification ranges, not statistical error bars. Fixing state weights
addresses geography composition only, not within-state mix, payment cohort
selection, changed rules or a causal effect.

| Issuance year | Intrastate: after 30 days | Interstate: after 30 days | Interstate minus intrastate |
| --- | ---: | ---: | ---: |
| 2019 | 3.82–5.44% | 4.79–6.61% | −0.64 to +2.79 pp |
| 2020 | 15.30–19.00% | 19.45–23.16% | +0.44 to +7.86 pp |
| 2024 | 10.37–13.47% | 13.08–16.49% | −0.38 to +6.12 pp |
| 2025 | 9.20–11.87% | 11.40–14.54% | −0.47 to +5.34 pp |

In both classes, every 2025 within-bin assignment has more first payments as
a share issued after day 30 than every 2019 assignment, both at observed and
common 2019 state weights. For intrastate, the 2025 minus 2019 observed-mix
difference is +3.77 to +8.05 percentage points. For interstate it is +4.80
to +9.75 points. The interstate versus intrastate ordering in 2025 at day 30
is **not** identified even with common state weights. This is not a causal
estimate of any policy or program redesign.

**Lean 4** proves the count bound, integer attainability between its
endpoints, the separation implication, and arithmetic of differenced
intervals. It does not verify DOL's data, its measurement choices, the Python
extraction, or the empirical usefulness of a particular simulator design.

**Calibration boundary:** Use these as timing targets only for an observation
layer sharing the same issuance clock and selected payment frame. They do not
identify time to cash from job loss, transfers for the unpaid, benefit amounts,
dates of household hardship, or a link from payment delays to willingness to
move. No social outcome, causal institutional ranking, or new holdout is
claimed.

## Reproduction

The retained [compact extract](../empirical/ui_issued_payment_lapse/annual_state_histograms.csv)
contains all state/year/class duration marginals. Both its hash and the raw
download hash are in the [report](../empirical/ui_issued_payment_lapse/report.json).
The live raw download is revised by DOL and may no longer match the exact
snapshot; the offline compact version preserves the evaluated counts.

    python3 -m empirical.ui_issued_payment_lapse.lapse
    python3 -m empirical.ui_issued_payment_lapse.lapse --source ar9050.csv --emit-extract
    python3 -m unittest discover -s empirical/tests -p test_ui_issued_payment_lapse.py -v


The [issuance exposure extension](UI_ISSUANCE_EXPOSURE.md) bounds
pre-issuance days accumulated inside a window, beyond threshold counts.
