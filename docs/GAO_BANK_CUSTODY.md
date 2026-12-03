# EPA IRA outlays and the bank-to-recipient observation gap

An agency can report a disbursement even when the money has reached an intermediary rather than its intended final user. This [GAO benchmark](https://files.gao.gov/reports/GAO-26-108434/index.html#TOC_TABLE_2) separates those observations. It is input for the lab's measurement design, not a finding about the superiority of an institutional arrangement.

## Observed: one published funding ledger

GAO-26-108434, July 2026, Table 3 describes EPA Inflation Reduction Act funding as of **September 30, 2025**. The benchmark retains all nine printed program rows, the published total, and the distinction between a numeric rescission, an expiration label, and the printed dash for no amount. For each numeric column the printed values sum to the printed total at the published precision (numeric rescissions alone sum to $1,586.16 million). An expiration label is not a numeric zero or a measurement of an expired balance.

| Table 3 scope | Reported obligations | Reported agency disbursements | Disbursed / obligated |
|---|---:|---:|---:|
| All EPA IRA rows in Table 3 | $33,121.68M | $20,867.27M | 63.00% |
| Two rows with a documented financial-agent destination | $19,970.00M | $19,970.00M | 100.00% |
| Remaining rows only | $13,151.68M | $897.27M | 6.82% |

The two rows are the **National Clean Investment Fund** and **Clean Communities Investment Accelerator**. GAO reports, citing EPA officials, that the agency transferred their obligated funds to a private financial agent for distribution to grant recipients. They account for **95.70%** of the agency disbursement total. GAO reported that undistributed funds were frozen at the financial agent and that grant and recovery status was unclear in its review. It did not quantify the onward transfers or the remaining bank balance in this table. Those later report statements do not redate the September ledger or establish current custody. The **6.82%** figure excludes both rows from both sides of the ratio; it is another agency-ledger ratio, not a final-recipient rate or an estimate for the excluded rows.

## Conditional arithmetic: what would clear a half-obligations benchmark?

This is an illustrative threshold, not a target set by GAO or a performance standard. Assume we would count each dollar at most once, in the same cohort, and that eventual countable onward payments attributable to bank-routed and other disbursements lie within their respective gross published amounts. Denote the two hypothetical onward amounts by `x` and `y`, with `0 ≤ x ≤ $19,970.00M` and `0 ≤ y ≤ $897.27M`. The half benchmark uses the **full** obligation denominator: $16,560.84M in combined onward payments.

* Below **$15,663.57M** of bank-routed onward payment (78.44% of the booked bank outlay), reaching half would be impossible even if all other booked disbursements counted.
* From **$15,663.57M** up to, but not including, **$16,560.84M**, the result depends on the unknown other onward payments.
* At **$16,560.84M** or above (82.93% of the booked bank outlay), the threshold would be met even if none of the other disbursements counted.

These thresholds are inclusive at entry. They use printed amounts as exact points on the $0.01M grid; they are not estimates of transfers or a claim that the true dollar amounts are known to the cent. The upper caps are modeling assumptions for a fixed cohort of these dollars, not a measure of freeze size, new disbursements, recoveries, fees, or actual final-use spending. The uncertainty set does not incorporate unquantified qualitative evidence such as reports of undistributed amounts. In particular, its endpoints are witness scenarios, not historical reconstructions.

## Formal result, model boundary, and next measurement

[Lean 4](../lean/BankPassThrough.lean) proves possible and guaranteed threshold tests with unknown other payments under the stated cap, and constructs opposing downstream outcomes with the same booked caps when the target lies between the extreme cases. It does not verify GAO's source, imply the Python extraction is formally verified, or supply the missing onward ledger.

No simulation was rerun; no behavioral parameters or defaults changed. For an accountability comparison, keep statutory authority, agency obligation, agency cash outlay, custodian access/restrictions, recipient receipt, and final use separate. Link those layers by stable award/transaction IDs, recipient role, effective date, and reversal records before interpreting an approved or paid status as an achieved outcome. Apply the same measurement requirement under owner control and under other governance structures.

## Reproduce

```sh
curl -fL https://files.gao.gov/reports/GAO-26-108434/index.html -o /tmp/gao-26-108434.html
python -m empirical.gao_bank_custody.build_benchmark /tmp/gao-26-108434.html --output /tmp/gao-bank-custody.json
cmp /tmp/gao-bank-custody.json empirical/gao_bank_custody/benchmark.json
python -m unittest discover -s empirical/tests -p test_gao_bank_custody.py -v
```

SHA-256 of the official HTML used in this benchmark:
`56f8d3a7a266075b6d043532637d55e0395bc0e47468e3706535e8f82a7a2b02`.
