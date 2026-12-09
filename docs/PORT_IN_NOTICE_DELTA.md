# A late billing change differs from a late payment

Run508 distinguished geographic exit, who pays the owner, and
which office ultimately funds the same voucher. Here one tenant
stays at the same address under an already valid **ordinary billing**
arrangement. The change is in how much is authorized to be billed,
not in the tenant's paperwork, rent search, route, or actual receipts.

## Documentary rule and boundary

[HUD PIH 2016-09 §14.e, pp. 36–37](https://www.hud.gov/sites/documents/16-09pihn.pdf#page=36)
requires the receiving agency to notify the original agency of a
billing change using the updated forms, within 10 business days
after the change takes effect. When a notice of an increase is
late, the original agency need not pay the increase incurred before
notification. A properly identified decrease can still generate an
offset against later payments. Do not equate that obligation with a
refund that has already cleared. This differs from the original
agency owing but paying an authorized bill late (§15.a).

HUD gives two **worked illustrations**, not matched administrative
data: an October 2016 increase reported with forms received December
9 is first payable at the increased rate for January 2017; an
October decrease of $50 with forms received January 10 yields $200
to offset in future payments. The July 2026 [Clackamas County HCV
administrative plan, pp. 10-24–10-25](https://dochub.clackamas.us/documents/drupal/8ee6f7d1-0c36-48e4-9677-336b95fb9858#page=437)
also states the advance-notice window and differentiates a late
increase from a decrease. Use HUD's explicit business-day wording
here. The local plan corroborates the administrative mechanism,
not the operating status of the separate reciprocal agreement,
household eligibility, or whether anyone actually paid or offset.

## Matched synthetic cash and authority

Use four whole billing periods, same owner and address, old HAP
$100 per period, and $400 cleared cash from origin to host. The
host pays the owner at the revised rate for all four periods.

| Reported revision | Owner paid | Authorized origin HAP | Authorized unpaid | Owner spend above authority | Excess subject to offset |
| --- | ---: | ---: | ---: | ---: | ---: |
| Increase to $120, notice by day 10 | $480 | $480 | $80 | $0 | $0 |
| Same increase, late notice and two linked old-rate periods | $480 | $440 | $40 | $40 | $0 |
| Decrease to $80, accepted late notice | $320 | $320 | $0 | $0 | $80 |

The increase cases have the same $80 host cash gap. In the first,
all $80 is still an authorized claim. In the second, half is
outside the authorized increase. Even perfect collection of the
authorized claim leaves $40 of host spending unreimbursed in that
scenario. Day 10 is on time in the model; a separate day-11
example assumes one linked old-rate period. The analysis does not
derive the old-rate count from the day count or decide within-month
proration. The timing input concerns the required notification,
not a late receipt timestamp alone. The decrease spends less but leaves money to offset,
not a realized return.

If timing or the old-rate period link cannot be verified for the
increase, the modeled authorized amounts are $400, $420, $440,
$460, or $480. These are joint whole-period completions with the
same cleared cash, not a probability distribution, an unbroken
cash range, or proof that a notice was late. Each completion has
its own paired results; do not combine extremes from different
completions. Without a linked accepted change or reliably
attributed cash, this assay does not apply.

## What it adds to the exit model

A host's cash gap is not by itself a measure of a broken enforcement
mechanism or of what an incumbent lost from a move. The observable
gap can be separated into legitimate amounts to collect versus
spending for which the old payer was never authorized. Keep
time-stamped change notices and period linkage in the calibration
record, separately from payment and collection dates. This
single-case diagnostic infers neither how often billing changes
are late nor any effect on moving or regime performance.

The Lean 4 checks cover the truncated late increase, day-10/day-11
boundary, full recognized decrease, monotonicity in old-rate
periods, and signed reconciliation of authority, arrears and
offset. They do not prove the legal rule, calendar, Python
refinement, or payment behavior.

Reproduce with `python -m validation.portin_notice_delta.assay`,
`python -m unittest empirical.tests.test_portin_notice_delta -v`,
and `make check`. Set `PORTIN_NOTICE_DELTA_SOURCE_DIR` to the two
public PDFs named and pinned in the assay to run the raw checks.
No source PDFs are reproduced in the repository.
