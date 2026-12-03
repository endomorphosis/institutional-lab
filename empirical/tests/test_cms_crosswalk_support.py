import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.cms_crosswalk_support import build_benchmark as b


REPORT = Path(b.__file__).with_name("benchmark.json")


def row(state="OR", dental="N", old="12345OR0000001", dest="12345OR0000001",
        old_issuer="12345", dest_issuer="12345", fips="41001", zipcode="00000", level="0", reason="0"):
    values = dict(State=state, DentalPlan=dental, PlanID_2025=old, IssuerID_2025=old_issuer,
                  PlanID_2026=dest, IssuerID_2026=dest_issuer, FIPSCode=fips, ZipCode=zipcode,
                  CrosswalkLevel=level, ReasonForCrosswalk=reason)
    return [values.get(field, "ignored") for field in b.FIELDS]


DENTAL = row("OR", "Y", "22222OR0000001", "22222OR0000001",
             old_issuer="22222", dest_issuer="22222")


def make(*rows, header=b.FIELDS):
    stream = StringIO(newline="")
    out = csv.writer(stream)
    out.writerow(header)
    out.writerows((*rows, DENTAL))
    return stream.getvalue().encode()


class CMSCrosswalkSupportTest(unittest.TestCase):
    def test_nominal_classes_and_sentinel_pair(self):
        self.assertEqual(b.classify("OR", "12345OR0000001", "12345", "12345OR0000001", "12345"), "same_plan")
        self.assertEqual(b.classify("OR", "12345OR0000001", "12345", "12345OR0000002", "12345"),
                         "different_plan_same_issuer")
        self.assertEqual(b.classify("OR", "12345OR0000001", "12345", "54321OR0000002", "54321"),
                         "different_issuer")
        self.assertEqual(b.classify("OR", "12345OR0000001", "12345", b.NO_PLAN, b.NO_ISSUER),
                         "no_published_destination")
        for dest, issuer in ((b.NO_PLAN, "12345"), ("12345OR0000001", b.NO_ISSUER),
                             ("12345OR0000001", "54321"), ("12345WA0000001", "12345")):
            with self.subTest(dest=dest, issuer=issuer), self.assertRaises(ValueError):
                b.classify("OR", "12345OR0000001", "12345", dest, issuer)

    def test_any_all_support_differs_from_row_share_and_retains_geography(self):
        cross = row(dest="54321OR0000001", dest_issuer="54321", zipcode="97000", level="2", reason="8")
        only = row(old="12345OR0000010", dest="54321OR0000010", dest_issuer="54321", reason="8")
        absent = row("IL", "N", "12345IL0000001", b.NO_PLAN, dest_issuer=b.NO_ISSUER, fips="17001", reason="10")
        receipt = b.analyze(make(row(), cross, only, absent))
        self.assertEqual(receipt["raw_rows_excluding_header"], 5)
        main = receipt["qhp_different_issuer_support"]
        self.assertEqual(main["uniform_published_row_share"]["fraction"], "1/2")
        self.assertEqual(main["sharp_minimum_uniform_old_plan_share"]["fraction"], "1/3")
        self.assertEqual(main["sharp_maximum_uniform_old_plan_share"]["fraction"], "2/3")
        sensitivity = receipt["qhp_excluding_illinois_sensitivity"]
        self.assertEqual(sensitivity["uniform_old_plan_denominator"], 2)
        self.assertEqual(sensitivity["uniform_published_row_denominator"], 3)
        self.assertEqual(receipt["qhp"]["states_with_no_destination_rows"]["IL"]["no_destination_rows"], 1)
        geography = receipt["qhp"]["geography"]
        self.assertEqual(geography["specific_zip_groups_as_published"][0]["crosswalk_level"], "2")
        self.assertEqual(geography["specific_zip_rows_also_having_same_plan_county_00000_row"], 1)

    def test_qhp_reason_codes_and_duplicate_geography_fail_closed(self):
        for bad in (
            make(row(reason="8")),
            make(row(dest="54321OR0000001", dest_issuer="54321", reason="6")),
            make(row(reason="10")),
            make(row(dest=b.NO_PLAN, dest_issuer=b.NO_ISSUER, reason="5")),
            make(row(zipcode="0000")),
            make(row(), row()),
            make(row(), header=b.FIELDS[:-1]),
        ):
            with self.assertRaises(ValueError):
                b.analyze(bad)

    def test_dental_not_subject_to_qhp_reason_10_equivalence(self):
        dental_closed = row("OR", "Y", "22222OR0000002", b.NO_PLAN,
                            old_issuer="22222", dest_issuer=b.NO_ISSUER, reason="5", level="4")
        receipt = b.analyze(make(row(), dental_closed))
        self.assertEqual(receipt["dental"]["rows_by_reason_then_class"]["5"], {"no_published_destination": 1})
        self.assertEqual(receipt["qhp"]["rows_by_class"]["no_published_destination"], 0)

    def test_pin_rejects_wrong_source(self):
        with TemporaryDirectory() as temp:
            fake = Path(temp)/"some.csv"
            fake.write_bytes(make(row()))
            with self.assertRaisesRegex(ValueError, "CSV byte pin mismatch"):
                b.evaluate(fake)

    def test_frozen_counts_and_illinois_sensitivity(self):
        r = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(r["pinned_sources"]["crosswalk_csv"], b.CSV_SOURCE)
        self.assertEqual(r["pinned_sources"]["dictionary_pdf"], b.DICTIONARY)
        self.assertEqual(r["raw_rows_excluding_header"], 158746)
        qhp, dental = r["qhp"], r["dental"]
        self.assertEqual((qhp["rows"], qhp["old_plan_keys"], dental["rows"], dental["old_plan_keys"]),
                         (106427, 4541, 52319, 699))
        self.assertEqual(qhp["rows_by_class"], dict(zip(b.CLASSES, (74266, 15718, 12674, 3769))))
        self.assertEqual(qhp["states_with_no_destination_rows"],
                         {"IL": {"all_rows": 3769, "no_destination_rows": 3769, "old_plan_keys_with_no_destination": 347}})
        self.assertEqual(dental["states_with_no_destination_rows"]["IL"]["no_destination_rows"], 3344)
        self.assertEqual(dental["rows_by_class"]["no_published_destination"], 4863)
        self.assertEqual(qhp["geography"]["specific_zip_groups_as_published"], [{
            "state": "TX", "county_fips": "48209", "zip": "78666", "crosswalk_level": "2",
            "base_mapping_class": "different_plan_same_issuer", "reason_code": "6", "rows": 2,
        }])
        for fields, plan_n, row_n in (("qhp_different_issuer_support", 4541, 106427),
                                      ("qhp_excluding_illinois_sensitivity", 4194, 102658)):
            s = r[fields]
            self.assertEqual((s["uniform_old_plan_denominator"], s["uniform_published_row_denominator"]),
                             (plan_n, row_n))
            self.assertEqual((s["every_published_row_different_issuer"],
                              s["at_least_one_published_row_different_issuer"],
                              s["uniform_published_row_count"]), (298, 534, 12674))
