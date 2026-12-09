# Transferring voucher funding does not settle old bills

When administrative responsibility changes, future service may move to
a recipient without healing its existing balance sheet. The
[receipt-posting diagnostic](PORTIN_RECEIPT_POSTING.md) separates bulk
money received, accounting entries and attribution to a claim. This check
asks a different question: can a host fund one upcoming housing assistance
payment (HAP) by its deadline after a verified funding transfer?

## Policy and historical evidence, kept separate

In §7.6 of HUD's [May 2019 voucher guide](https://www.hud.gov/sites/dfiles/PIH/documents/HCV_Guidebook_Moves_and_Portability.pdf#page=27),
unresolved late interagency payments can trigger a discretionary transfer
process. Pages 27–28 describe the receiving public housing agency (PHA)
seeking resolution, notice and response, and an agency determination.
HUD then adjusts the annual contributions contracts (ACC): it moves the
affected baseline units and budget authority from the initial to the
receiving PHA, revises funding and ends their billing arrangement for the
affected families. The initial PHA remains responsible for outstanding
amounts due. The guide does not say the budget adjustment itself is a
dated bank receipt or repays the old balance. The rule authority is
[24 CFR § 982.355(f)(1)](https://www.ecfr.gov/current/title-24/subtitle-B/chapter-IX/part-982/subpart-H/section-982.355#p-982.355(f)(1)).
The modeled landlord HAP due date is not a reenactment of the interagency
deadlines in §7.5 or the notice/response clock in §7.6.

Separately, [HUD OIG's 2011 audit](https://www.hudoig.gov/sites/default/files/documents/audit-reports/2012-1002.pdf#page=14)
records a HUD-approved transfer of Sanford's portable voucher **program**
to other agencies effective January 1, 2011. This predates the guide and
does not establish that the specific later late-payment procedure was
used. Neither the transfer finding nor the earlier finding on missing
postings tells us the amount of old debt eventually collected for a
specific claim or the cash available at a particular deadline.

## Conditional one-deadline diagnostic

Start just before an effective transfer, with known spendable cash `C`
reserved for one modeled new HAP obligation, a known old claim `D`, and
known HAP due `H`. Track two disjoint types of distinct receipt lots after
the cutover: realized current HAP funding and cash recovered on that old
claim. Both must be independently usable for the modeled HAP, with no
double counting against opening cash, no competing claims on the money
and complete matched observation through review. No expected funding,
budget authority, ledger posting or claim face value enters cash. The
published budget field is context, not a normative cap on funds received
in the real program.

Let `F` and `R` be the typed cash usable on or before the deadline. The
cash funding gap is `max(0, H - C - F - R)`. The old claim remainder is
`D - R`; the outstanding balance is an asset claim, not cash. The minimum
recovery needed to close the gap is `max(0, H - C - F)`; if it exceeds
`D`, even paying this entire old claim in time cannot cover this due
amount. The diagnostic rejects duplicate or out-of-window lots, and
withholds numeric results for unknown or unmatched cash, a later transfer,
incomplete scope or recovery in excess of the known claim. It does not
simulate dispatch, borrowing, spending or future cycles. Amounts first
usable on the due day count; hours within that day are out of scope.
Later receipts appear only in the review totals, not the deadline test.

In the frozen **synthetic** example the transfer authorizes $100, but the
host has $0 opening cash and only $80 of current HAP funding usable on
day 10, when $100 is due. There is also a $60 legacy claim. If a separate
$20 recovery is usable on day 10, the funding gap is **$0**. If it is
usable on day 11, the funding gap on day 10 is **$20**. Both review
records show the same receipts and $40 legacy balance. Neither reveals
that anyone actually made or missed a HAP payment.

Lean proves the gap, balance and deadline arithmetic under those model
premises, not the transfer's institutional effects or the provenance of a
particular cash lot. The evidence supports separating reassigning service,
collecting old obligations, and timely payment capacity. It does not
estimate real agency solvency, sanction reach, household behavior or
which regime performs better.

## Reproduce

```sh
python -m empirical.voucher_portability.legacy_transfer
python -m unittest discover -s empirical/tests -p test_portin_legacy_transfer.py -v
make check
```

See the [design](../validation/portin_legacy_transfer/design.md),
[exact report](../validation/portin_legacy_transfer/report.json) and
[Lean statements](../lean/PortInLegacyTransfer.lean). Supply the pinned
PDFs via `PORTIN_TRANSFER_HUD_PDF` and `PORTIN_SANFORD_OIG_PDF` to
enable source replays with Poppler.
