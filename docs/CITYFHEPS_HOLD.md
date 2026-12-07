# A landlord's unit hold, a signing payment, and a refund

Holding a destination unit and financing the wait are separate. A receiving
jurisdiction can quote the same incentive under two payment schedules, yet
which landlords can keep a unit available can differ. This is a bounded
mechanism for an exit model, not evidence favoring a governing regime.

## Historical evidence: what the records do and do not show

- The [September 2018 HRA-145 voucher](https://www.nyc.gov/assets/hra/downloads/pdf/cityfheps-documents/hra-145-e.pdf)
  specifies an additional check of one month's rent at lease signing, subject
  to eligibility, inspection, documents, overlapping-payment and signed
  lease conditions. It requires a refund if the tenant does not move in
  after signing, and says the form itself does not create an enforceable
  guarantee by HRA. Check issuance is not a recorded clearing event.
- [OSC audit 2023-N-1, PDF pp. 14 and 30](https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2025-23n1.pdf#page=14)
  reports about $45 million paid to about 24,000 landlords from January 2019
  to March 2024. The auditors identified 916 cases coded Augmented CityFHEPS
  with about $1.7 million in incentives. DSS said a shared exit code could
  misclassify cases. The audit also identifies one agreed-ineligible $2,467
  incentive without evidence that recoupment had started, and says the 2021
  policy bulletin did not state the Augmented exclusion described by staff.
  Do not divide cases by landlords or treat the flagged amount as recovered,
  as unpaid as of today, or as a confirmed universe of overpayments.
- The [DSS May 2025 corrective plan, PDF pp. 6–7](https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2025-23n1-response.pdf#page=6)
  describes an investigation and referral process, a July 2024 lease tag,
  and a future system restriction. It does not report recovery on the
  flagged cases. Improper-payment recoupment in the audit is a separate
  trigger from the signed non-move refund in the voucher.

These are dated, version-pinned records, not a statement of current
eligibility, rights, cash balances, or the absence of later collections.

## Model: spendable cash at the hold cutoff

At fixed incentive I, compare payment at signing with a hypothetical
advance that is spendable before carrying cost K is due. With opening
cash W, the advance adds a hold exactly when W < K ≤ W+I. Both arms face
the same branch: no signing, signed but no move, or move if signed.
The hypothetical advance also must be repaid if there is no signing.
This added contract term is **not** from HRA-145. X arrives after the hold
decision and cannot finance it. We assume one collection opportunity
with no other creditors or collection costs. It collects at most the
incentive face and then-spendable cash, and only if timely.

With W=2, K=4 and I=3, signing payment alone cannot keep the unit available.
The advance pays the cost and leaves one cash unit. The outcome changes
with the branch or collection clock:

| Potential branch | Later cash X | Collection by cutoff? | Advanced arm: moved / collected / outstanding |
| --- | ---: | --- | --- |
| Move if signed | 0 | Yes | Yes / 0 / 0 |
| Sign, then no move | 0 | Yes | No / 1 / 2 |
| Sign, then no move | 2 | No | No / 0 / 3 |

In that last row, sufficient cash is present but no recovery has settled.
Had collection been timely with the same X, all three units would be
returned. In a funded failure with timely collection the outstanding
amount is max(0,K−W−X), not automatically the full incentive or zero.
When the two policies both hold and sign, cash and outcomes are equal
after signing under the same branch and collection clock.

Across 2,400 paired inputs (4,800 ledgers), the advance adds 360 holds,
240 signings, and 120 moves in the fixed potential branches; it removes
none. All 960 common-signing pairs have identical post-signing ledgers
net of the timing labels. Among the 120 extra holds that fail when
collection is timely, 60 leave principal outstanding; the other 60
repay in full. An additional 60 late-collection failures in the
advance-only hold band have sufficient cash but no recovery by cutoff.
The equal-weight grid counts are not rates or probabilities.

## Reproduce and interpret

[Source pins](../empirical/cityfheps_hold/sources.json),
[frozen design](../empirical/cityfheps_hold/DESIGN.md),
[model report](../empirical/cityfheps_hold/report.json), and
[independent audit](../empirical/cityfheps_hold/INDEPENDENT.txt).
With the exact source PDFs, Python 3 and `pdftotext`:

```sh
python empirical/cityfheps_hold/report.py --source-dir ../source --output /tmp/hold-report.json
cmp /tmp/hold-report.json empirical/cityfheps_hold/report.json
python empirical/cityfheps_hold/independent.py --source-dir ../source
python -m unittest discover -s empirical/tests -p test_cityfheps_hold.py -v
bash lean/check.sh
```

[Lean](../lean/CityFhepsHold.lean) checks seven conditional arithmetic
statements, including the funding band, conservation, repayment shortfall,
and the late gate. It does not prove that the simulator implements those
claims for all cases, or that its rules represent actual landlords or
municipal agency operations. The independent Python audit checks cash and
event order on the specified grid. This model fixes potential branches:
it does not estimate participation, supplier response, vacancy costs,
clearing/loss rates, displacement of alternative tenants, or causal
effects on exit, welfare, or discipline. No world mode or default changed.
