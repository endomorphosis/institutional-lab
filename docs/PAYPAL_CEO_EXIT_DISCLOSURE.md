# Executive handover: control, claims and company expense are separate

The [retained-claim model](REMOVAL_RETAINED_CLAIM.md) asks whether an
outgoing executive still receives cash after losing office. PayPal's
2026 handover gives a documented corporate measurement example. The
filings distinguish the office transition, termination of employment,
conditional severance rights and the issuer's accounting. They do not
supply a comparable no-handover path or a recipient cash ledger.

## Observed dates, as reported by PayPal

- **February 2:** Alex Chriss ceased to hold the CEO role and resigned
  from the board. Jamie Miller became interim CEO.
- **March 1:** Enrique Lores took over as the permanent CEO.
- **March 2:** Chriss's employment ended after a non-officer transition
  period. The proxy used the stock close on this date to value the
  continued-vesting RSUs.

The [February 3 Form 8-K](https://www.sec.gov/Archives/edgar/data/1633917/000119312526035860/d68718d8k.htm)
reports the February change and planned handover and employment dates.
The [April proxy](https://www.sec.gov/Archives/edgar/data/1633917/000119312526145721/d59508ddef14a.htm)
records the March events and specifies the conditional separation
arrangement. Date subtraction puts the permanent successor 27 calendar
days after the office exit and employment termination 28 days after it.
It would be incorrect to treat those 28 days as continued CEO control.
It would also be incorrect to label the exit a misconduct sanction:
the company used its without-cause severance terms. The same proxy
describes separate clawback authority for specified circumstances;
the existence of that policy is not proof that it was used here.

## Three measurements of different things

| Measurement | Reported or calculated value | What it does not establish |
| --- | ---: | --- |
| Cash-denominated lump sum and amount equal to the earned but unpaid 2025 bonus | $6,075,000 + $2,646,000 = **$8,721,000** | Amount or date actually received |
| Continued-vesting RSUs, marked at the March 2 close | **$5,799,664** | Vested, sold or received shares |
| Up-to COBRA coverage and outplacement estimate | $54,237 + $6,750 = **$60,987** | Cash delivered to the executive |
| Proxy departure package total, including the above | **$14,581,651** | An unconditional cash payment or all income after office |
| Issuer's Q1 non-GAAP reconciliation item identified as CEO exit costs | **$10 million**, at the table's precision | A recipient receipt or the full proxy package |

The proxy conditions the benefits on the separation terms and reports
a dash in the performance-based RSU line. It separately reports base
salary during the non-officer period at the annual rate, not an amount
to add to the package total. The [Q1 earnings release](https://www.sec.gov/Archives/edgar/data/1633917/000163391726000065/pypl1q-26earningsrelease.htm)
ties its separate company expense adjustment to the same separation,
including severance and stock-award expense. The company need not value
the same instruments or recognize the same expenses on the same dates
as the proxy. The amounts must not be added, and their difference is
not an unpaid balance. Separately, the proxy's March 25 stock ownership
table lists 505,191 beneficial shares (under 1%). The table's rule can
include near-term options and RSUs; this is not a vested share count,
a control percentage, or an amount to add to the exit package.

## Exact tests and limits

If the Q1 display uses nearest-million rounding with halfway values rounded
up, the numerical distance from the proxy total stays above $4,081,651.
So ordinary display precision alone cannot equate the two printed
totals under that assumption. This is a numerical comparison, not a
reconciliation of recognized expenses and receivables.

If the RSU mark is the $45.63 close times a whole number of units
rounded to the nearest dollar, only **127,102 units** fit the display:
the product is $5,799,664.26. This is a conditional recovery of a
valuation input, not proof that exactly that many shares vested or were
delivered. Lean 4 verifies uniqueness under that rounding convention
and the display gap bounds; it does not validate the source or the
accounting policy.

**Empirical scope.** This one issuer episode shows why recording zero
continuation claims whenever a person leaves office is not a safe
measurement convention. It does not identify an actual amount paid, the
incentive of the former CEO, a replacement-caused dividend change, or
a political regime comparison. No new simulated world or model default
changed. A calibration dataset would link office dates, employment dates,
contractual grants, payout and vesting events, and original beneficiary
identity, before fitting a post-office continuation payoff.

## Reproduce

Download the three linked EDGAR HTML documents without transforming the
captures. The replay verifies the recorded byte count and SHA-256 before
extracting the selected events and tables, and never executes the HTML.

```sh
python3 -m empirical.paypal_ceo_exit.assay current.html proxy.html earnings.html
python3 -m unittest discover -s empirical/tests -p test_paypal_ceo_exit.py
```

[Pinned sources](../empirical/paypal_ceo_exit/source.json) ·
[Retained report](../empirical/paypal_ceo_exit/report.json)
