"""Project controller PDF tables A1/A2/A4; offline replay does not need Poppler."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path


MONTHS = tuple(f"{2025 + (i + 6) // 12}-{(i + 6) % 12 + 1:02d}" for i in range(16))
KEYS = (*MONTHS, "2026-07-revised")
A1 = {
    "fiscal_start_cash": "GENERAL FUND BEGINNING CASH BALANCE",
    "fiscal_start_debt": "Or Beginning Outstanding Loan Balance",
    "ytd_receipts": "Total Receipts",
    "ytd_disbursements": "Total Disbursements",
    "ytd_net_loans": "Net Increase / (Decrease) in Temporary Loans",
    "end_cash": "GENERAL FUND ENDING CASH BALANCE",
    "end_debt": "Outstanding Loans to General Fund",
    "unused_borrowable": "UNUSED BORROWABLE RESOURCES",
    "combined_end_cash": "TOTAL CASH",
}
MONTHLY = {
    "receipts": ("A2", "Total Receipts", "ytd_receipts"),
    "disbursements": ("A4", "Total Disbursements", "ytd_disbursements"),
    "net_loans": ("A4", "Net Increase / (Decrease) Loans", "ytd_net_loans"),
}


def cells(page, label, count):
    rows = re.findall(r"^\s*" + re.escape(label) + r"(?: \([a-z]\))? {2,}([^\n]+)", page, re.M)
    if len(rows) != 1:
        raise ValueError(f"Expected one row: {label}")
    tokens = rows[0].replace("$", "").split()
    if len(tokens) not in count:
        raise ValueError(f"Unexpected column count: {label}: {tokens}")

    def integer(token):
        if token == "-":
            return 0
        if not re.fullmatch(r"(?:\([\d,]+\)|[\d,]+)", token):
            raise ValueError(f"Unexpected signed integer: {token}")
        return int(token.replace(",", "").replace("(", "-").replace(")", ""))

    return integer(tokens[0]), integer(tokens[2]) if len(tokens) == 7 else None


def project(text):
    markers = {
        "A1": "GENERAL FUND BEGINNING CASH BALANCE",
        "A2": "SCHEDULE OF CASH RECEIPTS",
        "A4": "Net Increase / (Decrease) Loans",
    }
    pages = {}
    for page in text.split("\f"):
        for key, marker in markers.items():
            # First actual attachment; some releases repeat it against
            # a different estimate. April 2026 misprints the A2 footer.
            if key not in pages and marker in page:
                if "Amounts in thousands" not in page:
                    raise ValueError(f"Unexpected units: {key}")
                pages[key] = page
    fields = {key: cells(pages["A1"], label, (5,))[0] for key, label in A1.items()}
    for key, (page, label, ytd) in MONTHLY.items():
        fields[key], actual = cells(pages[page], label, (7,))
        if fields[ytd] != actual:
            raise ValueError(f"{page} YTD actual disagrees with A1: {label}")
    return fields


def extract(directory):
    urls = dict(line.split(maxsplit=1) for line in (directory / "sources.tsv").read_text().splitlines())
    if set(urls) != set(KEYS):
        raise ValueError("Unexpected release set")
    rows = {}
    for key in KEYS:
        path = directory / f"{key}.pdf"
        fields = project(subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True))
        rows[key] = {"url": urls[key], "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **fields}
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf_directory", type=Path)
    print(json.dumps(extract(parser.parse_args().pdf_directory), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
