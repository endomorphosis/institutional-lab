# Who pays after a completed move?

The [sponsored admission fixture](SPONSORED_BOUNDARY_ADMISSION.md)
asks whether a household can fund a single service at entry. This
companion holds a **completed move** fixed and tracks recurring net
cost after entry. A household can leave one jurisdiction, keep the
same receiving administrator and get the same service, while a
different institution bears its cost. Counting just the people who
exit cannot identify which treasury remains exposed.

## Matched comparison

HUD's [Moves and Portability guidebook](https://www.hud.gov/sites/dfiles/PIH/documents/HCV_Guidebook_Moves_and_Portability.pdf)
distinguishes billing the initial agency and absorbing a port-in into
the receiving agency's own program. The synthetic replay uses one
completed move and three settled housing assistance payments (HAP)
of $800, $950 and $900. The receiving agency disburses HAP in every
case. Where billed, the initial agency reimburses the receiving
agency for those payments.

| Settled periods billed to origin | Origin net HAP | Host net HAP | Combined net HAP | Gross agency outflow |
|---|---:|---:|---:|---:|
| All three | $2,650 | $0 | $2,650 | $5,300 |
| First two | $1,750 | $900 | $2,650 | $4,400 |
| None | $0 | $2,650 | $2,650 | $2,650 |

Gross agency outflow adds the host disbursement and interagency
reimbursement. It is **not** program cost: the host also receives the
reimbursement. Host net cost is not the cash it needed before
settlement. Fees, reimbursement delays, reserves and behavioral
responses are outside this fixture. The mixed row tests settlement
accounting, not when agencies are entitled to switch arrangements.

Lean proves for any finite list of nonnegative payments that combined
net HAP equals household-linked HAP, that disbursement less settled
reimbursement equals the absorbed portion, and that switching from
fully billed to fully absorbed moves the entire burden to the host
without changing disbursement. This is not a proof of causation or a
change to the default simulator.

## Observed denominator check

The [HUD OIG audit, printed page 7](https://www.oversight.gov/sites/default/files/documents/reports/2020-09/2020-CH-0006.pdf#page=9)
reports the following 2018 leasing data for Oregon's Marion County
Housing Authority (OR014):

| Audit grouping | Unit-months | HAP | HAP per unit-month |
|---|---:|---:|---:|
| Port-out payments | 1,821 | $1,817,992 | $998.35 |
| Non-port-out | 9,053 | $4,226,055 | $466.81 |
| Combined | 10,874 | $6,044,047 | |

The port-out row accounts for **16.75% of combined unit-months** and
**30.08% of combined HAP**. The audit's displayed 20.11% and 43.02%
divide by the non-port-out row instead. Average HAP per unit-month was
**2.14×** the non-port-out average. Unit-months are not unique
households; origin-account payments do not count absorbed moves.
The audit selected this group of agencies for expensive port-outs
and did not identify an agency in shortfall due to portability. This
is not a national estimate, a causal effect of moving, or a measure
of local housing need. The observed amounts are not used to fix
the synthetic stream.

For an exit-discipline experiment, record geographic departure and
net liability separately before attributing changes in origin
finances to exit. Whether a retained obligation weakens or
strengthens discipline depends on the institution's other incentives
and capacity, which this accounting result does not identify.

Replay: `python -m empirical.voucher_portability.recurring`.

The [liquidity follow-up](RECURRING_VOUCHER_LIQUIDITY.md) holds settled
liability fixed and varies when the host receives reimbursements.

The [regional tax-base comparison](REGIONAL_TAX_BASE_EXIT.md) covers
a separate fiscal exposure: how much usable base leaves the region
when eligible capacity leaves a member jurisdiction.

For empirical limits of billed rather than absorbed voucher records, see
[the MTW portability benchmark](MTW_BILLED_PORTABILITY_BENCHMARK.md).
