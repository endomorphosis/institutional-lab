# A funding buffer can delay the incentive to retain residents

Does easier exit discipline an incumbent whose recurring funding is not tied
to current attendance? The [earlier fund-exposure test](WI_FUND_EXPOSURE.md)
varied how much of a net payment entered private payoff at one date. This
matched experiment holds exposure fixed across rules and changes *when* the
origin's attendance loss enters its funding basis.

## Institutional evidence, not a payoff calibration

California's Department of Education describes the 2025–26 Second Principal
Apportionment in its [certified calculation guide](https://www.cde.ca.gov/fg/aa/pa/calc25p2.asp)
and [apportionment page](https://www.cde.ca.gov/fg/aa/pa/pa2526.asp). In its
Local Control Funding Formula (LCFF), the school-district calculation uses
the highest of current average daily attendance (ADA), last year's ADA, and
the mean of the three preceding years. The guide contrasts that with
current-year attendance in the charter-school entitlement calculation.
The current-only arm is an accounting control, not a charter-versus-district
evaluation. The rule is observed in official administrative documentation.
No school-level attendance record, bank-date series, participation effect,
or private flow is measured here. In the actual calculation, grade spans,
adjustments, grant components, property taxes, and minimum state aid matter.
ADA is not enrollment headcount, geographical movement, or a bank receipt.

## Exact synthetic assay

The no-exit attendance path is 100 actual units every year, including the
three completed predecision years. One modeled departure removes one unit
either each year (persistent) or only in year 0 (one-year pulse, e.g. a
replacement restores attendance). The rolling arm uses previous *actual*
attendance, not previously funded units. The funding loss is funded
attendance with no exit minus funded attendance on the departing path.

| Attendance path | Current-year loss in years 0–3 | Rolling-rule loss in years 0–3 |
| --- | --- | --- |
| Persistent one-unit shortfall | 1, 1, 1, 1 | 0, 1/3, 2/3, 1 |
| One-year one-unit pulse | 1, 0, 0, 0 | 0, 0, 0, 0 |

Reuse the [three-jurisdiction offer menu](EXPIRING_EXIT_OFFER.md). Under
restraint the resident stays by assumption. Under extraction, the resident
values taking B now at 4 and waits for C (value 10, chance 1/2). Waiting
is worth 5 if B expires and 7 if B stays live. It is the strict best
choice in both arms. Conditional on extraction, departure probability is
1/2 or 1 respectively. Either reached destination costs the same origin
attendance; there is no destination-capacity or payment feedback.

The private loss per exit is the discounted sum of the **synthetic**
funded-unit losses multiplied by a stipulated exposure, at one payoff
unit per fully exposed funded unit. The owner chooses before the draw.
The margin is immediate extraction gain minus departure probability
times private loss per exit. Restraint is the zero reference. Year 0
has weight 1; later years have discount δ to the power of the year.
At four years and full private exposure, for gain 3/2:

| Rule and discount, persistent shortfall | Short margin | Live margin |
| --- | ---: | ---: |
| Current, δ=1 | −1/2 | −5/2 |
| Rolling, δ=1 | +1/2 | −1/2 |
| Current, δ=1/2 | +9/16 | −3/8 |
| Rolling, δ=1/2 | +61/48 | +25/24 |

With a live fallback the short-horizon (δ=1/2) owner extracts in the
rolling arm but restrains in the current-year arm: same resident route,
different timing of its fiscal effect. With δ=1 the rolling arm instead
disciplines extraction when the fallback remains live. For that arm at
gain 2, the live margin ties at zero; both owner actions remain optimal.
The one-year horizon sees no rolling-rule loss, and the zero-exposure
control leaves the whole gain regardless of attendance or deadline.

## Checks and boundaries

- **Lean 4** verifies max-rule monotonicity and the exact four-period
  identities for a flat baseline and a nonnegative shock, along with
  the scaled present-value, sign reversals and tie in this fixture.
  The identities are **not** a proof of Python refinement or California
  payments. Eight statements and four regression examples are registered.
- **Model:** the opt-in grid holds attendance and resident menu matched
  across both funding rules and enumerates 128 exact scenarios. No
  integrated simulation defaults change. The four-year truncation is
  deliberate; a persistent shortfall is still present in year 3 and
  would not magically disappear afterward. The comparisons use a
  single prior history and no owner response beyond the initial choice.
- **Empirical:** better coverage could protect service during a
  transition; the model has no service costs, quality response, cash
  financing, or welfare, and cannot rank the buffer. A later calibration
  would need matched cohorts, prior and current ADA, exact applicable
  funding exhibits and dated remittances, plus independent evidence about
  the authority's marginal exposure and predeparture alternatives.
  This tests one channel of the exit-discipline claim, not monarchy or
  succession in general.

Reproduce the [exact report](../validation/attendance_funding_exit/report.json):

```sh
python3 -m institutional_lab.attendance_funding_exit
python3 -m unittest discover -s tests -p test_attendance_funding_exit.py -v
```
