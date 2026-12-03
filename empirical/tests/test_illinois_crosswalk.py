import csv
from hashlib import sha256
from io import StringIO
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

from empirical.illinois_crosswalk import build_benchmark as assay


PLAN_A = "10000IL0000001"
PLAN_B = "10000IL0000002"
PLAN_C = "20000IL0000003"
COUNTY = "17001"
SAMPLE_ADVISORY = """
Get Covered Illinois Dashboard – Open Enrollment 2026
November 1, 2025 – January 31, 2026
Claimed Accounts (Migrated)      141,796
Qualified Health Plan (QHP)      448,568
QHP New Customers                 74,773
QHP Automatic Re-enrollees       191,628
QHP Active Re-enrollees          182,167
Qualified Dental Plan             95,520**
*Includes both effectuated and non-effectuated plan selections
**Many enrollees in QDPs are also enrolled in QHPs.
"""


def federal(rows):
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=assay.FIELDS)
    writer.writeheader()
    for kwargs in rows:
        row = {"State": "IL", "DentalPlan": "N", "FIPSCode": COUNTY, "PlanID_2025": PLAN_A,
               "IssuerID_2025": "10000", "ZipCode": "00000", "ReasonForCrosswalk": "10",
               "CrosswalkLevel": "2", "PlanID_2026": assay.NO_PLAN, "IssuerID_2026": assay.NO_ISSUER}
        writer.writerow(dict(row, **kwargs))
    return buffer.getvalue().encode()


def state(prior=PLAN_A, dest=PLAN_A, fips=COUNTY, typ="Medical", old="Named", new="Named"):
    return ["County", fips, old, prior, "old plan", typ, new, dest, "new plan"]


def compare(fed_rows, state_rows):
    return assay.compare(federal(fed_rows), json.dumps({"data": state_rows}).encode())


class IllinoisCrosswalkTest(unittest.TestCase):
    def test_pinned_aggregate_bijection_and_dental_separation(self):
        path = Path(assay.__file__).with_name("benchmark.json")
        report = json.loads(path.read_bytes())
        self.assertEqual(report["pinned_sources"]["state_json"], assay.STATE_TABLE)
        med, dental = (report["comparison"][label] for label in assay.TYPES)
        self.assertEqual(med["join"]["matched_county_plan_keys"], 3769)
        self.assertEqual(med["join"]["federal_unmatched_county_plan_keys"], 0)
        self.assertEqual(med["join"]["state_unmatched_county_plan_keys"], 0)
        self.assertEqual(med["federal"]["specific_zip_rows_excluded"], 0)
        self.assertEqual(med["state"]["duplicate_excess_rows"], 0)
        self.assertEqual(med["matched_state_mapping"]["state_rows_by_destination_class"],
                         {"same_plan": 1882, "different_plan_same_issuer": 211,
                          "different_issuer": 1676, "blank_destination_id": 0})
        self.assertEqual(med["matched_state_mapping"]["uniform_prior_plan_sensitivity_different_issuer_share"],
                         ["66/347", "72/347"])
        self.assertEqual(med["matched_state_mapping"]["raw_issuer_label_checks"]
                         ["same_issuer_id_different_label_rows"], 71)
        self.assertEqual(dental["join"]["matched_county_plan_keys"], 0)
        self.assertEqual(dental["join"]["federal_unmatched_county_plan_keys"], 3344)
        self.assertEqual(dental["state"]["rows"], 0)
        self.assertIsNone(dental["join"]["state_match_share"])
        self.assertEqual(report["advisory_context_not_joined"]["counts"], assay.advisory_counts(SAMPLE_ADVISORY))

    def test_blank_keys_zip_rows_and_county_matches_never_fan_out(self):
        med = compare([
            {}, {}, {"ZipCode": "60001"}, {"ZipCode": "60001", "FIPSCode": "17003"},
            {"ZipCode": "", "FIPSCode": "17005"}, {"FIPSCode": ""},
            {"PlanID_2025": "", "IssuerID_2025": ""}, {"FIPSCode": "17007"},
            {"DentalPlan": "Y"}, {"FIPSCode": "17009", "CrosswalkLevel": "1"},
        ], [state(), state(dest=PLAN_C), state(fips="17003"), state(fips="17009"),
            state(fips=""), state(prior="")])["Medical"]
        self.assertEqual(med["federal"]["county_eligible_duplicate_excess_rows"], 1)
        self.assertEqual(med["federal"]["specific_zip_rows_excluded"], 2)
        self.assertEqual(med["federal"]["specific_zip_projected_keys_matching_state"], 2)
        self.assertEqual(med["federal"]["specific_zip_projected_keys_also_county_eligible"], 1)
        self.assertEqual(med["federal"]["blank_zip_rows_excluded"], 1)
        self.assertEqual(med["federal"]["zip_00000_other_level_rows_excluded"], 1)
        self.assertEqual(med["federal"]["blank_key_rows_excluded"], 2)
        self.assertEqual(med["state"]["blank_key_rows_excluded"], 2)
        self.assertEqual(med["state"]["duplicate_excess_rows"], 1)
        self.assertEqual(med["join"]["matched_county_plan_keys"], 1)
        self.assertEqual(med["join"]["state_unmatched_county_plan_keys"], 2)
        self.assertEqual(med["join"]["federal_unmatched_county_plan_keys"], 1)
        self.assertEqual(med["matched_state_mapping"]["distinct_joined_keys_by_support_pattern"],
                         {"same_plan+different_issuer": 1})
        self.assertEqual(med["matched_state_mapping"]["uniform_prior_plan_sensitivity_different_issuer_share"],
                         ["0", "1"])

    def test_different_issuer_id_is_not_label_or_missing_destination(self):
        results = compare([{}, {"FIPSCode": "17003"}, {"FIPSCode": "17005"}, {"DentalPlan": "Y"}],
                          [state(dest=PLAN_B, new="Changed"), state(dest=PLAN_C, fips="17003"),
                           state(dest="", fips="17005")])
        med, dental = (results[label] for label in assay.TYPES)
        mapping = med["matched_state_mapping"]
        self.assertEqual(mapping["state_rows_by_destination_class"],
                         {"same_plan": 0, "different_plan_same_issuer": 1,
                          "different_issuer": 1, "blank_destination_id": 1})
        self.assertEqual(mapping["raw_issuer_label_checks"]["same_issuer_id_different_label_rows"], 1)
        self.assertEqual(mapping["raw_issuer_label_checks"]["different_issuer_id_same_label_rows"], 1)
        self.assertEqual(dental["join"]["federal_county_keys_also_in_other_state_product_type"], 1)
        self.assertEqual(dental["join"]["matched_county_plan_keys"], 0)

    def test_malformed_rows_and_partial_nominal_sentinel_rejected(self):
        for bad in (
            ([{"IssuerID_2026": "10000"}], [state()]),
            ([{"ZipCode": "not a zip"}], [state()]),
            ([{}], [state(fips="1701")]),
            ([{}], [state(dest="nonsense")]),
            ([{}], [state(typ="Vision")]),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                compare(*bad)

    def test_advisory_unique_counts_scope_and_partition(self):
        self.assertEqual(assay.advisory_counts(SAMPLE_ADVISORY)["qhp_selections"], 448568)
        for text in (SAMPLE_ADVISORY.replace("191,628", "191,629"),
                     SAMPLE_ADVISORY.replace("November 1, 2025", "December 1, 2025"),
                     SAMPLE_ADVISORY + "QHP Active Re-enrollees     182,167\n"):
            with self.assertRaises(ValueError):
                assay.advisory_counts(text)

    def test_pins_landing_schema_and_cli_input_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source"
            path.write_bytes(b"original")
            receipt = {"bytes": 8, "sha256": sha256(b"original").hexdigest()}
            self.assertEqual(assay._pin(path, receipt), b"original")
            path.write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "byte pin"):
                assay._pin(path, receipt)
            good_tag = (f'<div data-table-api="{assay.STATE_TABLE["url"]}" '
                        f'data-column-headers="\ufeff{assay.HEADERS}">')
            assay._verify_landing(good_tag.encode())
            with self.assertRaisesRegex(ValueError, "declared table"):
                assay._verify_landing(good_tag.replace("FIPS", "ZIP").encode())
            mod = [sys.executable, "-m", "empirical.illinois_crosswalk.build_benchmark"]
            link = Path(tmp) / "link"
            link.hardlink_to(path)
            result = subprocess.run(mod + [str(path)]*3 + ["--output", str(link)],
                                    capture_output=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"output aliases pinned input", result.stderr)
            self.assertEqual(path.read_bytes(), b"modified")
