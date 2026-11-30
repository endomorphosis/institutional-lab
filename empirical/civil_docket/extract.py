"""Project two U.S. Courts circuit comparison PDFs to paired civil delay measures."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


YEARS = (2025, 2026)
CIRCUITS = ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
            "Eighth", "Ninth", "Tenth", "Eleventh")
SIZES = (5, 6, 6, 9, 9, 9, 7, 10, 15, 8, 9)
CODES = r"[A-Z]{2,3}(?:,[A-Z])?"
URL = "https://www.uscourts.gov/sites/default/files/document/fcms_na_distcomparison0630.{}.pdf"


def tenths(cell):
    """A printed dash remains missing, not a zero."""
    if cell == "-":
        return None
    if not re.fullmatch(r"[0-9]*\.[0-9]", cell):
        raise ValueError(f"unexpected decimal: {cell}")
    return int(cell.replace(".", ""))


def only(matches):
    if len(matches) != 1:
        raise ValueError("missing or duplicated table field")
    return matches[0]


def rows(text, year):
    result = {}
    seen = set()
    for page in text.split("\f"):
        if not page.strip():
            continue
        name = only(re.findall(r"Comparison of Districts Within the (\w+) Circuit "
                               rf"— 12-Month Period Ending June 30, {year}", page))
        if name not in CIRCUITS or name in seen:
            raise ValueError(f"unexpected circuit: {name}")
        seen.add(name)
        codes = only(re.findall(rf"^\s+({CODES}(?:[ \t]+{CODES})+)[ \t]*$", page, re.M)).split()
        median = only(re.findall(r"Disposition\s+Civil ¹[ \t]+([^\n]+)", page)).split()
        old_count = only(re.findall(r"^\s+of Civil Cases[ \t]+([^\n]+)", page, re.M)).split()
        old_pct = only(re.findall(r"Over 3 Years Old ¹[ \t]+([^\n]+)", page)).split()
        if len(codes) != SIZES[CIRCUITS.index(name)]:
            raise ValueError("unexpected circuit district count")
        for code, m, n, p in zip(codes, median, old_count, old_pct, strict=True):
            if code in result:
                raise ValueError(f"duplicate district: {code}")
            if n != "-" and not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)", n):
                raise ValueError(f"unexpected count: {n}")
            result[code] = {
                "circuit": name,
                "termination_median_months_x10": tenths(m),
                "pending_over_3y_count": None if n == "-" else int(n.replace(",", "")),
                "pending_over_3y_pct_x10": tenths(p),
            }
    if seen != set(CIRCUITS):
        raise ValueError("incomplete circuit table")
    return result


def project(directory):
    periods = {}
    for year in YEARS:
        path = directory / f"cmp-{year}.pdf"
        data = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
        periods[str(year)] = {
            "url": URL.format(year),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "districts": rows(data, year),
        }
    return periods


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf_directory", type=Path)
    print(json.dumps(project(parser.parse_args().pdf_directory), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
