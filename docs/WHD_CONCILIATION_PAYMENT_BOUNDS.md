# Wage conciliation: assessed dollars are not verified receipts

An enforcement model can treat an agreement as fast to close without
assuming it has paid anyone. This benchmark targets the observation layer:
case closure, assessed dollars, the reported count affected, and cash
reaching workers should not collapse to one outcome. It complements the
[recipient-overlap benchmark](FLSA_RECIPIENT_OVERLAP.md), which asks about
overlap between remedy categories rather than whether money was received.

## Empirical evidence from the audit

[DOL OIG report 19-21-008-15-001, Table 2](https://www.oig.dol.gov/public/reports/oa/2021/19-21-008-15-001.pdf#page=13)
gives counts and back wages associated with conciliations. FFCRA is the
Families First Coronavirus Response Act; FLSA is the Fair Labor Standards Act.
The accompanying text identifies the FFCRA count as cases concluded from
April 1 to October 26, 2020 (printed p. 8). Non-FFCRA rows are from the FY2020
analysis (pp. 9–10). These are not a matched period or matched populations.
“All Other Acts” is the residual group as printed, not a single policy.

| Table 2 row | Concluded cases | Conciliations | Assessed wages | Reported affected | Dollars / conciliation | Dollars / reported affected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FFCRA | 3,586 | 3,102 | $1,982,362 | 1,701 | $639.06 | $1,165.41 |
| FLSA | 20,834 | 8,651 | $6,422,000 | 8,351 | $742.34 | $769.01 |
| All Other Acts | 5,479 | 187 | $55,940 | 35 | $299.14 | $1,598.29 |

FLSA plus All Other Acts reproduce Table 1's final non-FFCRA counts exactly:
8,838 conciliations / 26,313 cases (33.59%). Pooling the table as printed
gives 11,940 / 29,899 (39.93%); this is an arithmetic check, not a
same-period rate. FFCRA has more assessed dollars **per reported affected**
than FLSA, but fewer **per conciliation**, even before addressing payment.
The denominator is the count published by OIG, not proven unique people,
paid recipients, or the population experiencing violations.

On printed pp. 8–10, OIG describes a practice that could record a conciliation
as paid after a payment date passed without renewed contact from the worker.
Some investigators followed up, but the audit does not establish dollar
receipts for these rows. The agency's response (p. 22) describes both
verified payment and silence after the due date as paths to closed-as-paid.
Lack of confirmation does not prove nonpayment. Nor does a later
[WHD indicator in the department's FY2025 performance report](https://www.dol.gov/sites/dolgov/files/general/budget/2027/FY2025APR-FY2027APP.pdf#page=52)
identify the two 2020 cohort shares.

## Conditional model diagnostic

Let $p_A$ and $p_B$ be the fractions of listed FFCRA and FLSA dollars that
reached workers, each separately ranging from zero to one. This is a
sensitivity assumption for the listed dollars, not an estimate,
a time-to-payment model, or a fraction of workers. Fix the published affected
counts. The FFCRA-minus-FLSA cash gap per reported affected is
$p_A(1982362/1701)-p_B(6422000/8351)$ dollars. For positive $p_B$, the
gap is positive exactly when $p_A/p_B$ exceeds $780273000/1182478933$,
about **0.65986**. Both shares zero gives a tie; with FLSA zero and FFCRA
positive the gap is positive. For example, the gap is **+$396.40** if both
shares are one and **−$186.30** if FFCRA is half and FLSA one.

The gap has sharp dollar bounds **[−$769.01, +$1,165.41]**, rounded here,
within this accounting model. They are attained by setting the shares
to (0, 1) and (1, 0); these are logical witnesses, not evidence that
either happened. No probability distribution is assigned to the shares.
This is not a causal comparison between acts, enforcement tools or
government regimes. No society worlds were run and no simulator defaults
changed.

## Formal result and reproduction

[Lean 4](../lean/ConciliationCashBounds.lean) proves the scaled integer
bounds and endpoint identities; the regression checks the exact break-even
and sign witnesses after positive denominators are cleared. Lean does not
authenticate the audit, prove payment fractions, or validate a social model.
The parser checks the pinned PDF and reproduces the
[exact receipt](../empirical/whd_conciliation_payments/report.json) with
integer and rational arithmetic. With Poppler's pdftotext installed:

```sh
python3 -m empirical.whd_conciliation_payments.replay /path/to/whd-oig.pdf
```
