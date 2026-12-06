"""Reconcile SEC disgorgement and penalties, not individual order cohorts."""

import argparse
from fractions import Fraction
from hashlib import file_digest
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).parent
SOURCES = ROOT / "sources.json"
ROWS = ROOT / "source_rows.json"
YEARS = (2024, 2025, 2026)
TIER_HEADER = "Disgorgement and Penalties Accounts Receivable by Tiers"
FLOW_HEADER = "net inflows and outflows for Fund Balance with Treasury"
COLS = (
    ("Fund Balance with Treasury:", None),
    ("Beginning Balance", "opening_treasury"),
    ("Collections", "collections"),
    ("Purchases and Redemptions of Treasury Securities", "securities_net_cash"),
    ("Disbursements", "disbursements_signed"),
    ("Transfers and Deposits to the Investor Protection Fund", "investor_fund_signed"),
    ("Transfers and Deposits to the U.S. Treasury General Fund", "general_fund_signed"),
    ("Total Fund Balance with Treasury (Note 2)", "closing_treasury"),
    ("Cash and Other Monetary Assets:", None),
    ("Beginning Balance", "opening_other_cash"),
    ("Net Activity", "other_cash_activity"),
    ("Total Cash and Other Monetary Assets (Notes 2 and 4)", "closing_other_cash"),
    ("Investments, Net:", None),
    ("Beginning Balance", "opening_investments"),
    ("Net Activity", "investment_net_activity"),
    ("Total Investments, Net (Notes 2 and 5)", "closing_investments"),
    ("Accounts Receivable, Net:", None),
    ("Beginning Balance", "opening_net_receivable"),
    ("Net Activity", "net_receivable_activity"),
    ("Total Accounts Receivable, Net (Notes 2 and 6)", "closing_net_receivable"),
    ("Total Disgorgement and Penalties Assets", "closing_total_assets"),
)
TIERS = ("Tier 1", "Tier 2", "Tier 3", "Total Non-Entity Accounts Receivable: Disgorgement and Penalties")
TOKEN = re.compile(r"(?:[0-9]{1,3}(?:,[0-9]{3})*|[0-9]+)")
TRANSFERS = ("investor_fund_signed", "general_fund_signed")
STOCKS = ("treasury", "other_cash", "investments", "net_receivable")


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _records(page):
    return [line.strip() for line in page.splitlines() if line.strip()]


def _take_amounts(line, label, n):
    fields = re.split(r"\s{2,}", line.strip().replace("$", "").strip())
    _require(fields[0] == label and len(fields) == n + 1, f"invalid row for {label}")
    amounts = []
    for field in fields[1:]:
        wrapped = field.startswith("(") and field.endswith(")")
        digits = field[1:-1] if wrapped else field
        _require(TOKEN.fullmatch(digits), f"invalid amount for {label}")
        amounts.append(int(digits.replace(",", "")) * (-1 if wrapped else 1))
    return amounts


def parse_note6(page, year):
    _require(f"At September 30, {year}, accounts receivable consisted of the following:" in page,
             "Note 6 fiscal date missing")
    matches = [i for i, line in enumerate(_records(page)) if TIER_HEADER in line]
    _require(bool(matches), "Note 6 tiers missing")
    lines = _records(page)
    # The first tier table belongs to the first fiscal-date block.
    i = matches[0]
    _require("DOLLARS IN THOUSANDS" in lines[i + 1] and "Gross Receivable" in lines[i + 1]
             and "Allowance" in lines[i + 1] and "Net Receivable" in lines[i + 1],
             "unexpected Note 6 tier heading")
    _require(len(lines) >= i + 6, "truncated tiers")
    return [_take_amounts(lines[i + 2 + j], label, 3) for j, label in enumerate(TIERS)]


def parse_note16(page, years):
    _require(page.count(FLOW_HEADER) == 1, "Note 16 rollforward missing or repeated")
    lines = _records(page.split(FLOW_HEADER, 1)[1])
    i, = (i for i, line in enumerate(lines) if line.startswith("(DOLLARS IN THOUSANDS)"))
    _require(tuple(map(int, re.findall(r"\d+", lines[i]))) == tuple(years), "Note 16 year columns changed")
    _require(len(lines) >= i + 1 + len(COLS), "truncated rollforward")
    columns = {str(year): {} for year in years}
    for line, (label, key) in zip(lines[i + 1:], COLS):
        if key is None:
            _require(line == label, f"unexpected rollforward section: {line}")
        else:
            for year, amount in zip(years, _take_amounts(line, label, len(years))):
                columns[str(year)][key] = amount
    return columns


def extract(source_dir, manifest):
    results = {}
    for source in manifest:
        path = Path(source_dir) / source["filename"]
        with path.open("rb") as f:
            _require(path.stat().st_size == source["bytes"]
                     and file_digest(f, "sha256").hexdigest() == source["sha256"],
                     f"pinned SEC PDF bytes changed: {path.name}")
        def page(key):
            n = str(source[key])
            return subprocess.check_output(["pdftotext", "-f", n, "-l", n, "-layout", str(path), "-"],
                                           text=True, stderr=subprocess.PIPE)
        results[str(source["year"])] = {
            "note6_tiers_and_total": parse_note6(page("note6_pdf_page"), source["year"]),
            "note16_columns": parse_note16(page("note16_pdf_page"), source["note16_years"]),
        }
    return results


def _validate_flow(f):
    _require(set(f) == {key for _, key in COLS if key} and all(type(n) is int for n in f.values()),
             "malformed Note 16 column")
    _require(f["disbursements_signed"] <= 0 and f["collections"] >= 0
             and all(f[f"{b}_{k}"] >= 0 for k in STOCKS for b in ("opening", "closing")),
             "unexpected Note 16 cash signs")
    transfers = sum(f[k] for k in TRANSFERS)
    _require(f["opening_treasury"] + f["collections"] + f["securities_net_cash"]
             + f["disbursements_signed"] + transfers == f["closing_treasury"],
             "Treasury flow does not reconcile")
    for stock, activity in (("other_cash", "other_cash_activity"), ("investments", "investment_net_activity"),
                            ("net_receivable", "net_receivable_activity")):
        _require(f[f"opening_{stock}"] + f[activity] == f[f"closing_{stock}"], f"{stock} does not reconcile")
    _require(sum(f[f"closing_{k}"] for k in STOCKS) == f["closing_total_assets"],
             "asset stock does not reconcile")


def summarize(raw):
    _require(tuple(sorted(map(int, raw))) == YEARS, "expected FY2024, FY2025 and FY2026")
    summaries, previous = {}, None
    reports = {"2024": {"2024", "2023"}, "2025": {"2025"}, "2026": {"2026", "2025"}}
    for year in map(str, YEARS):
        data = raw[year]
        tier_rows = data["note6_tiers_and_total"]
        _require(len(tier_rows) == 4 and all(len(row) == 3 and all(type(n) is int and n >= 0 for n in row)
                     and row[0] - row[1] == row[2] and row[0] > 0 for row in tier_rows),
                 "invalid gross/allowance/net row")
        _require([sum(row[i] for row in tier_rows[:3]) for i in range(3)] == tier_rows[-1],
                 "receivable tiers do not sum to total")
        columns = data["note16_columns"]
        _require(set(columns) == reports[year], "unexpected Note 16 comparator years")
        for f in columns.values():
            _validate_flow(f)
        f = columns[year]
        _require(tier_rows[-1][2] == f["closing_net_receivable"], "Notes 6 and 16 closing net does not agree")
        gross, _, net = tier_rows[-1]
        disb = -f["disbursements_signed"]
        outward = disb + sum(max(0, -f[k]) for k in TRANSFERS)
        collections = f["collections"]
        summaries[year] = {
            "note16_current_year": f,
            "note6_total_net_over_gross": str(Fraction(net, gross)),
            "note6_tier_net_over_gross": [str(Fraction(row[2], row[0])) for row in tier_rows[:3]],
            "disbursements_over_current_collections": str(Fraction(disb, collections)) if collections else None,
            "current_collections_short_of_disbursements": max(0, disb - collections),
            "disbursements_plus_outward_transfers": outward,
            "current_collections_short_of_outward_uses": max(0, outward - collections),
            "opening_treasury_plus_current_collections_short_of_outward_uses":
                max(0, outward - collections - f["opening_treasury"]),
            "opening_minus_prior_printed_close": (
                {k: f[f"opening_{k}"] - previous[f"closing_{k}"] for k in STOCKS} if previous else None
            ),
        }
        previous = f
    _require(raw["2026"]["note16_columns"]["2025"] == raw["2025"]["note16_columns"]["2025"],
             "FY2025 flow comparator changed in FY2026 report")
    return summaries


def replay(source_dir=None):
    raw = json.loads(ROWS.read_text())
    manifest = json.loads(SOURCES.read_text())
    if source_dir is not None:
        _require(extract(source_dir, manifest) == raw, "parsed SEC rows differ from retained transcription")
    return {
        "schema": "sec-disgorgement-ledger/v1",
        "unit": "thousands of US dollars at published precision; fractions are exact ratios of displayed amounts",
        "years": summarize(raw),
        "scope": "Annual SEC Note 6 receivable stocks and Note 16 pooled flows, not order-cohort recoveries, "
                 "individual payments, recipient welfare, or executive deterrence.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="verify three pinned original PDFs with pdftotext")
    print(json.dumps(replay(parser.parse_args().source_dir), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
