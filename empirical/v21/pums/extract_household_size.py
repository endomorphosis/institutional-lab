"""Reproduce household-weighted ACS 2024 1-year public PUMS occupancy aggregates.

Reads the official national housing ZIP directly, retaining no microdata extracts.
Housing-weighted occupancy is not a PWGTP-weighted population estimate.
No confidence interval is calculated; replicate weights are not used.
"""
from pathlib import Path
from collections import Counter
import csv
import argparse
import hashlib
import json
import platform
import zipfile
import pandas as pd


def sha256_stream(stream):
    """Hash binary input incrementally; compatible with Python 3.10."""
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.hexdigest()


def sha256_path(path):
    with path.open("rb") as stream:
        return sha256_stream(stream)


if not __debug__:
    raise SystemExit("Extraction requires Python without -O/-OO: source validation assertions must execute.")
HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source-zip", type=Path, required=True,
                    help="External official csv_hus.zip (251500587 bytes); not included in release")
parser.add_argument("--acs-dir", type=Path, required=True,
                    help="Directory containing B11016, B11002, B19001 national .dat slices or full .dat files")
parser.add_argument("--output-dir", type=Path, default=HERE)
parser.add_argument("--verification-dir", type=Path, default=HERE,
                    help="Directory containing doc_sources.json and two official PUMS verification CSVs")
args = parser.parse_args()
ROOT, ZIP, DOCS = args.output_dir, args.source_zip, args.verification_dir
ROOT.mkdir(parents=True, exist_ok=True)
if not ZIP.is_file():
    raise SystemExit("External raw ZIP missing. Offline aggregate verification works without it; re-extraction does not.")
if ZIP.stat().st_size != 251500587 or sha256_path(ZIP) != "8281008e53de98f0ef81e7a2ee5a8725991dda1ecfd2713ead73246425e515d0":
    raise SystemExit("Raw ZIP does not match pinned 2024 ACS 1-year national housing input.")
FIELDS = ["RT", "STATE", "WGTP", "NP", "TYPEHUGQ", "HHT", "HHT2", "HINCP", "ADJINC"]
INCOME_UPPER = [10000, 15000, 20000, 25000, 30000, 35000, 40000, 45000,
                50000, 60000, 75000, 100000, 125000, 150000, 200000]
STATES = {1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19,
          20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34,
          35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 48, 49,
          50, 51, 53, 54, 55, 56}
counts, weights, states, unit_types, records_by_member = (Counter() for _ in range(5))
joint_counts, joint_weights, joint_slots, adjustment_factors = (Counter() for _ in range(4))
full_joint_counts, full_joint_weights, full_joint_slots = (Counter() for _ in range(3))
missing_income_records = negative_income_records = negative_income_weight = 0
vacant_records = vacant_weight = all_hu_weight = 0
members = []
with zipfile.ZipFile(ZIP) as z:
    assert set(z.namelist()) == {"psam_husa.csv", "psam_husb.csv", "ACS2024_PUMS_README.pdf"}
    for info in z.infolist():
        with z.open(info) as raw:
            h = sha256_stream(raw)
        members.append({"name": info.filename, "uncompressed_bytes": info.file_size,
                        "compressed_bytes": info.compress_size, "sha256": h,
                        "crc32": f"{info.CRC:08x}"})
        if not info.filename.endswith(".csv"):
            continue
        with z.open(info) as raw:
            for c in pd.read_csv(raw, usecols=FIELDS, dtype={"RT": str}, chunksize=100000):
                assert set(c["STATE"]) <= STATES, "Non-US state found"
                assert c["RT"].eq("H").all()
                records_by_member[info.filename] += len(c)
                states.update(c.groupby("STATE").size().to_dict())
                unit_types.update(c.groupby("TYPEHUGQ").size().to_dict())
                assert c.loc[c.TYPEHUGQ.ne(1), "WGTP"].eq(0).all()
                hu = c.loc[c.TYPEHUGQ.eq(1)].copy()
                assert hu.WGTP.gt(0).all()
                all_hu_weight += int(hu.WGTP.sum())
                vacancy = hu.NP.eq(0)
                vacant_records += int(vacancy.sum())
                vacant_weight += int(hu.loc[vacancy, "WGTP"].sum())
                occupied = hu.loc[~vacancy].copy()
                assert occupied.NP.between(1, 20).all()
                assert occupied.HHT.between(1, 7).all()
                assert occupied.HHT2.between(1, 12).all()
                missing_income_records += int(occupied.HINCP.isna().sum())
                assert occupied.HINCP.notna().all(), "Occupied-unit HINCP missing; investigate explicitly"
                assert occupied.ADJINC.notna().all(), "ADJINC missing"
                adjustment_factors.update(occupied.groupby("ADJINC").size().to_dict())
                assert occupied.ADJINC.eq(1015250).all(), "Unexpected 2024 ADJINC"
                occupied["income_2024"] = occupied.HINCP * occupied.ADJINC / 1_000_000
                negative_income_records += int(occupied.HINCP.lt(0).sum())
                negative_income_weight += int(occupied.loc[occupied.HINCP.lt(0), "WGTP"].sum())
                # searchsorted(side='right') implements <upper bins; equality enters the next bin.
                import numpy as np
                occupied["income_bin"] = np.searchsorted(INCOME_UPPER, occupied.income_2024, side="right") + 1
                occupied["household_type"] = np.where(occupied.HHT.le(3), "family", "nonfamily")
                occupied["size_bin"] = np.minimum(occupied.NP, 7)
                occupied["resident_slots"] = occupied.NP * occupied.WGTP
                jg = occupied.groupby(["household_type", "size_bin", "income_bin"])
                joint_counts.update(jg.size().to_dict())
                joint_weights.update(jg.WGTP.sum().to_dict())
                joint_slots.update(jg.resident_slots.sum().to_dict())
                jg_exact = occupied.groupby(["household_type", "NP", "income_bin"])
                full_joint_counts.update(jg_exact.size().to_dict())
                full_joint_weights.update(jg_exact.WGTP.sum().to_dict())
                full_joint_slots.update(jg_exact.resident_slots.sum().to_dict())
                occupied["HHT"] = occupied.HHT.astype(int)
                assert occupied.loc[occupied.HHT.isin([4, 6]), "NP"].eq(1).all()
                assert occupied.loc[occupied.HHT.isin([1, 2, 3, 5, 7]), "NP"].ge(2).all()
                grouped = occupied.groupby(["HHT", "NP"])
                counts.update(grouped.size().to_dict())
                weights.update(grouped.WGTP.sum().to_dict())

rows = []
for family, hhts in [("family", [1, 2, 3]), ("nonfamily", [4, 5, 6, 7])]:
    for n in range(1, 21):
        w = int(sum(weights[(h, n)] for h in hhts))
        rows.append({"household_type": family, "size": n,
                     "sample_households": int(sum(counts[(h, n)] for h in hhts)),
                     "households_wgtp": w, "resident_slots_np_x_wgtp": n * w})

joint_rows = []
for kind in ["family", "nonfamily"]:
    for n in range(1, 8):
        for b in range(1, 17):
            key = (kind, n, b)
            joint_rows.append({"household_type": kind, "size_bin": str(n) if n < 7 else "7+",
                               "income_bin": b, "b19001_cell": f"B19001_{b+1:03}",
                               "income_lower_2024": INCOME_UPPER[b-2] if b > 1 else None,
                               "income_upper_exclusive_2024": INCOME_UPPER[b-1] if b <= 15 else None,
                               "sample_households": int(joint_counts[key]),
                               "households_wgtp": int(joint_weights[key]),
                               "resident_slots_np_x_wgtp": int(joint_slots[key])})
assert sum(r["households_wgtp"] for r in joint_rows) == sum(r["households_wgtp"] for r in rows)
assert sum(r["resident_slots_np_x_wgtp"] for r in joint_rows) == sum(r["resident_slots_np_x_wgtp"] for r in rows)
full_joint_rows = []
for kind in ["family", "nonfamily"]:
    for n in range(1, 21):
        for b in range(1, 17):
            key = (kind, n, b)
            full_joint_rows.append({"household_type": kind, "size": n,
                                    "income_bin": b, "b19001_cell": f"B19001_{b+1:03}",
                                    "income_lower_2024": INCOME_UPPER[b-2] if b > 1 else None,
                                    "income_upper_exclusive_2024": INCOME_UPPER[b-1] if b <= 15 else None,
                                    "sample_households": int(full_joint_counts[key]),
                                    "households_wgtp": int(full_joint_weights[key]),
                                    "resident_slots_np_x_wgtp": int(full_joint_slots[key])})
assert sum(r["households_wgtp"] for r in full_joint_rows) == sum(r["households_wgtp"] for r in rows)
assert sum(r["resident_slots_np_x_wgtp"] for r in full_joint_rows) == sum(r["resident_slots_np_x_wgtp"] for r in rows)
assert all(r["resident_slots_np_x_wgtp"] == r["size"] * r["households_wgtp"] for r in full_joint_rows)

summary = {}
for kind in ["family", "nonfamily", "all"]:
    subset = [r for r in rows if kind == "all" or r["household_type"] == kind]
    def summarize(rr):
        hh = sum(r["households_wgtp"] for r in rr)
        slots = sum(r["resident_slots_np_x_wgtp"] for r in rr)
        return {"sample_households": sum(r["sample_households"] for r in rr),
                "households_wgtp": hh, "resident_slots_np_x_wgtp": slots,
                "mean_np_wgtp": slots / hh}
    summary[kind] = {"all_sizes": summarize(subset),
                     "seven_plus": summarize([r for r in subset if r["size"] >= 7])}
    tail_hh = summary[kind]["seven_plus"]["households_wgtp"]
    summary[kind]["seven_plus"]["conditional_size_distribution"] = {
        str(n): sum(r["households_wgtp"] for r in subset if r["size"] == n) / tail_hh
        for n in range(7, 21)}

acs, acs_sources = {}, {}
for table in ["B11016", "B11002", "B19001"]:
    name = f"acsdt1y2024-{table.lower()}"
    source_path = args.acs_dir / f"{name}.national.dat"
    if not source_path.is_file():
        source_path = args.acs_dir / f"{name}.dat"
    with source_path.open() as f:
        acs[table] = next(r for r in csv.DictReader(f, delimiter="|") if r["GEO_ID"] == "0100000US")
    acs_sources[table] = {"retained_filename": source_path.name,
                          "sha256": sha256_path(source_path),
                          "url": f"https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/{name}.dat"}
cell = lambda table, n: int(acs[table][f"{table}_E{n:03}"])
comparisons = []
for kind, cells in [("family", [(n, n + 1) for n in range(2, 8)]),
                    ("nonfamily", [(n, n + 9) for n in range(1, 8)])]:
    for n, k in cells:
        obs = sum(r["households_wgtp"] for r in rows if r["household_type"] == kind
                  and (r["size"] == n if n < 7 else r["size"] >= 7))
        target = cell("B11016", k)
        comparisons.append({"type": kind, "size_bin": str(n) if n < 7 else "7+",
                            "summary_cell": f"B11016_{k:03}", "summary_estimate": target,
                            "pums_wgtp_estimate": obs, "difference": obs-target,
                            "relative_difference": (obs-target)/target})
income_national = acs["B19001"]
income_comparisons = []
for b in range(1, 17):
    obs = sum(r["households_wgtp"] for r in joint_rows if r["income_bin"] == b)
    target = int(income_national[f"B19001_E{b+1:03}"])
    income_comparisons.append({"income_bin": b, "summary_cell": f"B19001_{b+1:03}",
                               "summary_estimate": target, "pums_wgtp_estimate": obs,
                               "difference": obs-target, "relative_difference": (obs-target)/target})
with (DOCS / "pums_record_count_24.csv").open() as f:
    published_records = {r["FILE_NAME"]: int(r["NUMBER_OF_RECORDS"]) for r in csv.DictReader(f)}
assert records_by_member["psam_husa.csv"] == published_records["PSAM_HUSA"]
assert records_by_member["psam_husb.csv"] == published_records["PSAM_HUSB"]
assert sum(records_by_member.values()) == published_records["National HU Records"]
with (DOCS / "pums_estimates_24.csv").open() as f:
    published_estimates = {r["CHARACTERISTIC"]: int(r["PUMS_EST_24"])
                           for r in csv.DictReader(f) if r["STATE"] == "US"}
assert all_hu_weight == published_estimates["Total housing units (TYPEHUGQ=1)"]
assert vacant_weight == published_estimates["Total vacant units"]
assert summary["all"]["all_sizes"]["households_wgtp"] == published_estimates["Total occupied units"]
for kind, k in [("family", 2), ("nonfamily", 12), ("all", 1)]:
    target = cell("B11002", k)
    obs = summary[kind]["all_sizes"]["resident_slots_np_x_wgtp"]
    summary[kind]["summary_person_margin_comparison"] = {
        "summary_cell": f"B11002_{k:03}", "summary_person_estimate": target,
        "pums_housing_weighted_resident_slots": obs, "difference": obs-target,
        "relative_difference": (obs-target)/target,
        "warning": "Different weighting estimands; this is not a direct person-count validation."}
    # Apply the PUMS within-7+ shape to full ACS household-bin margins without claiming it matches persons.
    first_size = 2 if kind == "family" else 1
    if kind != "all":
        below = sum(cell("B11016", (n+1 if kind == "family" else n+9))*n
                    for n in range(first_size, 7))
        tail_hh = cell("B11016", 8 if kind == "family" else 16)
        implied = below + tail_hh*summary[kind]["seven_plus"]["mean_np_wgtp"]
        summary[kind]["summary_bins_with_pums_tail_shape"] = {
            "resident_slots": implied, "person_margin_residual": implied-target,
            "residual_pct": 100*(implied-target)/target,
            "spurious_residual_tail_mean": (target-below)/tail_hh}

out = {
    "schema_version": 1, "dataset": "2024 ACS 1-year Public Use Microdata Sample housing file",
    "retrieved_at_utc": "2026-10-31T16:57:35Z",
    "geography": "United States, 50 states and DC; Puerto Rico excluded and absent from national ZIP",
    "source_url": "https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_hus.zip",
    "source_bytes": ZIP.stat().st_size,
    "source_sha256": sha256_path(ZIP),
    "source_last_modified_http": "Thu, 04 Dec 2025 12:00:06 GMT",
    "documentation_sources": json.loads((DOCS / "doc_sources.json").read_text()),
    "zip_members": members,
    "transform": {"script": Path(__file__).name, "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "python": platform.python_version(), "pandas": pd.__version__, "fields": FIELDS,
                  "occupied_filter": "RT == H; TYPEHUGQ == 1; NP > 0; WGTP > 0; STATE in 50 states + DC",
                  "family": "HHT in {1,2,3}", "nonfamily": "HHT in {4,5,6,7}",
                  "unit_estimate": "sum(WGTP)", "resident_slot_estimate": "sum(NP * WGTP)",
                  "tail_mean": "sum(NP * WGTP | NP>=7) / sum(WGTP | NP>=7)",
                  "income": "income_2024 = HINCP * ADJINC / 1000000; B19001 lower-inclusive/upper-exclusive bins; negative in first bin",
                  "confidence_intervals": "Not calculated. WGTP1..80 remain available in source ZIP, not extracted or analyzed."},
    "validation": {"state_count": len(states), "state_codes": sorted(states),
                   "records_by_member": dict(records_by_member), "records_by_typehugq": dict(unit_types),
                   "all_housing_unit_weight": all_hu_weight,
                   "vacant_records": vacant_records, "vacant_housing_unit_weight": vacant_weight,
                   "sample_occupied_records": sum(r["sample_households"] for r in rows),
                   "income_adjustment_factor_counts": dict(adjustment_factors),
                   "missing_occupied_income_records": missing_income_records,
                   "negative_income_records": negative_income_records,
                   "negative_income_households_wgtp": negative_income_weight,
                   "official_pums_verification": {"record_count_file": "pums_record_count_24.csv",
                                                  "estimate_file": "pums_estimates_24.csv",
                                                  "checks": "Both ZIP CSV record counts, combined record count, housing units, occupied units and vacant units match published Census verification exactly.",
                                                  "published_person_weighted_housing_population": published_estimates["Housing unit population (RELSHIPP=20-36)"]},
                   "assertions": "All included/excluded-unit, geography, household-type and size checks passed."},
    "by_size_and_type": rows, "summary": summary, "b11016_comparison": comparisons,
    "by_type_sizebin_income": joint_rows,
    "by_type_size_income": full_joint_rows,
    "b19001_comparison": income_comparisons,
    "acs_summary_inputs": acs_sources,
    "b19001_source": acs_sources["B19001"],
    "limitations": ["Housing-weighted NP describes public-use household roster size, not independently person-weighted population.",
                    "PUMS is an additional subsample with disclosure avoidance including weight perturbation and differs from ACS summary tables.",
                    "NP's documented support is 0..20; no inference is made about unobserved exact very-large-household tails.",
                    "No causal calibration, person joint distribution, or official statistical uncertainty is inferred."]}
(ROOT / "acs2024_pums_household_size.json").write_text(json.dumps(out, indent=2, sort_keys=True)+"\n")
with (ROOT / "acs2024_pums_household_size.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
with (ROOT / "acs2024_pums_type_size_income.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(full_joint_rows[0])); writer.writeheader(); writer.writerows(full_joint_rows)
with (ROOT / "acs2024_pums_type_sizebin_income.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(joint_rows[0])); writer.writeheader(); writer.writerows(joint_rows)
print(json.dumps({"summary": summary, "validation": out["validation"]}, indent=2))
