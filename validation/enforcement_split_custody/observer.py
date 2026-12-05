"""Align office and treasury evidence on exact closes at a fixed reporting vintage."""

import argparse
import json
from pathlib import Path
import re

CONFIRMED, DISCONFIRMED, UNKNOWN = "confirmed", "disconfirmed", "unknown"
MISSING = object()
MAX_TICKS = 10_000


def _fields(record, fields, label):
    if type(record) is not dict or set(record) != set(fields):
        raise ValueError(f"invalid {label} fields")


def _int(n, label):
    if type(n) is not int or n < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return n


def _feed(value, as_of):
    _fields(value, ("source", "observations"), "feed")
    name = value["source"]
    if type(name) is not str or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", name):
        raise ValueError("invalid source identifier")
    observations = value["observations"]
    if type(observations) is not list:
        raise ValueError("invalid observations")
    seen, visible = set(), {}
    for r in observations:
        _fields(r, ("effective_tick", "available_tick", "holder"), "observation")
        t = _int(r["effective_tick"], "effective tick")
        available = _int(r["available_tick"], "available tick")
        holder = r["holder"]
        if holder is not None:
            _int(holder, "holder")
        if t in seen or available < t:
            raise ValueError("ambiguous effective tick or observation available before it took effect")
        seen.add(t)
        if available <= as_of:
            visible[t] = (holder, available)
    return name, visible


def _evidence(row, nominated):
    if row is MISSING:
        return {"observed": False, "status": UNKNOWN}
    holder, visible_at = row
    return {"observed": True, "holder": holder, "available_tick": visible_at,
            "status": CONFIRMED if holder == nominated else DISCONFIRMED}


def joint(office, custody):
    """A known mismatch defeats the claim even when the other feed is absent."""
    if office not in (CONFIRMED, DISCONFIRMED, UNKNOWN) or custody not in (CONFIRMED, DISCONFIRMED, UNKNOWN):
        raise ValueError("unknown verification state")
    if DISCONFIRMED in (office, custody):
        return DISCONFIRMED
    return CONFIRMED if office == custody == CONFIRMED else UNKNOWN


def assess(value):
    _fields(value, ("nominated", "first_tick", "last_tick", "as_of", "office", "treasury"), "trace")
    nominee = _int(value["nominated"], "nominated holder")
    first, last, as_of = (_int(value[k], k) for k in ("first_tick", "last_tick", "as_of"))
    if not first <= last <= as_of or last - first + 1 > MAX_TICKS:
        raise ValueError("invalid or oversized closed observation horizon")
    office_name, office = _feed(value["office"], as_of)
    custody_name, custody = _feed(value["treasury"], as_of)
    if office_name == custody_name:
        raise ValueError("office and treasury must have distinct declared source identifiers")

    rows = []
    continuity = CONFIRMED
    prefix = 0
    first_unknown = first_disconfirmed = None
    for t in range(first, last + 1):
        a, b = (_evidence(source.get(t, MISSING), nominee) for source in (office, custody))
        combined = joint(a["status"], b["status"])
        if combined == CONFIRMED and prefix == t - first:
            prefix += 1
        elif combined == UNKNOWN and first_unknown is None:
            first_unknown = t
        elif combined == DISCONFIRMED and first_disconfirmed is None:
            first_disconfirmed = t
        continuity = joint(continuity, combined)
        rows.append(dict(tick=t, office=a, treasury=b, joint=combined))

    return {
        "schema": "institutional-lab/split-custody-observer/v1",
        "nominated": nominee, "as_of": as_of, "source_ids": [office_name, custody_name],
        "rows": rows, "state_at_first_close": rows[0]["joint"], "state_at_last_close": rows[-1]["joint"],
        "continuity_over_requested_closes": continuity, "confirmed_prefix_closes": prefix,
        "first_unknown_tick": first_unknown, "first_disconfirmed_tick": first_disconfirmed,
    }


def _unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate JSON field")
        out[k] = v
    return out


def pretty(report):
    return json.dumps(report, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--as-of", type=int, help="override the trace reporting cutoff")
    args = parser.parse_args()
    value = json.loads(args.trace.read_bytes(), object_pairs_hook=_unique)
    if args.as_of is not None:
        _fields(value, ("nominated", "first_tick", "last_tick", "as_of", "office", "treasury"), "trace")
        value["as_of"] = args.as_of
    print(pretty(assess(value)), end="")


if __name__ == "__main__":
    main()
