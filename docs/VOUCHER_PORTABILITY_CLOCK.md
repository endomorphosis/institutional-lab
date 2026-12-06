# A filing deadline is not a deadline to finish the move

The [origin funding fixture](VOUCHER_PORTABILITY_PREAPPROVAL.md) concerns
whether a voucher can be issued for a move. This separate observation
fixture starts with a valid receiver-issued voucher and tracks filing,
written decision and contract evidence. It tests a specific way the
[observed lease-up timing](VOUCHER_LEASEUP_TIMING.md) and a household's
remaining search time can differ, without attributing the observed
timing shift to this mechanism.

## Source rule and scoped conventions

[24 CFR 982.355(c)(13)–(16), December 3, 2026 snapshot](https://www.ecfr.gov/on/2026-12-03/title-24/subtitle-B/chapter-IX/part-982/subpart-H/section-982.355)
sets a receiving expiration floor of 30 calendar days after initial
voucher expiration; a timely tenancy request suspends the term.
[24 CFR 982.303(c)](https://www.ecfr.gov/on/2026-12-03/title-24/subtitle-B/chapter-IX/part-982/subpart-G/section-982.303)
ties the suspension to submission and written notification of approval
or denial. The [HUD guide, pp. 20–21](https://www.hud.gov/sites/dfiles/PIH/documents/HCV-Guidebook_Housing-Search-and-Leasing-Chapter_June-2025.pdf#page=20)
uses an inclusive filing deadline and a worked example: May 15 filing,
May 24 denial and June 29 pre-suspension expiration produce July 8
expiration, a nine-day shift. The fixture reconstructs that arithmetic
on elapsed days. Its day indices use that convention; day-end cutoff
includes receipts recorded on that day.

[HUD-52665, October 2026, Part II-B lines 1–3](https://www.hud.gov/sites/dfiles/OCHCO/documents/52665.pdf#page=2)
distinguishes no timely eligible request, executed Housing Assistance
Payment (HAP) contract with absorption, and execution with billing.
The billing line distinguishes execution and effective dates. Those
codes do not record the request and written-notice timestamps. A
missing filing in a partial log is not line 1; the official statement
also concerns unit eligibility, which this fixture does not adjudicate.
The fixture keeps a separate recording day. In keeping with the
[contract timing provisions](https://www.ecfr.gov/on/2026-12-03/title-24/subtitle-B/chapter-IX/part-982/subpart-G/section-982.305),
it permits execution before the effective day or within 60 days after
it, in these otherwise valid synthetic cases. Effective contract
evidence is counted only once both effective and recorded. It does not
prove occupancy, reimbursement, or actual cash receipt.

This is a narrow single-request trace, not a complete administration
or compliance engine. Arrival after expiration is outside scope
because an origin extension determination is needed. No additional
extension, cancellation, repeated filing, alternative inspection
procedure, conflicting receipt or retroactive correction is modeled.
Filing-stream completeness is a supplied premise, not inferred from
silence; written notice and contract availability are evaluated
separately.

## Synthetic replay

Origin expiration is day 60; receiver issues on day 50 and chooses day
90 as its baseline expiration. The household files day 85. Written
approval is notified day 105 and recorded day 107. A billed contract
is effective day 110, executed day 112 and recorded day 114.

| Snapshot | What the record supports |
|---|---|
| Day 95 | Timely filing, no visible written decision. The balance at filing was five days. |
| Day 107 | Written approval now visible; no contract evidence. |
| Day 112 | Effective day has passed, but contract execution is not yet visible. |
| Day 114 | Effective executed contract is visible; payer route is billed. |

A model that treats day 90 as the lease deadline would wrongly close
this case. A first filing on day 92 is late in the matched no-extension
case. No filing visible at day 95 is still unresolved if the filing log
is only complete through day 89; coverage through day 90 lets this
bounded observer label it no timely filing. A denial written on day 105
restores the same five-day balance, so a new search would have through
day 110 under the stated clock. The fixture does not simulate that
second search. Changing the payer to absorption changes neither the
filing nor the notice clock. Two billed contracts with the same closing
observation can also have different day-95 approval states; endpoint
records alone do not identify delay.

[Lean 4](../lean/VoucherPortabilityClock.lean) proves the restored
balance and its deadline test, the coverage premise, and the execution
lower bound for a visible effective contract. Lean does not interpret
a regulation or certify the program's historical administration. This
fixture uses no household records, estimates no rates or effects, and
does not run or change the society simulator. For a fair exit comparison,
record the same filing, decision, execution and evidence clocks under
each governance rule instead of treating all unfinished moves as refusals.

```sh
python3 -m validation.voucher_portability_clock.fixture > /tmp/portability-clock.json
cmp /tmp/portability-clock.json validation/voucher_portability_clock/report.json
python3 -m unittest discover -s empirical/tests -p test_voucher_portability_clock.py -v
```

The exact [replay receipt](../validation/voucher_portability_clock/report.json)
contains the two HUD PDF pins and all synthetic inputs and cutoffs.
