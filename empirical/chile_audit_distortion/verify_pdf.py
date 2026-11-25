"""Check retained published cells against the exact author-hosted PDF."""

import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from empirical.chile_audit_distortion.benchmark import CELLS, RD


def numbers(line):
    return [Decimal(x.replace(",", "")) for x in
            re.findall(r"(?<![A-Za-z0-9])[-+]?\d[0-9,]*(?:\.\d+)?", line.replace("−", "-"))]


def strip_table(page, label, ncols):
    lines = page.splitlines()
    i = next(i for i, line in enumerate(lines) if line.strip().startswith(label))
    b, se = (numbers(line)[-ncols:] for line in lines[i:i+2])
    n = next(numbers(line) for line in lines[i+2:] if line.strip().startswith("Observations"))
    return b, se, n


def require(observed, expected, label):
    if observed != expected:
        raise ValueError(f"{label}: expected {expected}, got {observed}")


def verify(pdf):
    source = json.loads(CELLS.read_text())
    require(sha256(pdf.read_bytes()).hexdigest(), source["paper_pdf_sha256"], "PDF digest")
    raw = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True,
                         capture_output=True, text=True).stdout
    pages = raw.split("\f")
    first = next(p for p in pages if "Table 3:" in p and "Audit Probability" in p)
    reduced = next(p for p in pages if "Table 4:" in p and "Panel B: Direct Contracting" in p)
    reduced_a, reduced_b = reduced.split("Panel B: Direct Contracting", 1)
    for key, page in zip(RD, (first, reduced_a, reduced_b)):
        b, se, n = strip_table(page, "1{Relative importance", 8)
        bands = next(numbers(line) for line in page.splitlines() if line.strip().startswith("Bandwidth"))
        for col, spec in source["rd_columns"].items():
            i = int(col) - 1
            require([b[i], se[i]], list(map(Decimal, spec[key])), f"{key}, column {col}")
            require(n[i], spec["n"], f"{key}, sample size")
            require(bands[i], Decimal(spec["bandwidth"]), f"{key}, bandwidth")
    appendix = next(p for p in pages if "Table A12:" in p and "Panel B: With Control" in p)
    app_a, app_b = appendix.split("Panel B: With Control", 1)
    for key, page in zip(("A", "B"), (app_a, app_b)):
        row = source["additional_audits_TA12"][key]
        b, se, n = strip_table(page, "Auction ", 7)
        require(list(zip(b, se)), [tuple(map(Decimal, p)) for p in row["auction_minus_direct"]],
                f"Table A12, Panel {key}")
        require(n, [row["n"]] * 7, f"Table A12, Panel {key} sample")
        if "direct_mean" in row:
            means = next(numbers(line) for line in page.splitlines() if line.strip().startswith("Constant"))
            require(means, list(map(Decimal, row["direct_mean"])), "Table A12, Panel A means")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    verify(parser.parse_args().pdf)
    print("Verified 27 retained estimate/SE/mean entries plus sample sizes and bandwidths.")
