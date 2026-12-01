"""Extract Table 3 and four corroborating state pages of a fixed DOL PDF."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess


SOURCE = "https://oui.doleta.gov/unemploy/docs/trustFundSolvReport2021.pdf"
SHA256 = "e2bcec83b125466d028e6330afb3a7dd93077420880fe40cc7b50692344600f3"
DETAIL_PAGES = {"DELAWARE": 15, "GEORGIA": 17, "INDIANA": 22, "VIRGINIA": 53}
DOLLARS = r"(?:0|[1-9]\d{0,2}(?:,\d{3})*)"


def page_text(pdf, page):
    return subprocess.check_output(
        ["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(pdf), "-"], text=True)


def table_rows(text):
    if not all(marker in text for marker in (
            "TABLE 3", "SUMMARY OF OUTSTANDING ADVANCE STATUS", "Balance as of 1/1/2021",
            "since 1/1/2020", "12/31/2019")):
        raise ValueError("wrong table or vintage")
    rows = {}
    pattern = rf"^\s*([A-Z][A-Z ]*?)\s+({DOLLARS})\s+({DOLLARS})\s+({DOLLARS})[ \t]*$"
    for state, close, peak, earlier in re.findall(pattern, text, re.M):
        if state in rows:
            raise ValueError("duplicate jurisdiction in Table 3")
        rows[state] = dict(zip(
            ("outstanding_jan1", "peak_month_end", "peak_before_2020"),
            (int(x.replace(",", "")) for x in (close, peak, earlier)), strict=True))
    if len(rows) != 53:
        raise ValueError("expected 53 jurisdictions in Table 3")
    return rows


def state_detail(text, state, page):
    if not re.search(rf"^\s*{re.escape(state)}[ \t]*$", text, flags=re.M):
        raise ValueError("wrong state detail page")

    def read(tag, field):
        found = re.findall(rf"{re.escape(tag)}:[ \t]+({field})(?=[ \t\r\n]|$)", text)
        if len(found) != 1:
            raise ValueError(f"missing or duplicated field on page {page}: {tag}")
        return found[0]

    def amount(tag):
        return int(read(tag, r"\$" + DOLLARS)[1:].replace(",", ""))

    return {
        "page": page,
        "outstanding_jan1": amount("3) Outstanding Title XII Advance as of 1/1/2021"),
        "gross_advances_since_2020_start": amount("5) Total Title XII Advances Since 1/1/2020"),
        "peak_month_end": amount("6) Max. Amount of Outstanding Advances"),
        "date_of_peak": datetime.strptime(
            read("8) Date of Maximum Outstanding Amount", r"\d{1,2}/\d{1,2}/\d{4}"),
            "%m/%d/%Y").date().isoformat(),
    }


def project(pdf):
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if digest != SHA256:
        raise ValueError("PDF does not match the audited DOL edition")
    return {
        "schema": "institutional-lab/title-xii-2021-projection/v1",
        "pdf_url": SOURCE,
        "pdf_sha256": digest,
        "table_page": 63,
        "table_rows": table_rows(page_text(pdf, 63)),
        "state_details": {s: state_detail(page_text(pdf, p), s, p)
                          for s, p in DETAIL_PAGES.items()},
    }


def render(data):
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    print(render(project(parser.parse_args().pdf)), end="")
