"""Replay the Illinois/federal nominal mapping comparison with a separate advisory panel."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from html.parser import HTMLParser
from io import StringIO
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urljoin

from empirical.cms_crosswalk_support.build_benchmark import CSV_SOURCE, FIELDS, NO_ISSUER, NO_PLAN, classify


LANDING = {
    "url": "https://getcovered.illinois.gov/plans-and-cost/2026-plan-changes.html",
    "bytes": 63617,
    "sha256": "26bedd641454bb460ec58f55988579c73c179a7167b3cf5f22a9de68e1e02b02",
}
STATE_TABLE = {
    "url": ("https://getcovered.illinois.gov/content/soi/getcovered/en/plans-and-cost/2026-plan-changes/"
            "jcr:content/responsivegrid/container/container/data_table.datatablejson.json"),
    "bytes": 777880,
    "sha256": "e60179c8df79affd83ef456527e768bfab2faab13a1010a4d2e6f4887de3a9af",
}
ADVISORY = {
    "url": ("https://idoi.illinois.gov/content/dam/soi/en/web/insurance/about-us/documents/"
            "lhbeac-march-2026-final.pdf"),
    "bytes": 660758,
    "sha256": "98ee41667b8c38b4a839943f074fa1fa54b3d1a88a113d03da7c0ece012b8415",
    "page": 8,
}
HEADERS = ("County,FIPS,2025 Insurer,2025 Plan ID,2025 Plan Name,Type,"
           "2026 Insurer,2026 Plan ID,2026 Plan Name")
CLASSES = ("same_plan", "different_plan_same_issuer", "different_issuer", "blank_destination_id")
TYPES = ("Medical", "Dental")
PLAN = re.compile(r"[0-9]{5}IL[A-Z0-9]{7}")
FIPS = re.compile(r"17[0-9]{3}")


def _pin(path, receipt):
    raw = Path(path).read_bytes()
    if len(raw) != receipt["bytes"] or sha256(raw).hexdigest() != receipt["sha256"]:
        raise ValueError(f"source byte pin mismatch: {path}")
    return raw


class _LandingParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []

    def handle_starttag(self, tag, attrs):
        if tag == "div" and (data := dict(attrs)).get("data-table-api"):
            self.tables.append((urljoin(LANDING["url"], data["data-table-api"]),
                                data.get("data-column-headers", "").lstrip("\ufeff")))


def _verify_landing(raw):
    parser = _LandingParser()
    parser.feed(raw.decode("utf-8"))
    if parser.tables != [(STATE_TABLE["url"], HEADERS)]:
        raise ValueError("state page does not expose the declared table and headers")


def _geographic_key(fips, prior):
    if not fips.strip() or not prior.strip():
        return None
    if FIPS.fullmatch(fips) is None or PLAN.fullmatch(prior) is None:
        raise ValueError("invalid Illinois FIPS or prior plan ID")
    return fips, prior


def _state_destination(prior, dest):
    if not dest.strip():
        return "blank_destination_id"
    if PLAN.fullmatch(dest) is None:
        raise ValueError("invalid Illinois destination plan ID")
    return classify("IL", prior, prior[:5], dest, dest[:5])


def _state(raw):
    doc = json.loads(raw)
    if type(doc) is not dict or doc.keys() != {"data"} or type(doc["data"]) is not list:
        raise ValueError("unexpected Illinois table container")
    stats = {typ: Counter() for typ in TYPES}
    records = {typ: defaultdict(list) for typ in TYPES}
    for row in doc["data"]:
        if type(row) is not list or len(row) != 9 or any(type(x) is not str for x in row):
            raise ValueError("invalid Illinois table row")
        _, fips, label_old, prior, _, typ, label_new, dest, _ = row
        if typ not in TYPES:
            raise ValueError("unknown Illinois table type")
        stats[typ]["rows"] += 1
        key = _geographic_key(fips, prior)
        if key is None:
            stats[typ]["blank_key_rows"] += 1
            continue
        records[typ][key].append((_state_destination(prior, dest), label_old, label_new))
    return stats, records


def _federal(raw):
    rd = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(next(rd, ())) != FIELDS:
        raise ValueError("unexpected federal CSV header")
    names = ("State", "DentalPlan", "FIPSCode", "PlanID_2025", "IssuerID_2025", "ZipCode",
             "ReasonForCrosswalk", "CrosswalkLevel", "PlanID_2026", "IssuerID_2026")
    cols = [FIELDS.index(key) for key in names]
    stats, county, zip_specific = [{typ: Counter() for typ in TYPES} for _ in range(3)]
    for row in rd:
        if len(row) != len(FIELDS):
            raise ValueError("invalid federal CSV row width")
        state, dental, fips, prior, issuer, zip_code, reason, lev, dest, dest_issuer = (row[i] for i in cols)
        if state != "IL":
            continue
        if dental not in ("N", "Y"):
            raise ValueError("unknown federal dental flag")
        typ = "Dental" if dental == "Y" else "Medical"
        fields = stats[typ]
        fields["illinois_rows"] += 1
        nominal = classify(state, prior, issuer, dest, dest_issuer) if prior.strip() else None
        if nominal != "no_published_destination":
            # Still distinguish a structural missing key from an actually published destination.
            if not prior.strip() and (dest, dest_issuer) == (NO_PLAN, NO_ISSUER):
                nominal = "no_published_destination"
            else:
                fields["not_no_target_rows"] += 1
                continue
        fields["sentinel_rows"] += 1
        fields[f"sentinel_reason_{reason}"] += 1
        fields[f"sentinel_level_{lev}"] += 1
        key = _geographic_key(fips, prior)
        if key is None:
            fields["blank_key_rows"] += 1
        elif zip_code == "00000" and lev == "2":
            county[typ][key] += 1
        elif zip_code == "00000":
            fields["placeholder_zip_other_level_rows"] += 1
        elif not zip_code.strip():
            fields["blank_zip_rows"] += 1
        elif re.fullmatch(r"[0-9]{5}", zip_code):
            zip_specific[typ][key] += 1
        else:
            raise ValueError("invalid federal ZIP string")
    return stats, county, zip_specific


def _share(count, total):
    return str(Fraction(count, total)) if total else None


def _mapping(records, matched):
    row_counts, patterns, plan_support, label_checks = Counter(), Counter(), defaultdict(set), Counter()
    already_key_support = {}
    for key in matched:
        support = set()
        for label, old_text, new_text in records[key]:
            row_counts[label] += 1
            support.add(label)
            if label == "blank_destination_id":
                continue
            id_same = label != "different_issuer"
            if not old_text.strip() or not new_text.strip():
                label_checks["unknown_label_comparison"] += 1
            elif id_same != (old_text == new_text):
                label_checks["same_id_different_label" if id_same else "different_id_same_label"] += 1
        already_key_support[key] = support
        plan_support[key[1]].update(support)
    plan_patterns = Counter("+".join(c for c in CLASSES if c in v) for v in plan_support.values())
    patterns.update("+".join(c for c in CLASSES if c in v) for v in already_key_support.values())
    any_other = sum("different_issuer" in s for s in plan_support.values())
    all_other = sum(s == {"different_issuer"} for s in plan_support.values())
    n = len(plan_support)
    return {
        "state_rows_by_destination_class": {label: row_counts[label] for label in CLASSES},
        "distinct_joined_keys_by_support_pattern": dict(patterns),
        "distinct_joined_prior_plan_ids_by_support_pattern": dict(plan_patterns),
        "prior_plan_ids": n,
        "prior_plan_ids_all_rows_different_issuer": all_other,
        "prior_plan_ids_any_row_different_issuer": any_other,
        "uniform_prior_plan_sensitivity_different_issuer_share": [_share(all_other, n), _share(any_other, n)],
        "uniform_matched_state_row_share_different_issuer": _share(row_counts["different_issuer"], sum(row_counts.values())),
        "raw_issuer_label_checks": {
            "same_issuer_id_different_label_rows": label_checks["same_id_different_label"],
            "different_issuer_id_same_label_rows": label_checks["different_id_same_label"],
            "blank_issuer_label_rows_among_valid_destinations": label_checks["unknown_label_comparison"],
        },
    }


def compare(federal_csv, state_json):
    fstats, county, zip_specific = _federal(federal_csv)
    sstats, state = _state(state_json)
    result = {}
    for typ in TYPES:
        f, z, s = county[typ], zip_specific[typ], state[typ]
        matched = f.keys() & s.keys()
        other = state["Dental" if typ == "Medical" else "Medical"]
        result[typ] = {
            "federal": {
                "illinois_rows": fstats[typ]["illinois_rows"],
                "sentinel_rows": fstats[typ]["sentinel_rows"],
                "not_no_target_rows": fstats[typ]["not_no_target_rows"],
                "sentinel_reason_counts": {k.removeprefix("sentinel_reason_"): v for k, v in fstats[typ].items()
                                           if k.startswith("sentinel_reason_")},
                "sentinel_level_counts": {k.removeprefix("sentinel_level_"): v for k, v in fstats[typ].items()
                                          if k.startswith("sentinel_level_")},
                "county_eligible_rows": sum(f.values()),
                "county_eligible_distinct_keys": len(f),
                "county_eligible_prior_plan_ids": len({key[1] for key in f}),
                "county_eligible_fips": len({key[0] for key in f}),
                "county_eligible_duplicate_excess_rows": sum(f.values()) - len(f),
                "blank_key_rows_excluded": fstats[typ]["blank_key_rows"],
                "blank_zip_rows_excluded": fstats[typ]["blank_zip_rows"],
                "zip_00000_other_level_rows_excluded": fstats[typ]["placeholder_zip_other_level_rows"],
                "specific_zip_rows_excluded": sum(z.values()),
                "specific_zip_projected_keys_also_county_eligible": len(z.keys() & f.keys()),
                "specific_zip_projected_keys_matching_state": len(z.keys() & s.keys()),
                "specific_zip_projected_keys_unmatched_state": len(z.keys() - s.keys()),
            },
            "state": {
                "rows": sstats[typ]["rows"],
                "distinct_keys": len(s),
                "prior_plan_ids": len({key[1] for key in s}),
                "fips": len({key[0] for key in s}),
                "duplicate_excess_rows": sum(map(len, s.values())) - len(s),
                "blank_key_rows_excluded": sstats[typ]["blank_key_rows"],
            },
            "join": {
                "matched_county_plan_keys": len(matched),
                "federal_unmatched_county_plan_keys": len(f.keys() - s.keys()),
                "state_unmatched_county_plan_keys": len(s.keys() - f.keys()),
                "federal_county_keys_also_in_other_state_product_type": len(f.keys() & other.keys()),
                "federal_match_share": _share(len(matched), len(f)),
                "state_match_share": _share(len(matched), len(s)),
            },
            "matched_state_mapping": _mapping(s, matched),
        }
    return result


def advisory_counts(text):
    if ("Get Covered Illinois Dashboard" not in text or "November 1, 2025 – January 31, 2026" not in text
            or "both effectuated and non-effectuated plan selections" not in text
            or "Many enrollees in QDPs are also enrolled in QHPs" not in text):
        raise ValueError("unexpected advisory page scope")
    fields = {
        "claimed_migrated_accounts_households": r"Claimed Accounts \(Migrated\)",
        "qhp_selections": r"Qualified Health Plan \(QHP\)",
        "qhp_new_customers": "QHP New Customers",
        "qhp_automatic_reenrollees": "QHP Automatic Re-enrollees",
        "qhp_active_reenrollees": "QHP Active Re-enrollees",
        "qualified_dental_plan_selections": "Qualified Dental Plan",
    }
    out = {}
    for key, label in fields.items():
        matches = re.findall(rf"^\s*{label}[ \t]+([\d,]+)(?:\*\*)?[ \t]*$", text, flags=re.M)
        if len(matches) != 1:
            raise ValueError(f"missing or duplicate advisory count: {key}")
        out[key] = int(matches[0].replace(",", ""))
    if out["qhp_selections"] != sum(out[key] for key in fields if key.startswith("qhp_") and key != "qhp_selections"):
        raise ValueError("advisory QHP partition does not reconcile")
    return out


def build(csv_path, table_path, advisory_path, landing_path=None):
    csv_bytes = _pin(csv_path, CSV_SOURCE)
    state = _pin(table_path, STATE_TABLE)
    if landing_path is not None:
        _verify_landing(_pin(landing_path, LANDING))
    pdf = _pin(advisory_path, ADVISORY)
    page = str(ADVISORY["page"])
    text = subprocess.run(["pdftotext", "-f", page, "-l", page, "-layout", "-", "-"], input=pdf,
                          check=True, capture_output=True).stdout.decode("utf-8")
    return {
        "schema": "illinois-py26-nominal-crosswalk-benchmark-v1",
        "pinned_sources": {"cms_crosswalk": CSV_SOURCE, "state_landing": LANDING, "state_json": STATE_TABLE,
                           "state_advisory": ADVISORY},
        "comparison": compare(csv_bytes, state),
        "advisory_context_not_joined": {
            "period": ["2025-11-01", "2026-01-31"],
            "counts": advisory_counts(text),
            "scope": ("Selections include effectuated and non-effectuated; dental can overlap QHP. "
                      "Migrated accounts are households. There are no plan/county/cohort links to the crosswalk."),
        },
        "scope": [
            "Exact within-product county FIPS and prior plan ID join; only federal nominal sentinel rows with level 2 and ZIP 00000. "
            "Blank keys, other levels, and specific/blank ZIP rows are excluded; projected ZIP matches are audit-only, not precedence.",
            "Matches and duplicate diagnostics use distinct keys; mapping-class row counts describe published state rows "
            "of matched keys, not hypothetical row resolution. Base IDs only; no age-off/CSR alternative comparison.",
            "Issuer comparison uses the first five HIOS ID characters, not the raw insurer-string labels or ownership.",
            "All/any prior-plan support assumes equal prior-plan weighting and selection among published matched rows. "
            "Rows and plans are not people and equal weighting is not a population bound.",
            "The federal no-target sentinel does not mean lack of coverage. These are published mappings, not choices, "
            "issuer exits, effectuated coverage, household opportunities, or causal mobility.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cms_csv", type=Path)
    parser.add_argument("state_json", type=Path)
    parser.add_argument("advisory_pdf", type=Path)
    parser.add_argument("--verify-landing", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output and any(args.output.resolve() == source.resolve() or
                           (os.path.exists(args.output) and source.exists() and args.output.samefile(source))
                           for source in (args.cms_csv, args.state_json, args.advisory_pdf, args.verify_landing)
                           if source is not None):
        parser.error("output aliases pinned input")
    report = json.dumps(build(args.cms_csv, args.state_json, args.advisory_pdf, args.verify_landing),
                        indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
