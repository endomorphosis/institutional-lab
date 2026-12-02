"""Replay the CFPB's two closed-distribution tables at their reported scale."""

import argparse
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import file_digest
from itertools import permutations
import json
from pathlib import Path
import re
import subprocess

SOURCES = Path(__file__).with_name("sources.json")
AMOUNT = r"([0-9][0-9,]*)"
ROW = re.compile(
    rf"\${AMOUNT}\s+\${AMOUNT}\s+{AMOUNT}\s+(\d+)%\s+(FY\d\d Q[1-4])\s*$"
)
TOTAL = re.compile(rf"^\s*Total\s+\${AMOUNT}\s+\${AMOUNT}\s+{AMOUNT}\s*$")


@dataclass(frozen=True)
class Distribution:
    label: str
    allocated: int
    sent: int
    count: int
    displayed_claim_percent: int
    closed_quarter: str

    def __post_init__(self):
        if not all(type(v) is int for v in
                   (self.allocated, self.sent, self.count, self.displayed_claim_percent)):
            raise ValueError("table values must be integers")
        if not 0 <= self.sent <= self.allocated or not self.allocated:
            raise ValueError("require 0 <= sent <= allocated and positive allocation")
        if self.count < 0 or not 0 <= self.displayed_claim_percent <= 100:
            raise ValueError("invalid count or displayed percent")

    def claimed(self, tolerance: Q) -> tuple[Q, Q]:
        """Closed envelope under the specified whole-point tolerance."""
        if not isinstance(tolerance, (Q, int)) or tolerance < 0:
            raise ValueError("tolerance must be a nonnegative rational")
        p = self.displayed_claim_percent
        return (Q(self.sent, 100) * max(0, p - tolerance),
                Q(self.sent, 100) * min(100, p + tolerance))


def _ints(groups):
    return tuple(int(x.replace(",", "")) for x in groups)


def parse_layout(page: str, year: int, labels: list[str]):
    title = f"CIVIL PENALTY FUND DISTRIBUTIONS CONCLUDED IN FISCAL YEAR {year}"
    headings = page.count(title)
    if headings != 1:
        raise ValueError("missing or repeated conclusion table title")
    rows = []
    total = None
    for line in page.split(title, 1)[1].splitlines():
        if m := TOTAL.match(line):
            if total is not None:
                raise ValueError("duplicate total")
            total = _ints(m.groups())
        elif m := ROW.search(line):
            if total is not None or len(rows) >= len(labels):
                raise ValueError("unexpected extra distribution")
            *numbers, quarter = m.groups()
            if not quarter.startswith(f"FY{year % 100:02d} "):
                raise ValueError("unexpected cohort year")
            rows.append(Distribution(labels[len(rows)], *_ints(numbers), quarter))
    if len(rows) != len(labels) or total is None:
        raise ValueError("distribution rows or total missing")
    if total != tuple(sum(getattr(r, attr) for r in rows)
                      for attr in ("allocated", "sent", "count")):
        raise ValueError("distribution totals do not reconcile")
    return rows


def _bounds(rows, tolerance):
    limits = [r.claimed(tolerance) for r in rows]
    return tuple(sum(b[i] for b in limits) for i in (0, 1))


def _range(values):
    return [str(v) for v in values]


def summary(rows):
    rows = tuple(rows)
    allocated = sum(r.allocated for r in rows)
    sent = sum(r.sent for r in rows)
    lo, hi = _bounds(rows, Q(1, 2))
    lo_wide, hi_wide = _bounds(rows, Q(1))
    return {
        "allocated": allocated, "sent": sent, "count": sum(r.count for r in rows),
        "allocated_minus_sent": allocated - sent,
        "sent_share_of_allocation": str(Q(sent, allocated)),
        "claimed_dollars_half_point": _range((lo, hi)),
        "claimed_share_of_allocation_half_point": _range((lo / allocated, hi / allocated)),
        "claimed_share_of_sent_half_point": _range((lo / sent, hi / sent)) if sent else None,
        "sent_minus_claimed_half_point": _range((sent - hi, sent - lo)),
        "claimed_share_of_allocation_one_point": _range((lo_wide / allocated, hi_wide / allocated)),
    }


def robust_reversals(rows):
    """Strictly higher claimed/sent but strictly lower claimed/allocation."""
    pairs = []
    for a, b in permutations(rows, 2):
        if not a.sent or not b.sent:
            continue
        a_lo, a_hi = a.claimed(Q(1))
        b_lo, b_hi = b.claimed(Q(1))
        if a_lo / a.sent > b_hi / b.sent and a_hi / a.allocated < b_lo / b.allocated:
            pairs.append({"higher_claimed_share_of_sent": a.label,
                          "higher_claimed_share_of_allocation": b.label})
    return pairs


def report(directory):
    sources = json.loads(SOURCES.read_bytes())
    cohorts = {}
    for year, source in sources.items():
        path = directory / source["file"]
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != source["sha256"]:
                raise ValueError(f"{year} PDF checksum mismatch")
        n = str(source["pdf_page"])
        layout = subprocess.run(
            ["pdftotext", "-layout", "-f", n, "-l", n, str(path), "-"],
            check=True, capture_output=True, encoding="utf-8",
        ).stdout
        rows = parse_layout(layout, int(year), source["rows"])
        cohorts[year] = {
            "count_label": source["count_label"],
            "cohort": summary(rows),
            "robust_reversals_one_point": robust_reversals(rows),
            "rows": [
                {"label": r.label, "quarter": r.closed_quarter,
                 "displayed_claim_percent_of_sent": r.displayed_claim_percent,
                 **summary([r])}
                for r in rows
            ],
        }
    return {
        "schema": "institutional-lab/cfpb-cpf-closed-distributions/v1",
        "scope": "Reported case distributions concluded in two fiscal years; "
                 "not final recovery, defendant payments or total harm.",
        "sources": sources,
        "cohorts": cohorts,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source_directory", type=Path)
    args = cli.parse_args()
    print(json.dumps(report(args.source_directory), indent=2, sort_keys=True))
