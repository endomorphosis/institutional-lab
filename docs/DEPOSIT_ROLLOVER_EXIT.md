# Can a refundable deposit finance exit?

A household can have enough net assets to leave yet not enough cash to
close a move. This opt-in exercise compares two contractual schedules
for the **same** origin and destination deposit. It complements the
[exit liquidity work](RECURRING_VOUCHER_LIQUIDITY.md), without treating a
preexisting claim as a grant or using a benchmark about benefit issuance
as a proxy for a deposit refund.

## Timing and accounting

The household starts with cash C and a separate origin escrow O. At a
successful move it owes a new refundable deposit D and a nonrefundable
moving expense K. The origin closes on the same day, applying a fixed
deduction F. Any untransferred residual is issued to the household at a
known positive number of days after closing. No refund is issued if the
move does not close. The quote is valid only in the fixed inclusive
offer window.

- **Cash then refund:** pay D+K from cash on closing; the residual O−F
  becomes a pending claim payable later.
- **Atomic rollover:** with stipulated acceptance at both ends, the old
  escrow pays R directly into the destination escrow on closing, capped
  by the smallest of O−F, D and the authorized limit. The household
  pays D−R+K from cash. Only O−F−R remains for later refund.

Daily external net cash flows and any scheduled refund clear before
testing the cash available for a proposed closing at that day's boundary.
We do not claim to detect intraday order or funding gaps. A negative
balance on the daily path identifies an unfunded obligation, not credit
or an actual overdraft. The experiment retains the counterfactual schedule
after such a shortfall but never labels it maintained. Negative net balances
before the proposed closing also disqualify the path, even if receipts
would later cover them. Costs and deductions remain separate cumulative
outflows. Pending claims and escrow are never spendable cash. A refund
beyond the modeled horizon stays in the ledger as a claim.

The API enumerates all candidate days under both schedules and a no-move
path. It reports whether the household can close and, separately, whether
all obligations are covered through the declared horizon. It does not pick
the move a person prefers, model destination selection, change net cash
flows after moving, assume credit availability, or change the integrated
simulator. Cash units, offers, delays, deductions, eligibility and net
flows are stipulated. Actual bilateral settlement would require consent
and an enforceable mechanism to make both transfers simultaneously. This
is not a statement of tenancy law or a claim that anyone offers this
contract.

## Exact constructed cases

With cash 250, origin escrow 700, deduction 100, new deposit 700 and
moving cost 50, the cash-only close needs 750. A 600 rollover cuts
the cash required to 150 without increasing assets. It makes the two
days before an offer expires feasible in the first fixture. In a second
fixture using the same balances, a 110 obligation the next day exceeds
the 100 of cash left after closing, so the move closes but is not
maintained. A partial rollover capped at 500 retains a separate 100
refund claim beyond the observation window.

With initial cash 800 both schedules can close on day zero. If the next
day has a 100 obligation and refund is on day two, the cash-only
schedule has a 50 shortfall before the refund. Both counterfactual
cash schedules end at 550. A terminal snapshot would not detect this
difference. Another control with no intervening obligation passes under
both schedules.

**Lean 4:** `DepositRolloverExit` proves the closing cash threshold
cannot increase with a nonnegative transfer, the exact closing ledger
identity, and the cash difference before and after refund on a matched
funded move. The integer identities do not verify contract enforceability,
the full Python schedule, or actual returns and shortfalls.

**Empirical evidence:** None added. To use this mechanism empirically,
record at least opening liquid cash, amount already in escrow, agreed
deductions, new deposit required, validity dates, and the effective release
and cash receipt dates. Do not infer credit, willingness to move or a
regime advantage from refundable balances or nominal mobility rights.

    python3 -m validation.deposit_rollover_exit.assay
    python3 -m unittest tests.test_deposit_rollover_exit -v
