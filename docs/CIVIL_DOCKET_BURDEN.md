# A larger old civil docket can be a smaller share of pending cases

The [civil docket stock/flow benchmark](CIVIL_DOCKET_STOCK_FLOW.md) compares
completed-case speed with the aged share of a still-open stock. This replay
asks a separate question: can a summary based on numbers of old cases or on
equally weighted districts tell the same story as a summary weighted by pending
cases? It uses the same frozen U.S. Courts district columns for [June 2025](https://www.uscourts.gov/sites/default/files/document/fcms_na_distcomparison0630.2025.pdf)
and [June 2026](https://www.uscourts.gov/sites/default/files/document/fcms_na_distcomparison0630.2026.pdf):
93 districts across the eleven numbered circuits, including listed territorial
districts, excluding D.C. No new data or simulator runs are needed.

## What can be recovered from the publication?

Take the exact printed count `a` of civil cases over three years old and the
adjacent printed percentage, `k` tenths of a percentage point. Assume those
two entries share a denominator `n` and the percentage lies within half a
display unit of the unrounded ratio. The closed band allows either rounding
direction at an exact tie; no particular tie-breaking convention is assumed.
For every row in this panel, `a` and `k` are positive. The compatible integer
sizes are exactly the integers satisfying

    n >= a,  (2k - 1)n <= 2000a <= (2k + 1)n.

There is no substitution of the printed overall pending total, which covers
other case types. The assay rejects missing, unsupported zero, and inconsistent
rows rather than imputing a size. For each period and group, add the district
minima and maxima. A pooled aged share is the sum of counts divided by the sum
of compatible sizes, so its smallest value uses every district's maximum size
and vice versa. Those extrema, and the difference extrema across periods, are
attainable under the assumed independent district-period bands. These are
rounding bounds, not confidence intervals or a model of reporting error.

## Empirical replay

| June snapshot | Published aged count, summed | Compatible pending size | Pooled aged share | Mean of displayed district shares |
| --- | ---: | ---: | ---: | ---: |
| 2025 | 122,752 | 410,537–413,818 | 29.66%–29.90% | 15.66% |
| 2026 | 124,240 | 470,698–475,603 | 26.12%–26.39% | 14.35% |

Bounds in the table are approximate; the report stores exact fractions.
The stock of old cases rose by **1,488**, but the pooled aged share fell by
roughly **3.27–3.78 percentage points** because the compatible pending stock
grew faster. In the **First Circuit**, the mean printed district share went
from 18.10% to 17.82%, but the case-weighted share went from about
14.28–14.43% to 15.44–15.56%. In the **Second Circuit**, the case-weighted
direction cannot be certified from these bands: the possible change interval
contains zero. By design, the mean of displayed shares represents an equally
weighted district summary, not a precision-corrected estimate.

## What this means for the institutional model

Report old-case counts for unresolved workload and the case-weighted share for
exposure among the pending docket. If comparing places on equal footing, label
their equally weighted result separately. A lower share can arise without
clearing more old cases. This benchmark does not follow a filing cohort or
measure the chance of relief, judges' throughput, welfare, or a causal regime
effect. Large litigation concentrations and the mix of cases can dominate the
pooled result. None of these numbers assigns a score to neomonarchy or voting
or sets a simulator default.

Lean 4 proves the integer interval inversion, aggregation bound, and
cross-multiplied share ordering, with an arithmetic regression for the
pooled decline. It does not verify publication accuracy, the rounding
assumption, the Python analysis, or the behavior of courts.

Reproduce the exact report with `python3 -m empirical.civil_docket.burden`.

The [case-mix follow-up](CIVIL_DOCKET_CASE_MIX.md) uses two separate September
snapshots to show how excluding a single category can reverse the aged-count
trend. It does not pool those observations with the June district series.
