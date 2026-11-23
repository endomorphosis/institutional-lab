# Alaska's dividend: administrative eligibility is not spendable cash

The native claim and return experiments distinguish reserved, delivered,
and usable food. The Alaska Permanent Fund Dividend is not a simulation of
tradable claims or resident exit. Its public administrative figures do,
however, expose a failure mode for a payment model that treats a valid
claim, an issued payment and money received by the applicant as one state.

## Source and measured quantities

The Alaska Department of Revenue's [2024 report](https://pfd.alaska.gov/docs/permanentfunddividendlibraries/annual-reports/2024-pfd-annual-report.pdf),
printed pages 16–18, and [2023 report](https://pfd.alaska.gov/docs/permanentfunddividendlibraries/annual-reports/2023-pfd-annual-report.pdf),
printed pages 16–18, separate application status from payment status.
The source file transcribes the historical December 31 margins; the 2022
and 2023 counts agree between the two reports. For these tables, “issued”
includes fully reduced dividends. “Applicant-directed” includes the
direct-deposit, warrant and multiple-method categories but **does not**
prove when the applicant could spend the money. Partial deductions can
reduce the applicant's amount, paper payment can arrive later, and there
are no person-level receipt records here.

| Dividend year, Dec. 31 | Eligible | Issued including full offsets | Applicant-directed | Eligible not paid: compatible range | Eligible without applicant-directed payment: compatible range |
|---|---:|---:|---:|---:|---:|
| 2021 | 637,427 | 623,656 | 613,886 | 13,771–44,387 | 23,541–54,157 |
| 2022 | 626,396 | 621,872 | 619,826 | 4,524–35,928 | 6,570–37,974 |
| 2023 | 628,406 | 620,482 | 617,694 | 7,924–45,604 | 10,712–48,392 |
| 2024 | 627,030 | 621,902 | 611,717 | 5,128–37,520 | 15,313–47,705 |

The report does not link eligibility and payment rows by applicant.
Given only a population of size N and two marginal counts A and B,
the possible overlap ranges from max(0, A+B−N) to min(A,B). The checked
Lean statement constructs all four cells for any integer in that interval.
The bounds are sharp given **only those margins**, not with all administrative
rules imposed. In particular, if every person in an issued category was
also eligible at this same cutoff, the separate conditional calculation
makes the lower endpoint exact. The report labels this as an assumption
instead of treating a subtraction as a joined record.

In 2024 the administrator counted 10,185 full reductions. Thus, regardless
of how the two year-end margins are joined, at least 15,313 of 627,030
eligible applicants (2.44%) were not in an applicant-directed payment
category by year-end. That is **not** a delinquency or denial estimate.
The 2024 report separately lists 11,948 dividends issued in calendar 2024
for dividend year 2023. These later counts include categories such as
review, appeal and extended filings. They are stored separately: there
is no crosswalk making those issues transitions out of the year-end
eligible-not-paid set, and the older-year issuance table is not a
disbursement hazard or a schedule of money received.

## How this constrains model use

A simulation can include a simplified same-tick paid-all endpoint as an
explicit idealization; it should not present it as reproducing this
administrative system. At minimum, distinguish eligibility, unresolved
or deferred issuance, payment to the applicant, and full offsets.
For return affordability, this is evidence for *keeping the states
separate*, not an estimate of the chance a migrant is paid or can return.
The data do not identify wait durations, portable or transferable titles,
exit incentives, household net liquidity, or whether specific payments
would have changed a real move. No probabilities or physical food values
are transplanted into the simulation.

Replay: `python -m empirical.pfd_settlement.assay`.
