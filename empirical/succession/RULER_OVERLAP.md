# Does the historical gap survive a common-support restriction?

Use the same [accession cohort](RULER_RECORDS.md), its fifth inclusive calendar-year bin, both deposition codings and the source's archived primogeniture label. Now compare labels only within each polity or each polity and fixed calendar bin, dropping strata without both labels. A stratum with label counts `n0,n1` gets weight `n0*n1/(n0+n1)`, normalized over all eligible strata. It is weighted toward strata with substantial observations of both labels. Combine the two finite-cohort completion bounds by subtracting the upper risk for label 1 from the lower risk for label 0, and vice versa. No statistical uncertainty is included.

| Strata | Shared cells (polities) | Shared reigns (label 0 / 1) | Authors' coding difference | Alternate coding difference |
|---|---:|---:|---:|---:|
| Polity | 10 (10) | 266 / 124 | +10.7 to +14.6 pp | +3.1 to +7.0 pp |
| Polity × 100 years | 14 (10) | 41 / 33 | +20.9 to +22.6 pp | +5.8 to +7.4 pp |
| Polity × 50 years | 9 (6) | 21 / 9 | +21.0 pp | +7.1 pp |
| Polity × 25 years | 3 (3) | 8 / 3 | +12.5 pp | +25.0 pp |

The comparison remains positive under both codings after dropping any one common-support polity for the first three designs. In the narrowest comparison, dropping one polity can reverse the authors' coding (minimum −25 points); only eleven reigns support that comparison. Refining strata changes both the comparison and the population it represents; it is not a sequence of improvements to the same causal estimate. The label itself is not an independently verified ex ante rule. These diagnostics do not control historical selection, establish a causal effect, or define a simulator calibration target. Keep the sample loss visible rather than treating the unmatched reigns as exchangeable.

Reproduce: `python3 -m empirical.succession.ruler_overlap`. The [exact report](../../validation/succession_ruler_overlap/report.json) includes stratum sizes, weights and all leave-one-polity bounds; its [independent check](../../validation/succession_ruler_overlap/independent_review.py) uses SQL matching and a cross-product calculation rather than subtracting within-stratum rates in Python.

See the [held-out succession-label forecast audit](../../docs/SUCCESSION_LABEL_TRANSPORT.md) for a distinct comparison on the same archive with separate polity and chronological tests.
