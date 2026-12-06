"""Finite payment simulator for standing claims during an exogenous custody split."""
from dataclasses import dataclass

POLICIES = ("custodian_all", "joint_all", "continuity_joint")
PRIORITIES = ("oldest_first", "newest_first")
MAX_CLOSES = 256


def _nat(x, label):
    if type(x) is not int or x < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return x


@dataclass(frozen=True)
class Close:
    office: int | None
    custody: int | None
    requester: int
    standing_due: int
    discretionary_request: int
    standing_channel_live: bool = True
    top_up: int = 0

    def __post_init__(self):
        # None is explicit vacancy. Incomplete evidence must not be encoded
        # as vacancy when building one of these complete scenario inputs.
        for label in ("office", "custody"):
            x = getattr(self, label)
            if x is not None:
                _nat(x, label)
        for label in ("requester", "standing_due", "discretionary_request", "top_up"):
            _nat(getattr(self, label), label)
        if type(self.standing_channel_live) is not bool:
            raise ValueError("standing_channel_live must be boolean")


def simulate(policy, priority, opening, closes, *, max_wait):
    """Run a bounded ledger with an inclusive whole-claim payment deadline.

    There is at most one scheduled standing claim per close. Unaffordable
    claims remain active but do not prevent attempting the next claim.
    Newest-first prioritizes current standing over arrears; no payment can
    skip the standing class altogether. Unspent discretionary requests
    do not become obligations. Closing pending mass is not expired mass.
    """
    if policy not in POLICIES or priority not in PRIORITIES:
        raise ValueError("Unknown authority policy or priority")
    _nat(opening, "opening balance")
    _nat(max_wait, "maximum wait")
    if type(closes) not in (tuple, list) or not 1 <= len(closes) <= MAX_CLOSES:
        raise ValueError("Supply a finite, nonempty sequence of at most 256 closes")
    if any(type(c) is not Close for c in closes):
        raise ValueError("Each close must be a complete Close value")

    balance = opening
    pending = {}
    totals = dict(booked=0, paid_on_time=0, paid_late=0,
                  expired=0, discretionary=0, top_up=0)
    trace = []
    for tick, c in enumerate(closes, start=1):
        before = balance
        balance += c.top_up
        totals["top_up"] += c.top_up
        expired = []
        for due in tuple(pending):
            if due + max_wait < tick:
                expired.append({"due": due, "amount": pending.pop(due)})
        totals["expired"] += sum(x["amount"] for x in expired)
        if c.standing_due:
            pending[tick] = c.standing_due
            totals["booked"] += c.standing_due

        custodian = c.custody == c.requester
        joint = custodian and c.office == c.requester
        discretionary_allowed = custodian if policy == "custodian_all" else joint
        standing_allowed = discretionary_allowed or (
            policy == "continuity_joint" and c.standing_channel_live
        )
        attempts = []
        for due in sorted(pending, reverse=priority == "newest_first"):
            amount = pending[due]
            if not standing_allowed:
                status = "not_authorized"
            elif balance < amount:
                status = "unfunded"
            else:
                status = "paid_on_time" if due == tick else "paid_late"
                totals[status] += amount
                balance -= amount
                del pending[due]
            attempts.append({"due": due, "deadline": due + max_wait,
                             "amount": amount, "status": status})

        d = c.discretionary_request
        if not d:
            discretionary_status = "not_requested"
        elif not discretionary_allowed:
            discretionary_status = "not_authorized"
        elif d > balance:
            discretionary_status = "unfunded"
        else:
            discretionary_status = "paid"
            totals["discretionary"] += d
            balance -= d
        pending_amount = sum(pending.values())
        paid = totals["paid_on_time"] + totals["paid_late"]
        if totals["booked"] != paid + totals["expired"] + pending_amount:
            raise AssertionError("Standing claim conservation failure")
        if opening + totals["top_up"] != balance + paid + totals["discretionary"]:
            raise AssertionError("Cash conservation failure")

        trace.append({
            "tick": tick, "office": c.office, "custody": c.custody, "requester": c.requester,
            "opening_cash": before, "top_up": c.top_up, "scheduled_standing": c.standing_due,
            "standing_channel_live": c.standing_channel_live,
            "standing_allowed": standing_allowed, "discretionary_allowed": discretionary_allowed,
            "expired_at_open": expired, "standing_attempts": attempts,
            "discretionary_request": d, "discretionary_status": discretionary_status,
            "closing_cash": balance,
            "closing_pending_claims": [{"due": due, "deadline": due + max_wait, "amount": amt}
                                       for due, amt in pending.items()],
            "cumulative": {**totals, "paid_standing": paid, "pending_standing": pending_amount},
        })
    return {
        "authority_policy": policy, "priority": priority, "max_wait": max_wait,
        "opening_cash": opening, "closing_cash": balance,
        "closing_pending_is_right_censored": bool(pending),
        "totals": trace[-1]["cumulative"].copy(), "trace": trace,
    }
