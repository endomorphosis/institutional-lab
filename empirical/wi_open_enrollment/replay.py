"""Audit WI DPI open-enrollment usage against matched state-aid accounting."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import subprocess
import warnings

HERE = Path(__file__).resolve().parent
NUM = r"(?:-?[\d,]+|\*)"
ROW = re.compile(r"^\s*(.*?)\s{2,}" + r"\s+".join([f"({NUM})"] * 6) + r"\s*$")
ALIASES = {
    "Durand-Arkansaw": "DURAND",
    "Galesville-Ettrick-Trempealeau": "GALESVILLE-ETTRICK",
    "Goodman-Armstrong Creek": "GOODMAN-ARMSTRONG",
    "Ladysmith": "LADYSMITH-HAWKINS",
    "Lake Geneva-Genoa City UHS": "LAKE GENEVA-GENOA UHS",
    "Port Washington-Saukville": "PORT WASH-SAUKVILLE",
    "Washington Island": "WASHINGTON",
    "West Allis-West Milwaukee": "WEST ALLIS",
}
SUFFIXES = ("", "area", "sd", "metropolitan", "unified", "schools", "community", "public")
FIELDS = (
    "district_code", "appendix_district", "workbook_district", "appendix_pdf_page",
    "workbook_row", "applications_in", "applications_out", "applications_net",
    "transfers_in", "transfers_out", "transfers_net", "f10_revenue_cents",
    "f27_revenue_cents", "f10_original_expense_cents", "f10_adjusted_expense_cents",
    "f27_expense_cents", "alt_adjustment_cents", "waiver_revenue_cents",
    "waiver_expense_cents", "projected_in_cents", "projected_out_cents",
)
META = ("standard_rate", "special_standard_rate", "reported_aid", "regular_applications",
        "alternative_applications", "new_regular", "new_alternative", "continuing", "total_transfers")


def normalized(s):
    return re.sub(r"[^a-z0-9]", "", s.casefold())


def money(value):
    """Read cached workbook currency as cents; tolerate BIFF binary roundoff only."""
    if type(value) not in (int, float):
        raise ValueError(f"non-numeric workbook currency: {value!r}")
    value = Decimal(str(value)) * 100
    cents = value.to_integral_value()
    if not value.is_finite() or abs(value - cents) > Decimal("0.00001"):
        raise ValueError(f"value is not whole cents: {value!r}")
    return int(cents)


def pin_bytes(base, name, pin):
    data = (base / name).read_bytes()
    if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
        raise ValueError(f"source mismatch: {name}")
    return data


def pdf_pages(data, lo, hi):
    pages = subprocess.run(
        ["pdftotext", "-layout", "-f", str(lo), "-l", str(hi), "-", "-"],
        input=data, capture_output=True, check=True, timeout=30
    ).stdout.decode().split("\f")
    if len(pages) != hi - lo + 2 or pages[-1].strip():
        raise ValueError("unexpected page boundaries")
    return pages[:-1]


def annual(data):
    a, b = pdf_pages(data, 12, 13)
    match = re.findall(r"^\s*2022-23\s+\$([\d,]+)/\$([\d,]+)\s+\$([\d,]+)\s*$", a, re.M)
    if len(match) != 1:
        raise ValueError("expected one Table 1 school-year row")
    values = list(match[0])
    for name in ("Regular Applications", "Alternative Applications", "New Transfers – Reg Applications",
                 "New Transfers – Alt Applications", "Continuing Transfers", "Total Transfers"):
        lines = re.findall(r"^\s*" + re.escape(name) + r"\s+([\d,]+)\s*$", b, re.M)
        if len(lines) != 1:
            raise ValueError(f"expected one Table 2 row: {name}")
        values += lines
    meta = dict(zip(META, (int(x.replace(",", "")) for x in values)))
    out = {}
    for page, layout in enumerate(pdf_pages(data, 16, 23), 16):
        for line in layout.splitlines():
            # The source contains one marked number and a marked net in the PDF
            # text layer. Preserve the suppression, not the underlying tokens.
            if re.match(r"^\s*Lac du Flambeau #1\s{2,}", line):
                line = re.sub(r"-?[\d,]+\s+\*", "*", line)
            if (m := ROW.fullmatch(line)) is not None:
                district, *v = m.groups()
                if district in out:
                    raise ValueError("duplicate appendix district")
                out[district] = (page, *(None if x == "*" else int(x.replace(",", "")) for x in v))
    total = out.pop("TOTALS", None)
    if "Transfers in and out data are redacted if fewer than 20." not in layout:
        raise ValueError("unverified suppression threshold")
    if total != (23, 41242, 41242, 0, 73280, 73280, 0) or len(out) != 421:
        raise ValueError("appendix coverage or total mismatch")
    return meta, out


def extract(base: Path, manifest):
    # Optional raw replay dependencies only; the bundled projection is stdlib-only.
    import openpyxl
    import xlrd

    data = {n: pin_bytes(base, n, p) for n, p in manifest["files"].items()}
    meta, appendix = annual(data["2022-23.pdf"])
    rec = xlrd.open_workbook(file_contents=data["reconciliation.xls"], on_demand=True)
    s = rec.sheet_by_name("DATA")
    indices = (7, 8, 9, 10, 11, 35, 12, 13)
    labels = ("JunOERev-F10", "JunOERev-F27", "JunOEExp-F10", "Adjusted JunOEExp-F10",
              "JunOEExp-F27", "OE Alt Appl.", "TWRev", "TWExp")
    if tuple(s.cell_value(0, c) for c in indices) != labels:
        raise ValueError("unexpected reconciliation headings")
    ws = rec.sheet_by_name("Reconciliation")
    if "expected journal entries" not in ws.cell_value(3, 1) or "FY22-23" not in ws.cell_value(5, 1):
        raise ValueError("wrong reconciliation scope")
    alt = rec.sheet_by_name("OE Alt Appl Adjust")
    named_alt = {}
    for i in (*range(1, 5), *range(8, 12)):
        marker = re.search(r"\((\d+)\)$", alt.cell_value(i, 0))
        if marker is None or int(marker[1]) in named_alt:
            raise ValueError("unexpected alternative adjustment row")
        named_alt[int(marker[1])] = money(alt.cell_value(i, 2))

    w = openpyxl.load_workbook(BytesIO(data["adjustment.xlsx"]), read_only=True, data_only=True)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Cannot parse header or footer.*")
        if "projected" not in w["Letter"]["B6"].value or w["Letter"]["I4"].value.date().isoformat() != "2023-06-14":
            raise ValueError("wrong projection date or status")
        rows = list(w["Withholding"].values)
    w.close()
    if (rows[0][2], rows[0][5]) != ("AID_TRANSFER_IN", "AID_TRANSFER_OUT"):
        raise ValueError("unexpected projection headings")
    proj = {}
    for row in rows[2:]:
        if type(row[0]) is int and row[0] > 1 and type(row[1]) is str:
            if row[0] in proj:
                raise ValueError("duplicate projected district")
            proj[row[0]] = (row[1], money(row[2]), money(row[5]))
    books = {}
    for i in range(2, s.nrows):
        row = s.row_values(i)
        if type(row[0]) is not float:
            continue
        key = normalized(row[2])
        code = int(row[0])
        if row[0] != code or row[1] != code or key in books or code not in proj:
            raise ValueError("invalid or unmatched district code")
        p, inc, out = proj.pop(code)
        values = tuple(money(row[j]) for j in indices)
        if normalized(p) != key or named_alt.pop(code, 0) != values[5] or money(row[39]) != 0:
            raise ValueError("workbook bridge does not reconcile")
        books[key] = (code, row[2], i + 1, values, inc, out)
    if proj or named_alt or len(books) != len(appendix):
        raise ValueError("incomplete workbook coverage")
    out = []
    for name, (page, *v) in appendix.items():
        key = normalized(name)
        if name in ALIASES:
            matches = [normalized(ALIASES[name])]
        elif key in books:
            matches = [key]
        else:
            matches = [key + s for s in SUFFIXES[1:] if key + s in books]
            if key.endswith("uhs") and key[:-3] + "unionhigh" in books:
                matches.append(key[:-3] + "unionhigh")
        if len(matches) != 1 or matches[0] not in books:
            raise ValueError(f"no unique district name: {name}")
        code, bookname, i, amounts, inc, out_amt = books.pop(matches[0])
        out.append(dict(zip(FIELDS, (code, name, bookname, page, i, *v, *amounts, inc, out_amt))))
    if books:
        raise ValueError("unused named districts")
    return meta, out


def csv_text(rows):
    out = StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def read_projection(path):
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("unexpected projection schema")
        out = []
        for row in reader:
            if set(row) != set(FIELDS) or any(v is None for v in row.values()):
                raise ValueError("truncated or overlong row")
            out.append({k: (v if k in FIELDS[1:3] else (int(v) if v else None)) for k, v in row.items()})
    return out


def sign(x):
    return "positive" if x > 0 else "negative" if x < 0 else "zero"


def render(meta, rows):
    if set(meta) != set(META) or any(type(v) is not int or v <= 0 for v in meta.values()):
        raise ValueError("invalid Table 1 or 2 inputs")
    if meta["new_regular"] + meta["new_alternative"] + meta["continuing"] != meta["total_transfers"]:
        raise ValueError("inconsistent Table 2 transfer cohorts")
    if len(rows) != 421:
        raise ValueError("incorrect district coverage")
    seen = {k: set() for k in ("district_code", "appendix_district", "workbook_row")}
    cross = Counter()
    one_sided = Counter()
    sum_by = Counter()
    mismatches = []
    changes = []
    for r in rows:
        if set(r) != set(FIELDS):
            raise ValueError("bad district fields")
        for k, keys in seen.items():
            if r[k] in keys:
                raise ValueError("duplicate district key")
            keys.add(r[k])
        ai, ao, an, ti, to, tn = (r[k] for k in FIELDS[5:11])
        if any(type(x) is not int or x < 0 for x in (ai, ao)) or an != ai - ao:
            raise ValueError("inconsistent application-margin row")
        if any(x is not None and (type(x) is not int or x < 20) for x in (ti, to)):
            raise ValueError("invalid or unsuppressed sub-threshold headcount")
        if (tn is not None) != (ti is not None and to is not None) or (tn is not None and tn != ti - to):
            raise ValueError("inconsistent transfer-margin row")
        if any(type(r[k]) is not int or (r[k] < 0 and k != "alt_adjustment_cents") for k in FIELDS[11:]):
            raise ValueError("invalid money")
        d = {k.removesuffix("_cents"): r[k] for k in FIELDS[11:]}
        f10 = d["f10_revenue"] - d["f10_adjusted_expense"]
        f27 = d["f27_revenue"] - d["f27_expense"]
        net = f10 + f27
        old = d["f10_revenue"] - d["f10_original_expense"] + f27
        if d["f10_original_expense"] - d["f10_adjusted_expense"] != d["alt_adjustment"]:
            raise ValueError("alternative adjustment does not bridge the expense columns")
        if (d["projected_in"], d["projected_out"]) != (d["f10_revenue"] + d["f27_revenue"],
                d["f10_original_expense"] + d["f27_expense"]):
            raise ValueError("projection and original OE lines differ")
        sum_by.update(d)
        sum_by["applications_in"] += ai
        sum_by["applications_out"] += ao
        cross[("suppressed" if tn is None else sign(tn), sign(net))] += 1
        if tn is None and (ti is None) != (to is None):
            # The report's cutoff makes the direction public without recovering
            # any hidden count; do not attach district identities to this table.
            one_sided["negative" if ti is None else "positive", sign(net)] += 1
        if r["alt_adjustment_cents"]:
            changes.append({"district": r["appendix_district"], "change_cents": d["alt_adjustment"]})
        if tn is not None and sign(net) != sign(tn):
            mismatches.append({"district": r["appendix_district"], "transfers_in": ti, "transfers_out": to,
                "net_count": tn, "net_f10_cents": f10, "net_f27_cents": f27, "net_oe_cents": net,
                "flat_rate_proxy_cents": 100 * meta["standard_rate"] * tn})
        if net != old + d["alt_adjustment"]:
            raise ValueError("inconsistent adjusted net")
    g = sum_by
    if not g["f10_revenue"] == g["f10_adjusted_expense"] == g["f10_original_expense"]:
        raise ValueError("F10 statewide gross does not balance")
    if g["f27_revenue"] != g["f27_expense"] or g["waiver_revenue"] != g["waiver_expense"]:
        raise ValueError("F27 or separate tuition-waiver gross does not balance")
    if g["f10_revenue"] + g["f27_revenue"] != meta["reported_aid"] * 100:
        raise ValueError("report and accounts disagree on statewide gross")
    if not g["applications_in"] == g["applications_out"] == meta["regular_applications"] + meta["alternative_applications"]:
        raise ValueError("statewide application margin mismatch")
    comparison = ["negative", "zero", "positive"]
    return {
        "annual_report": meta,
        "accounting_sums_cents": dict(g),
        "district_sign_table": {x: {y: cross[x, y] for y in comparison} for x in comparison + ["suppressed"]},
        "one_sided_suppression_sign_table": {
            x: {y: one_sided[x, y] for y in comparison} for x in ("negative", "positive")},
        "known_count_sign_disagreements": mismatches,
        "alt_changes": changes,
        "alt_positive_cents": sum(x["change_cents"] for x in changes if x["change_cents"] > 0),
        "count_times_standard_rate_minus_reported_gross_dollars": (
            meta["total_transfers"] * meta["standard_rate"] - meta["reported_aid"]),
        "scope": {"bank_receipts_observed": False, "causal_effects_estimated": False,
                  "suppressed_transfer_counts_imputed": False,
                  "net_definition": "F10 revenue less adjusted F10 expense, plus F27 revenue less F27 expense",
                  "separate_tuition_waivers_excluded": True},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir", type=Path, help="directory with the three pinned originals")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--write-projection", type=Path, help="write raw extracted projection for independent comparison")
    args = p.parse_args()
    if args.source_dir:
        meta, rows = extract(args.source_dir, json.loads((HERE / "sources.json").read_text()))
    elif args.write_projection:
        p.error("--write-projection needs --source-dir")
    else:
        meta = json.loads((HERE / "report.json").read_text())["annual_report"]
        rows = read_projection(HERE / "projection.csv")
    if args.write_projection:
        args.write_projection.write_text(csv_text(rows))
    args.output.write_text(json.dumps(render(meta, rows), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
