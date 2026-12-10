"""Audit the January–March 2024 NHS RTT reporting-frame break, not treatments."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MONTHS = {"2024-01": "January", "2024-02": "February", "2024-03": "March"}
TAILS = (52, 65, 78, 104)
GROUPS = ("Other - Paediatric Services", "Other - Other Services")
N = r"([0-9][0-9,]*)"
S = r"(-?[0-9][0-9,]*)"
XML = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def take(pattern: str, text: str, field: str):
    matches = re.findall(pattern, text, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"{field}: expected one pinned source match, found {len(matches)}")
    return matches[0]


def integer(s: str) -> int:
    return int(s.replace(",", ""))


def pdf_page(data: bytes, page: int) -> str:
    p = str(page)
    return subprocess.run(
        ["pdftotext", "-f", p, "-l", p, "-layout", "-", "-"],
        input=data, capture_output=True, check=True, timeout=30
    ).stdout.decode("utf-8")


def pinned(root: Path, pin: dict) -> bytes:
    data = (root / pin["local_name"]).read_bytes()
    if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
        raise ValueError(f"source mismatch: {pin['local_name']}")
    return data


def table1_row(text: str, name: str) -> tuple[int, str]:
    p = rf"^{re.escape(name)} +{N} +(\d+\.\d+)% +{N} +{N} *$"
    stock, pct, _, _ = take(p, text, name)
    return integer(stock), pct


def observed(first: str, table: str, month: str) -> dict:
    note = " ".join(first.split())
    if (f"All acute trusts submitted data for {month} 2024." not in note or
            "Table 1 – RTT pathways by treatment function not including estimates for missing" not in table):
        raise ValueError(f"unexpected reporting frame for {month}")
    pattern = (rf"among the [0-9.]+ million, in {N} cases .*?"
               rf"more than 52 weeks, in {N} cases .*?more than 65 weeks, "
               rf"in {N} cases .*?more than 78 weeks, and in {N} cases .*?more than 104")
    tails = list(map(integer, take(pattern, note.lower(), month + " tail counts")))
    stock, within = table1_row(table, "Total")
    if not stock >= tails[0] >= tails[1] >= tails[2] >= tails[3] >= 0:
        raise ValueError("tail thresholds must nest")
    return {"stock": stock, "within_18_pct_printed": within,
            "tails": dict(zip(map(str, TAILS), tails)),
            "other_groups": {name: table1_row(table, name)[0] for name in GROUPS}}


def scope_notes(feb: str, mar: str) -> dict:
    note = " ".join(feb.split())
    march = " ".join(mar.split())
    if "should instead be captured in community health services data collections." not in note:
        raise ValueError("expected scope transfer, not treatment")
    expected = integer(take(rf"approximately {N} pathways within the community paediatric", note, "expected scope"))
    feb_excluded = integer(take(rf"about {N} of those pathways have been excluded", note, "February scope"))
    march_remaining = integer(take(rf"most of the remaining {N} pathways were excluded", march, "March scope"))
    effects = dict(zip(("52", "65", "78"), map(integer, take(
        rf"approximately {N} fewer 52-week waits, {N} fewer 65-week waits and {N} fewer 78-week waits",
        note, "February tail effects"))))
    changes = {}
    for name in (*GROUPS, "Total of above categories"):
        row = take(rf"^{re.escape(name)} +{S}\s+{S}\s+{S}\s+{S}\s+{S} *$", feb, name)
        changes[name] = dict(zip(("stock", "52", "65", "78", "104"), map(integer, row)))
    return {"expected_community_paediatric_approx": expected, "feb_excluded_approx": feb_excluded,
            "march_most_of_remaining_approx": march_remaining, "feb_tail_excluded_approx": effects,
            "feb_two_group_reported_changes": changes}


def weekly_workbook(data: bytes) -> dict:
    with ZipFile(BytesIO(data)) as book:
        ss = ET.fromstring(book.read("xl/sharedStrings.xml"))
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    strings = ["".join(t.text or "" for t in s.findall(".//x:t", XML)) for s in ss]
    values = {}
    for c in sheet.findall(".//x:c", XML):
        v = c.find("x:v", XML)
        if v is not None:
            values[c.attrib["r"]] = strings[int(v.text)] if c.attrib.get("t") == "s" else int(v.text)
    if (values["A8"], values["A9"], values["A10"]) != ("ACUTE TRUST", "COMMUNITY TRUST", "Total"):
        raise ValueError("weekly provider type labels changed")
    if (values["B7"] != values["B10"] or values["B8"] + values["B9"] != values["B10"] or
            "no records relating to the latter" not in values["A4"] or
            "includes estimates for non-reporting providers" not in values["A17"]):
        raise ValueError("weekly workbook population or totals changed")
    return {"reference": values["A2"], "acute_trust": values["B8"],
            "community_trust": values["B9"], "total": values["B10"],
            "codes": [290, 504], "no_records_in_504": True, "includes_estimates": True,
            "used_as_actual_month_end_exclusion": False}


def extract(root: Path, pins: dict) -> dict:
    data = {k: pinned(root, v) for k, v in pins.items()}
    text = {k: {p: pdf_page(data[k], p) for p in pins[k]["pages"]} for k in MONTHS}
    return {"published": {k: observed(text[k][1], text[k][6], name) for k, name in MONTHS.items()},
            "notice_scope": scope_notes(text["2024-02"][2], text["2024-03"][2]),
            "weekly_management": weekly_workbook(data["weekly_management"])}


def break_even(opening: int, closing: int) -> dict:
    if type(opening) is not int or type(closing) is not int or not (opening > closing >= 0):
        raise ValueError("break-even summary requires a decline in nonnegative stocks")
    return {"published_change": closing - opening, "omitted_stock_delta_to_tie": opening - closing,
            "minimum_omitted_stock_delta_to_increase": opening - closing + 1}


def render(source: dict, pins: dict) -> dict:
    jan, feb, mar = (source["published"][k] for k in MONTHS)
    warning = source["notice_scope"]
    changes = warning["feb_two_group_reported_changes"]
    groups = changes["Total of above categories"]
    for field, combined in groups.items():
        if sum(changes[n][field] for n in GROUPS) != combined:
            raise ValueError(f"February subgroup {field} does not add up")
    if any(feb["other_groups"][n] - jan["other_groups"][n] != changes[n]["stock"] for n in GROUPS):
        raise ValueError("February subgroup stock does not match Table 1")
    comparisons = {
        label: break_even(a["stock"], b["stock"]) for label, a, b in
        (("jan_to_feb", jan, feb), ("feb_to_mar", feb, mar), ("jan_to_mar", jan, mar))
    }
    delta = comparisons["jan_to_feb"]["published_change"]
    point = warning["feb_excluded_approx"]
    tails = {}
    for key in map(str, TAILS):
        observed_delta = feb["tails"][key] - jan["tails"][key]
        add = warning["feb_tail_excluded_approx"].get(key)
        tails[key] = {"published_change": observed_delta,
                      "illustrative_add_back": add,
                      "illustrative_change": observed_delta + add if add is not None else None}
    return {"schema": "nhs-rtt-scope-shift-v1", "source_sha256": {k: p["sha256"] for k, p in pins.items()},
            "source": source, "comparisons": comparisons,
            "feb_published_change_outside_named_groups": delta - groups["stock"],
            "feb_point_scenario_change": delta + point,
            "feb_assumed_addback_stress": {"inputs": [point - 500, point + 500],
                                          "change_interval": [delta + point - 500, delta + point + 500],
                                          "statistical_interval": False},
            "feb_tail_point_scenarios": tails}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pins = json.loads((HERE / "sources.json").read_text())
    body = json.dumps(render(extract(args.source_dir, pins), pins), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(body, end="")
    else:
        args.output.write_text(body, encoding="utf-8")


if __name__ == "__main__":
    main()
