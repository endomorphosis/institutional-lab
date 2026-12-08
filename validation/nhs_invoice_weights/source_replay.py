"""Check the two exact published PDF pages without silently fixing table wrapping."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess

from validation.nhs_invoice_weights.assay import load_source


def extract(directory, spec):
    path = directory / spec["file"]
    if sha256(path.read_bytes()).hexdigest() != spec["sha256"]:
        raise ValueError(f"{path.name}: raw PDF hash mismatch")
    page = str(spec["pdf_page"])
    text = subprocess.run(["pdftotext", "-f", page, "-l", page, "-layout", str(path), "-"],
                          check=True, capture_output=True, text=True).stdout
    condensed = re.sub(r"\s+", "", text).lower()
    for phrase in ("Better Payment Practice Code", "unless other terms are agreed",
                   "30 days of the receipt of goods or a valid invoice, whichever is the later"):
        if re.sub(r"\s+", "", phrase).lower() not in condensed:
            raise ValueError("payment disclosure or stated clock changed")
    if text.strip().splitlines()[-1].strip() != str(spec["printed_page"]):
        raise ValueError("printed page changed")
    return text


def numbers(line):
    return [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", line)]


def fields(row):
    return [row["paid_count"], row["paid_value"],
            row["timely_count"], row["timely_value"], *row["display_pct"]]


def table_lines(page, counterparty):
    label = "Total " + ("non-NHS" if counterparty == "non_nhs" else "NHS") + " trade invoices paid in the year"
    lines = [s for s in page.splitlines() if s.strip()]
    idx, = (i for i, line in enumerate(lines) if line.lstrip().startswith(label))
    return lines[idx:idx + 4]


def require(actual, expected, message):
    if actual != expected:
        raise ValueError(message)


def verify(directory: Path):
    spec, _ = load_source()
    past = extract(directory, spec["sources"]["prior"])
    present = extract(directory, spec["sources"]["current"])
    rows = {(r["period"], r["type"]): r for r in spec["rows"]}
    for kind in ("nhs", "non_nhs"):
        prior = fields(rows["fy2024_25", kind])
        current = fields(rows["fy2025_26", kind])
        past_lines = table_lines(past, kind)
        require([n for line in past_lines[:3] for n in numbers(line)[:2]], prior,
                f"{kind}: original prior-year values differ")

        new_lines = table_lines(present, kind)
        require([n for line in new_lines[:3] for n in numbers(line)[:2]], current,
                f"{kind}: current-year values differ")
        if kind == "nhs":
            require([n for line in new_lines[:3] for n in numbers(line)[2:]], prior,
                    "NHS reprint values differ")
        else:
            # Publication wraps a trailing digit into the next table line,
            # and shifts the second amount into the printed percent line.
            # Only the complete prior-year original determines the amounts.
            whole, target, printed, wrap = map(numbers, new_lines)
            require((whole[2], target[2], printed[2], wrap[1]),
                    (prior[0], prior[2], prior[4], prior[5]),
                    "non-NHS reprint counts or percentages differ")
            require((whole[3], target[3], printed[3], wrap[0]),
                    (prior[1] // 10, prior[1] % 10, prior[3] // 10, prior[3] % 10),
                    "non-NHS reprint fragments inconsistent with prior original")
    print("Both exact PDFs and four aggregate rows rechecked; wrapped reprint reconciled.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    verify(parser.parse_args().directory)
