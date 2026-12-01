from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.irs_county_mobility import agi_balance as agi


class IrsCountyAgiBalanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(agi.__file__).parent
        cls.report = json.loads((root / "agi_balance.json").read_text())
        cls.waves = cls.report["waves"]
        cls.counts = (json.loads((root / "development.json").read_text())["counties"],
                      json.loads((root / "holdout.json").read_text())["observed"]["counties"])

    def test_count_margins_reconcile_to_prior_endpoint_benchmark(self):
        for wave, counts in zip(agi.WAVES, self.counts):
            for a, count in counts.items():
                with self.subTest(wave=wave, county=a):
                    actual = self.waves[wave]["counties"][a]
                    for k, kind in (("incoming", "in"), ("outgoing", "out")):
                        self.assertEqual(actual["all_domestic_movers"][k]["n1"], count[f"domestic_{kind}"])
                        self.assertEqual(actual["outside_panel_only"][k]["n1"], count[k]["outside"])

    def test_panel_and_multnomah_reversals(self):
        for wave, panel, mn in zip(agi.WAVES, [(-492, -757202), (405, -706915)], [365, 734]):
            outputs = self.waves[wave]
            p = outputs["panel_boundary"]
            self.assertEqual(p["net"], dict(zip(agi.METRICS, panel)))
            self.assertEqual(p["opposite_net_signs"], panel[0] > 0)
            for measure in agi.METRICS:
                self.assertEqual(p["net"][measure], sum(
                    county["all_domestic_movers"]["net"][measure] for county in outputs["counties"].values()))
            portland = outputs["counties"]["41051"]
            self.assertLess(portland["all_domestic_movers"]["net"]["n1"], 0)
            self.assertEqual(portland["outside_panel_only"]["net"]["n1"], mn)
            self.assertTrue(portland["outside_panel_only"]["opposite_net_signs"])

    def test_exact_decomposition_and_signed_agi(self):
        for wave in self.waves.values():
            for r in [wave["panel_boundary"], *(v for c in wave["counties"].values() for v in c.values())]:
                terms = ("volume_kusd_at_midpoint_mean", "composition_kusd_at_midpoint_count")
                self.assertEqual(sum(Fraction(r[k]) for k in terms), r["net"]["agi_kusd"])
        r = agi.balance((4, -5), (3, 9))
        self.assertEqual(r["net"], {"n1": 1, "agi_kusd": -14})
        self.assertTrue(r["opposite_net_signs"])
        self.assertEqual(r["volume_kusd_at_midpoint_mean"], "7/8")
        with self.assertRaisesRegex(ValueError, "positive"):
            agi.balance((0, 3), (3, 9))

    def test_conditional_transfer_and_two_distinct_error_targets(self):
        reference, target = (self.waves[w] for w in agi.WAVES)
        transfer = agi.transfer(reference, target)
        self.assertEqual(transfer, self.report["conditional_transfer"])
        rules = transfer["rules"]
        self.assertGreater(Fraction(rules["pooled"]["panel_net_agi_kusd"]), 0)
        self.assertLess(Fraction(rules["direction_only"]["panel_net_agi_kusd"]), 0)
        self.assertLess(Fraction(rules["county_by_direction"]["panel_net_agi_kusd"]), 0)
        gross, net = ("gross_absolute_error_kusd_per_observed_return", "panel_net_absolute_error_kusd")
        self.assertLess(Fraction(rules["county_by_direction"][gross]), Fraction(rules["direction_only"][gross]))
        self.assertLess(Fraction(rules["direction_only"][net]), Fraction(rules["county_by_direction"][net]))
        mutated = deepcopy(target)
        mutated["counties"]["41051"]["outside_panel_only"]["outgoing"]["agi_kusd"] += 50_000
        changed = agi.transfer(reference, mutated)["rules"]
        for name in rules:
            self.assertEqual(rules[name]["county"], changed[name]["county"])
        self.assertNotEqual(rules["pooled"][gross], changed["pooled"][gross])

    def test_csv_orientation_and_suppression(self):
        header = b"\xef\xbb\xbfy2_statefips,y2_countyfips,y1_statefips,y1_countyfips,n1,agi\n"
        cell = b"53,011,41,051,200,-42\n"
        self.assertEqual(agi.read_rows(header + cell, "inflow", self.report["panel"]),
                         {("41051", "53011"): (200, -42)})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            agi.read_rows(header + cell * 2, "inflow", self.report["panel"])
        for unsafe in (cell.replace(b"200", b"-1"), cell.replace(b"-42", b"-1")):
            with self.assertRaisesRegex(ValueError, "suppressed"):
                agi.read_rows(header + unsafe, "inflow", self.report["panel"])
        with self.assertRaisesRegex(ValueError, "layout"):
            agi.read_rows(header + cell, "outflow", self.report["panel"])

    def test_two_view_mismatch_empty_coverage_and_hash_fail_closed(self):
        c, other = "41051", agi.DOMESTIC_TOTAL
        out, inc = {(c, c): (200, 100), (c, other): (20, -42)}, {
            (c, c): (200, 100), (other, c): (30, 42)}
        self.assertEqual(agi.ledger(out, inc, [c])["panel_boundary"]["net"]["agi_kusd"], 84)
        with self.assertRaisesRegex(ValueError, "duplicates disagree"):
            agi.ledger(out, inc | {(c, c): (200, 101)}, [c])
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            agi.ledger(out, {}, [c])
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "source.csv"
            f.write_bytes(b"not the pinned file")
            with self.assertRaisesRegex(ValueError, "checksum"):
                agi.extract(f, f, [c], self.waves[agi.WAVES[0]]["sources"])
