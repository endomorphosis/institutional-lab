# When the treasury pays late after a handoff

The [earlier matched ledger](SPLIT_CUSTODY_PAYMENTS.md) tries each
standing payment once. If it cannot pay, that payment never returns.
The new [optional payment model](../institutional_lab/custody_arrears.py)
keeps each unpaid standing claim until a declared deadline. It separates
authority to act, cash to act, and who goes first when cash is scarce.
The integrated society engine and default policies are unchanged.

Each close adds any disclosed cash top-up, expires claims whose deadline
has **already passed**, books the current standing claim, and attempts
authorized standing payments before the current discretionary request.
A deadline is inclusive. Standing claims are whole payments with zero
interest; an individually unaffordable claim remains pending but doesn't
block attempts on smaller claims. Discretion never carries over.
Custodian-only, joint authority, and joint authority with a dedicated
standing channel match the earlier authority definitions. The standing
channel cannot pay an optional request. A recorded vacancy is an input,
not an inference from missing records. The simulation requires a complete
supplied authority history.

## Same total paid is not continuity

All three arms start with 10 cash and the same three closes. The old
custodian retains treasury authority at close 2 after someone else
takes office. Authority and custody reunite at close 3. Two standing
units and three discretionary units are requested at each close.

| Authority and claim rule | On-time standing | Late standing | Expired | Discretionary paid | Closing cash |
| --- | ---: | ---: | ---: | ---: | ---: |
| Joint, no carry | 4 | 0 | 2 | 6 | 0 |
| Joint, one-close carry | 4 | 2 | 0 | 3 | 1 |
| Standing channel plus joint discretion, one-close carry | 6 | 0 | 0 | 3 | 1 |

Catch-up and continuity pay the same six standing units and finish
with the same balance. But catch-up leaves two units unpaid until the
handoff completes. If the standing channel is unavailable at the split
close, its ledger agrees with the joint-authority catch-up control.
The shorter waiting period is a rule of this example, not an estimate of
how or when arrears legally expire.

## The same cash balance can hide a different deadline

Now open with eight cash, retain the two-unit obligation at close 3,
and remove the optional request at that close. The handoff leaves three
cash before the two whole claims are attempted. Both priorities pay two
standing units at close 3 and end that close with one cash and two pending.
Oldest-first pays the claim due at close 2, at its last eligible close.
Newest-first pays the claim due at close 3 on time. At close 4 both
receive the same two units of cash, with no new request.

| Joint authority with one-close carry | On-time standing through close 4 | Late standing | Expired | Closing cash |
| --- | ---: | ---: | ---: | ---: |
| Oldest first | 2 | 4 | 0 | 1 |
| Newest first | 4 | 0 | 2 | 3 |

Oldest-first pays more in total; newest-first pays more **on time**.
The higher closing balance in newest-first reflects an expired
obligation, not a more productive treasury. Had the observation ended
at close 3, the unpaid claim would still be pending in both arms. Don't
assign expiration from a missing follow-up. Priorities here are explicit
synthetic policy choices, not a welfare ranking.

## Verification and evidence

[Lean 4](../lean/CustodyArrears.lean) checks inclusive expiry, disjoint
late/on-time classification, cash and claim conservation for one supplied
ordered list of already booked claims and supplied authority gates, and
two policy witnesses. It does not show that the simulator implements
every theorem, validate a legal authority decision, or rule out undeclared
cash flows in reality. Python checks conservation at every observed close
and at zero wait reproduces the old model's per-close cash results.
The [predeclared scenarios](../validation/custody_arrears/DESIGN.md) and
[exact report](../validation/custody_arrears/report.json) are synthetic,
not actual payment records. No regime preference, ruler response or
whole-society calibration follows. For an empirical test, record due and
paid dates, legally dated cancellation, custody authority, and actual
cash entering the account; measuring only paid and scheduled totals at
one endpoint cannot identify these paths.

```sh
python3 -m validation.custody_arrears.replay > /tmp/custody-arrears.json
cmp /tmp/custody-arrears.json validation/custody_arrears/report.json
python3 -m unittest discover -s empirical/tests -p test_custody_arrears.py -v
```
