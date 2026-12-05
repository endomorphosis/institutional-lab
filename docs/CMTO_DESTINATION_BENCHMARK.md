# A mobility intervention can change destinations without raising total placement much

In Phase 1 of the Seattle and King County randomized Creating Moves to
Opportunity study, households offered customized assistance were much more
likely to lease in designated high-opportunity neighborhoods. Their estimated
rate of using the voucher anywhere changed much less.

| First voucher lease outcome | Control | Offered assistance | Difference |
| --- | ---: | ---: | ---: |
| High-opportunity lease | 15.4% | 53.2% | +37.8 pp (SE 4.2) |
| Any lease before voucher expired | 86.8% | 87.3% | +0.5 pp (SE 3.3) |
| Other voucher lease (any minus high) | 71.4% | 34.1% | −37.3 pp |
| No voucher lease before expiry | 13.2% | 12.7% | −0.5 pp |

Source: Bergman et al., [author manuscript, Figure 3A and 3B](https://opportunityinsights.org/wp-content/uploads/2019/08/cmto_paper.pdf#page=95),
[AER article](https://doi.org/10.1257/aer.20200407). The first two rows are the
published rounded rates; the last two are accounting residuals. Both panels
use the same Phase 1 analysis sample excluding five transfer cases. Plotted
treatment rates are control means plus housing-authority-adjusted treatment
effects, not raw counts. Panel C selects households who leased, a
post-treatment outcome, so it is not used to construct these joint bounds.
Not using the voucher before expiry is not the same as never moving.

## What the two arms do and do not identify

Treat the displayed arm rates as plug-in marginal probabilities of the
outcomes under two counterfactual assignments. The same household is not
observed under both assignments. Nevertheless, every joint table matching
these marginals puts **at least 24.6% and at most 53.2%** of households in
the cell "other voucher lease under control, high-opportunity voucher lease
under treatment."

For a joint table of total one, a cell cannot exceed either its row or
column total. Its lower bound is their sum minus one, or zero if negative:
at most the complement of its row can supply its column from elsewhere.
Here the sum is `0.714 + 0.532`, leaving at least `0.246` in the
other-to-high cell. Two valid 3-by-3 tables attain these endpoints; any
intermediate value is feasible by mixing them. The result does not assume
that no household loses a voucher lease or leaves a high-opportunity area.

The same arithmetic allows **0.5% to 13.2%** to gain any voucher lease and
**0% to 12.7%** to lose one. These ranges are linked: their difference
must be the net half-point change. The aggregate estimate is not evidence
that each household's placement decision stayed unchanged. Nor does its
standard error establish equivalence.

The sharp interval is conditional on the displayed point estimates, not a
confidence interval or a count of known transitions. Display rounding alone
can lower the 24.6-point floor by at most 0.15 percentage points; sampling
uncertainty is separate. No regime parameter or individual benefit is
identified by this exercise, and the Phase 1 results are not a claim about
all voucher support programs.

## Model check

An exit model that records only whether people move would miss this
benchmark's destination response. Track where households can go separately
from whether they move at all. The exact replay generates endpoint tables
and Lean checks the generic cell bounds, the concrete bound and both
witnesses.

```sh
python -m empirical.cmto_destination.replay
python -m unittest empirical.tests.test_cmto_destination
```

The [Phase 2 replication](CMTO_PHASE_TWO_BENCHMARK.md) checks where the same
accounting generalizes and where the overall lease-up response differs.

For a separate Phase 1 follow-up sample, see the
[later residence benchmark](CMTO_LATER_RESIDENCE_BENCHMARK.md).
