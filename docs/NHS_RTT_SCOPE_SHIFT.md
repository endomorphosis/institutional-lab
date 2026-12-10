# A change in the reporting frame can obscure a waiting-list trend

Run525 isolates a documented change in what gets counted. NHS England's
2 February 2024 guidance moved affected community service pathways from
the referral-to-treatment (RTT) return to the community health services
collection. Removal from this report is not evidence that the underlying
care was delivered. This complements the [later stock-flow reconciliation](NHS_RTT_STOCK_FLOW.md),
which did not infer a cause for any balancing item.

## Published evidence

The [pinned original press notices and workbook](../empirical/nhs_rtt_scope_shift/sources.json)
distinguish three observations: the exact original official monthly
counts, approximate NHS estimates of the reporting impact, and a
separate weekly management extract. For the monthly stock, use Table 1
(PDF p. 6 in each notice); all acute trusts submitted in each period
(p. 1), which does not mean all services remained in scope. For the
tails, use the exact national counts on p. 1. The March file is the
publicly posted dated release PDF, with its expired prepublication
marking retained. This is not a revised time series or a linked cohort.

| Reference month end | Published incomplete pathways | More than 52 weeks |
|---|---:|---:|
| January 2024 | 7,575,914 | 321,394 |
| February 2024 | 7,539,716 | 305,050 |
| March 2024 | 7,538,800 | 309,300 |

The February notice (pp. 1–2) reports about **36,000** community
paediatric pathways excluded from February, from an initially estimated
impact of about **43,000** in that specialty, with more limited impact
elsewhere. The March notice (p. 2) says most of the remaining roughly
**7,000** were excluded in March. Neither provides an exact count of
omitted month-end pathways for both months. Excluded in March is not the
same as the **net** growth of the omitted stock since February: retained
community pathways can start or stop between snapshots.

The cited WLMDS workbook (Sheet1 A2, A4, A7:B10, A12, A15:A17) has
**42,990** pathways for the week ending 4 February, including
**36,780** at acute trusts and **6,210** at community trusts. It covers
submitted treatment-function codes 290 and 504, with none in 504, and
includes estimates for nonreporters and data-quality issues. Its
figures are neither a February month-end exclusion census nor
statistical bounds around the impact. In particular **36,780** is not
a more precise replacement for **about 36,000**.

## What changes direction under a common frame?

Write the counterfactual stock measured in the old frame as the
published stock plus the count absent solely because of the change in
reporting frame. Hold all other aspects of reporting fixed in that
construction. The common-frame change then equals the published
change plus the **change** in omitted stocks.

| Comparison | Published change | Net omitted stock increase that ties | Minimum that reverses direction |
|---|---:|---:|---:|
| Jan to Feb | −36,198 | 36,198 | 36,199 |
| Feb to Mar | −916 | 916 | 917 |
| Jan to Mar | −37,114 | 37,114 | 37,115 |

With zero omitted by *this particular rule* in January, a point
add-back of 36,000 would leave February lower by just **198 pathways**.
That is an illustrative calculation, not an observed adjusted total.
Assuming an add-back of 35,500–36,500 purely for sensitivity gives a
change of **−698 to +302**, allowing either direction. The ±500 was
chosen for the check; it is not an NHS range, sampling interval,
rounding rule, or upper bound on other affected services.

The February notice's two broad impacted treatment-function groups
declined by **48,506** together, while all other reported groups rose
by **12,308** in aggregate. The two groups contain unaffected
treatment functions too, so **48,506** is not an estimate of
reclassified pathways. For the separately printed >52, >65 and >78
tails, adding back the respective approximate point estimates still
leaves declines of 11,944, 14,709 and 2,644 pathways in the point
scenarios. Those are not realized treatment counts or a joint
identification interval. No affected >104 estimate was given in
the notices, so no >104 correction is imputed.

## Replay and limits

```sh
python3 -m empirical.nhs_rtt_scope_shift.replay --source-dir /path/to/sources --output /tmp/nhs-rtt-scope-shift.json
cmp /tmp/nhs-rtt-scope-shift.json empirical/nhs_rtt_scope_shift/report.json
NHS_RTT_SCOPE_SHIFT_SOURCE_DIR=/path/to/sources python3 -m unittest discover -s empirical/tests -p test_nhs_rtt_scope_shift.py -v
bash lean/check.sh
```

[Exact replay](../empirical/nhs_rtt_scope_shift/report.json) ·
[Lean statements](../lean/NhsRttScopeShift.lean). Lean verifies
conditional signed arithmetic, including the integer reversal
threshold and endpoints, not the size of the reporting effect. For
regime comparisons, either put both simulations through the same
reporting rule or report a separate range for the measurement change.
No single national snapshot provides a common-scope service rate.
No case-level link, care effect, model default or regime ranking is
changed here.
