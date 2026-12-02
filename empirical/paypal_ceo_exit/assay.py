"""Replay three pinned PayPal SEC disclosures without treating them as a cash ledger."""

import argparse
from dataclasses import dataclass, field
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re


ROLES = ("current", "proxy", "earnings")
MANIFEST = Path(__file__).with_name("source.json")
_DATE = r"([A-Z][a-z]+ \d{1,2}, \d{4})"
_UINT = r"(?:0|[1-9]\d{0,2}(?:,\d{3})*)"


@dataclass
class _Table:
    start: int
    end: int = 0
    rows: list = field(default_factory=list)
    row: list | None = None
    cell: list | None = None


class _Document(HTMLParser):
    """Read document text and isolated table cells; never execute source HTML."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.tables = []
        self._stack = []
        self._ignored = 0
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "ix:header"):
            self._ignored += 1
        if self._ignored:
            return
        if tag == "table":
            self._stack.append(_Table(len(self.parts)))
        if not self._stack:
            return
        table = self._stack[-1]
        if tag == "tr":
            table.row = []
        elif tag in ("td", "th"):
            table.cell = []

    def handle_data(self, text):
        text = " ".join(text.split())
        if self._ignored or not text:
            return
        self.parts.append(text)
        if self._stack and self._stack[-1].cell is not None:
            self._stack[-1].cell.append(text)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "ix:header"):
            self._ignored -= 1
        if self._ignored or not self._stack:
            return
        table = self._stack[-1]
        if tag in ("td", "th") and table.row is not None and table.cell is not None:
            value = " ".join(table.cell)
            if value:
                table.row.append(value)
            table.cell = None
        elif tag == "tr" and table.row is not None:
            if table.row:
                table.rows.append(tuple(table.row))
            table.row = None
        elif tag == "table":
            table.end = len(self.parts)
            self.tables.append(self._stack.pop())

    @property
    def text(self):
        return " ".join(self.parts)

    def before(self, table, count=180):
        return " ".join(self.parts[max(0, table.start - count):table.start])

    def after(self, table, count=180):
        return " ".join(self.parts[table.end:table.end + count])


def _find(pattern, text, label):
    match = re.search(pattern, text)
    if match is None:
        raise ValueError(f"missing {label}")
    return match


def _unique(items, label):
    if len(items) != 1:
        raise ValueError(f"expected exactly one {label}, got {len(items)}")
    return items[0]


def _uint(cell, label):
    if not re.fullmatch(_UINT, cell, flags=re.ASCII):
        raise ValueError(f"invalid {label}: expected nonnegative displayed integer")
    return int(cell.replace(",", ""))


def _iso(date):
    return datetime.strptime(date, "%B %d, %Y").date().isoformat()


def parse_current(doc):
    section = _find(r"Item\s+5\.02\..*?(?=Item\s+7\.01\.)", doc.text, "8-K Item 5.02")[0]
    board_date, permanent_date, exit_date, interim_end = _find(
        rf"announced that on {_DATE}, the Board of Directors .{{1,160}} "
        rf"appointed Enrique Lores as President and Chief Executive Officer of the Company, "
        rf"effective as of {_DATE}\. Alex Chriss ceased to serve as President and Chief Executive "
        rf"Officer of the Company and resigned as a member of the Board, effective as of {_DATE}\. "
        r"The Board also appointed Jamie Miller, .{1,160}, to serve as Interim President and Chief "
        rf"Executive Officer, effective immediately, until Mr\. Lores assumes the role of President "
        rf"and Chief Executive Officer on {_DATE}\.", section, "linked CEO dates"
    ).groups()
    planned_end = _find(
        rf"contemplates that Mr\. Chriss will remain an employee of the Company in a non-officer "
        rf"capacity through {_DATE}", section, "planned non-officer transition"
    )[1]
    if interim_end != permanent_date:
        raise ValueError("8-K interim end and permanent appointment dates differ")
    return {
        "board_appointment_date": _iso(board_date),
        "office_and_board_exit": _iso(exit_date),
        "interim_start_8k_wording": "effective immediately",
        "permanent_start": _iso(permanent_date),
        "planned_nonofficer_employment_through": _iso(planned_end),
    }


_PROXY_ROWS = (
    ("lump_sum_usd", "Lump sum equal to", 2),
    ("cobra_premium_limit_usd", "Up to 18 months of Company-paid", 2),
    ("earned_2025_bonus_usd", "Amount equal to", 2),
    ("continued_rsu_vesting_value_usd", "12 months of continued vesting of all RSUs", 3),
    ("pbrsu_display", "Continued vesting of PBRSUs", 2),
    ("outplacement_services_usd", "Outplacement services", 2),
    ("total_reported_value_usd", "TOTAL", 2),
)


def proxy_package(doc):
    header = ("Severance Type", "Amount ($) 1")
    table = _unique([t for t in doc.tables if header in t.rows], "proxy severance table")
    if table.rows[0] != header or len(table.rows) != len(_PROXY_ROWS) + 1:
        raise ValueError("unexpected severance table extent")
    rows = {}
    for row, (key, prefix, width) in zip(table.rows[1:], _PROXY_ROWS):
        if len(row) != width or not row[0].startswith(prefix):
            raise ValueError(f"unexpected severance row for {key}")
        if prefix in ("TOTAL", "Outplacement services") and row[0] != prefix:
            raise ValueError(f"invalid exact row label for {key}")
        if width == 3 and row[2] != "1":
            raise ValueError("missing footnote link on RSU value")
        if key == "pbrsu_display":
            if row[1] != "—":
                raise ValueError("expected a dash for PBRSUs")
            rows[key] = row[1]
        else:
            rows[key] = _uint(row[1], key)
    cash = rows["lump_sum_usd"] + rows["earned_2025_bonus_usd"]
    service = rows["cobra_premium_limit_usd"] + rows["outplacement_services_usd"]
    rsu = rows["continued_rsu_vesting_value_usd"]
    if cash + service + rsu != rows["total_reported_value_usd"]:
        raise ValueError("numeric severance rows do not reconcile to displayed total")
    price_dollars, price_cents, price_date = _find(
        rf"^1 RSUs are valued at \$(\d+)\.(\d{{2}}) per share, which was our closing stock price on "
        rf"{_DATE}, Mr\. Chriss’ last day of employment", doc.after(table), "RSU closing-price footnote"
    ).groups()
    transition_end = _find(
        rf"Mr\. Chriss remained an employee of the Company in a non-officer capacity through {_DATE}",
        doc.before(table), "confirmed non-officer transition"
    )[1]
    if transition_end != price_date:
        raise ValueError("proxy non-officer end and RSU valuation dates differ")
    return {
        **rows, "cash_denominated_entitlements_usd": cash, "coverage_and_services_listed_usd": service,
        "rsu_price_cents": 100 * int(price_dollars) + int(price_cents),
        "rsu_price_and_confirmed_last_employment_date": _iso(price_date),
    }


def parse_proxy_transition(doc):
    board, permanent, exit_date, interim, interim_end = _find(
        rf"2026 CEO Transition On {_DATE}, the Board appointed Enrique Lores as President and CEO "
        rf"of the Company, effective as of {_DATE}\..{{1,400}} Alex Chriss ceased serving as our "
        rf"President and CEO and as a member of the Board, effective as of {_DATE}\. The Board "
        rf"appointed Jamie Miller to serve as Interim President and CEO,.{{1,250}}effective from "
        rf"{_DATE} until Mr\. Lores assumed the role of President and CEO on {_DATE}\.",
        doc.text, "proxy 2026 CEO transition"
    ).groups()
    if interim_end != permanent:
        raise ValueError("proxy interim end and permanent appointment dates differ")
    return {
        "board_appointment_date": _iso(board), "office_and_board_exit": _iso(exit_date),
        "interim_start": _iso(interim), "permanent_start": _iso(permanent),
    }


def proxy_ownership(doc):
    header = ("Name 1", "Number", "Percent")
    table = _unique([t for t in doc.tables if header in t.rows and
                     any(r[0] == "Alex Chriss" for r in t.rows)], "proxy officer ownership table")
    row = _unique([r for r in table.rows if r[0] == "Alex Chriss"], "Alex Chriss ownership row")
    if len(row) != 3 or row[2] != "*":
        raise ValueError("unexpected disclosed ownership row")
    note = doc.after(table)
    match = _find(
        rf"^\* Less than one percent .{{1,240}}options that are currently exercisable or exercisable "
        rf"within 60 days of {_DATE} and RSUs that are scheduled to vest within 60 days of {_DATE} "
        rf".{{1,600}}based on ({_UINT}) shares of common stock outstanding as of {_DATE}\.",
        note, "beneficial-ownership denominator and 60-day convention"
    )
    option_date, rsu_date, outstanding, record_date = match.groups()
    if option_date != rsu_date or option_date != record_date:
        raise ValueError("inconsistent ownership record dates")
    return {
        "as_of": _iso(record_date), "beneficial_shares_reported": _uint(row[1], "beneficial shares"),
        "common_shares_outstanding_base": _uint(outstanding, "outstanding shares"),
        "reported_percent_category": "less than one percent",
        "scope": "The disclosure can include currently exercisable or 60-day exercisable options "
                 "and RSUs scheduled to vest in 60 days. Not an all-vested or voting stake, "
                 "and not added to the severance package.",
    }


def parse_earnings(doc):
    header = [("Three Months Ended March 31,",), ("2026", "2025"),
              ("(In millions, except percentages)",), ("(unaudited)",)]
    table = _unique([t for t in doc.tables if t.rows[:4] == header and
                     any(r[0] == "Total non-GAAP operating income adjustments" for r in t.rows)],
                    "Q1 operating-income reconciliation table")
    row = _unique([r for r in table.rows if r[0] == "Other (1)"], "Other (1) reconciliation row")
    if len(row) != 3 or row[2] != "—":
        raise ValueError("unexpected Q1 reconciliation row")
    _find(
        r"^\(1\) Represents CEO exit costs associated with Alex Chriss' separation agreement, "
        r"including severance payments and acceleration of restricted stock awards\.",
        doc.after(table), "CEO exit-cost footnote"
    )
    return {
        "quarter_end": "2026-03-31", "other_1_usd_millions_displayed": _uint(row[1], "Q1 Other (1)"),
        "prior_year_display": row[2],
        "scope": "Issuer's non-GAAP operating-income reconciliation adjustment for CEO exit costs; "
                 "includes severance and restricted-stock acceleration, not recipient cash.",
    }


def compatible_whole_unit_bounds(displayed_dollars, unit_price_cents):
    """Inclusive half-dollar tolerance under nearest-dollar display; no midpoint rule assumed."""
    if (type(displayed_dollars) is not int or displayed_dollars < 0
            or type(unit_price_cents) is not int or unit_price_cents <= 0):
        raise ValueError("need nonnegative displayed dollars and positive price in whole cents")
    center = 100 * displayed_dollars
    low = max(0, -(-(center - 50) // unit_price_cents))
    high = (center + 50) // unit_price_cents
    return (low, high) if low <= high else None


def _load(paths):
    source = json.loads(MANIFEST.read_text(encoding="utf-8"))
    docs = {}
    for role, path in zip(ROLES, paths):
        data = Path(path).read_bytes()
        if len(data) != source[role]["bytes"] or sha256(data).hexdigest() != source[role]["sha256"]:
            raise ValueError(f"{role}: source byte pin mismatch")
        docs[role] = _Document(data.decode("utf-8"))
    return source, docs


def evaluate(current_html, proxy_html, earnings_html):
    source, docs = _load((current_html, proxy_html, earnings_html))
    current = parse_current(docs["current"])
    transition = parse_proxy_transition(docs["proxy"])
    package = proxy_package(docs["proxy"])
    for name in ("board_appointment_date", "office_and_board_exit", "permanent_start"):
        if current[name] != transition[name]:
            raise ValueError(f"8-K and proxy conflict: {name}")
    if (current["planned_nonofficer_employment_through"]
            != package["rsu_price_and_confirmed_last_employment_date"]):
        raise ValueError("planned and confirmed last dates differ")
    value = package["continued_rsu_vesting_value_usd"]
    price = package["rsu_price_cents"]
    bounds = compatible_whole_unit_bounds(value, price)
    if bounds is None or bounds[0] != bounds[1]:
        raise ValueError("expected exactly one integer compatible with this RSU display")
    return {
        "classification": "SEC disclosure replay; no actual-payment ledger or causal inference",
        "sources": source,
        "transition_8k": current,
        "transition_proxy": transition,
        "proxy_package": package,
        "conditional_rsu_display_check": {
            "compatible_whole_units": bounds[0],
            "price_times_units_minus_display_cents": price * bounds[0] - 100 * value,
            "scope": "Assumes reported price times whole units alone produced the nearest-dollar "
                     "display; does not observe units vested, received or sold.",
        },
        "proxy_beneficial_ownership": proxy_ownership(docs["proxy"]),
        "q1_issuer_cost_adjustment": parse_earnings(docs["earnings"]),
        "limits": [
            "The severance package is subject to compliance with the separation terms. Cash-denominated "
            "entitlements do not establish disbursements; coverage and services are not unconditional direct cash.",
            "The PBRSU dash is not an observed zero payout. Continued vesting is based on applicable "
            "performance targets.",
            "The proxy package, beneficial ownership and the issuer cost adjustment are different "
            "measures; none reconciles amounts paid or unpaid to Chriss.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for role in ROLES:
        parser.add_argument(f"{role}_html", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.current_html, args.proxy_html, args.earnings_html),
                     ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
