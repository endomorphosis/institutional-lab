"""Construct exact matched custody-split scenarios without a society-world run."""
from dataclasses import replace
import json

from institutional_lab.custody_arrears import Close, POLICIES, PRIORITIES, simulate


def report():
    handoff = (
        Close(1,1,1,2,3),
        Close(2,1,1,2,3),
        Close(2,2,2,2,3),
    )
    scarce = (*handoff[:2], replace(handoff[2], discretionary_request=0),
              Close(2,2,2,0,0, top_up=2))
    skip_old = (
        Close(2,1,1,5,0),
        Close(2,2,2,2,0),
    )
    batches = {
        "handoff_at_10": (handoff,10, (0,1)),
        "scarce_prefix_at_8": (scarce[:3],8, (1,)),
        "scarce_followup_at_8": (scarce,8, (1,)),
        "live_channel_but_no_custodian": (
            (Close(2,None,2,2,3),), 5, (1,)
        ),
        "split_channel_outage": (
            (handoff[0], replace(handoff[1], standing_channel_live=False), handoff[2]),
            10,(1,)
        ),
        "skip_individually_unfunded": (skip_old, 3, (1,)),
    }
    out = {}
    for name,(closes,opening,waits) in batches.items():
        out[name] = {
            f"{pol}/{priority}/{wait}": simulate(pol, priority, opening, closes, max_wait=wait)
            for pol in POLICIES for priority in PRIORITIES for wait in waits
        }
    return {
        "schema": "institutional-lab/split-custody-standing-arrears/v1",
        "scope": "synthetic conditional payment ledger; no empirics, default change or regime ranking",
        "scenarios": out,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
