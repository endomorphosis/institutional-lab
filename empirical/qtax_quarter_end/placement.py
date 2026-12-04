"""Exact proportional opening-reserve stress in separate state QTAX accounts."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from empirical.qtax_quarter_end import reserve

EXTRACT_SHA256 = "3a18a217da7147fb0a2b093f1423980570224671ba431abd40e5eee6642cf58c"
BASELINE = reserve.EXTRACT.with_name("report.json")
BASELINE_SHA256 = "92173480015519e380b5d5bd7a57b730f6f68407538b373d2db1dc1028740632"


def _renders(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")


def _read_pinned(path, expected_hash):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected_hash:
        raise ValueError(f"{path.name} does not match its pinned SHA256")
    return raw


def _checkpoint(periods, index):
    return {"prefix_index": index, "quarter_end": periods[index - 1] if index else None}


def placement(receipts, annual_dues, periods):
    """Compute separate-account minima without constraining amounts to currency quanta."""
    if (not receipts or receipts.keys() != annual_dues.keys() or len(periods) != 4
            or len(set(periods)) != 4):
        raise ValueError("expected four distinct quarters and matched nonempty state accounts")
    local = {name: reserve.required_reserve(values, annual_dues[name]) for name, values in receipts.items()}
    due_total = sum(annual_dues.values())
    minima = {name: Fraction(row["required_reserve_x4"], 4) for name, row in local.items()}
    unrestricted = sum(minima.values(), Fraction())
    due_shares = {
        name: Fraction(due, due_total) if due_total else Fraction()
        for name, due in annual_dues.items()
    }
    factors = {name: minima[name] / due for name, due in annual_dues.items() if due > 0}
    if any(minima[name] != 0 for name, due in annual_dues.items() if due == 0):
        raise ArithmeticError("zero-dues row cannot have a positive minimum")
    factor = max(factors.values(), default=Fraction())
    proportional = due_total * factor
    if proportional < unrestricted:
        raise ArithmeticError("proportional reserve cannot beat unrestricted placement")
    binders = [{
        "state": name,
        "annual_due": annual_dues[name],
        "local_minimum_opening_reserve": str(minima[name]),
        "binding_checkpoints": [_checkpoint(periods, i) for i in local[name]["binding_prefix_indices"]],
    } for name in sorted(factors) if factors[name] == factor]

    failures = []
    for name, row in sorted(local.items()):
        paths = [Fraction(prefix, 4) for prefix in row["net_prefixes_x4"]]
        at_unrestricted_budget = [unrestricted * due_shares[name] + net for net in paths]
        at_proportional_budget = [proportional * due_shares[name] + net for net in paths]
        if min(at_proportional_budget) < 0 or min(paths) + minima[name] != 0:
            raise ArithmeticError("explicit balance witness fails")
        if min(at_unrestricted_budget) < 0:
            failures.append({
                "state": name,
                "opening_allocation": str(unrestricted * due_shares[name]),
                "local_minimum_opening_reserve": str(minima[name]),
                "worst_balance": str(min(at_unrestricted_budget)),
                "negative_checkpoints": [_checkpoint(periods, i) for i, x in
                                         enumerate(at_unrestricted_budget) if x < 0],
            })

    if bool(failures) != (proportional > unrestricted):
        raise ArithmeticError("same-budget failure does not match strict placement penalty")
    return {
        "annual_due": due_total,
        "unrestricted_placement_minimum": str(unrestricted),
        "proportional_placement_minimum": str(proportional),
        "proportional_reserve_share_of_annual_due": str(factor) if due_total else None,
        "proportional_placement_penalty": str(proportional - unrestricted),
        "proportional_binders": binders,
        "same_budget_proportional_witness": {
            "budget": str(unrestricted),
            "failing_state_count": len(failures),
            "failures": failures,
        },
    }


def replay(extract=reserve.EXTRACT, baseline=BASELINE):
    extract_raw = _read_pinned(extract, EXTRACT_SHA256)
    baseline_raw = _read_pinned(baseline, BASELINE_SHA256)
    baseline_data = json.loads(baseline_raw)
    if _renders(reserve.build(reserve.load(extract_raw.decode("utf-8")))) != baseline_raw:
        raise ValueError("pinned separate-accounts baseline does not replay from the extract")

    def view(window):
        local = window["local"]
        result = placement(
            {name: row["receipts"] for name, row in local.items()},
            {name: row["annual_due"] for name, row in local.items()},
            window["periods"],
        )
        if Fraction(result["unrestricted_placement_minimum"]) != Fraction(window["separate_reserve_x4"], 4):
            raise ValueError("unrestricted placement disagrees with prior separation benchmark")
        return {**result, "periods": window["periods"], "annual_due_benchmark": window["benchmark"]}

    return {
        "schema": "institutional-lab/qtax-quarter-end-opening-reserve-placement/v1",
        "sources": {
            "normalized_collections_csv": {"sha256": EXTRACT_SHA256, "bytes": len(extract_raw)},
            "separate_reserve_report": {"sha256": BASELINE_SHA256, "bytes": len(baseline_raw)},
        },
        "units": "nominal thousands of USD, exact rational strings for calculated amounts",
        "scope": [
            "Use pinned Census QTAX state tax collection receipts and stipulated dues; 50 state accounts only. "
            "Do not substitute the published U.S. aggregate, or include D.C.",
            "Five ex-post four-quarter windows spread each state's realized window total uniformly across "
            "quarter ends. A distinct 2025 window fixes the state's annual due at its 2024 receipts total.",
            "No transfers, borrowing, cross-state pooling, or intraperiod cash timing. Compare only opening "
            "allocation: unrestricted ex-post placement versus allocation proportional to stipulated annual "
            "dues. Amounts are unrounded in both rules.",
            "Each state's minimum is its largest nonnegative cumulative deficit over the opening and closing "
            "boundaries. The unrestricted minimum sums these minima. Proportional allocation has a common "
            "reserve-to-due ratio and must meet the largest local minimum-to-due ratio. Zero-due states "
            "under these nonnegative receipts need no reserve.",
            "An adequate total under unrestricted placement can leave negative balances with the same total "
            "placed pro rata, without requiring the states with the largest dollar deficit and highest local "
            "minimum-to-due ratio to be the same.",
            "Neither rule estimates actual government obligations, reserves, necessary financing or policy "
            "effect. No within-quarter payment or welfare claims.",
        ],
        "windows": {key: view(window) for key, window in baseline_data["windows"].items()},
        "prior_year_comparator": view(baseline_data["prior_year_comparator"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    output = _renders(replay())
    if args.output is None:
        print(output.decode("utf-8"), end="")
    else:
        with args.output.open("xb") as file:
            file.write(output)


if __name__ == "__main__":
    main()
