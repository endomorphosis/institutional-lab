"""Verify reported ETA 8401 bridges and distinguish balances from issue flows."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

from .freeze import (DATES, DEPOSIT_FIELDS, FIELDS, FRAME, ISSUE_FIELDS, MAP,
                     SOURCE, STATES, YEARS, render)


HERE = Path(__file__).resolve().parent
OBS = HERE / "observations.json"


def ledger_residuals(row):
    days = int(row["end"][-2:])
    return {
        "closing_minus_bridge": row["c8"] - (row["c5"] + row["c6"] - row["c7"]),
        "deposits_minus_components": row["c6"] - sum(row[k] for k in DEPOSIT_FIELDS),
        "checks_minus_components": row["c7"] - sum(row[k] for k in ISSUE_FIELDS),
        "exact_daily_average_minus_printed": Fraction(row["c18"], days) - row["c9"],
    }


def fixed_summary_witness(balance, minimum, days):
    """Synthetic stocks; issue is immediately debited, with no other flows."""
    if not all(type(x) is int for x in (balance, minimum, days)) or not (
            0 <= minimum <= balance and 3 <= days <= 31):
        raise ValueError("require 0 <= minimum <= balance and 3..31 days")
    t = balance - minimum
    deposits = [0, 2 * balance, 0] + [0] * (days - 3)
    issues = [t, 2 * minimum, t] + [0] * (days - 3)
    closes = []
    current = balance
    for d, p in zip(deposits, issues, strict=True):
        current += d - p
        closes.append(current)
    return {
        "deposits": deposits, "issues": issues, "daily_closes": closes, "minimum": min(closes),
        "summary": {"opening": balance, "deposits": sum(deposits), "issues": sum(issues),
                    "closing": closes[-1], "sum_of_closes": sum(closes),
                    "average_close": str(Fraction(sum(closes), days))},
    }


def _validate(data):
    if (data["schema"] != "institutional-lab/eta-8401-or-wa/v1"
            or data["source"] != SOURCE or data["map"] != MAP
            or not re.fullmatch(r"[a-f0-9]{64}", data["source_sha256"])):
        raise ValueError("unexpected panel provenance")
    result = {}
    for row in data["rows"]:
        k = row["state"], row["end"]
        if k not in FRAME or k in result or set(row) != {"state", "end", *FIELDS} or any(
                type(row[c]) is not int for c in FIELDS):
            raise ValueError("invalid state-month observations")
        result[k] = row
    if set(result) != FRAME:
        raise ValueError("incomplete panel")
    return result


def build(observation_bytes):
    data = json.loads(observation_bytes)
    rows = _validate(data)
    diagnostics = []
    annual = {}
    for s in STATES:
        previous = None
        for d in DATES:
            r = rows[s, d]
            residuals = ledger_residuals(r)
            values = {k: str(v) if isinstance(v, Fraction) else v for k, v in residuals.items()}
            diagnostics.append({"state": s, "end": d, **values,
                                "opening_minus_previous_close": None if previous is None
                                else r["c5"] - previous})
            previous = r["c8"]
        annual[s] = {}
        for year in YEARS:
            group = [rows[s, d] for d in DATES if d[:4] == str(year)]
            annual[s][str(year)] = {
                "checks_issued": sum(r["c7"] for r in group),
                "deposits": sum(r["c6"] for r in group),
                "check_source_totals": {k: sum(r[k] for r in group) for k in ISSUE_FIELDS},
                "months_with_negative_ending_balance": sum(r["c8"] < 0 for r in group),
                "months_with_negative_average_daily_balance": sum(r["c9"] < 0 for r in group),
                "peak_month": max(group, key=lambda r: r["c7"])["end"],
            }
    monthly = {d: sum(rows[s, d]["c7"] for s in STATES) for d in DATES}
    peak = {str(y): max((d for d in DATES if d[:4] == str(y)), key=monthly.get)
            for y in YEARS}
    return {
        "schema": "institutional-lab/ui-payment-ledger/v1",
        "source": data["source"],
        "source_sha256": data["source_sha256"],
        "projection_sha256": sha256(observation_bytes).hexdigest(),
        "scope": "reported ledger entries and issued amounts, not household receipt",
        "state_year": annual,
        "two_state_matched_month_checks_issued": monthly,
        "two_state_peak_month": peak,
        "ledger_residuals": diagnostics,
        "synthetic_daily_minimum_witness": [fixed_summary_witness(2, m, 30) for m in range(3)],
    }


if __name__ == "__main__":
    print(render(build(OBS.read_bytes())), end="")
