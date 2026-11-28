"""Separate cumulative clawback balances, their filing vintages and timing scenarios."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from empirical.claim_event_clocks.assay import day


SCHEMA = "institutional-lab/partial-recovery/v1"
INPUT = Path(__file__).with_name("solesence.json")
CUTOFF = "2026-11-16"
SCALE = 1000
MONEY = ("gross_usd", "recovered_usd", "outstanding_usd")


def timing_sensitivity(recovered, horizon):
    """Exact endpoints if settlement tranches lie in [0,horizon].

    All tranches get the synthetic nonnegative weight (1000 - offset)/1000.
    The filing date is never used as a payment day.
    """
    if type(recovered) is not int or recovered < 0 or type(horizon) is not int or not 0 <= horizon <= SCALE:
        raise ValueError("invalid bounded timing assumption")
    return {
        "assumption": "reported recovered amount is paid in tranches within offsets 0 through horizon",
        "weight_rule": "(1000 - offset_days) / 1000",
        "horizon_days": horizon,
        "value_milli_usd": [recovered * (SCALE - horizon), recovered * SCALE],
    }


def analyze(data, cutoff):
    if data["schema"] != SCHEMA:
        raise ValueError("wrong evidence schema")
    limit = day(cutoff)
    sources = data["sources"]
    groups, events, receivables = defaultdict(lambda: defaultdict(list)), defaultdict(list), defaultdict(list)
    seen = set()
    visible_sources = {}
    for row in data["assertions"]:
        idx, cik, rest = row["source"], row["cik"], row["restatement_date"]
        if not isinstance(cik, str) or not re.fullmatch(r"[0-9]{10}", cik):
            raise ValueError("invalid issuer")
        key = (cik, rest)
        source = sources[idx]
        filing = day(source["filed_on"])
        if source["cik"] != cik or filing < day(rest):
            raise ValueError("issuer or filing chronology mismatch")
        if (idx, key) in seen:
            raise ValueError("duplicate accession and case")
        seen.add((idx, key))

        balance = row["balance"]
        if balance is not None:
            effective = day(balance["as_of"])
            amounts = tuple(balance[f] for f in MONEY)
            if (not day(rest) <= effective <= filing or any(type(x) is not int or x <= 0 for x in amounts)
                    or amounts[0] != amounts[1] + amounts[2]):
                raise ValueError("partial balance must reconcile with positive parts and valid dates")
        accounting = row["probable_recovery_receivable"]
        if accounting is not None:
            if (not day(rest) <= day(accounting["accounting_period_end"]) <= filing
                    or type(accounting["amount_usd"]) is not int or accounting["amount_usd"] <= 0):
                raise ValueError("invalid probable receivable")
        if filing > limit:
            continue

        visible_sources[idx] = source
        events[key].append(idx)
        if balance is not None:
            groups[(*key, balance["as_of"])][amounts].append(idx)
        if accounting is not None:
            receivables[(*key, accounting["accounting_period_end"], accounting["amount_usd"])].append(idx)

    snapshots = []
    for (cik, rest, effective), variants in sorted(groups.items()):
        first_visible = min(sources[idx]["filed_on"] for ids in variants.values() for idx in ids)
        one = len(variants) == 1
        snapshots.append({
            "cik": cik, "restatement_date": rest, "observed_as_of": effective,
            "first_visible_in_pinned_sources": first_visible,
            "days_since_restatement": (day(effective) - day(rest)).days,
            "days_until_first_pinned_filing": (day(first_visible) - day(effective)).days,
            "status": "reported_partial" if one else "conflicting_reports",
            "asserted_balances": [{**dict(zip(MONEY, amounts)), "accessions": sorted(ids)}
                                  for amounts, ids in sorted(variants.items())],
            "collection_date": None,
            "conditional_timing_sensitivity": timing_sensitivity(
                next(iter(variants))[1], (day(effective) - day(rest)).days
            ) if one and (day(effective) - day(rest)).days <= SCALE else None,
        })
    return {
        "schema": SCHEMA, "known_by_filing_date": cutoff, "sources": visible_sources,
        "restatement_events": [{"cik": c, "restatement_date": d, "accessions": sorted(ids)}
                               for (c, d), ids in sorted(events.items())],
        "balance_snapshots": snapshots,
        "accounting_only_receivables": [
            {"cik": c, "restatement_date": d, "accounting_period_end": period,
             "amount_usd": amount, "accessions": sorted(ids)}
            for (c, d, period, amount), ids in sorted(receivables.items())
        ],
        "calibration_status": "one selected case; no transfer dates, eventual collection, or frequency inferred",
    }


def report(cutoff=CUTOFF):
    raw = INPUT.read_bytes()
    result = analyze(json.loads(raw), cutoff)
    result["input_sha256"] = sha256(raw).hexdigest()
    return result


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("usage: python -m empirical.partial_recovery.assay [YYYY-MM-DD]")
    print(json.dumps(report(*sys.argv[1:]), indent=2, sort_keys=True))
