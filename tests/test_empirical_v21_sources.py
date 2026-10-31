"""Offline source integrity, exact-table extraction and measurement boundaries."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "empirical/v21"
SPEC = importlib.util.spec_from_file_location("v21_sources_under_test", ROOT / "ingest.py")
source = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(source)
FETCH_SPEC = importlib.util.spec_from_file_location("v21_fetch_under_test", ROOT / "fetch_sources.py")
fetch = importlib.util.module_from_spec(FETCH_SPEC)
FETCH_SPEC.loader.exec_module(fetch)


class V21SourceTests(unittest.TestCase):
    def test_manifest_retained_and_original_contracts(self):
        manifest = source.verify_sources(ROOT)
        self.assertEqual(len(manifest["sources"]), 15)
        for entry in manifest["sources"]:
            content = (ROOT / entry["path"]).read_bytes()
            self.assertEqual(len(content), entry["retained_bytes"])
            self.assertEqual(hashlib.sha256(content).hexdigest(), entry["retained_sha256"])
            if entry["retention"] == "complete official file":
                self.assertEqual(entry["original_sha256"], entry["retained_sha256"])
            else:
                self.assertLess(entry["retained_bytes"], entry["original_bytes"])
                self.assertNotEqual(entry["original_sha256"], entry["retained_sha256"])

    def test_all_generated_targets_equal_reextraction(self):
        expected = source.build_targets(ROOT)
        self.assertEqual(set(expected), {"household_targets.json", "economic_targets.json", "migration_targets.json", "fertility_2023.json"})
        for filename, data in expected.items():
            self.assertEqual(json.loads((ROOT / filename).read_text()), data)

    def test_migration_identity_and_periods(self):
        rows = source.load_migration_components(ROOT)
        self.assertEqual(len(rows), 4)
        for row in rows:
            self.assertEqual(row["end_population"] - row["start_population"], row["population_change"])
            self.assertEqual(row["births"] - row["deaths"], row["natural_change"])
            self.assertEqual(row["population_change"], row["natural_change"] + row["net_migration"] + row["residual"])
            self.assertEqual(row["net_domestic_migration"], 0)
            self.assertEqual(row["net_migration"], row["net_international_migration"])
        last = rows[-1]
        self.assertEqual((last["start_date"], last["end_date"], last["flow_end_inclusive"]), ("2023-07-01", "2024-07-01", "2024-06-30"))
        self.assertEqual((last["start_population"], last["end_population"], last["births"], last["deaths"], last["net_international_migration"]), (336806231, 340110988, 3605563, 3086925, 2786119))

    def test_household_marginal_identities_and_controlled_moe(self):
        data = source.load_household_targets(ROOT)
        t = data["calibration_targets"]
        self.assertEqual((t["year"], t["geography"]), (2024, "United States"))
        self.assertEqual(sum(t["household_totals_by_type"].values()), t["total_households"])
        self.assertEqual(sum(t["household_population_by_type"].values()), t["household_population"])
        for kind, bins in t["household_counts_by_type_and_size"].items():
            self.assertEqual(sum(bins), t["household_totals_by_type"][kind])
        self.assertEqual(t["household_population"] + t["group_quarters_population"], t["population_total"])
        self.assertEqual(t["population_total"] - source.load_migration_components(ROOT)[-1]["end_population"], 2)
        c = data["tables"]["B26001"]["cells"]["B26001_001"]
        self.assertEqual((c["raw_moe"], c["moe_status"], c["moe90"]), (-555555555, "controlled", None))
        self.assertTrue(any("different weights" in warning for warning in data["warnings"]))

    def test_economic_bins_and_same_survey_checks(self):
        data = source.load_economic_targets(ROOT)
        income = data["income"]
        self.assertEqual(len(income["bins"]), 16)
        self.assertEqual(sum(b["count"] for b in income["bins"]), income["total_households"])
        self.assertIsNone(income["bins"][0]["lower_usd"])
        self.assertIsNone(income["bins"][-1]["upper_usd"])
        for a, b in zip(income["bins"][:-1], income["bins"][1:]):
            self.assertEqual(a["upper_usd"], b["lower_usd"])
        self.assertEqual(income["validation"]["median_income_usd"], 81604)
        self.assertEqual(income["validation"]["gini"], .4809)
        employment = data["employment"]["estimates"]
        g = lambda n: employment[f"B23025_{n:03d}E"]
        self.assertEqual(g(1), g(2) + g(7))
        self.assertEqual(g(2), g(3) + g(6))
        self.assertEqual(g(3), g(4) + g(5))

    def test_published_2023_fertility_schedule(self):
        data = source.load_fertility_2023(ROOT)
        self.assertEqual(data["status"], "final")
        self.assertEqual([r["age_start"] for r in data["age_specific_rates"]], list(range(10, 50, 5)))
        self.assertEqual([r["rate_per_1000"] for r in data["age_specific_rates"]], [.2, 13.1, 57.7, 91.0, 94.3, 54.3, 12.5, 1.1])
        self.assertAlmostEqual(5 * sum(r["rate_per_1000"] for r in data["age_specific_rates"]), data["total_fertility_rate_per_1000"])
        self.assertTrue(any("45 and older" in warning for warning in data["warnings"]))

    def test_2023_profile_uses_original_population_not_life_radix(self):
        profile = source.load_demography_profile_2023(ROOT.parent / "v20", ROOT)
        self.assertEqual(profile.year, 2023)
        self.assertEqual(sum(sum(v) for v in profile.population.values()), 336806231)
        self.assertEqual(len(profile.annual_qx["male"]), 101)
        self.assertEqual(profile.annual_qx["female"][-1], 1)
        self.assertIsNone(profile.fertility_parameters)
        self.assertIn("Common population exposures are not established", profile.provenance["denominator_compatibility"])
        self.assertEqual(profile._verification["source_status"], "original_bytes_verified_against_manifest")

    def test_exact_excerpt_reconstruction(self):
        sample = b"GEO_ID|B11001_E001\r\n0400000US01|42\r\n0100000US|100\r\n0400000US02|58\r\n"
        result = fetch.retained_bytes({"retention": "exact header and national row excerpt"}, sample)
        self.assertEqual(result, b"GEO_ID|B11001_E001\r\n0100000US|100\r\n")
        with self.assertRaises(ValueError):
            fetch.retained_bytes({"retention": "exact header and national row excerpt"}, sample + b"0100000US|101\r\n")

    def test_reject_modified_raw_or_derived_target(self):
        for mutate in (lambda p: (p / "raw/acsdt1y2024-b11016.national.dat").write_text("changed"),
                       lambda p: (p / "household_targets.json").write_text("{}")):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "v21"; shutil.copytree(ROOT, root)
                mutate(root)
                with self.assertRaises(ValueError):
                    source.load_household_targets(root)

    def test_reject_invalid_manifest_paths_counts_and_duplicates(self):
        mutations = [lambda m: m["sources"][0].update(path="../escape"),
                     lambda m: m["sources"][0].update(path="/tmp/escape"),
                     lambda m: m["sources"][0].update(retained_bytes=True),
                     lambda m: m["sources"][0].update(original_sha256="no"),
                     lambda m: m["sources"].append(m["sources"][0].copy()),
                     lambda m: m["sources"].pop(),
                     lambda m: m.update(generated_extractions=[])]
        for mutate in mutations:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "v21"; shutil.copytree(ROOT, root)
                path = root / "manifest.json"; manifest = json.loads(path.read_text()); mutate(manifest)
                path.write_text(json.dumps(manifest))
                with self.assertRaises(ValueError):
                    source.verify_sources(root)

    def test_reject_symlink_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "v21"; shutil.copytree(ROOT, root)
            entry = source.verify_sources(root)["sources"][0]
            path = root / entry["path"]
            outside = Path(directory) / "outside"; outside.write_bytes(path.read_bytes())
            path.unlink(); path.symlink_to(outside)
            with self.assertRaises(ValueError):
                source.verify_sources(root)

    def test_reject_nonfinite_cell_even_with_self_updated_hash(self):
        for bad in ("NaN", "Infinity", "-Infinity"):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "v21"; shutil.copytree(ROOT, root)
                manifest_path = root / "manifest.json"; manifest = json.loads(manifest_path.read_text())
                entry = next(e for e in manifest["sources"] if e["id"] == "acsdt1y2024-b19083.dat")
                path = root / entry["path"]
                changed = path.read_bytes().replace(b"0.4809", bad.encode())
                path.write_bytes(changed); entry.update(retained_sha256=hashlib.sha256(changed).hexdigest(), retained_bytes=len(changed))
                manifest_path.write_text(json.dumps(manifest))
                with self.assertRaises(ValueError):
                    source.build_targets(root)

    def test_2023_loader_never_executes_code_from_data_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            v20 = Path(directory) / "v20"; shutil.copytree(ROOT.parent / "v20", v20)
            marker = Path(directory) / "MALICIOUS_CODE_EXECUTED"
            (v20 / "source_data.py").write_text(f"from pathlib import Path\nPath({str(marker)!r}).write_text('executed')\nraise RuntimeError('data-directory code executed')\n")
            profile = source.load_demography_profile_2023(v20, ROOT)
            self.assertEqual(profile.year, 2023)
            self.assertFalse(marker.exists())
            (v20 / "source_data.py").unlink()
            self.assertEqual(source.load_demography_profile_2023(v20, ROOT).year, 2023)

    def test_2023_loader_rejects_original_and_normalized_tamper(self):
        for filename in ("sources/census_v2024_age_sex.csv", "population_age_sex.csv", "mortality_age_sex.csv"):
            with tempfile.TemporaryDirectory() as directory:
                v20 = Path(directory) / "v20"; shutil.copytree(ROOT.parent / "v20", v20)
                with (v20 / filename).open("ab") as stream:
                    stream.write(b"changed")
                with self.assertRaises(ValueError):
                    source.load_demography_profile_2023(v20, ROOT)

    def test_2023_loader_rejects_bad_normalized_schema_and_cells(self):
        mutations = [lambda t: t.replace("2023,male,0,1,False,1866311", "2023,other,0,1,False,1866311", 1),
                     lambda t: t.replace("2023,male,0,1,False,1866311", "2023,male,0,2,False,1866311", 1),
                     lambda t: t.replace("2023,male,0,1,False,1866311", "2023,male,0,1,False,NaN", 1),
                     lambda t: "\n".join(t.splitlines()[0:1] + t.splitlines()[2:]) + "\n",
                     lambda t: t + t.splitlines()[1] + "\n"]
        for mutate in mutations:
            with tempfile.TemporaryDirectory() as directory:
                v20 = Path(directory) / "v20"; shutil.copytree(ROOT.parent / "v20", v20)
                path = v20 / "population_age_sex.csv"; changed = mutate(path.read_text()).encode(); path.write_bytes(changed)
                manifest_path = v20 / "source_manifest.json"; manifest = json.loads(manifest_path.read_text())
                item = next(i for i in manifest["normalized"] if i["filename"] == path.name)
                item.update(bytes=len(changed), sha256=hashlib.sha256(changed).hexdigest())
                manifest_path.write_text(json.dumps(manifest))
                with self.assertRaises(ValueError):
                    source.load_demography_profile_2023(v20, ROOT)

    def test_manifest_schema_and_derivative_references_fail_closed(self):
        mutations = [lambda m: m.update(schema_version=True),
                     lambda m: m.update(derivative_references=[None]),
                     lambda m: m["derivative_references"][0].update(path="../outside"),
                     lambda m: m["derivative_references"][0].update(bytes=True),
                     lambda m: m["derivative_references"][0].update(sha256="0" * 64)]
        for mutate in mutations:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "v21"; shutil.copytree(ROOT, root)
                path = root / "manifest.json"; manifest = json.loads(path.read_text()); mutate(manifest)
                path.write_text(json.dumps(manifest))
                with self.assertRaises(ValueError):
                    source.verify_sources(root)


if __name__ == "__main__":
    unittest.main()
