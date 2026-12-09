# Mixed workload does not identify recurring portability billing cost

[Run 503](PORTABILITY_ADMIN_FEE.md) replayed a 2026 scheduled fee.
This follow-up checks a possible workload source without treating
historical workload as a current expense or proof of payment.
To test whether competing jurisdictions can afford to accept exit,
first separate the cost of processing new moves from maintaining
arrangements already in place.

## Historical evidence

[HUD's August 2015 final study, §4.2.3 and Exhibit 4-8](https://www.huduser.gov/portal/publications/pdf/AdminFeeStudy_2015.pdf#page=113)
reports a median of 100 and a mean of 155 minutes across 50 receiving
housing agencies with the requisite observations. It combines work on
new arrivals and billing/paperwork for existing arrivals during the
random-moment sampling exercise. Its denominator adds new transactions
to the average existing billed count (two months of billing records
divided by two), not the number of billed unit-months. Counts were not
available for all agencies. The exhibit note allows counts from the
sampling period or the prior year; the text discusses agency counts and
occasional lagged administrative substitutes. The published distribution
is across the agencies studied, not a pooled unit-month ledger.

In nine agencies mostly doing ongoing billing, the mixed average was
31 minutes per count during the eight-week period. Assuming most of
that time was billing throughout the year, the report approximated
202 annual minutes. It subtracted an estimated 100 annual minutes of
ordinary duties these agencies would not perform for a billed port-in,
leaving approximately 102 incremental minutes per year compared with
administering their own household. Neither 202 nor 102 is a separately
observed recurring transaction time or measured 2026 expense.

## Exact conditional accounting

Suppose a single **invented** agency records 310 closed workload minutes
for one new arrival and two billed unit-months in the same window. Its
HUD-style mixed ratio is 155 minutes per count: `310/(1+2/2)`. The number
matches the printed mean by construction, not by reconstructing an
agency. If work buckets are disjoint, recurring minutes equal total
minutes minus new-arrival minutes. Without a subtotal, 0 through 310
recurring minutes are attainable. If a separate record restricts new
work to 70–240 minutes inclusive, recurring work is also 70–240 minutes,
or 35–120 per billed unit-month in half-minute steps.

| Matched history | New work | Billing work | Billing minutes per billed month | Assumed fee less billing labor |
| --- | ---: | ---: | ---: | ---: |
| Mostly new work | 240 | 70 | 35 | +$18.24 |
| Mostly billing work | 70 | 240 | 120 | −$24.26 |

Both histories have the same mixed ratio, two billed months, and
310 combined minutes. The money column assumes a full $35.74 receipt
per billed month from the earlier **illustrative** fee schedule and
50 cents per minute solely to show a sign change. It excludes other
functions, overhead, subsidies, and settlement risks. It is not agency
profit, observed revenue or an estimate of whether staffing pays off.

The checker will retain a mixed ratio but not give a recurring range
if the matched work buckets are not closed. It also abstains for
unmatched windows, missing observations, or a zero billed denominator.
The buckets describe activities, not disjoint sets of people. For a cost
calibration, obtain same-window counts and separately allocated staff
minutes by task, payroll and overhead in the right period, and keyed
invoices and bank receipts. No policy, demand, regime or engine defaults
change. **Lean** proves conditional integer partition bounds and tests
that the reporting gate requires a nonzero denominator and matched scope;
none of those statements prove that a real agency satisfies the assumptions.

```sh
python3 -m empirical.voucher_portability.billing_workload > /tmp/portin-billing-workload.json
cmp /tmp/portin-billing-workload.json validation/portin_billing_workload/report.json
python3 -m unittest discover -s empirical/tests -p test_portin_billing_workload.py -v
```

Set `PORTIN_FEE_STUDY_PDF` to the official PDF to include the optional
hash and transcription check. The report pins the exact source bytes.
