"""Replay hypothetical payments under exogenous office and custody histories."""
import argparse
from dataclasses import asdict, dataclass, replace
import json

POLICIES = ("custodian_all", "joint_all", "continuity_joint")


def _amount(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected a nonnegative integer")


@dataclass(frozen=True)
class Close:
    office: int | None
    custody: int | None
    requester: int
    standing_due: int
    discretionary_request: int
    standing_channel_live: bool = True

    def __post_init__(self):
        for actor in (self.office, self.custody):
            if actor is not None:
                _amount(actor)
        for n in (self.requester, self.standing_due, self.discretionary_request):
            _amount(n)
        if type(self.standing_channel_live) is not bool:
            raise ValueError("standing_channel_live must be boolean")


def _pay(allowed, amount, available):
    if not amount:
        return 0, "not_requested"
    if not allowed:
        return 0, "not_authorized"
    if amount > available:
        return 0, "unfunded"
    return amount, "paid"


def settle(policy, opening, close):
    """Apply whole scheduled obligations first, then discretionary requests."""
    if policy not in POLICIES:
        raise ValueError("unknown payment policy")
    _amount(opening)
    custodian = close.custody == close.requester
    joint = custodian and close.office == close.requester
    discretion_allowed = custodian if policy == "custodian_all" else joint
    standing_allowed = discretion_allowed or (
        policy == "continuity_joint" and close.standing_channel_live
    )
    standing, s_reason = _pay(standing_allowed, close.standing_due, opening)
    discretionary, d_reason = _pay(discretion_allowed, close.discretionary_request, opening - standing)
    return {
        **asdict(close), "opening": opening,
        "standing_paid": standing, "standing_status": s_reason,
        "discretionary_paid": discretionary, "discretionary_status": d_reason,
        "closing": opening - standing - discretionary,
    }


def run(policy, opening, closes):
    if policy not in POLICIES:
        raise ValueError("unknown payment policy")
    _amount(opening)
    records = []
    cash = opening
    for c in closes:
        row = settle(policy, cash, c)
        records.append(row)
        cash = row["closing"]
    return {
        "opening": opening, "closing": cash,
        "standing_paid": sum(r["standing_paid"] for r in records),
        "discretionary_paid": sum(r["discretionary_paid"] for r in records),
        "closes": records,
    }


def report():
    # Charter and custody are held fixed across policy arms in each scenario.
    split = (
        Close(1, 1, 1, 2, 3),
        Close(2, 1, 1, 2, 3),
        Close(2, 2, 2, 2, 3),
    )
    unified = (split[0], replace(split[1], custody=2, requester=2), split[2])
    outage = (split[0], replace(split[1], standing_channel_live=False), split[2])
    return {
        "scope": "synthetic exogenous custody, no empirical parameters or society worlds",
        "scenarios": {
            name: {p: run(p, balance, closes) for p in POLICIES}
            for name, balance, closes in (
                ("funded_split", 15, split),
                ("tight_split", 10, split),
                ("channel_outage_at_split", 15, outage),
                ("unified_control", 15, unified),
            )
        },
    }


def pretty(data):
    return json.dumps(data, sort_keys=True, indent=2) + "\n"


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(pretty(report()), end="")


if __name__ == "__main__":
    main()
