"""Offline integrity/arithmetic verification of the pinned public PUMS aggregate.

This verifies a retained local snapshot, not a Census digital signature. It does
not re-extract the national ZIP; that requires the separately obtained raw input.
All checks use explicit exceptions and remain enabled under python -O.
"""
from pathlib import Path
from collections import defaultdict
import csv
import hashlib
import json
import math


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _digest(path):
    """Stream SHA256 using APIs available on Python 3.10."""
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_source_artifacts(root=None):
    """Verify PUMS directory (or v21 directory containing pums); return totals."""
    root = Path(root) if root is not None else Path(__file__).resolve().parent
    if (root / "pums").is_dir():
        root = root / "pums"
    manifest = json.loads((root / "pums_manifest.json").read_text())
    _require(type(manifest.get("schema_version")) is int and manifest["schema_version"] == 1,
             "Unsupported PUMS manifest schema: expected integer 1, not bool")
    _require({"verify.py", "extract_household_size.py", "acs2024_pums_household_size.json",
              "pums_record_count_24.csv", "pums_estimates_24.csv", "doc_sources.json"}
             <= set(manifest["retained_artifacts"]), "Required retained artifact omitted")
    _require("pums_manifest.json" not in manifest["retained_artifacts"], "Recursive manifest hash")
    for name, meta in manifest["retained_artifacts"].items():
        _require(isinstance(meta, dict), f"Artifact metadata must be an object: {name}")
        _require(type(meta.get("bytes")) is int and meta["bytes"] > 0,
                 f"Artifact bytes must be a positive integer, not bool: {name}")
        _require(type(meta.get("sha256")) is str and len(meta["sha256"]) == 64
                 and all(c in "0123456789abcdef" for c in meta["sha256"]), f"Invalid SHA256: {name}")
        _require(Path(name).name == name, "Artifact name must be local basename")
        path = root / name
        _require(path.resolve().parent == root.resolve(), "Artifact escapes source directory")
        _require(path.is_file(), f"Missing retained artifact: {name}")
        _require(path.stat().st_size == meta["bytes"], f"Size mismatch: {name}")
        _require(_digest(path) == meta["sha256"], f"SHA256 mismatch: {name}")
    j = json.loads((root / "acs2024_pums_household_size.json").read_text())
    _require(type(j.get("schema_version")) is int and j["schema_version"] == 1,
             "Unsupported PUMS aggregate schema: expected integer 1, not bool")
    raw = manifest["external_raw_input"]
    _require(type(raw.get("bytes")) is int and raw["bytes"] > 0, "Raw bytes must be a positive integer, not bool")
    _require(type(j.get("source_bytes")) is int and j["source_bytes"] > 0, "Aggregate raw bytes must be a positive integer, not bool")
    _require(j["source_sha256"] == raw["sha256"] and j["source_bytes"] == raw["bytes"], "Raw provenance mismatch")
    _require(j["source_url"] == raw["url"], "Raw URL mismatch")
    _require(j["transform"]["script_sha256"] == _digest(root / "extract_household_size.py"), "Transform hash mismatch")
    for doc in j["documentation_sources"]:
        _require(Path(doc["name"]).name == doc["name"] and (root / doc["name"]).resolve().parent == root.resolve(), "Invalid documentation path")
        _require(_digest(root / doc["name"]) == doc["sha256"], f"Documentation mismatch: {doc['name']}")
    full = j["by_type_size_income"]
    fields = ["sample_households", "households_wgtp", "resident_slots_np_x_wgtp"]
    expected_keys = {(kind, n, b) for kind in ["family", "nonfamily"] for n in range(1, 21) for b in range(1, 17)}
    _require(len(full) == 640, "Expected exactly 640 full joint cells")
    for r in full:
        _require(type(r.get("size")) is int and 1 <= r["size"] <= 20,
                 "Cell size must be an integer in 1..20, not bool")
        _require(type(r.get("income_bin")) is int and 1 <= r["income_bin"] <= 16,
                 "Cell income_bin must be an integer in 1..16, not bool")
    _require({(r["household_type"], r["size"], r["income_bin"]) for r in full} == expected_keys,
             "Duplicate or missing full joint cells")
    limits = [10000, 15000, 20000, 25000, 30000, 35000, 40000, 45000, 50000, 60000, 75000,
              100000, 125000, 150000, 200000]
    for r in full:
        for field in fields:
            _require(type(r[field]) is int and r[field] >= 0, f"Invalid nonnegative integer: {field}")
        _require(r["resident_slots_np_x_wgtp"] == r["size"] * r["households_wgtp"], "NP times WGTP identity failed")
        if r["household_type"] == "family" and r["size"] == 1:
            _require(all(r[f] == 0 for f in fields), "One-person family is invalid")
        b = r["income_bin"]
        _require(r["income_lower_2024"] == (limits[b-2] if b > 1 else None), "Income lower bound mismatch")
        _require(r["income_upper_exclusive_2024"] == (limits[b-1] if b < 16 else None), "Income upper bound mismatch")
        _require(r["b19001_cell"] == f"B19001_{b+1:03}", "Income cell code mismatch")
    size_totals, coarse_totals = defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0, 0])
    for r in full:
        a = (r["household_type"], r["size"])
        b = (r["household_type"], str(r["size"]) if r["size"] < 7 else "7+", r["income_bin"])
        for k, field in enumerate(fields):
            size_totals[a][k] += r[field]
            coarse_totals[b][k] += r[field]
    _require(len(j["by_size_and_type"]) == 40, "Size marginal length mismatch")
    _require(len(j["by_type_sizebin_income"]) == 224, "Coarse joint length mismatch")
    _require({(r["household_type"], r["size"]) for r in j["by_size_and_type"]} == set(size_totals), "Duplicate or missing size marginal")
    _require({(r["household_type"], r["size_bin"], r["income_bin"]) for r in j["by_type_sizebin_income"]} == set(coarse_totals), "Duplicate or missing coarse cell")
    for r in j["by_size_and_type"]:
        _require(type(r.get("size")) is int, "Size marginal size must be an integer, not bool")
        _require([r[f] for f in fields] == size_totals[(r["household_type"], r["size"])], "Size marginal mismatch")
    for r in j["by_type_sizebin_income"]:
        _require(type(r.get("income_bin")) is int, "Coarse cell income_bin must be an integer, not bool")
        _require([r[f] for f in fields] == coarse_totals[(r["household_type"], r["size_bin"], r["income_bin"])], "Coarse marginal mismatch")
    for kind in ["family", "nonfamily", "all"]:
        rows = [r for r in full if kind == "all" or r["household_type"] == kind]
        for key, selected in [("all_sizes", rows), ("seven_plus", [r for r in rows if r["size"] >= 7])]:
            summary = j["summary"][kind][key]
            for field in fields:
                _require(summary[field] == sum(r[field] for r in selected), f"{kind}/{key} total mismatch")
            mean = summary[fields[2]] / summary[fields[1]]
            _require(math.isclose(summary["mean_np_wgtp"], mean, abs_tol=1e-12), "Tail mean mismatch")
    with (root / "pums_record_count_24.csv").open() as f:
        controls_n = {r["FILE_NAME"]: int(r["NUMBER_OF_RECORDS"]) for r in csv.DictReader(f)}
    with (root / "pums_estimates_24.csv").open() as f:
        controls_w = {r["CHARACTERISTIC"]: int(r["PUMS_EST_24"]) for r in csv.DictReader(f) if r["STATE"] == "US"}
    v = j["validation"]
    members = v["records_by_member"]
    _require(members == {"psam_husa.csv": controls_n["PSAM_HUSA"], "psam_husb.csv": controls_n["PSAM_HUSB"]}, "Official sample counts mismatch")
    _require(sum(members.values()) == controls_n["National HU Records"], "Official combined sample count mismatch")
    total = j["summary"]["all"]["all_sizes"]
    _require(total["households_wgtp"] == controls_w["Total occupied units"], "Official occupied unit count mismatch")
    _require(v["all_housing_unit_weight"] == controls_w["Total housing units (TYPEHUGQ=1)"], "Official total housing count mismatch")
    _require(v["vacant_housing_unit_weight"] == controls_w["Total vacant units"], "Official vacancy count mismatch")
    _require(v["missing_occupied_income_records"] == 0, "Unexpected missing income")
    _require(v["income_adjustment_factor_counts"] == {"1015250": total["sample_households"]}, "Income adjustment counts mismatch")
    _require(v["negative_income_records"] > 0 and v["negative_income_households_wgtp"] > 0, "Negative income retention proof missing")
    raw_dir = root.parent / "raw"
    _require(raw_dir.is_dir(), "Missing retained ACS raw directory")
    _require(raw_dir.resolve().parent == root.parent.resolve(), "Retained ACS raw directory escapes intended v21 directory")
    for table, meta in j["acs_summary_inputs"].items():
        _require(Path(meta["retained_filename"]).name == meta["retained_filename"], "Invalid retained ACS path")
        raw_path = raw_dir / meta["retained_filename"]
        _require(raw_path.resolve().parent == raw_dir.resolve(), "Retained ACS slice escapes intended raw directory")
        _require(raw_path.is_file(), f"Missing retained ACS slice: {table}")
        _require(_digest(raw_path) == meta["sha256"], f"Retained ACS slice mismatch: {table}")
    return {"status": "verified_local_snapshot", "government_signature_verified": False,
            "full_joint_cells": len(full), "household_count": total["households_wgtp"],
            "resident_slots": total["resident_slots_np_x_wgtp"],
            "person_weighted_control": controls_w["Housing unit population (RELSHIPP=20-36)"],
            "cross_weight_residual_slots_minus_persons": total["resident_slots_np_x_wgtp"] - controls_w["Housing unit population (RELSHIPP=20-36)"],
            "raw_zip_in_release": False, "raw_reextraction_performed": False,
            "uncertainty_estimation_performed": False}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=None)
    print(json.dumps(verify_source_artifacts(parser.parse_args().root), indent=2, sort_keys=True))
