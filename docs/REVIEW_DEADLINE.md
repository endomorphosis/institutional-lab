# Correct final review can still miss an essential-service deadline

The [interim escrow assay](INTERIM_ESCROW.md) holds eventual enforcement fixed and asks how timing shifts an executive's payoffs. This complementary household fixture asks what a terminal review or balance metric misses when **access has an earlier deadline**. It separates previously existing inability to pay from exclusion that an interim hold creates.

## Timeline and matched comparison

Each resident is flagged on an underlying conduct allegation **before** the service invoice is due. Inability to perform, compliance, and substantiated willing refusal are three alternative adjudicated histories, not judgments inferred from the resident's ability to pay that invoice. The final review clears the first two and collects a four-unit penalty for the third. The comparison holds the history and final decision fixed across procedures. There are no estimates for the frequency of these histories.

1. The resident starts with spendable cash `B`. Before the deadline, **stay** takes no deposit; **full hold** takes up to four units from available cash; **protected hold** takes up to four units but leaves enough to pay the essential invoice if the resident could already afford it.
2. The five-unit invoice is paid if affordable at the deadline, which yields service for the current window. Otherwise the window expires and the invoice remains due. The service-window assumption is explicit: paying late cannot restore it.
3. A certain nine-unit cash inflow arrives. Any late invoice is settled at face value, and review then uses the held principal toward the penalty, releases surplus, or collects the unpaid balance from spendable cash.

No late fees, interest, credit lines, or extra borrowing are included. The inflow makes the same final collection feasible in all fixture rows, including late-invoice cases. The interim protection rule is not assumed to preserve collection if cash can disappear, the later inflow fails, or enforcement authority changes.

| Starting cash | Held: stay / full / protected | Service on time: stay / full / protected | Final cash if cleared / penalized (all arms) |
|---:|---|---|---:|
| 4 | 0 / 4 / 0 | no / no / no | 8 / 4 |
| 5 | 0 / 4 / 0 | yes / no / yes | 9 / 5 |
| 8 | 0 / 4 / 3 | yes / no / yes | 12 / 8 |
| 9 | 0 / 4 / 4 | yes / yes / yes | 13 / 9 |

At cash 5 and 8, full hold alone causes the resident to miss the service window. At cash 4, none of the rules creates a *new* binary exclusion, although holding four units increases the payment shortfall. At cash 9, protecting the invoice costs no early security. Below that, the protected arm can leave the authority with less collateral before review; at cash 8, for example, confirmed refusal requires a one-unit later top-up instead of zero. That tradeoff is tracked even though the late inflow makes eventual collection equal in this fixture.

## Formal and empirical boundaries

[Lean](../lean/ReviewDeadline.lean) proves that the protected hold preserves preexisting affordability and cannot exceed the full hold. For a positive invoice, full-hold access requires cash sufficient for **both** invoice and target deposit. Under the stipulated full settlement, terminal balance is initial cash plus inflow minus invoice minus penalty: deposit and early-payment timing terms cancel. A sufficient funding lemma covers the outstanding invoice and unsecured penalty when the later inflow is at least the total invoice and penalty. A finite witness has equal terminal cash but opposite timely access. Python traces the cash ledger and expired service flag for each fixture row; the proof does not establish that a real invoice, penalty, or refund will settle.

**Empirical evidence:** none added. To calibrate this mechanism, match deadline-time spendable resources, actual deposit and invoice payments, service access, review disposition and final collection in the same case. A reported correction or refund alone does not identify whether there was an intervening loss. The fixture identifies a measurement gap, not a welfare valuation, optimal hold policy, causal effect, or regime ranking.

## Reproduce

From the repository root:

```sh
python3 -m institutional_lab.review_deadline | diff -u validation/review_deadline/report.json -
python3 -m unittest discover -s tests -p test_review_deadline.py -v
```
