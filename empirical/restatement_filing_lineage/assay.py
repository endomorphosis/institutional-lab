"""Filing-vintage replay for the already-selected EDGAR amendment frame."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from empirical.claim_event_clocks.assay import day
from empirical.restatement_filing_frame.assay import ERROR, RECOVERY, STATES, accession_base
from empirical.restatement_filing_frame.assay import report as frame_report


SCHEMA = "institutional-lab/restatement-filing-lineage/v1"
INPUT = Path(__file__).with_name("lineage.json")
CUTOFF = "2026-03-27"
PROXY_ROUTE = ("traced_incorporation", "traced_but_part_iii_amended", "not_traced")


def key(filing):
    return filing["cik"], filing["fiscal_end"]


def filing_url(row):
    if not re.fullmatch(r"[0-9]{10}-[0-9]{2}-[0-9]{6}", row["accession"]):
        raise ValueError("invalid accession")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.htm", row["primary"]):
        raise ValueError("invalid primary filename")
    return accession_base(row) + row["primary"]


def analyze(data, amendments, cutoff):
    if data["schema"] != SCHEMA or data["amendment_input_sha256"] != amendments["input_sha256"]:
        raise ValueError("unsupported lineage or mismatched amendment frame")
    limit = day(cutoff)
    frame = {r["accession"]: r for r in amendments["filings"]}
    linked, seen, groups, visible = set(), set(), set(), []

    def record(row, role, states, **extra):
        accession = row["accession"]
        if accession in seen:
            raise ValueError("duplicate filing accession")
        seen.add(accession)
        if not isinstance(row["cik"], str) or not re.fullmatch(r"[0-9]{10}", row["cik"]):
            raise ValueError("invalid filing issuer")
        if day(row["filed_on"]) <= day(row["fiscal_end"]):
            raise ValueError("annual lineage filing does not follow fiscal year end")
        if states is not None and (set(states) != {ERROR, RECOVERY}
                                   or any(v not in STATES for v in states.values())):
            raise ValueError("invalid accession-specific cover states")
        return {**row, "url": filing_url(row), "role": role, "cover": states, **extra}

    for case in data["lineages"]:
        o, a, p = case["original"], case["amendment"], case["proxy"]
        if a["accession"] not in frame or a["accession"] in linked:
            raise ValueError("invalid or duplicate amendment anchor")
        indexed = frame[a["accession"]]
        linked.add(a["accession"])
        cik, fiscal_end = key(o)
        if key(a) != (cik, fiscal_end) or indexed["cik"] != cik or key(o) in groups:
            raise ValueError("annual report lineage key mismatch")
        groups.add(key(o))

        original = record(o, "original", o["cover"])
        indexed_day = indexed["filed"]
        amended_day = f"{indexed_day[:4]}-{indexed_day[4:6]}-{indexed_day[6:]}"
        if day(o["filed_on"]) > day(amended_day):
            raise ValueError("amendment precedes original")
        a_row = {**a, "filed_on": amended_day,
                 "primary": indexed["primary_url"].rsplit("/", 1)[-1]}
        amended = record(a_row, "amendment",
                         {f: indexed["evidence"][f]["cover"] for f in (ERROR, RECOVERY)})
        route = case["proxy_route"]
        if route not in PROXY_ROUTE or (route == "not_traced") != (p is None):
            raise ValueError("proxy route/evidence mismatch")
        if p is not None:
            if key(p) != key(o) or day(p["filed_on"]) < day(o["filed_on"]):
                raise ValueError("proxy does not match annual filing lineage")
            proxy = record(p, "proxy", None, route=route,
                           days_from_fiscal_end=(day(p["filed_on"]) - day(fiscal_end)).days)
        else:
            proxy = None

        annual = [r for r in (original, amended) if day(r["filed_on"]) <= limit]
        if annual:
            # Explicit form lineage breaks a same-filing-day tie for this comparator;
            # both rows are visible as of that day, with no inferred clock time.
            visible.append({
                "cik": cik, "fiscal_end": fiscal_end, "annual_observations": annual,
                "latest_annual_cover": annual[-1]["cover"],
                "positive_error_correction_accessions": [
                    r["accession"] for r in annual if r["cover"][ERROR] == "checked"
                ],
                "proxy_observation": proxy if proxy and day(proxy["filed_on"]) <= limit else None,
            })
    if linked != frame.keys():
        raise ValueError("amendment anchor coverage is incomplete")

    visible.sort(key=lambda r: (r["cik"], r["fiscal_end"]))
    counts = Counter(
        r["role"] for g in visible for r in g["annual_observations"] if r["cover"][ERROR] == "checked"
    )
    return {
        "schema": SCHEMA, "as_known_by_filing_date": cutoff, "lineages": visible,
        "selection": "Retrospectively fixed February amendment frame, not all original reports.",
        "error_correction_positive": {
            "originals": counts["original"], "amendments": counts["amendment"],
            "latest_annual_only": sum(g["latest_annual_cover"][ERROR] == "checked" for g in visible),
            "ever_visible_within_lineage": sum(bool(g["positive_error_correction_accessions"]) for g in visible),
        },
        "outcome_denominator": None,
    }


def report(cutoff=CUTOFF):
    raw = INPUT.read_bytes()
    out = analyze(json.loads(raw), frame_report(), cutoff)
    out["input_sha256"] = sha256(raw).hexdigest()
    return out


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("usage: python -m empirical.restatement_filing_lineage.assay [YYYY-MM-DD]")
    print(json.dumps(report(*(sys.argv[1:])), indent=2, sort_keys=True))
