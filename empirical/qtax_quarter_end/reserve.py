"""Quarter-end liquidity stress using pinned Census QTAX Table 3 collections."""
import argparse
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

BASE = "https://www2.census.gov/programs-surveys/qtax/tables"
FILES = {
    "2024-Q1": "22a6e29692f79e8a2e05fb5c2724e9f3db51727fefd75f574118cf46bf7932f0",
    "2024-Q2": "f851a09f0346f3c1a7ad6ad37fb21b2aba8282c64fb70f84f895cd6f3418ff88",
    "2024-Q3": "b1279a30b872d7954eb9cfcd69126cf90383b5a5821a64273876456d902158e8",
    "2024-Q4": "915c60d34bdc33bf317d02de2153a16bb25f4b9cdebd40f57ac03d22d8229589",
    "2025-Q1": "c1ecf72c26f6fde19c0fef5b486516f86a5e454fcb0cb1e3f58797c431441030",
    "2025-Q2": "a5f7a055e7241f0bbbc9f6263e01db1b40bc2dcfd48a979743c8d84e9efacfc7",
    "2025-Q3": "384d8d043de8ca93842487f2723c4aba1020fef82cca0a9e572e0ab8ffca17cf",
    "2025-Q4": "7db287012fd1bf6f8c729c34be3a677e69ac2b0bc1af9fc5a04435dff25b916d",
}
STATES = tuple(("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming").split("|"))
US = "U.S. Total (excludes Washington, D.C.)"
DC = "Washington, D.C."
GEOS = (US, *STATES, DC)
HEADER = ("quarter", "geography", "total_tax_thousands_usd", "total_revised",
          "one_or_more_tax_codes_imputed")
EXTRACT = Path(__file__).with_name("collections.csv")
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def workbook(path, period):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != FILES[period]:
        raise ValueError("workbook does not match the pinned source")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        strings = [
            "".join(t.text or "" for t in row.findall(".//s:t", NS))
            for row in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        content = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = {}
    for row in content.findall(".//s:row", NS):
        rnum = int(row.attrib["r"])
        if rnum not in (1, 3, 5, 6, 7):
            continue
        cells = {}
        for cell in row.findall("s:c", NS):
            raw = cell.findtext("s:v", namespaces=NS)
            if raw is None:
                continue
            cells[cell.attrib["r"]] = strings[int(raw)] if cell.attrib.get("t") == "s" else int(raw)
        rows[rnum] = cells
    year, q = period.split("-Q")
    if (rows[1]["A1"] != "TABLE 3. STATE GOVERNMENT TAX COLLECTIONS BY STATE AND TYPE OF TAX"
        or not rows[5]["A5"].startswith(f"Year {year}, Quarter {q} ")
        or rows[3]["A3"] != "Data shown in thousands of dollars"
        or rows[7]["A7"] != "Total Taxes"):
        raise ValueError("selected workbook is not the named quarter's total tax row")
    # Paired columns: geography label/revision marker, followed by amount.
    def excel_col(i):
        result = ""
        while i:
            i, r = divmod(i-1, 26)
            result = chr(65+r)+result
        return result
    records = {}
    for i, geo in enumerate(GEOS):
        label = excel_col(3+2*i)
        value = excel_col(4+2*i)
        name = rows[6][label+"6"]
        flag = rows[7].get(label+"7", "")
        amount = rows[7][value+"7"]
        if name.rstrip("*") != geo or flag not in ("", "r/") or type(amount) is not int or amount < 0:
            raise ValueError("unexpected geography row, status or amount")
        records[period, geo] = (amount, flag == "r/", name.endswith("*"))
    return records


def export(records):
    output = io.StringIO(newline="")
    w = csv.writer(output, lineterminator="\n")
    w.writerow(HEADER)
    for q in FILES:
        for state in GEOS:
            a, r, i = records[q, state]
            w.writerow((q, state, a, int(r), int(i)))
    return output.getvalue()


def load(text):
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    if tuple(next(reader, ())) != HEADER:
        raise ValueError("unexpected extract header")
    data = {}
    for q, name, amount, revised, imputed in reader:
        if ((q, name) in data or not amount.isascii() or not amount.isdecimal()
            or revised not in ("0", "1") or imputed not in ("0", "1")):
            raise ValueError("invalid or duplicated extract record")
        data[q, name] = (int(amount), revised == "1", imputed == "1")
    if tuple(data) != tuple((q, g) for q in FILES for g in GEOS):
        raise ValueError("incomplete or noncanonical extract")
    return data


def required_reserve(receipts, annual_due):
    """Solvency at four closing boundaries; all reported results scaled by four."""
    if (len(receipts) != 4 or any(type(x) is not int or x < 0 for x in (*receipts, annual_due))):
        raise ValueError("four nonnegative integer receipts and nonnegative annual due required")
    flows = [0]
    for r in receipts:
        flows.append(flows[-1]+4*r-annual_due)
    need = -min(flows)
    return dict(receipts=list(receipts), annual_due=annual_due, net_prefixes_x4=flows,
                required_reserve_x4=need, terminal_gap_x4=max(0, -flows[-1]),
                binding_prefix_indices=[i for i, x in enumerate(flows) if x == -need])


def _fraction(num, den):
    return str(Fraction(num, den)) if den else None


def window(records, periods, previous_periods=None):
    local = {}
    for name in STATES:
        receipts = [records[q, name][0] for q in periods]
        due = sum(records[q, name][0] for q in previous_periods) if previous_periods else sum(receipts)
        local[name] = required_reserve(receipts, due)
    total = [sum(local[s]["receipts"][i] for s in STATES) for i in range(4)]
    obligations = sum(row["annual_due"] for row in local.values())
    pooled = required_reserve(total, obligations)
    separated = sum(row["required_reserve_x4"] for row in local.values())
    need = pooled["required_reserve_x4"]
    if need > separated:
        raise ArithmeticError("pooled reserve is greater than the matched separate reserve")
    return dict(periods=list(periods), benchmark=("prior_year_equal_quarterly_due" if previous_periods
                else "same_window_total_equal_quarterly_due"), local=local, pooled=pooled,
                separate_reserve_x4=separated, netting_reduction_x4=separated-need,
                share_of_annual_due=dict(separated=_fraction(separated, 4*obligations),
                                         pooled=_fraction(need, 4*obligations)),
                positive_reserve_states=sum(r["required_reserve_x4"] > 0 for r in local.values()))


def build(records):
    q = tuple(FILES)
    return dict(schema="institutional-lab/qtax-quarter-end-reserves/v1",
                sources={p: dict(sha256=h, url=f"{BASE}/{p[:4]}/q{p[-1]}t3.xlsx")
                         for p, h in FILES.items()},
                extract_sha256=hashlib.sha256(export(records).encode()).hexdigest(),
                state_sum_minus_published_us={p: sum(records[p,s][0] for s in STATES)-records[p,US][0] for p in q},
                units="nominal thousands of USD, x4 fields scaled by four",
                windows={q[i]: window(records, q[i:i+4]) for i in range(len(q)-3)},
                prior_year_comparator=window(records, q[4:], q[:4]),
                empirical_tax_collections_used=True, actual_reserves_estimated=False,
                whole_society_validated=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir", type=Path, help="directory with pinned original workbooks")
    p.add_argument("--emit-extract", action="store_true")
    args = p.parse_args()
    if args.source_dir:
        data = {}
        for q in FILES:
            data.update(workbook(args.source_dir / (q.lower()+".xlsx"), q))
    else:
        data = load(EXTRACT.read_text())
    if args.emit_extract:
        print(export(data), end="")
    else:
        print(json.dumps(build(data), sort_keys=True, indent=2))
