# Home and workplace departures can have different fiscal effects

The [workplace benchmark](LODES_WORKPLACE_LINKS.md) distinguishes the
jurisdiction of work from the jurisdiction of home. This synthetic assay
shows a consequence for exit discipline: under one explicit credit rule,
even learning **both** marginal departure counts is not enough. Which
residents moved both their home and their work can determine the sign of
the focal owner's extraction incentive.

## Model contract

The fixed opening cohort has N people with both home and work at the focal
site. Restraint retains both links. Extraction has an exogenous gain G
before incremental receipt losses. It may induce H home-link departures and
W workplace-link departures by the endpoint; K people account for both.
The work link can be lost through a change of employer location, a new
workplace or leaving the covered job. Nothing depends on how other sites
split those links. Counts and rates are hypothetical fixed inputs.

The focal site collects R on a retained home link and S on a retained
workplace link. If it retains both links for one person, it subtracts
a fixed credit C from the combined charge, with `0 ≤ C ≤ min(R,S)`.
This is one stylized same-site credit, not a legal rule for credits across
states. It leaves a nonnegative combined charge of at least either
single charge. There is no credit after either link leaves. Rates and
ability to pay do not respond to extraction in this slice, and there are
no replacement, public spending, discounting or welfare terms.

| Extraction outcome | People | Focal receipts per person |
| --- | ---: | ---: |
| Both links leave | K | 0 |
| Only home leaves | H − K | S |
| Only work leaves | W − K | R |
| Neither leaves | N − H − W + K | R + S − C |

The receipt loss from opening is `L(K) = H·R + W·S − (H+W−K)·C`.
The increase in the owner's payoff from choosing extraction rather than
restraint is `G − L(K)`. Strictly negative favors restraint; zero ties.

## Sharp bounds and sign reversal

Nonnegative cell counts are equivalent to
`max(0,H+W−N) ≤ K ≤ min(H,W)`. Every integer in this interval corresponds
to a feasible table. Because `C ≥ 0`, lost receipts weakly increase in
overlap, so the endpoint tables attain the exact extrema. When `C=0`,
the two marginal departure counts are sufficient for **this** homogeneous
additive loss rule. For a positive credit, the payoff sensitivity to a
unit of overlap is exactly `−C`. These are sharp endpoint bounds, not a
claim that every number between them can be attained.

For two focal people, exactly one home exit and one job exit, R=S=4 and
G=2, hold everything fixed **within each row** except overlap:

| Credit | Different people leave each link (K=0) | Same person leaves both (K=1) |
| --- | ---: | ---: |
| None (C=0) | −6 | −6 |
| Partial (C=2) | −2 | −4 |
| Full (C=4) | +2 | −2 |

With full credit and different people, each keeps one taxable link,
so opening and closing receipts are both 8. If the same person loses
both links, the remaining person supplies only 4. The home count
and job count therefore cannot discriminate strict extraction from
strict restraint under this rule. A binary switch equating home exit
with loss of both links would pick the wrong sign in the disjoint case.

## Verification and limits

[Lean](../lean/WorkplaceReceiptOverlap.lean) verifies the feasible-overlap
equivalence, receipt-loss identity, monotonicity and sharp endpoint
witnesses, zero-credit invariance, and concrete strict sign reversal.
These are arithmetic results about the specified model, not a refinement
proof for Python. The Python tests independently enumerate every assignment
of two binary departure labels for rosters up to four persons across small
credit and receipt combinations, and test ties and invalid input.

```sh
python -m empirical.workplace_receipts.overlap
python -m unittest discover -s empirical/tests -p test_workplace_receipt_overlap.py
bash lean/check.sh
```

No fitted parameter, current tax rule, actual owner revenue or effect on
institutional welfare is claimed. LODES is a home-to-work cross-section:
it supplies neither marginal changes nor who lost both links relative to
a restraint outcome. A calibration effort would need aligned residence
and workplace changes, receipt rules and relevant contribution weights,
then a design that distinguishes extraction-induced changes from routine
ones. No native engine or default behavior changes.
