# A proposed budget cut changes incentives without changing grant shares

The [FY2027 budget comparison, State Library p. 157](https://cga.ct.gov/ofa/Documents/year/APPJF/2026APPJF-20260331_Appropriations%20Committee%20Budget%20FY%2027%20Midterm%20Adjustments.pdf)
shows that the Governor proposed a cut the Appropriations Committee did
not include. Connecticut's [May 18, 2026 State Library Board minutes, p. 3](https://portal.ct.gov/csl/-/media/csl/meetings-and-agendas/slb05_26.pdf?hash=904576CE35A960DAF2325934064E69AD&rev=726465a8618a43c8bc5506f2e754ed0c#page=3)
record that the proposed **$140,727** BorrowIT cut did not advance
and the amount remained **$703,638**. The State Librarian's
[February budget testimony, p. 2](https://www.cga.ct.gov/2026/APPdata/TMY/2026HB-05032-R000217-Schander%2C%20Deborah%2C%20State%20Librarian-Connecticut%20State%20Library--TMY.PDF#page=2)
raised the possibility of libraries withdrawing. It did not estimate
their marginal costs or establish a response.

Test the unadopted $562,911 alternative, split equally between
the same gross and positive-net pools. The prior
[two-ended loan assay](BORROWIT_CT_MARGINAL_INCIDENCE.md) specifies
how each additional recorded loan changes the lender's award.
Reuse the FY2026 quantities in both arms, with no endogenous
changes in behaviors or eligibility. Scaling both pools changes
every modeled unrounded dollar amount by the same ratio
562,911/703,638, leaving shares unchanged. It can still change
whether a local benefit crosses a fixed absolute participation
threshold.

## One matching cost example, not a measured cost

Suppose the lender values an additional loan only through its own
marginal grant and needs that grant to **strictly exceed** a
hypothetical avoidable cost of 35 cents. Holding the same lender and
all other records fixed gives these examples under the documented
Waterbury sensitivity:

| Patron's home library (Darien lends) | Marginal cents, retained | Marginal cents, proposed | 35¢ test under proposed budget |
| --- | ---: | ---: | --- |
| Manchester | 45.5480 | 36.4384 | Pass |
| Bethlehem | 42.5152 | 34.0122 | Fail |

The two-case result holds for a common synthetic cost from about
34.0122 cents inclusive to 36.4384 cents exclusive (exact endpoints
are in the report). The home library matters because it may lose
positive-net weight, so the two loans affect the common bonus
denominator differently. This is not a direct charge to the patron
or the patron's home institution.

At 35 cents, of the 35,910 hypothetical distinct ordered row pairs,
13,370 pass at both funding levels, 238 pass only at retained funding,
22,302 pass at neither, and none pass only under the cut. The counts
are identical using raw gross weights and the Waterbury sensitivity.
Pairs are not sampled or weighted by actual traffic; some may not
even be feasible. Do not read these fractions as a change in the
number of loans or libraries participating.

Lean verifies the cleared scaling identity, monotonicity for a
nonnegative marginal weight, and the exact two-fixture threshold.
Independent tests recompute both budget amounts for all pairs without
using the scaling implementation.

## What is observed

The budget decision is documented; the lower level never took effect
in this proposal. The [FY2026 schedule](https://libguides.ctstatelibrary.org/ld.php?content_id=72702154)
reports expected awards. The [State Library's May 8 newsletter](https://myemail.constantcontact.com/CT-State-Library---DLD-Weekly-Wrap-Up---05-08-2026.html?aid=06xr39cjWfw&soid=1116756545918)
said payments had been sent, which is program-level evidence, not
recipient-level verification of the listed amounts or of receipt.
The assumed cost, marginal valuation and changing transaction are
synthetic; a policy response is not identified, and welfare and
political comparisons are outside this assay.

[Exact report](../empirical/borrowit_ct/budget_sensitivity_report.json):
`python -m empirical.borrowit_ct.budget_sensitivity`.

[Route exposure bounds](BORROWIT_CT_ROUTE_EXPOSURE.md) show what
the published row and column totals imply about traffic on these pairs.
