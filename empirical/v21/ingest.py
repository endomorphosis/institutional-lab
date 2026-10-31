"""Rebuild v21 targets offline from hash-pinned official national excerpts.

No API key, third-party service, network request, estimated observation, or
population-vintage substitution is used. Full original files' hashes and URLs
are in manifest.json; retained national excerpts are individually hash-pinned.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOUSEHOLD_TABLES = ("B01001", "B11001", "B11002", "B11016", "B26001")
ECONOMIC_TABLES = ("B19001", "B19013", "B19083", "B23025")


def _safe_path(root: Path, filename: str) -> Path:
    if not isinstance(filename, str) or not filename or "\\" in filename:
        raise ValueError("Invalid source path")
    path = Path(filename)
    if path.is_absolute() or any(p in ("", ".", "..") for p in filename.split("/")):
        raise ValueError("Source path must be canonical and relative")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("Source path escapes root")
    return resolved


def verify_sources(root: Path = ROOT) -> dict:
    root = Path(root)
    manifest = json.loads(_safe_path(root, "manifest.json").read_text())
    if not isinstance(manifest, dict) or type(manifest.get("schema_version")) is not int or manifest["schema_version"] != 1:
        raise ValueError("Unknown source manifest")
    required = {f"acsdt1y2024-{t.lower()}.dat" for t in HOUSEHOLD_TABLES + ECONOMIC_TABLES}
    required.update({"ACS20241YR_Table_Shells.txt", "NST-EST2024-ALLDATA.csv", "NST-EST2024-ALLDATA.pdf", "methods-statement-v2024.pdf", "nvsr74-1.pdf", "ACS_Accuracy_of_Data_2024.pdf"})
    if not isinstance(manifest.get("sources"), list) or not all(isinstance(s, dict) for s in manifest["sources"]) or {s.get("id") for s in manifest["sources"]} != required:
        raise ValueError("Missing or unexpected manifest sources")
    seen_ids, seen_paths = set(), set()
    for source in manifest["sources"]:
        if source["id"].startswith("acsdt1y2024-"):
            expected_path = "raw/" + source["id"].replace(".dat", ".national.dat")
        elif source["id"] == "ACS20241YR_Table_Shells.txt":
            expected_path = "raw/ACS20241YR_selected_table_shells.txt"
        else:
            expected_path = "raw/" + source["id"]
        if source.get("path") != expected_path:
            raise ValueError("Manifest source ID/path mismatch")
        path = _safe_path(root, source["path"])
        if source["id"] in seen_ids or path in seen_paths:
            raise ValueError("Duplicate manifest source")
        seen_ids.add(source["id"]); seen_paths.add(path)
        for key in ("retained_sha256", "original_sha256"):
            if not isinstance(source.get(key), str) or not re.fullmatch(r"[0-9a-f]{64}", source[key]):
                raise ValueError("Invalid manifest SHA256")
        for key in ("retained_bytes", "original_bytes"):
            if type(source.get(key)) is not int or source[key] < 0:
                raise ValueError("Invalid manifest byte count")
        content = path.read_bytes()
        if len(content) != source["retained_bytes"] or hashlib.sha256(content).hexdigest() != source["retained_sha256"]:
            raise ValueError(f"Source checksum mismatch: {source['path']}")
    extractions = manifest.get("generated_extractions")
    if not isinstance(extractions, list) or len(extractions) != 1 or not isinstance(extractions[0], dict) or extractions[0].get("path") != "raw/nvsr74-1-tables2-3.txt":
        raise ValueError("Missing or unexpected PDF extraction")
    for source in extractions:
        content = _safe_path(root, source["path"]).read_bytes()
        if hashlib.sha256(content).hexdigest() != source["sha256"]:
            raise ValueError(f"Extraction checksum mismatch: {source['path']}")
    # Optional references extend provenance, not the fixed set of 15 originals.
    # Their own structural verifier is still required before using their data.
    references = manifest.get("derivative_references", [])
    if not isinstance(references, list):
        raise ValueError("Derivative references must be a list")
    for reference in references:
        if not isinstance(reference, dict):
            raise ValueError("Invalid derivative reference")
        path = _safe_path(root, reference["path"])
        if path in seen_paths:
            raise ValueError("Duplicate manifest derivative path")
        seen_paths.add(path)
        if type(reference.get("bytes")) is not int or reference["bytes"] <= 0:
            raise ValueError("Invalid derivative byte count")
        if not isinstance(reference.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", reference["sha256"]):
            raise ValueError("Invalid derivative SHA256")
        content = path.read_bytes()
        if len(content) != reference["bytes"] or hashlib.sha256(content).hexdigest() != reference["sha256"]:
            raise ValueError(f"Derivative checksum mismatch: {reference['path']}")
    return manifest


def read_tables(root: Path = ROOT) -> dict:
    root = Path(root)
    manifest = verify_sources(root)
    sources = {s["id"]: s for s in manifest["sources"]}
    with (root / "raw/ACS20241YR_selected_table_shells.txt").open() as stream:
        shells = list(csv.DictReader(stream, delimiter="|"))
    result = {}
    for table in HOUSEHOLD_TABLES + ECONOMIC_TABLES:
        source = sources[f"acsdt1y2024-{table.lower()}.dat"]
        with (root / source["path"]).open() as stream:
            rows = list(csv.DictReader(stream, delimiter="|"))
        if len(rows) != 1 or rows[0]["GEO_ID"] != "0100000US":
            raise ValueError(f"Expected unique national row: {table}")
        data = rows[0]
        selected = [s for s in shells if s["Table ID"] == table]
        cells, stack = {}, []
        for shell in selected:
            line = shell["Unique ID"].split("_")[-1]
            converter = float if shell["Type"] == "float" else int
            estimate = converter(data[table + "_E" + line])
            raw_moe = converter(data[table + "_M" + line])
            if not math.isfinite(estimate) or not math.isfinite(raw_moe):
                raise ValueError(f"Nonfinite estimate/MOE: {table}/{line}")
            if estimate < 0:
                raise ValueError(f"Unsupported special estimate: {table}/{line}")
            if raw_moe < 0 and raw_moe != -555555555:
                raise ValueError(f"Unsupported special MOE: {table}/{line}")
            stack = stack[:int(shell["Indent"])] + [shell["Label"]]
            cells[shell["Unique ID"]] = {
                "estimate": estimate,
                "moe90": None if raw_moe < 0 else raw_moe,
                "moe_status": "controlled" if raw_moe < 0 else "published",
                "raw_moe": raw_moe,
                "label": shell["Label"], "label_path": stack.copy(),
                "source_estimate_field": table + "_E" + line,
                "source_moe_field": table + "_M" + line,
                "api_estimate_variable": shell["Unique ID"] + "E",
                "api_moe_variable": shell["Unique ID"] + "M",
            }
        unit = "persons"
        if selected[0]["Universe"] == "Households":
            unit = "households"
        if table == "B19013":
            unit = "2024 USD"
        if table == "B19083":
            unit = "unitless Gini index"
        result[table] = {
            "title": selected[0]["Title"], "universe": selected[0]["Universe"],
            "unit": unit, "source_url": source["url"],
            "raw_path": source["path"], "original_sha256": source["original_sha256"],
            "retained_sha256": source["retained_sha256"], "cells": cells,
        }
    return result


def build_targets(root: Path = ROOT) -> dict[str, dict]:
    root = Path(root)
    tables = read_tables(root)

    def cell(table, line):
        return tables[table]["cells"][f"{table}_{line:03d}"]

    def value(table, line):
        return cell(table, line)["estimate"]

    common = {
        "schema_version": 1, "year": 2024,
        "dataset": "ACS 1-Year Estimates Detailed Tables",
        "geo_id": "0100000US", "geography": "United States (50 states and District of Columbia)",
        "period": "calendar-year survey period estimate, not a July 1 stock",
    }
    targets = {
        "year": 2024,
        "geography": "United States",
        "household_counts_by_type_and_size": {
            "family": [0] + [value("B11016", n) for n in range(3, 9)],
            "nonfamily": [value("B11016", n) for n in range(10, 17)],
        },
        "household_population_by_type": {"family": value("B11002", 2), "nonfamily": value("B11002", 12)},
        "household_population": value("B11002", 1),
        "group_quarters_population": value("B26001", 1),
        "population_total": value("B01001", 1),
        "household_totals_by_type": {"family": value("B11001", 2), "nonfamily": value("B11001", 7)},
        "total_households": value("B11001", 1),
        "size_bin_labels": ["1", "2", "3", "4", "5", "6", "7+"],
        "provenance": {
            "family_counts": "B11016_003E..B11016_008E; singleton 0 is a definitional structural zero",
            "nonfamily_counts": "B11016_010E..B11016_016E",
            "family_residents": "B11002_002E", "nonfamily_residents": "B11002_012E",
            "household_population": "B11002_001E", "group_quarters_population": "B26001_001E",
            "population_total": "B01001_001E", "family_households": "B11001_002E",
            "nonfamily_households": "B11001_007E", "total_households": "B11001_001E",
        },
    }
    households = {**common, "tables": {k: tables[k] for k in HOUSEHOLD_TABLES}, "calibration_targets": targets,
        "warnings": [
            "ACS2024 total 340110990 exceeds PEP Vintage2024 total 340110988 by two persons; preserve both.",
            "B11002 persons and B11016 households use different weights (person versus housing-unit). Matching both yields EFFECTIVE mass-closure 7+ occupancy, not observed physical mean occupancy.",
            "7+ counts do not identify the tail distribution or household-level relationships.",
            "B11002 family-household residents include nonrelatives; family-member counts are not substitutes.",
            "MOE sentinel -555555555 denotes a controlled estimate; neither zero uncertainty nor a valid sampling-variance test.",
        ]}
    bounds = [None, 10000, 15000, 20000, 25000, 30000, 35000, 40000, 45000, 50000, 60000, 75000, 100000, 125000, 150000, 200000, None]
    income = {
        "year": 2024, "currency": "USD", "dollar_year": 2024, "universe": "households",
        "total_households": value("B19001", 1),
        "bins": [{"variable": f"B19001_{n:03d}E", "lower_usd": bounds[n-2], "upper_usd": bounds[n-1],
                  "count": value("B19001", n), "moe90": cell("B19001", n)["moe90"]} for n in range(2, 18)],
        "validation": {"year": 2024, "median_income_usd": value("B19013", 1), "median_income_moe90": cell("B19013", 1)["moe90"],
                       "gini": value("B19083", 1), "gini_moe90": cell("B19083", 1)["moe90"]},
        "warnings": ["Income refers to the 12 months before each interview and is inflation-adjusted to 2024 dollars; not a single shared January-December accounting period.",
                     "Lowest bin includes zero and negative income. A positive-support fit is a modeling restriction, not a source fact.",
                     "Bins do not identify within-bin distribution or top-bin tail; held-out median and Gini are same-survey cross-statistic checks, not independent external validation.",
                     "Households are not BLS consumer units; no unobserved household-person income/labor joint distribution is identified."],
    }
    employment = {"year": 2024, "universe": "population 16 years and over",
                  "estimates": {f"B23025_{n:03d}E": value("B23025", n) for n in range(1, 8)},
                  "moes90": {f"B23025_{n:03d}M": cell("B23025", n)["moe90"] for n in range(1, 8)},
                  "reference_period": "employment status in the reference week, collected across 2024; not annual earnings or calendar-year employment spells"}
    economics = {**common, "income": income, "employment": employment, "tables": {k: tables[k] for k in ECONOMIC_TABLES}}

    with (root / "raw/NST-EST2024-ALLDATA.csv").open() as stream:
        national = [r for r in csv.DictReader(stream) if r["SUMLEV"] == "010" and r["STATE"] == "00"]
    if len(national) != 1:
        raise ValueError("Expected one PEP national row")
    national = national[0]
    periods = []
    for year in range(2021, 2025):
        row = {"start_date": f"{year-1}-07-01", "end_date": f"{year}-07-01", "flow_end_inclusive": f"{year}-06-30",
               "start_population": int(national[f"POPESTIMATE{year-1}"]), "end_population": int(national[f"POPESTIMATE{year}"])}
        for key, field in {"population_change": "NPOPCHG_", "births": "BIRTHS", "deaths": "DEATHS", "natural_change": "NATURALCHG",
                           "net_international_migration": "INTERNATIONALMIG", "net_domestic_migration": "DOMESTICMIG", "net_migration": "NETMIG", "residual": "RESIDUAL"}.items():
            row[key] = int(national[field + str(year)])
        periods.append(row)
    migration = {"schema_version": 1, "vintage": 2024, "geography": "United States (50 states and District of Columbia)", "unit": "persons",
                 "source_url": "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv",
                 "row_selection": {"SUMLEV": "010", "STATE": "00", "NAME": "United States"}, "periods": periods,
                 "official_source_row": national,
                 "warnings": ["Same-vintage endpoints and components are an accounting identity, not independent predictive validation.",
                              "Calendar-year CDC rates and July-to-July Census component totals are different periods; any exposure/rate bridge must be explicit.",
                              "Published national NIM totals do not identify net-migrant age-sex allocation. Residual cohorts or gross ACS arrivals are not observed net migrant cohorts.",
                              "Vintage2025 revises the complete historical series; do not mix it into this Vintage2024 fixture."]}

    pages = (root / "raw/nvsr74-1-tables2-3.txt").read_text().split("\f")
    rate_line = next(line for line in pages[0].splitlines() if line.startswith("2023"))
    numbers = re.findall(r"\d[\d,]*(?:\.\d+)?", rate_line)
    expected = [2023, 1621.0, 0.2, 13.1, 5.5, 24.6, 57.7, 91.0, 94.3, 54.3, 12.5, 1.1]
    parsed = [float(s.replace(",", "")) for s in numbers]
    if parsed != expected:
        raise ValueError("Unexpected CDC Table2 2023 row")
    rates = parsed[2:4] + parsed[6:]
    fertility = {"schema_version": 1, "year": 2023, "status": "final", "geography": "United States (50 states and District of Columbia)",
                 "period_start": "2023-01-01", "period_end": "2023-12-31", "unit": "live births per 1000 females in the specified age group",
                 "source_url": "https://www.cdc.gov/nchs/data/nvsr/nvsr74/nvsr74-1.pdf", "source_table": "Table2, All races and origins, 2023, printed page14",
                 "release_date": "2025-03-18", "total_fertility_rate_per_1000": parsed[1],
                 "age_specific_rates": [{"age_start": age, "age_end": age+4, "rate_per_1000": rate} for age, rate in zip(range(10, 50, 5), rates)],
                 "warnings": ["2023 rates are calendar-year published rates; 50/50 mixing with2024 rates is an approximate time bridge, not observed July-to-July rates.",
                              "Published2023 rates use Census population denominators as documented in NVSR74(1), including Vintage2023 references; rebasing to Vintage2024 female exposures changes implied births.",
                              "45-49 rate numerator includes births to women45 and older, including50+; do not add separate50+ births again.",
                              "Rounded ASFRs are not exact individual probabilities, fertility schedules or event histories."]}
    return {"household_targets.json": households, "economic_targets.json": economics, "migration_targets.json": migration, "fertility_2023.json": fertility}


def write_targets(root: Path = ROOT) -> None:
    for filename, data in build_targets(root).items():
        (root / filename).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def _load_target(filename: str, root: Path = ROOT) -> dict:
    """Verify raw hashes AND reject a stale/tampered derived target."""
    root = Path(root)
    expected = build_targets(root)[filename]
    actual = json.loads(_safe_path(root, filename).read_text())
    if actual != expected:
        raise ValueError(f"Derived target differs from verified sources: {filename}")
    return actual


def load_household_targets(root: Path = ROOT) -> dict:
    """Full fixture; runtime measurements are under calibration_targets."""
    return _load_target("household_targets.json", root)


def load_economic_targets(root: Path = ROOT) -> dict:
    """Full fixture; consumer sections are income and employment."""
    return _load_target("economic_targets.json", root)


def load_migration_components(root: Path = ROOT) -> list[dict]:
    """Four July-to-July national rows, ascending end-year2021..2024."""
    return _load_target("migration_targets.json", root)["periods"]


def load_fertility_2023(root: Path = ROOT) -> dict:
    """Published calendar2023 schedule, not a July-to-July profile."""
    return _load_target("fertility_2023.json", root)


def load_demography_profile_2023(v20_root: Path, v21_root: Path = ROOT):
    """Verified2023 stock/life tables plus published2023 ASFR; no fitting.

    The frozen v20 fixture is neither edited nor replaced. Its2023 population
    remains Vintage2024, while mortality and fertility retain their published
    period/denominator conventions. This is explicitly not a reconciled joint
    set of demographic exposures or an observed July2023–July2024 schedule.
    """
    from institutional_lab.empirical_demography import DemographyProfile, load_profile

    v20_root, v21_root = Path(v20_root), Path(v21_root)
    if not v20_root.is_dir():
        raise ValueError("v20_root must be a source-data directory")
    # Trusted application code verifies every original AND normalized byte hash.
    # Never import/execute source_data.py or any other code from an input folder.
    verified_2024 = load_profile(v20_root, year=2024)
    v20_manifest = verified_2024.provenance["source_manifest"]

    def normalized_rows(filename, numeric_fields):
        common_fields = ["year", "sex", "age_start", "age_end", "open_ended"]
        path = _safe_path(v20_root, filename)
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != common_fields + numeric_fields:
                raise ValueError(f"Unexpected normalized schema: {filename}")
            rows = list(reader)
        seen, parsed = set(), []
        for row in rows:
            if set(row) != set(common_fields + numeric_fields) or any(v is None for v in row.values()):
                raise ValueError(f"Malformed normalized row: {filename}")
            if row["year"] not in ("2023", "2024") or row["sex"] not in ("male", "female"):
                raise ValueError(f"Unexpected normalized year/sex: {filename}")
            if not re.fullmatch(r"(?:0|[1-9][0-9]*)", row["age_start"]):
                raise ValueError(f"Invalid normalized age: {filename}")
            age, year = int(row["age_start"]), int(row["year"])
            if not 0 <= age <= 100:
                raise ValueError(f"Normalized age out of range: {filename}")
            if (age < 100 and (row["age_end"] != str(age + 1) or row["open_ended"] != "False")) or (age == 100 and (row["age_end"] != "" or row["open_ended"] != "True")):
                raise ValueError(f"Invalid normalized age interval: {filename}")
            key = (year, row["sex"], age)
            if key in seen:
                raise ValueError(f"Duplicate normalized age/sex/year: {filename}")
            seen.add(key)
            result = dict(year=year, sex=row["sex"], age_start=age)
            for field in numeric_fields:
                if field == "population":
                    if not re.fullmatch(r"(?:0|[1-9][0-9]*)", row[field]):
                        raise ValueError("Population must be a nonnegative integer count")
                    number = int(row[field])
                else:
                    number = float(row[field])
                if not math.isfinite(number) or number < 0:
                    raise ValueError(f"Invalid normalized numeric value: {filename}/{field}")
                result[field] = number
            if "qx" in result and ((age < 100 and not result["qx"] < 1) or (age == 100 and result["qx"] != 1)):
                raise ValueError("Invalid normalized mortality probability")
            if "ex" in result and result["ex"] <= 0:
                raise ValueError("Remaining life must be positive")
            parsed.append(result)
        required = {(year, sex, age) for year in (2023, 2024) for sex in ("male", "female") for age in range(101)}
        if seen != required:
            raise ValueError(f"Missing normalized age/sex/year: {filename}")
        return [row for row in parsed if row["year"] == 2023]

    fertility = load_fertility_2023(v21_root)
    v21_manifest = verify_sources(v21_root)
    population_rows = normalized_rows("population_age_sex.csv", ["population"])
    mortality_rows = normalized_rows("mortality_age_sex.csv", ["qx", "lx", "dx", "Lx", "Tx", "ex"])
    population, qx, terminal_ex = {}, {}, {}
    for sex in ("male", "female"):
        pop = sorted((r for r in population_rows if r["sex"] == sex), key=lambda r: r["age_start"])
        mort = sorted((r for r in mortality_rows if r["sex"] == sex), key=lambda r: r["age_start"])
        if [r["age_start"] for r in pop] != list(range(101)) or [r["age_start"] for r in mort] != list(range(101)):
            raise ValueError("Missing or duplicate2023 age bins")
        population[sex] = tuple(float(r["population"]) for r in pop)
        qx[sex] = tuple(float(r["qx"]) for r in mort)
        terminal_ex[sex] = float(mort[-1]["ex"])
    profile = DemographyProfile(
        population=population, annual_qx=qx, terminal_ex=terminal_ex,
        fertility_per_female_year=tuple(r["rate_per_1000"] / 1000 for r in fertility["age_specific_rates"]),
        year=2023,
        provenance={
            "source_manifest": {"v20": v20_manifest, "v21": v21_manifest},
            "population_reference_date": "2023-07-01",
            "population_vintage": 2024,
            "mortality_reference_period": "calendar2023 published NCHS life tables",
            "fertility_reference_period": "calendar2023 final NCHS Table2, NVSR74(1)",
            "rate_status": "observed published aggregate period rates; no tuning, fitting or denominator rebasing",
            "denominator_compatibility": "Population2023 is Census Vintage2024; mortality and ASFR retain their own published agency denominator vintages. Common population exposures are not established.",
            "projection_interpretation": "A period scenario starting2023-07-01; not observed July2023–July2024 rates. Compare Census components only with this time and denominator mismatch explicit.",
            "fertility_source": fertility,
        },
    )
    object.__setattr__(profile, "_verification", {
        "source_status": "original_bytes_verified_against_manifest",
        "payload_integrity": "not_serialized",
        "authenticity": "manifest provenance asserted; hashes check consistency, not external authenticity",
    })
    return profile


if __name__ == "__main__":
    write_targets()
    print("Verified retained source hashes; rebuilt four v21 target files offline.")
