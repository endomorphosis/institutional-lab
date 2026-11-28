from copy import deepcopy
from itertools import product
import json
import unittest

from empirical.restatement_filing_frame.assay import (
    DAYS, ERROR, INPUT, RECOVERY, analyze, extract_dei, parse_form_paths,
    parse_master, primary_document, reconcile, report,
)


class RestatementFilingFrameTests(unittest.TestCase):
    def test_report_and_fixed_frame(self):
        r = report()
        self.assertEqual(r, json.loads(INPUT.with_name("report.json").read_bytes()))
        self.assertEqual(r["filings_by_date"], dict(zip(DAYS, (2, 0, 2, 0, 1))))
        self.assertEqual(
            {x["accession"] for x in r["filings"]},
            {"0001903596-26-000024", "0001104659-26-008770", "0001562762-26-000013",
             "0000002488-26-000021", "0000092380-26-000006"},
        )
        self.assertIsNone(r["outcome_denominator"])

    def test_tag_only_and_cover_completeness_are_different(self):
        c = report()["counts"]
        self.assertEqual(c[RECOVERY]["tag"], dict(checked=0, unchecked=0, unknown=5))
        self.assertEqual(c[RECOVERY]["screen"], dict(checked=0, unchecked=4, unknown=1))
        self.assertEqual(c[ERROR]["tag"], dict(checked=0, unchecked=5, unknown=0))
        for field in c.values():
            for counts in field.values():
                self.assertEqual(sum(counts.values()), 5)

    def test_form_match_is_exact_and_both_indices_use_filed_date(self):
        path = "edgar/data/12/0000000012-26-000001.txt"
        h = "CIK|Company Name|Form Type|Date Filed|File Name\n---\n"
        raw = (h + f"12|A|B|10-K/A|20260202|{path}\n"
               f"12|A|10-K|20260202|{path}\n"
               f"12|A|10-K/A-Z|20260202|{path}\n").encode()
        self.assertEqual([x["issuer"] for x in parse_master(raw, DAYS[0])], ["A|B"])
        other = (f"10-K/A      A B   12 20260202   {path}\n"
                 f"10-K/A-Z    A B   12 20260202   {path}\n").encode()
        self.assertEqual(parse_form_paths(other, DAYS[0]), [path])
        with self.assertRaises(ValueError):
            parse_master(raw, DAYS[1])
        with self.assertRaises(ValueError):
            parse_form_paths(other, DAYS[1])

    def test_xml_multiline_and_namespace(self):
        raw = f"""<x xmlns:dei="http://xbrl.sec.gov/dei/2025" xmlns:bad="http://example.com">
        <dei:{ERROR}
            contextRef="a">true</dei:{ERROR}>
        <bad:{RECOVERY}>true</bad:{RECOVERY}>
        <dei:{RECOVERY} contextRef="a"> false </dei:{RECOVERY}>
        <dei:{RECOVERY} contextRef="b">0</dei:{RECOVERY}></x>""".encode()
        self.assertEqual(extract_dei(raw), {ERROR: ["true"], RECOVERY: ["false", "0"]})

    def test_screen_truth_table_independent_oracle(self):
        cases = [([], None), (["false", "0"], False), (["true", "1"], True),
                 (["false", "true"], "invalid"), ([""], "invalid"), (["maybe"], "invalid")]
        label = {None: "unknown", False: "unchecked", True: "checked"}
        for (facts, machine), cover in product(cases, (None, True, False)):
            votes = {v for v in (machine, cover) if v is not None}
            oracle = label[next(iter(votes))] if len(votes) == 1 and "invalid" not in votes else "unknown"
            self.assertEqual(reconcile(facts, label[cover]), oracle)

    def test_sgml_selects_primary_form_not_an_exhibit(self):
        primary = b"<DOCUMENT>\n<TYPE>10-K/A\n<FILENAME>filing.htm\n<TEXT>cover</TEXT>\n</DOCUMENT>"
        exhibit = b"<DOCUMENT>\n<TYPE>EX-31\n<FILENAME>filing.htm\n<TEXT>exhibit</TEXT>\n</DOCUMENT>"
        self.assertEqual(primary_document(exhibit + primary, "filing.htm"), b"cover")
        for raw in (exhibit, primary + primary, primary.replace(b"</TEXT>", b"")):
            with self.assertRaises(ValueError):
                primary_document(raw, "filing.htm")

    def test_duplicate_accession_and_missing_index_day_fail_closed(self):
        data = json.loads(INPUT.read_bytes())
        partial = deepcopy(data)
        del partial["indices"][1]
        with self.assertRaises(ValueError):
            analyze(partial)
        data["indices"][0]["filings"].append(data["indices"][0]["filings"][0])
        with self.assertRaises(ValueError):
            analyze(data)
