# A fully reimbursed move still needs cash

The [recurring payer fixture](RECURRING_VOUCHER_PAYER.md) separates
geographic exit from settled cost. This follow-up separates settled cost
from the cash required to keep service going before reimbursement.
It is a standalone test and does not alter the default society engine.

The [HUD portability guidebook, §§7.5–7.6](https://www.hud.gov/sites/dfiles/PIH/documents/HCV_Guidebook_Moves_and_Portability.pdf#page=27)
distinguishes initial and recurring billing dates. The initial amount is
due within 30 calendar days of receipt of Form HUD-52665; subsequent
payments are due by the fifth business day of each month while billing
continues. It also describes possible remedies for late payment. This
is evidence that the payment calendar and its enforcement are separate
from the payer assignment. It is not a dataset of actual delays.

## Matched synthetic stress test

Hold fixed one completed geographic move, its receiving agency, three
landlord payments ($800, $950, $900), and full eventual reimbursement
by the origin. The host releases each installment before collecting
that installment's reimbursement. Only the ordering of collections
changes.

| Reimbursement schedule | Settled host cost | Minimum opening host cash above reserve | Can execute with $1,000 above reserve and no credit? |
|---|---:|---:|:---|
| After each payment, before the next | $0 | $950 | Yes |
| All after the third payment | $0 | $2,650 | No; the second payment would cross the reserve |

Both rows represent the same promised, fully settled payment stream.
The delayed row does **not** record a successful payout with $1,000,
an actual late-payment rate, or a schedule asserted to comply with
HUD's guidebook. It identifies the first payment that cannot be made
as scheduled under that cash constraint. The fixture does not assume
the already-completed move is reversed.

At any event, the planned cash deficit is cumulative disbursements
minus cumulative reimbursements. The exact opening threshold is the
maximum deficit over all prefixes, including zero before the first
event. The order at a tie must be explicit: settling two events on
the same calendar day does not guarantee they are netted atomically.
The example has no credit line, pooled treasury, other expenses,
fees, strategic response, or advance funding.

Lean verifies that all prefix balances are nonnegative exactly when
opening headroom meets the computed minimum, and checks both
numerical witnesses. Python replays event order separately and
exhaustively checks all valid orders for a three-period small grid
against an independent cash walk. The accounting result does not
estimate how often cash constraints bind.

For the exit-discipline test, a guarantee of eventual payment is
not equivalent to service continuity at the receiving jurisdiction.
Treat the legal claim, the settlement date, and available host cash
as separate records before attributing a failed continuation to lack
of household demand or lack of a willing sponsor.

Replay: `python -m empirical.voucher_portability.liquidity`.

The [deposit rollover exercise](DEPOSIT_ROLLOVER_EXIT.md) separately models
a preexisting refundable origin deposit, direct settlement, and the cash
needed at closing. It does not reuse the voucher data or reimbursement clock.
