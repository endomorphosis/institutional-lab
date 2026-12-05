"""Reconcile a selected 2018 Detroit FRC docket, not execution or payments."""
import argparse
from datetime import date
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent


def verify_sources(folder, spec):
    pages = {}
    for name, src in spec["sources"].items():
        raw = (folder / name).read_bytes()
        if len(raw) != src["bytes"] or hashlib.sha256(raw).hexdigest() != src["sha256"]:
            raise ValueError(f"not the pinned source: {name}")
        pages[name] = subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw,
                                     check=True, stdout=subprocess.PIPE).stdout.decode("utf-8")
    text9 = pages["detroit-r9.pdf"]
    ids = re.findall(r"(?<!\d)(?:600|302)[0-9]{4}(?!\d)", text9)
    cash = re.findall(r"Contract Amount:\s*(?:REVENUE CONTRACT\s*-\s*)?\$([0-9,.]+)", text9)
    found = list(zip(ids, (int(Decimal(s.replace(",", "")) * 100) for s in cash)))
    expected = [(row["contract_id"], row["displayed_cents"]) for row in spec["rows"]]
    if len(ids) != len(cash) or found != expected:
        raise ValueError("exhibit identifiers or displayed amounts differ")
    markers = {
        "detroit-m16.pdf": ("April 16, 2018", "12 contract", "exception of contract No. 1"),
        "detroit-m20.pdf": ("April 20, 2018", "No.1", "reviewed and approved by City Council",
                            "Resolution 2018-11 as presented"),
        "detroit-r11.pdf": ("April 20, 2018", "For April 30, 2018", "6001392", "4/17/2018", "4/30/2018"),
        "detroit-r13.pdf": ("April 30, 2018", "June 30, 2019", "immediate effect", "continue to meet monthly"),
    }
    for name, terms in markers.items():
        flat = " ".join(pages[name].split())
        if not all(term in flat for term in terms):
            raise ValueError(f"missing reconciliation markers in {name}")


def summarize(rows, approval_dates, cutoff):
    """Count known vote dates by effective cutoff, not public availability."""
    if len({r["contract_id"] for r in rows}) != len(rows):
        raise ValueError("duplicate docket ID")
    if any(type(r["displayed_cents"]) is not int or r["displayed_cents"] < 0 for r in rows):
        raise ValueError("expected nonnegative displayed cents")
    if set(approval_dates) != {r["contract_id"] for r in rows}:
        raise ValueError("approval mapping must cover this exact docket")
    approved, outstanding = [], []
    for r in rows:
        vote = approval_dates[r["contract_id"]]
        (approved if vote is not None and vote <= cutoff else outstanding).append(r)
    return {
        "approved_rows": len(approved),
        "approved_displayed_cents": sum(r["displayed_cents"] for r in approved),
        "not_yet_approved_in_reconstruction_rows": len(outstanding),
        "not_yet_approved_in_reconstruction_displayed_cents": sum(r["displayed_cents"] for r in outstanding),
    }


def report(folder=None):
    spec = json.loads((HERE / "source.json").read_text())
    if folder is not None:
        verify_sources(folder, spec)
    early, late = (date.fromisoformat(spec[k]["date"]) for k in ("april16", "april20"))
    excl, = (r for r in spec["rows"] if r["number"] == spec["april16"]["excluded_row"])
    if excl["contract_id"] != spec["april20"]["approved_contract_id"] or early >= late:
        raise ValueError("inconsistent reconsideration record")
    approval_dates = {r["contract_id"]: late if r == excl else early for r in spec["rows"]}
    total = sum(r["displayed_cents"] for r in spec["rows"])
    return {
        "scope": "retrospective FRC vote-date reconstruction of the 12 listed requests, not spending or execution",
        "docket_rows": len(spec["rows"]),
        "displayed_total_cents": total,
        "votes_by_effective_date": {
            t.isoformat(): summarize(spec["rows"], approval_dates, t) for t in (early, late)
        },
        "excluded_then_approved": {
            **excl,
            "elapsed_days_between_frc_meetings": (late - early).days,
            "fraction_of_displayed_docket_amount": str(Fraction(excl["displayed_cents"], total)),
            "fraction_of_docket_rows": str(Fraction(1, len(spec["rows"]))),
            "later_vote_date_and_exhibit_metadata": spec["april20"],
        },
        "subsequent_initial_waiver": spec["waiver"],
    }


def pretty(data):
    return json.dumps(data, sort_keys=True, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="verify the pinned FRC records before replay")
    args = parser.parse_args()
    print(pretty(report(args.source_dir)), end="")


if __name__ == "__main__":
    main()
