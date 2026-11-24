from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.audit_monitoring.sao_paulo_disclosure import (
    Precinct, SOURCE_SHA256, ballot_accounting, checked_source, paired_effects,
)


class SaoPauloDisclosureTests(unittest.TestCase):
    def setUp(self):
        control = Precinct("1", 0, 100, .8, .45, .50, 2, 2, .3)
        self.rows = [
            control,
            replace(control, treated=1, marta_share=.35, kassab_share=.6),
            replace(control, pair="2"),
            replace(control, pair="2", treated=1, marta_share=.43, kassab_share=.52),
        ]

    def test_pair_effect_and_variance(self):
        result = paired_effects(self.rows[::-1], "marta")
        self.assertEqual(result["n_pairs"], 2)
        self.assertEqual(result["outcomes"]["named_share_of_cast_ballots"], {
            "effect_pp": -6.0, "se_pp": 4.0, "normal_95_pp": [-13.84, 1.84],
        })

    def test_ballot_diagnostic_does_not_filter_treatment(self):
        rows = [*self.rows[:1], replace(self.rows[1], marta_share=.25), *self.rows[2:]]
        audit = ballot_accounting(rows)["by_assignment"]
        self.assertEqual(audit["control"]["rows_not_reconciling"], 0)
        self.assertEqual(audit["treated"]["rows_not_reconciling"], 1)
        self.assertEqual(audit["treated"]["rows_with_gap_over_one_pp"], 1)
        self.assertEqual(audit["treated"]["max_absolute_gap_pp"], 8)
        self.assertEqual(paired_effects(rows, "marta")["n_pairs"], 2)

    def test_bad_pairs_and_source_fail(self):
        for bad in (self.rows[:3], self.rows + [self.rows[0]]):
            with self.assertRaises(ValueError):
                paired_effects(bad, "marta")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.rda"
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                checked_source(path)

    def test_checked_in_aggregate_receipt(self):
        path = Path(__file__).resolve().parents[1] / "audit_monitoring/sao_paulo_disclosure_report.json"
        receipt = json.loads(path.read_text())
        self.assertEqual(receipt["source_sha256"], SOURCE_SHA256)
        m, k = (receipt["results_by_named_candidate"][name] for name in ("marta", "kassab"))
        self.assertEqual(m["unadjusted_paired"]["outcomes"]["turnout"]["effect_pp"], -1.78430635)
        self.assertEqual(m["adjusted_hc2"]["named_share_of_cast_ballots"]["se_pp"], .93122273)
        self.assertEqual(k["adjusted_hc2"]["named_share_of_cast_ballots"]["effect_pp"], 1.45251475)
        self.assertEqual(m["ballot_accounting_diagnostic"]["by_assignment"]["treated"][
            "rows_with_gap_over_one_pp"], 68)
