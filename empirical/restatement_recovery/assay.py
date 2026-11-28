"""Replay manually coded, case-local SEC recovery disclosures at a filing cutoff."""
from hashlib import sha256
import json
from pathlib import Path

from empirical.claim_event_clocks.assay import day


INPUT = Path(__file__).with_name("disclosures.json")
SCHEMA = "institutional-lab/restatement-recovery/v1"
CUTOFF = "2026-08-10"


def snapshot(data, cutoff):
    """Return the latest observed disclosure per case, not the latest actual outcome.

    A filing with no case observation produces no row. Absence is not a zero,
    and the last observed state is not an assertion that it still holds.
    """
    if data["schema"] != SCHEMA:
        raise ValueError("unsupported evidence schema")
    limit = day(cutoff)
    seen, latest = set(), {}
    for obs in data["observations"]:
        cik, restatement, source = obs["cik"], obs["restatement_date"], obs["source"]
        if not isinstance(cik, str) or len(cik) != 10 or not (cik.isascii() and cik.isdecimal()):
            raise ValueError("canonical SEC CIK required")
        filing = data["sources"][source]
        filed = day(filing["filed_on"])
        if filing["cik"] != cik or day(restatement) > filed:
            raise ValueError("filing does not match issuer or chronology")
        key = (cik, restatement)
        if (key, filed) in seen:
            raise ValueError("ambiguous same-day observation for case")
        seen.add((key, filed))

        state, amount = obs["determination"], obs["excess_usd"]
        valid_amount = type(amount) is int
        if not ((state == "pending" and amount is None) or
                (state == "no_recovery_required" and valid_amount and amount == 0) or
                (state == "positive" and valid_amount and amount > 0)):
            raise ValueError("unsupported determination/amount combination")
        expected = obs["expects_no_recovery"]
        if type(expected) is not bool or (expected and state != "pending"):
            raise ValueError("expectation is not a final determination")
        collection = obs["collection"]
        if collection not in {"not_documented", "reported_full"} or (
            collection == "reported_full" and state != "positive"
        ):
            raise ValueError("full collection requires a positive determination")
        historical = obs["amount_undetermined_as_of"]
        if historical is not None and day(historical) >= filed:
            raise ValueError("retrospective amount reference must predate filing")
        # This v1 fixture codes statements of full recovery only. It does not
        # infer a transfer day or support partial collection.
        row = {**obs, "filed_on": filing["filed_on"],
               "reported_recovered_usd": amount if collection == "reported_full" else None,
               "collection_date": None,
               "filing_days_from_restatement": (filed - day(restatement)).days}
        if filed <= limit and (key not in latest or row["filed_on"] > latest[key]["filed_on"]):
            latest[key] = row
    return [latest[key] for key in sorted(latest)]


def report(path=INPUT, cutoff=CUTOFF):
    raw = path.read_bytes()
    data = json.loads(raw)
    rows = snapshot(data, cutoff)
    return {
        "schema": SCHEMA,
        "known_by_filing_date": cutoff,
        "input_sha256": sha256(raw).hexdigest(),
        "selection": data["selection"],
        "filing_sources": {key: data["sources"][key] for key in sorted({r["source"] for r in rows})},
        "last_disclosed_observations": rows,
        "calibration_status": "descriptive fixtures only; no outcome frequencies or transfer times",
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
