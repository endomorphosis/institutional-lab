"""Replay the pinned GAO Table 3 and compute conditional two-route accounting thresholds."""

import argparse
from dataclasses import dataclass, field
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re


SOURCE_SHA256 = "56f8d3a7a266075b6d043532637d55e0395bc0e47468e3706535e8f82a7a2b02"
SOURCE_URL = "https://files.gao.gov/reports/GAO-26-108434/index.html"
CAPTION = ("Table 3: Environmental Protection Agency (EPA) Inflation Reduction Act Appropriations, "
           "Rescissions, Obligations, and Disbursements as of September 30, 2025 (Dollars in Millions)")
COLUMNS = ("appropriated", "rescinded", "obligated", "disbursed")
HEADER = ("EPA IRA programs", "Appropriated", "Rescinded", "Obligated", "Disbursed")
PROGRAMS = (
    "Greenhouse Gas Reduction Fund: National Clean Investment Fund",
    "Greenhouse Gas Reduction Fund: Clean Communities Investment Accelerator",
    "Greenhouse Gas Reduction Fund: Solar For All",
    "Climate Pollution Reduction Grants",
    "Environmental and Climate Justice Block Grants",
    "Reduce Air Pollution at Ports",
    "Methane Emissions and Waste Reduction Incentive Program",
    "Clean Heavy Duty Vehicles",
    "Other EPA Programs",
)
CUSTODY_PROGRAMS = PROGRAMS[:2]
_MONEY = re.compile(r"\$(0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)\.([0-9]{2})\Z")
_CUSTODY_CONTEXT = (
    "disbursed all obligated GGRF National Clean Investment Fund and Clean Communities Investment Accelerator",
    "private bank that serves as the GGRF’s financial agent",
    "distribution to grant recipients",
    "status of these GGRF grants is unclear due to ongoing litigation",
    "undistributed funds are currently frozen",
)
_COVERAGE_CONTEXT = (
    "Dashes indicate that there were no amounts associated",
    "entire period of availability occurs after September 30, 2025",
    "certain amounts designated for administrative costs and EPA operations",
)


@dataclass
class _Table:
    start: int
    end: int = 0
    rows: list = field(default_factory=list)
    row: list | None = None
    cell: list | None = None


class _Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.parts = []
        self.tables = []
        self._stack = []
        self._ignored = 0
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._ignored += 1
        if self._ignored:
            return
        if tag == "table":
            self._stack.append(_Table(len(self.parts)))
        if self._stack:
            t = self._stack[-1]
            if tag == "tr":
                t.row = []
            elif tag in ("td", "th"):
                t.cell = []

    def handle_data(self, data):
        text = " ".join(data.split())
        if not text or self._ignored:
            return
        self.parts.append(text)
        if self._stack and self._stack[-1].cell is not None:
            self._stack[-1].cell.append(text)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._ignored -= 1
        if self._ignored or not self._stack:
            return
        t = self._stack[-1]
        if tag in ("td", "th") and t.row is not None and t.cell is not None:
            t.row.append(" ".join(t.cell))
            t.cell = None
        elif tag == "tr" and t.row is not None:
            if any(t.row):
                t.rows.append(tuple(t.row))
            t.row = None
        elif tag == "table":
            t.end = len(self.parts)
            self.tables.append(self._stack.pop())


def _money(cell):
    """Parse a printed USD millions amount in exact hundredth-million units."""
    match = _MONEY.fullmatch(cell)
    if match is None:
        raise ValueError(f"invalid Table 3 amount: {cell!r}")
    return 100 * int(match[1].replace(",", "")) + int(match[2])


def parse_table(html):
    """Decode the exact Table 3 layout and verify adjacent attribution and scope notes."""
    doc = _Document(html)
    tables = [
        table for table in doc.tables if table.rows and table.rows[0] == HEADER
        and " ".join(doc.parts[max(0, table.start-20):table.start]).endswith(CAPTION)
    ]
    if len(tables) != 1:
        raise ValueError("expected exactly one Table 3 caption and header match")
    table = tables[0]
    rows = table.rows[1:]
    if any(len(row) != len(HEADER) for row in rows) or tuple(row[0] for row in rows) != (*PROGRAMS, "Total"):
        raise ValueError("unexpected Table 3 row sequence or width")
    note = " ".join(doc.parts[table.end:table.end + 80])
    note = note.split("In July 2025, Public Law", 1)[0]
    if not note.startswith("Source:") or "Note:" not in note or not all(
        phrase in note for phrase in (*_CUSTODY_CONTEXT, *_COVERAGE_CONTEXT)
    ):
        raise ValueError("missing adjacent Table 3 coverage or financial-agent attribution")
    numeric = []
    for name, *cells in rows:
        values = {}
        for column, cell in zip(COLUMNS, cells):
            values[column] = cell if name != "Total" and column == "rescinded" and cell in ("Expired", "-") else _money(cell)
        numeric.append({"program": name, **values})
    return numeric[:-1], numeric[-1]


def _m_display(units):
    """Render exact display units, including an extra digit for a half-unit in a threshold."""
    value = Fraction(units, 100)
    with localcontext() as ctx:
        ctx.prec = 50
        decimals = 2 if Fraction(units).denominator == 1 else 3
        return f"{Decimal(value.numerator) / Decimal(value.denominator):.{decimals}f}"


def _ratio(numerator, denominator=1):
    ratio = Fraction(numerator, denominator)
    with localcontext() as ctx:
        ctx.prec = 50
        percent = Decimal(100 * ratio.numerator) / Decimal(ratio.denominator)
        return {"fraction": str(ratio), "percent_rounded_7dp": f"{percent:.7f}"}


def onward_sensitivity(total_obligated, other_agency_disbursed, bank_receipt):
    """Half-obligation accounting thresholds with hypothetical route caps, in display units.

    If X is assumed attributable onward bank delivery and Y is assumed onward
    other delivery, use only 0 <= X <= bank_receipt and 0 <= Y <= other_agency_disbursed.
    These are scenario assumptions, not measured receipts or bank balances.
    """
    if (any(type(value) is not int for value in (total_obligated, other_agency_disbursed, bank_receipt))
            or total_obligated <= 0 or bank_receipt <= 0 or other_agency_disbursed < 0
            or other_agency_disbursed + bank_receipt > total_obligated):
        raise ValueError("invalid same-cohort scenario controls")
    target = Fraction(total_obligated, 2)
    possible = target - other_agency_disbursed
    guaranteed = target
    return {
        "threshold_target_m": _m_display(target),
        "hypothetical_bank_onward_m": ["0.00", _m_display(bank_receipt)],
        "hypothetical_other_onward_m": ["0.00", _m_display(other_agency_disbursed)],
        "possible_if_bank_onward_at_least_m": _m_display(possible),
        "guaranteed_if_bank_onward_at_least_m": _m_display(guaranteed),
        "possible_threshold_share_of_gross_bank": _ratio(possible, bank_receipt),
        "guaranteed_threshold_share_of_gross_bank": _ratio(guaranteed, bank_receipt),
        "possible_at_some_bank_onward_in_assumed_range": possible <= bank_receipt,
        "guaranteed_at_some_bank_onward_in_assumed_range": guaranteed <= bank_receipt,
        "scope": "Only under the same-cohort no-double-counting scenario with the stated route caps. "
                 "Possible allows other onward delivery up to its recorded agency disbursement, including "
                 "the illustrative fixed-other benchmark. Guaranteed includes zero other onward delivery. "
                 "Thresholds are unclipped and apply only within assumed ranges, not estimates or "
                 "empirical bounds on bank balances, beneficiary receipts, or recovery.",
    }


def _display_row(row):
    return {
        column: _m_display(value) if type(value) is int else value
        for column, value in row.items()
    }


def evaluate(path):
    """Verify source bytes, then extract published displayed values without network access."""
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("GAO source SHA256 mismatch")
    rows, total = parse_table(raw.decode("utf-8"))
    numeric = {
        column: sum(row[column] for row in rows if type(row[column]) is int)
        for column in COLUMNS
    }
    bank_d = sum(row["disbursed"] for row in rows if row["program"] in CUSTODY_PROGRAMS)
    bank_o = sum(row["obligated"] for row in rows if row["program"] in CUSTODY_PROGRAMS)
    if any(row["obligated"] != row["disbursed"] for row in rows if row["program"] in CUSTODY_PROGRAMS):
        raise ValueError("bank routes not fully disbursed at the agency hop")
    if not 0 < bank_o < total["obligated"] or not 0 < bank_d <= total["disbursed"]:
        raise ValueError("incompatible gross bank totals")
    other_d, other_o = total["disbursed"] - bank_d, total["obligated"] - bank_o
    return {
        "schema": "gao-epa-ira-financial-agent-benchmark/v1",
        "source": {"id": "GAO-26-108434", "url": SOURCE_URL, "sha256": SOURCE_SHA256,
                   "bytes": len(raw), "published": "2026-07-22", "table": 3, "as_of": "2025-09-30"},
        "money_unit": "USD millions as displayed, not raw ledger cents",
        "coverage": [
            "EPA IRA programs in Table 3 only. GAO excludes budget authority wholly unavailable until "
            "after the cutoff, and some appropriations include administrative or agency operations costs.",
            "A dash denotes no reported amount for that program and action. Expired is a distinct printed "
            "rescission-column status. Both are retained as labels, not converted to dollars.",
        ],
        "program_rows": [_display_row(row) for row in rows],
        "printed_total": _display_row(total),
        "numeric_row_subtotals_excluding_markers_m": _display_row(numeric),
        "numeric_row_subtotal_minus_printed_m": _display_row({
            column: numeric[column] - total[column] for column in COLUMNS
        }),
        "agency_hop": {
            "all_rows_obligated_m": _m_display(total["obligated"]),
            "all_rows_disbursed_m": _m_display(total["disbursed"]),
            "all_rows_disbursed_over_obligated": _ratio(total["disbursed"], total["obligated"]),
            "bank_tagged_programs": list(CUSTODY_PROGRAMS),
            "bank_tagged_obligated_m": _m_display(bank_o),
            "bank_tagged_disbursed_to_financial_agent_m": _m_display(bank_d),
            "bank_tagged_disbursed_over_obligated": _ratio(bank_d, bank_o),
            "bank_tagged_share_of_all_agency_disbursed": _ratio(bank_d, total["disbursed"]),
            "other_printed_total_residual_obligated_m": _m_display(other_o),
            "other_printed_total_residual_disbursed_m": _m_display(other_d),
            "other_disbursed_over_obligated": _ratio(other_d, other_o),
            "attribution": "Per EPA officials as described by GAO, those two programs' obligated funds "
                           "were disbursed to the private financial agent. GAO says undistributed funds "
                           "were frozen and grant status unclear due to litigation. The note does not "
                           "quantify cumulative onward delivery, the remaining bank balance, or final recovery.",
        },
        "conditional_half_obligation_sensitivity": onward_sensitivity(total["obligated"], other_d, bank_d),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gao_html", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(evaluate(args.gao_html), sort_keys=True, indent=2) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        if (args.output.resolve() == args.gao_html.resolve() or
                (args.output.exists() and args.output.samefile(args.gao_html))):
            raise ValueError("output must not overwrite source")
        args.output.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
