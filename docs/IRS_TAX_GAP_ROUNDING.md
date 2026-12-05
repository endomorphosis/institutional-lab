# IRS tax-gap projections do not support one recovery rate for all tax types

A fiscal simulation can distinguish timely receipts from cash arriving
after the due date. A single national recovery fraction would additionally
assume that every tax type recovers the same fraction of its gross gap.
This replay checks that assumption against the IRS's **tax-year 2022
projections**, not against realized cash or a causal enforcement study.

## Source and result

[IRS Publication 5870 (October 2024)](https://www.irs.gov/pub/irs-pdf/p5870.pdf)
displays gross gap, combined late payments, and residual net gap in
billions of dollars. [Publication 5869](https://www.irs.gov/pub/irs-pdf/p5869.pdf#page=4)
explains that the combined row includes both payments after IRS
administrative or enforcement activity and late voluntary payments.
The denominator here is **gross tax-gap dollars**, not all liability,
filed returns, taxpayers, or enforcement actions.

| Projection row | Gross | Combined late | Net | Compatible combined late / gross |
| --- | ---: | ---: | ---: | ---: |
| All taxes | 696 | 90 | 606 | 12.86–13.00% |
| Individual income | 514 | 68 | 447 | 13.12–13.22% |
| Corporation income | 50 | 10 | 40 | 19.00–21.00% |
| Employment | 127 | 8 | 119 | 5.91–6.69% |
| Estate | 5 | 4 | 0.4 | 90.00–92.78% |

Presentation percentages are rounded; the exact fractions and witness
dollars are in the [receipt](../empirical/irs_tax_gap_rounding/report.json).
Conditional on the display reconciliation below, the four type ranges are
strictly separated. Even the all-tax interval overlaps none of them.
In the estate row, blindly dividing the displayed $4B by $5B gives 80%;
that quotient contradicts the separately displayed $0.4B net gap under
the assumed rounding rule. This is not a diagnosis of an IRS error: the
displayed numbers are rounded independently for presentation. The total
includes excise, which is not printed as a separate row. The corporate
nonfiling marker has no estimate and is not read as zero.

## Exact accounting model and formal scope

Treat each figure as lying within half a unit of its printed last digit,
using a **closed** envelope; for example, $0.4B means [0.35, 0.45].
This rounding sensitivity assumes no particular handling of ties. It is
not a confidence interval for the underlying IRS projections. For each row
separately, impose gross = combined late + net and nonnegative dollars.
No precise cross-type add-up, liability constraints, or gap-component
summation are imposed. Adding valid constraints could tighten these
envelopes but cannot give a common share in this model.

With feasible combined late $l$ and net $n$, the ratio $l/(l+n)$ is
increasing in $l$ and decreasing in $n$. At the smallest feasible $l$,
choose the greatest feasible $n$; at the largest feasible $l$, choose the
smallest feasible $n$. The intersection with the gross strip makes those
two corner pairs bound the other pairs in the relevant coordinate order.
The replay checks both witnesses against all three display intervals.
Bounds are sharp **per row** under the stipulated constraints, not a
simultaneous feasibility claim across tax types. [Lean
4](../lean/TaxGapRounding.lean) proves the scaled corner inequalities
and cross-multiplied ratio ordering; the source and projection are not
theorems.

## Calibration use and limits

Use the type ratios as provisional targets for a matching **combined**
late-receipts endpoint, with projection uncertainty handled separately,
not as regime-specific defaults or direct measures of coercive capacity.
The report does not split voluntary late payment from enforcement-related
payment, identify a payment clock, or establish what an extra dollar of
enforcement spending collects. Tax types differ in who pays, reporting,
and administrative treatment; their ordering is not a regime comparison.
No simulator parameters changed and no worlds were run.

To reproduce from the pinned [PDF](../empirical/irs_tax_gap_rounding/sources.json)
with Poppler's pdftotext:

```sh
python3 -m empirical.irs_tax_gap_rounding.replay /path/to/irs-5870.pdf
```
