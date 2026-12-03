from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.cps_fss_adult_roster import assay


REPORT = Path(assay.__file__).with_name("report.json")
MODULE = [sys.executable, "-m", "empirical.cps_fss_adult_roster.assay"]


def person(**changes):
    return assay.Person(basic_interview=1, members=1, household_type=6, relationship=41,
                        age=45, line=1, supplement_interview=1, weight=10, tenure=2,
                        annual=1, month=1, count=2)._replace(**changes)


class CpsFssAdultRosterTest(unittest.TestCase):
    def test_public_bridge_includes_reference_partner_codes_and_children(self):
        people = [
            person(members=3, household_type=3, line=1, relationship=40),
            person(members=3, household_type=3, line=3, relationship=47, age=17),
            person(members=3, household_type=3, line=5, relationship=48, age=5),
        ]
        house = assay.collapse(people)
        self.assertEqual((house.public_adults, house.age_only_adults, house.literal_public_le45_adults), (2, 1, 1))
        self.assertEqual(assay._category(house, house.public_adults), assay.MULTI)
        self.assertEqual(assay._category(house, house.age_only_adults), assay.ONE_WITH_CHILDREN)
        self.assertTrue(house.noncontiguous_lines)
        self.assertEqual(assay._category(assay.collapse([person(household_type=10)]), 1), assay.EXCLUDED)

    def test_invalid_rosters_and_nonresponding_keys(self):
        first = person(members=2, household_type=3, relationship=40)
        other = person(members=2, household_type=3, relationship=48, age=7, line=2)
        for modified, label in (
            (other._replace(members=1), "HRNUMHOU"),
            (other._replace(weight=20), "household supplement weight"),
            (other._replace(line=1), "line number"),
            (other._replace(relationship=41), "exactly one reference"),
            (other._replace(supplement_interview=2), "flags differ"),
            (other._replace(count=-2), "copied household fields"),
        ):
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, label):
                assay.collapse([first, modified])
        self.assertIsNone(assay.collapse([person(basic_interview=2)]))

    def test_missing_affirmative_count_interval_and_per_wave_code_seven(self):
        houses = [assay.collapse([person(weight=w, count=c)]) for w, c in ((10, 1), (30, -9), (20, 30), (40, 7))]
        result = assay.summarize(houses, 2024, calendars=True)
        self.assertEqual(result["affirmative_households"], 4)
        self.assertEqual(result["affirmative_weight_units"], 100)
        self.assertEqual(result["unresolved_count_households"], 1)
        self.assertEqual(result["unresolved_count_weight_units"], 30)
        diag = result["conditional_calendar_diagnostics"]
        self.assertEqual(diag["duration_intervals_by_observed_code"][7], (6, 7))
        self.assertEqual(assay.summarize(houses, 2023, calendars=True)["conditional_calendar_diagnostics"]
                         ["duration_intervals_by_observed_code"][7], (7, 7))
        self.assertEqual(diag["count_only_at_least_two_days"]["weighted_bounds"], ["3/5", "9/10"])
        self.assertEqual(diag["at_least_two_consecutive_days"]["weighted_bounds"], ["1/5", "9/10"])
        with self.assertRaisesRegex(ValueError, "routing"):
            assay.summarize([assay.collapse([person(annual=2)])], 2024, calendars=True)

    def test_pinned_report_singleton_parity_and_one_adult_plus_children(self):
        report = json.loads(REPORT.read_bytes())
        prior, _ = assay._read_prior()
        expected = {
            "2023": (1118, 23, 0, [22, 22], [2, 22], [44413934, 868994421], 892187956),
            "2024": (1235, 42, 1, [32, 33], [3, 33], [202800941, 1891052312], 2249520185),
        }
        for year, release in report["releases"].items():
            single = release["scopes"][assay.SINGLE]
            base = prior[year]["by_tenure"]["all"]
            self.assertEqual(single["affirmative_count_code_households"], base["count_codes"])
            self.assertEqual(single["affirmative_count_code_weight_units"], base["count_code_weight_units"])
            self.assertEqual(single["conditional_calendar_diagnostics"]["at_least_two_consecutive_days"]
                             ["weighted_bounds"], base["adjacent_weighted_share_bounds"])
            group = release["scopes"][assay.ONE_WITH_CHILDREN]
            eligible, affirm, missing, repeat, adj, weighted_adj, total = expected[year]
            self.assertEqual((group["eligible_interviewed_households"], group["affirmative_households"],
                              group["unresolved_count_households"], group["affirmative_weight_units"]),
                             (eligible, affirm, missing, total))
            diag = group["conditional_calendar_diagnostics"]
            self.assertEqual(diag["count_only_at_least_two_days"]["unweighted_numerator_bounds"], repeat)
            self.assertEqual(diag["at_least_two_consecutive_days"]["unweighted_numerator_bounds"], adj)
            self.assertEqual(diag["at_least_two_consecutive_days"]["weighted_bounds"],
                             [str(Fraction(v, total)) for v in weighted_adj])

    def test_multi_adult_scope_never_produces_calendar_metrics(self):
        report = json.loads(REPORT.read_bytes())
        for year, n in (("2023", 143), ("2024", 158)):
            group = report["releases"][year]["scopes"][assay.MULTI]
            self.assertNotIn("conditional_calendar_diagnostics", group)
            self.assertEqual(group["affirmative_households"], n)
        example = assay.union_control()
        self.assertTrue(all(row["number_of_distinct_household_days"] == 2 for row in example))
        self.assertEqual([row["some_adult_repeated"] for row in example], [True, False, True])
        self.assertEqual([row["some_adult_had_consecutive_days"] for row in example], [True, False, False])
        self.assertEqual([row["household_union_had_consecutive_days"] for row in example], [True, True, False])

    def test_input_tamper_and_unsafe_output_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "wrong.zip"
            path.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "pinned bytes"):
                assay.read_households(path, 2023)
            with patch.object(assay, "PRIOR", path), self.assertRaisesRegex(ValueError, "SHA256"):
                assay._read_prior()
            cmd = MODULE + ["--release-2023", str(path), "--release-2024", str(path), "--output", str(path)]
            response = subprocess.run(cmd, capture_output=True, check=False)
            self.assertNotEqual(response.returncode, 0)
            self.assertIn(b"refusing to overwrite", response.stderr)
            self.assertEqual(path.read_bytes(), b"invalid")
