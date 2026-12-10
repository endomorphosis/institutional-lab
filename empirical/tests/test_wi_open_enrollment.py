from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.wi_open_enrollment.replay import HERE, csv_text, extract, money, pin_bytes, read_projection, render


class WiOpenEnrollmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((HERE / "report.json").read_text())
        cls.manifest = json.loads((HERE / "sources.json").read_text())
        cls.rows = read_projection(HERE / "projection.csv")
        cls.meta = cls.report["annual_report"]

    def test_exact_frozen_replay(self):
        actual = json.dumps(render(self.meta, self.rows), indent=2, sort_keys=True) + "\n"
        self.assertEqual(actual, (HERE / "report.json").read_text())

    def test_statewide_balance_excludes_waivers(self):
        s = self.report["accounting_sums_cents"]
        self.assertEqual((s["f10_revenue"], s["f27_revenue"]), (58466681500, 144469700))
        self.assertEqual(s["f10_revenue"] + s["f27_revenue"], s["projected_out"])
        self.assertEqual(s["waiver_revenue"], 164974500)
        self.assertEqual(self.report["count_times_standard_rate_minus_reported_gross_dollars"], 16543208)
        self.assertEqual(s["applications_in"], 41242)

    def test_signs_both_directions_and_zero(self):
        t = self.report["district_sign_table"]
        self.assertEqual(t["negative"]["positive"], 6)
        self.assertEqual(t["positive"]["negative"], 4)
        self.assertEqual(t["zero"]["negative"], 1)
        self.assertEqual(sum(sum(row.values()) for k, row in t.items() if k != "suppressed"), 397)
        m = {r["district"]: r for r in self.report["known_count_sign_disagreements"]}
        self.assertEqual((m["Mosinee"]["net_count"], m["Mosinee"]["net_oe_cents"]), (-8, 818900))
        self.assertEqual((m["Phillips"]["net_count"], m["Phillips"]["net_oe_cents"]), (1, -4736600))

    def test_suppression_not_removed_or_imputed(self):
        t = self.report["one_sided_suppression_sign_table"]
        self.assertEqual(t["positive"]["negative"], 1)
        self.assertEqual(sum(sum(r.values()) for r in t.values()), 21)
        lac = next(r for r in self.rows if r["appendix_district"] == "Lac du Flambeau #1")
        self.assertIsNone(lac["transfers_in"])
        self.assertIsNone(lac["transfers_net"])

    def test_later_adjustment_is_already_in_expense(self):
        changes = self.report["alt_changes"]
        self.assertEqual((len(changes), sum(r["change_cents"] for r in changes)), (8, 0))
        self.assertEqual(self.report["alt_positive_cents"], 150545)
        s = next(r for r in self.report["known_count_sign_disagreements"] if r["district"] == "South Milwaukee")
        self.assertEqual(s["net_oe_cents"], -6632041)

    def test_bad_rows_are_rejected(self):
        for mutate in (
            lambda v: v.pop(),
            lambda v: v.__setitem__(1, v[0]),
            lambda v: v[0].update(transfers_net=0),
            lambda v: v[0].update(f10_adjusted_expense_cents=0),
            lambda v: v[0].update(projected_in_cents=0),
        ):
            rows = deepcopy(self.rows)
            mutate(rows)
            with self.assertRaises(ValueError):
                render(self.meta, rows)

    def test_exact_cents_and_same_size_corruption(self):
        self.assertEqual(money(66320.41000000015), 6632041)
        with self.assertRaises(ValueError):
            money(1.001)
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            p = self.manifest["files"]["adjustment.xlsx"]
            (base / "adjustment.xlsx").write_bytes(b"X" * p["bytes"])
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                pin_bytes(base, "adjustment.xlsx", p)

    @unittest.skipUnless(os.environ.get("WI_OPEN_ENROLLMENT_SOURCE_DIR"), "optional pinned Wisconsin sources")
    def test_raw_sources_agree_byte_for_byte(self):
        meta, rows = extract(Path(os.environ["WI_OPEN_ENROLLMENT_SOURCE_DIR"]), self.manifest)
        self.assertEqual(meta, self.meta)
        self.assertEqual(csv_text(rows), (HERE / "projection.csv").read_text())
        self.assertEqual(json.dumps(render(meta, rows), indent=2, sort_keys=True) + "\n",
                         (HERE / "report.json").read_text())
