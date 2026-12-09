# Portability: cleared cash is not a ledger entry or a case match

A meaningful exit may depend on the receiving office being able to carry and
reconcile cross-jurisdiction claims. The existing [recurring settlement and
liquidity fixtures](../empirical/voucher_portability/) specify payments by
construction. This diagnostic instead asks when a bank-confirmed bulk
receipt can be attributed to a particular unpaid claim. It complements the
[scheduled fee](PORTABILITY_ADMIN_FEE.md) and
[workload](PORTIN_BILLING_WORKLOAD.md) checks; it does not change policy payoffs.

## Historical source, not a calibration sample

In an [October 2011 audit of Sanford Housing Authority](https://www.hudoig.gov/sites/default/files/documents/audit-reports/2012-1002.pdf#page=13)
(2012-AT-1002, printed/PDF pages 13–14), HUD's Inspector General identified
**more than $39,000** in incoming direct deposits reimbursing housing
assistance payments (HAP). Neither the general ledger nor the subsidiary
receivables ledger recorded those deposits. This is a counterexample to
“nothing posted means nothing received.” It is a strict floor for the
identified unposted amount, not the population's total collections, receipts
still available to spend, a reimbursement rate or an administrative fee.

A different finding compared HAP paid to landlords with amounts accrued as
receivables in December 2009–March 2010. The posting finding does not provide
a deposit-level roster or a matching unit-month denominator or deposit-date
series. Do not join the accrual gap to the receipt floor or use the accrual
test dates as the receipt dates. The audit did not attribute overall Section
8 deficits to these conditions. It separately records a prospective program
transfer; it does not establish how old arrears were ultimately settled.

## Exact synthetic diagnostic

The caller must establish one compatible cutoff and scope, and certify that
the listed cleared deposits are a complete record of the *modeled
reconciliation pool*. Each distinct deposit can go to the focal claim, only
to the pooled alternatives, or to either. “Either” is an explicit
remittance/candidate-set assumption, not the default for an unknown link.
There must be only these two destinations, known unpaid caps, divisible
payments, and no permitted unapplied balance within the pool. Other payer,
case, or time constraints must be resolved outside the diagnostic. Unmatched
cutoffs, unavailable amounts or links, incomplete scope and inconsistent
caps get no numeric focal bounds. Observed bank and book totals stay
separate. Book amounts, even if erroneous or missing, neither confirm nor
overrule bank receipts or remittance evidence.

Let `F`, `O`, and `E` be cents restricted to the focal claim, restricted to
the alternate pool, and eligible for either; let `A` and `B` be the unpaid
caps. The pool is feasible iff `F <= A`, `O <= B`, and
`F + O + E <= A + B`. Its complete focal interval in cents is
`[F + max(0, E - (B - O)), min(A, F + E)]`. The unspent *cap* is
not an unapplied deposit. Lean proves every integer inside the bounds has a
split of the original flexible receipts and every integer outside does not.
It does not prove that the historical or any future inputs meet the premises.

For example, hold cleared cash at **$150**, with zero posted in either book,
and the two unpaid caps at $100 and $150. If both deposits can match either
destination, the focal amount can be **$0–$100**. If independent remittance
evidence restricts the $60 deposit to the focal claim, the range is
**$60–$100**. Updating both books alone does not move the range. If a link is
unknown, the modeled reconciliation abstains instead. All amounts in this
example are synthetic, not a replay of Sanford transactions.

This bounds what could be *attributed* given verified receipts and
assumptions. It does not show which case was credited, when the cash was
spendable, what actually cleared outside the pool, whether parties complied
with law, or how any political regime performs. A later model can use this
layer to keep aggregate cash and case-specific auditable settlements
separate for both origin and host, not to infer strategic behavior from
bookkeeping failures.

## Reproduce

```sh
python -m empirical.voucher_portability.receipt_posting
python -m unittest discover -s empirical/tests -p test_portin_receipt_posting.py -v
make check
```

See the [design](../validation/portin_receipt_posting/design.md),
[exact report](../validation/portin_receipt_posting/report.json), and
[Lean propositions](../lean/PortInReceiptPosting.lean). Set
`PORTIN_SANFORD_OIG_PDF` to the official PDF (digest in the report) to
include exact source verification with Poppler.
