"""Replay the duplicated grand totals of two SEC Fannie Mae filings."""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re


SOURCE = Path(__file__).with_name("source.json")
LABELS = (
    ("assets_by_originator", "Total Assets by Originator"),
    ("subject_of_demand", "Assets that Were Subject of Demand"),
    ("repurchased_or_replaced", "Assets that Were Repurchased or Replaced"),
    ("pending_repurchase_or_replacement", "Assets Pending Repurchase or Replacement"),
    ("demand_in_dispute", "Demand in Dispute"),
    ("demand_withdrawn", "Demand Withdrawn"),
    ("demand_rejected", "Demand Rejected"),
)
HEADER = ("Name of Issuing Entity", "Check if Registered", "Name of Originator") + tuple(
    label for _, label in LABELS
)
METRIC_HEADER = ("", "", "") + ("#", "$", "(% of principal balance)") * len(LABELS)
INTEGER = r"(?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)"


class Tables(HTMLParser):
    """Read text cells and preserve case; HTML or script is never executed."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.table = self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            if self.table is not None:
                raise ValueError("unexpected nested table")
            self.table = []
        if tag == "tr" and self.table is not None:
            if self.row is not None:
                raise ValueError("nested row")
            self.row = []
        if tag in ("td", "th") and self.row is not None:
            if self.cell is not None:
                raise ValueError("nested cell")
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.row is not None:
            if self.cell is not None:
                raise ValueError("unclosed cell")
            if any(self.row):
                self.table.append(tuple(self.row))
            self.row = None
        if tag == "table" and self.table is not None:
            if self.row is not None:
                raise ValueError("unclosed row")
            self.tables.append(self.table)
            self.table = None


def number(text):
    if not re.fullmatch(INTEGER, text, re.ASCII):
        raise ValueError("invalid whole asset count")
    return int(text.replace(",", ""))


def cents(text):
    match = re.fullmatch(rf"\$({INTEGER})\.([0-9]{{2}})", text, re.ASCII)
    if match is None:
        raise ValueError("invalid exact-dollar-and-cent balance")
    return 100 * number(match[1]) + int(match[2])


def parse_totals(html):
    parser = Tables()
    parser.feed(html)
    parser.close()
    if parser.table is not None:
        raise ValueError("unclosed table")
    matching = [table for table in parser.tables if table[:2] == [HEADER, METRIC_HEADER]]
    if len(matching) != 1:
        raise ValueError("expected one exact SEC grand-total table schema")
    table = matching[0]
    candidates = [i for i, row in enumerate(table) if row[0] == "TOTAL"]
    if candidates != [len(table) - 2, len(table) - 1] or len(table) < 4:
        raise ValueError("expected exactly two terminal uppercase TOTAL rows")
    row, duplicate = table[-2:]
    if row != duplicate:
        raise ValueError("duplicated grand totals disagree")
    if len(row) != len(METRIC_HEADER) or row[1:3] != ("", "") or any(row[5::3]):
        raise ValueError("unexpected grand-total layout or percentage")
    result = {}
    for i, (key, _) in enumerate(LABELS):
        count, amount, _ = row[3 + 3 * i:6 + 3 * i]
        result[key] = {"reported_loan_count": number(count),
                       "reported_principal_balance_cents": cents(amount)}
    return result


def overlap_bounds(n, k, r, *, shared_unique_universe):
    """Sharp count overlap only when both margins describe the same n units."""
    if shared_unique_universe is not True:
        raise ValueError("a common universe of unique units must be assumed explicitly")
    if any(type(v) is not int for v in (n, k, r)) or not (0 <= k <= n and 0 <= r <= n):
        raise ValueError("require integer margins 0 <= k,r <= n")
    return max(0, k + r - n), min(k, r)


def _status_sum_minus_demand(measures):
    demand = measures["subject_of_demand"]
    statuses = [measures[key] for key, _ in LABELS[2:]]
    return {field: sum(status[field] for status in statuses) - v for field, v in demand.items()}


def evaluate(q2, q3):
    manifest = json.loads(SOURCE.read_text())
    filings = {}
    for label, path in (("q2", q2), ("q3", q3)):
        source = manifest["filings"][label]
        raw = Path(path).read_bytes()
        if len(raw) != source["bytes"] or sha256(raw).hexdigest() != source["sha256"]:
            raise ValueError(f"source byte count or SHA-256 mismatch: {label}")
        measures = parse_totals(raw.decode("utf-8"))
        filings[label] = {
            "source": source,
            "printed_grand_total_copies": 2,
            "grand_total_copies_counted": 1,
            "measures": measures,
            "printed_status_sum_minus_subject_of_demand": _status_sum_minus_demand(measures),
        }
    previous, later = (filings[label]["measures"] for label in ("q2", "q3"))
    return {
        "schema": "institutional-lab/fannie-warranty-filing-accounting/v1",
        "issuer": manifest["issuer"],
        "form": manifest["form"],
        "filings": filings,
        "later_minus_previous_printed_totals": {
            key: {field: v - previous[key][field] for field, v in row.items()}
            for key, row in later.items()
        },
        "measurement": {
            "assets_by_originator": "issue-date principal balance of loans in reported trusts",
            "demand_and_status_fields": "reported outstanding principal; not payment, loss or collateral",
            "repurchased_or_replaced": "includes repurchase, replacement, agreement to indemnify or settlement",
            "period_differences": "printed-file arithmetic only; not transitions of a matched cohort",
            "status_reconciliation": "printed identity only; does not verify unique exhaustive loan-level statuses",
        },
        "not_identified": [
            "repurchase-demand vintage or time-since-demand margin",
            "common unique demand-vintage/status comparison universe",
            "demand-vintage-specific resolution or demand incidence",
            "cash recovered or payment timing",
            "contract enforcement or seller incentive effects",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("q2_html", type=Path)
    parser.add_argument("q3_html", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.q2_html, args.q3_html), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
