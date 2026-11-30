"""Separate spendable cash, destination funding, and a vacated deposit claim."""
from collections.abc import Sequence

SCHEMA = "institutional-lab/deposit-rollover-exit/v1"
MAX_DAYS = 90
MAX_INPUT = 10**9


def _integer(x, label, low=0, high=MAX_INPUT):
    if type(x) is not int or not low <= x <= high:
        raise ValueError(f"{label} must be an integer in [{low},{high}]")
    return x


def evaluate(*, opening_cash, old_deposit, old_deduction, new_deposit, moving_cost,
             rollover_limit, release_delay, offer_first, offer_last, daily_net):
    """Evaluate each fixed move day under delayed refund and atomic rollover.

    Dates are integer indexes starting at zero. Release delay is at least one
    day after closing. A deposit rollover is a direct payment from old escrow
    to new escrow, not a cash credit to the household.
    """
    if not isinstance(daily_net, Sequence) or isinstance(daily_net, (str, bytes)) or not 1 <= len(daily_net) <= MAX_DAYS:
        raise ValueError("daily net sequence must contain 1..90 days")
    flows = tuple(_integer(x, "daily net cash flow", -MAX_INPUT) for x in daily_net)
    first = _integer(offer_first, "offer first", 0, len(flows)-1)
    last = _integer(offer_last, "offer last", first, len(flows)-1)
    delay = _integer(release_delay, "release delay", 1, MAX_DAYS)
    cash = _integer(opening_cash, "opening cash")
    old = _integer(old_deposit, "old deposit")
    deduction = _integer(old_deduction, "old deduction", 0, old)
    new = _integer(new_deposit, "destination deposit")
    cost = _integer(moving_cost, "moving cost")
    limit = _integer(rollover_limit, "rollover limit")
    refundable = old-deduction

    def path(move, rollover):
        wallet, origin, pending, destination = cash, old, 0, 0
        paid_deduction = paid_cost = cumulative_flow = 0
        rows = []
        first_deficit = None
        funded = False
        cash_required = new-rollover+cost if move is not None else None
        for day, net in enumerate(flows):
            wallet += net
            cumulative_flow += net
            refund = 0
            # Later refunds release only the outstanding claim. It stays in
            # the ledger when the payment date is beyond the analysis horizon.
            if funded and day == move+delay:
                refund = pending
                wallet += refund
                pending = 0
            if wallet < 0 and first_deficit is None:
                first_deficit = day
            before = wallet
            if day == move and first_deficit is None and wallet >= cash_required:
                wallet -= cash_required
                origin = 0
                pending = refundable-rollover
                destination = new
                paid_deduction = deduction
                paid_cost = cost
                funded = True
            # Also record shortfall paths, but do not extend actual credit. A
            # negative wallet is a required unfunded balance on this schedule.
            if wallet+origin+pending+destination+paid_deduction+paid_cost != cash+old+cumulative_flow:
                raise ArithmeticError("money and claims did not reconcile")
            rows.append(dict(day=day, net_flow=net, refund_paid=refund, cash_before_move=before,
                             cash=wallet, origin_escrow=origin, refund_claim=pending,
                             destination_escrow=destination, deduction_paid=paid_deduction, move_cost_paid=paid_cost))
        return dict(move_day=move, rollover=rollover if funded else 0, cash_required_at_close=cash_required,
                    close_funded=funded, maintained_through_horizon=funded and first_deficit is None,
                    all_cash_obligations_covered=first_deficit is None,
                    first_unfunded_day=first_deficit, rows=rows)

    policies = {}
    for label, amount in (("cash_then_delayed_refund", 0),
                          ("atomic_rollover", min(refundable, new, limit))):
        trials = [path(day, amount) for day in range(first, last+1)]
        feasible = [t["move_day"] for t in trials if t["maintained_through_horizon"]]
        policies[label] = dict(eligible_transfer_on_close=amount,
                               funded_closing_days=[t["move_day"] for t in trials if t["close_funded"]],
                               maintained_move_days=feasible,
                               earliest_maintained_move_day=min(feasible) if feasible else None,
                               trials=trials)
    return dict(schema=SCHEMA, inputs=dict(opening_cash=cash, old_deposit=old,
                    old_deduction=deduction, new_deposit=new, moving_cost=cost,
                    rollover_limit=limit, release_delay=delay, offer_first=first,
                    offer_last=last, daily_net=list(flows)), policies=policies,
                no_move=path(None, 0), empirical_data_used=False, whole_society_validated=False)
