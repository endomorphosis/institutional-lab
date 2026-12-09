# A final recovery rate does not date spendable cash

A successor can take over while some claims on the old institution
are still unresolved. For an exit mechanism, record continuity of
service, residual claim eligibility, and the date funds actually
become usable separately. The [FDIC resolution-clock audit](FDIC_RESOLUTION_CLOCK.md)
measures a different boundary: public operation versus effective
private assumption.

## Observed: nine reported postings, not a depositor ledger

The [FDIC dividend table, fund 10030](https://closedbanks.fdic.gov/dividends/bankfind/Dividendindex?fin=10030)
reports that 1st Centennial closed January 23, 2009. The first of the nine
captured deposit-priority rows has a pay date 158 calendar days later.
The FDIC reports 32.936% cumulative on that row and no newer row by
day 365. The reported total first passes 50% at day 943 (53.271%).
The final row reports 78.497% at day 5,165. Before the
first captured row there is no posted amount in this series; the
replay returns null, not an observed deposit recovery of zero.

The displayed increments sum to 78.495%, not 78.497%. The 0.002
percentage-point difference first appears on the 2018 row and
persists through the final row. We preserve both source columns
and report the difference without assigning a cause or filling it
with a fictional payment. The original plural priority label on the
first row is retained; the capture groups it with the other
deposit-priority rows for this case.

The [Centennial closing announcement, p. 1](https://archive.fdic.gov/view/fdic/3856/fdic_3856_DS1.pdf#page=1)
announced that the purchaser would assume insured deposits, with
brokered deposits excluded from that transaction and insured brokered
funds to be paid to brokers by the FDIC. It is an announcement, not
a linkage between a claimant, a balance, a payment and a usable date.
Nor does the mere existence of a depositor-priority series identify a
household that lost access: the [America West announcement, p. 1](https://archive.fdic.gov/view/fdic/3798/fdic_3798_DS1.pdf#page=1)
announced assumption of all deposits, and [its public priority series](https://closedbanks.fdic.gov/dividends/bankfind/Dividendindex?fin=10057)
still shows a final depositor-priority row (61.910% cumulative). Neither
source identifies who held residual or subrogated claims. The
percentages are not shares of pre-failure deposit balances, of
households, of insured money, or of balances held back.

## Model: equal eventual money, different deadline result

Stipulate an already-allowed $1,000 claim subject to these nine increments,
$200 in other cash and a one-time $500 expense due at day 365.
Treat each displayed increment as an exact stipulated payment on
this base and add it only on its modeled clearance day. All three
cases use the same posted dates, amounts and eligibility; a common lag
shifts only clearance.

| Stipulated lag | First spendable payment | Available by day 365 | Shortfall | Gross cash by day 5,373 |
|---:|---:|---:|---:|---:|
| 0 days | day 158 | $529.36 | $0 | $984.95 |
| 207 days | day 365 | $529.36 | $0 | $984.95 |
| 208 days | day 366 | $200.00 | $300.00 | $984.95 |

The 207/208 boundary is a stress test chosen to straddle the deadline,
not an estimate of payment lag. Gross cash is before any spending; the
test does not execute the expense or model loans, interest, other
transactions, settlement-day ordering, or later losses caused by missing the
deadline. The $784.95 stipulated receipt total uses displayed increments,
not the separately reported 78.497% cumulative rate. Without payee
eligibility, clearance evidence and the expense deadline there is no
identified funding rate. In particular, quick continued service and a
long residual-claim tail can coexist without showing either was typical.

## Formal result and applicability

Lean proves that available balance is nondecreasing by inclusive
deadline under a fixed nonnegative receipt schedule and no outflows,
that a late credit does not count, and that matched amounts give
equal terminal balances once all clear. It checks the finite counterexample
to inferring timely liquidity from equal eventual cash. The proof
neither validates the source table nor establishes who could spend
money when. The result gives regime comparisons a testable distinction
between a paper exit right and financing an actual move. It is not
evidence of voluntary exit, a finding about which regime is better,
or a claim that bank resolutions are equivalent to jurisdictional exit.
No society-model defaults are calibrated or changed.

## Replay

From the repository root:

```sh
python3 -m empirical.fdic_dividend_deadline.replay > /tmp/fdic-dividend.json
cmp /tmp/fdic-dividend.json empirical/fdic_dividend_deadline/report.json
python3 -m unittest empirical.tests.test_fdic_dividend_deadline
```

The hash-pinned CSV is a manual projection of the nine rows visible
under the selected FDIC fund on December 9, 2026, not an extract of
claim-level records. `sources.json` identifies the public sources and
the normalized capture. For optional PDF byte and text checks, download
the two original announcements to the filenames in `sources.json` and
set `FDIC_DIVIDEND_SOURCE_DIR` to that directory. This does not turn the
public announcements into observed receipt data.
