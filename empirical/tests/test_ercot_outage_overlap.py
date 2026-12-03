from fractions import Fraction
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree.ElementTree import Element, SubElement, tostring
from zipfile import ZipFile

from empirical.ercot_outage_overlap import build_benchmark as b


REPORT = Path(b.__file__).with_name("benchmark.json")


def workbook(*, end="44237.125", reduction="2", bad_cell=False):
    """Small OOXML fixture with cached literals, the pinned layout and no real records."""
    strings = Element("sst")
    for value in (*b.HEADER, "A-name", "S-name", "U-name", "F-type", "E-entity", "C-county"):
        SubElement(SubElement(strings, "si"), "t").text = value
    worksheet = Element("worksheet")
    data = SubElement(worksheet, "sheetData")
    layout = [
        [(str(i), "s") for i in range(11)],
        list(zip(["11", "12", "13", "5", "3", reduction, "14", "44237", end, "15", "16"],
                 ["s", "s", "s", "n", "n", "n", "s", "n", "n", "s", "s"])),
    ]
    for row_num, cells in enumerate(layout, 1):
        row = SubElement(data, "row", r=str(row_num))
        for col, (value, kind) in zip("ABCDEFGHIJK", cells):
            cell = SubElement(row, "c", r=f"{col}{row_num}", t=kind)
            if bad_cell and col == "F" and row_num == 2:
                SubElement(cell, "f").text = "2"
            SubElement(cell, "v").text = value
    raw = BytesIO()
    with ZipFile(raw, "w") as z:
        z.writestr("xl/workbook.xml",
                   '<workbook xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                   '<workbookPr/><sheets><sheet name="OutageData" r:id="rId2"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<Relationships><Relationship Id="rId2" Target="worksheets/sheet2.xml"/></Relationships>')
        z.writestr("xl/sharedStrings.xml", tostring(strings))
        z.writestr("xl/worksheets/sheet2.xml", tostring(worksheet))
    return raw.getvalue()


class ERCOTOutageOverlapTest(unittest.TestCase):
    def test_standard_library_workbook_and_minute_guard(self):
        record, = b.parse_workbook(workbook())
        self.assertEqual(record, b.Incident("A-name", "U-name", 0, 180, 2))
        for kwargs in ({"end": "44237.1249"}, {"reduction": "3"}, {"bad_cell": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                b.parse_workbook(workbook(**kwargs))

    def test_half_open_union_clips_respects_station_and_ignores_zero(self):
        i = b.Incident
        rows = [
            i("a", "same", -5, 10, 2), i("a", "same", 8, 12, 2),
            i("a", "same", 12, 15, 1), i("a", "same", 7, 11, 0),
            i("b", "same", 10, 20, 3), i("b", "same", 1430, 1449, 3),
            i("z", "zero", 1, 2, 0), i("z", "zero", 1440, 1500, 3),
        ]
        result = b.analyze(rows, days=1)
        cov = result["coverage"]
        self.assertEqual(cov["listed_reporting_keys"], 3)
        self.assertEqual(cov["keys_with_in_window_positive_reduction"], 2)
        self.assertEqual(cov["zero_reduction_rows_ignored"], 2)
        self.assertEqual(cov["affected_key_minutes_after_union"], 35)
        self.assertEqual(cov["clipped_positive_row_minutes_before_union"], 37)
        self.assertEqual(cov["overlap_key_minutes_removed"], 2)
        self.assertEqual(cov["positive_rows_clipped_at_left"], 1)
        self.assertEqual(cov["positive_rows_clipped_at_right"], 1)
        self.assertEqual(cov["positive_rows_wholly_outside"], 1)
        self.assertEqual(cov["union_segments"], 3)
        self.assertEqual(result["observed_count_squared_minute_sum"], 45)
        self.assertEqual(Fraction(result["whole_window"]["observed"]["expected_affected_unordered_pair_count"]["fraction"]),
                         Fraction(5, 1440))
        self.assertEqual(Fraction(result["whole_window"]["observed"]["both_affected_uniform_distinct_pair"]["fraction"]),
                         Fraction(5, 1440 * 3))

    def test_day_mix_retains_between_day_variation_without_within_day_covariance(self):
        rows = [b.Incident("a", u, 0, 1440, 20) for u in ("1", "2")]
        result = b.analyze(rows, days=2)
        m = result["whole_window"]
        for label in ("observed", "pooled_independence", "civil_day_mixture_independence"):
            self.assertEqual(m[label]["mean"]["fraction"], "1")
        self.assertEqual(m["observed"]["variance"]["fraction"], "1")
        self.assertEqual(m["pooled_independence"]["variance"]["fraction"], "1/2")
        self.assertEqual(m["civil_day_mixture_independence"]["variance"]["fraction"], "1")
        self.assertEqual(m["observed_minus_day_mixture_variance"]["fraction"], "0")
        self.assertEqual(result["variance_decomposition"]["average_observed_within_day_variance"]["fraction"], "0")

    def test_within_day_dependence_at_same_margins(self):
        one = b.Incident("a", "1", 0, 720, 20)
        together = b.analyze([one, b.Incident("a", "2", 0, 720, 20)], days=1)["whole_window"]
        apart = b.analyze([one, b.Incident("a", "2", 720, 1440, 20)], days=1)["whole_window"]
        self.assertEqual(together["pooled_independence"], apart["pooled_independence"])
        self.assertEqual(together["civil_day_mixture_independence"], apart["civil_day_mixture_independence"])
        self.assertEqual(together["observed"]["variance"]["fraction"], "1")
        self.assertEqual(apart["observed"]["variance"]["fraction"], "0")
        self.assertEqual(together["observed_minus_day_mixture_variance"]["fraction"], "1/2")
        self.assertEqual(apart["observed_minus_day_mixture_variance"]["fraction"], "-1/2")

    def test_pin_and_invalid_data_fail_closed(self):
        with TemporaryDirectory() as temp:
            fake = Path(temp) / "fake.xlsx"
            fake.write_bytes(workbook())
            with self.assertRaisesRegex(ValueError, "SHA256"):
                b.evaluate(fake)
        with self.assertRaisesRegex(ValueError, "invalid incident interval"):
            b.Incident("a", "b", 4, 4, 5)
        with self.assertRaisesRegex(ValueError, "invalid MW"):
            b.Incident("a", "b", 1, 2, -1)
        with self.assertRaisesRegex(ValueError, "reporting key"):
            b.Incident("a", " ", 1, 2, 1)
        with self.assertRaisesRegex(ValueError, "empty reporting"):
            b.analyze([], days=1)

    def test_retained_aggregate_exact_identities_and_no_rows(self):
        result = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(result["source"]["sha256"], b.SOURCE_SHA256)
        self.assertEqual(result["minutes_observed"], 14400)
        cov = result["coverage"]
        self.assertEqual((cov["input_rows"], cov["listed_reporting_keys"],
                          cov["keys_with_in_window_positive_reduction"]), (2599, 585, 583))
        self.assertEqual((cov["zero_reduction_rows_ignored"], cov["positive_rows_clipped_at_right"],
                          cov["affected_key_minutes_after_union"]), (74, 254, 3860527))
        self.assertEqual(result["observed_count_squared_minute_sum"], 1179620717)
        self.assertEqual((result["observed_min_count"], result["observed_max_count"]), (1, 403))
        m = result["whole_window"]
        self.assertEqual(m["observed"]["variance"]["fraction"], "2082869607071/207360000")
        self.assertEqual(m["pooled_independence"]["variance"]["fraction"], "5985696511/69120000")
        self.assertEqual(m["civil_day_mixture_independence"]["variance"]["fraction"], "659952954857/69120000")
        self.assertEqual(m["observed_minus_day_mixture_variance"]["fraction"], "41204297/82944")
        self.assertEqual(sum(row["affected_key_minutes"] for row in result["day_rows"]), 3860527)
        self.assertEqual(len(result["day_rows"]), 10)
        self.assertNotIn("incidents", result)
        self.assertNotIn("units", result)
