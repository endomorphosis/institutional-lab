import io
import json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import unittest

from empirical.htops_joint_hardship.assay import PAIRS, REGIONS, aggregate
from empirical.htops_joint_hardship.region import PAIRED, decompose, summarize


def table(*cells):
    return dict(zip(PAIRED, cells))


class HardshipRegionTests(unittest.TestCase):
    def test_conditional_independence_can_leave_pooled_excess(self):
        effects, groups = decompose({
            "a": table(9, 3, 3, 1), "b": table(1, 3, 3, 9),
        })
        self.assertTrue(all(g["gap"] == 0 for g in groups.values()))
        self.assertEqual(effects, {
            "pooled_gap": F(1, 16), "within_region": 0, "between_region": F(1, 16),
        })

    def test_negative_between_can_hide_positive_within(self):
        effects, _ = decompose({
            "a": table(4, 8, 0, 4), "b": table(4, 0, 8, 4),
        })
        self.assertEqual(effects["within_region"], F(1, 16))
        self.assertEqual(effects["between_region"], -F(1, 16))
        self.assertEqual(effects["pooled_gap"], 0)

    def test_zero_paired_mass_stratum_does_not_enter_denominator(self):
        active = {**table(2, 0, 0, 2), (True, None): 100}
        inactive = {**table(0, 0, 0, 0), (None, None): 500}
        effects, by_region = decompose({"a": active, "b": inactive})
        self.assertEqual(set(by_region), {"a"})
        self.assertEqual(effects["within_region"], F(1, 4))
        self.assertEqual(effects["between_region"], 0)
        with self.assertRaisesRegex(ValueError, "no positively weighted"):
            decompose({"b": inactive})

    def test_aggregation_uses_main_region_on_exact_replicate_join(self):
        header = "SCRAMID,HWEIGHT,FD_SUFF,HSE_TEMP,REGION\n"
        raw = "x,2,1.0,2.0,1.0\ny,1,4.0,1.0,4.0\n"
        rep = "SCRAMID,HWEIGHT0,HWEIGHT1\ny,1,4\nx,2,1\n"
        counts, tables = aggregate(io.StringIO(header + raw), io.StringIO(rep), 1,
                                   stratify_region=True)
        self.assertEqual(counts["West"][True, True], 1)
        effects, _ = decompose({g: t[1] for g, t in tables.items()})
        self.assertEqual(effects["between_region"], F(4, 25))
        with self.assertRaisesRegex(ValueError, "unexpected Census region"):
            aggregate(io.StringIO(header + raw.replace("4.0\n", "-99.0\n")),
                      io.StringIO(rep), 1, stratify_region=True)

    def test_replicates_recompute_paired_shares_and_components(self):
        groups = tuple(REGIONS.values())
        a, b = groups[:2]
        counts = {g: Counter() for g in groups}
        tables = {g: [dict.fromkeys(PAIRS, 0) for _ in range(81)] for g in groups}
        for t in tables[a]:
            t[False, False] = 1
        for t in tables[b]:
            t[True, True] = 1
        tables[b][1][True, True] = 3
        stats = summarize(counts, tables)["national_decomposition"]
        self.assertEqual(stats["within_region"]["replicate_standard_error"], 0)
        self.assertAlmostEqual(stats["between_region"]["replicate_standard_error"],
                               float(F(1, 16)) * (4 / 80)**0.5)
        self.assertEqual(stats["pooled_gap"], stats["between_region"])

    def test_committed_region_receipt_reconciles_to_national(self):
        folder = Path(__file__).resolve().parents[1] / "htops_joint_hardship"
        national = json.loads((folder / "report.json").read_text())
        regional = json.loads((folder / "region_report.json").read_text())
        self.assertEqual(regional["source_zip_sha256"], national["source_zip_sha256"])
        stats = regional["national_decomposition"]
        self.assertEqual(stats["pooled_gap"],
                         national["paired_design_estimates"]["joint_minus_independent"])
        self.assertAlmostEqual(stats["pooled_gap"]["estimate"],
                               stats["within_region"]["estimate"] +
                               stats["between_region"]["estimate"], places=14)
        rows = regional["regions"].values()
        self.assertEqual(sum(r["paired_n"] for r in rows), national["paired_n"])
        self.assertEqual(sum(r["released_n"] for r in rows), national["eligible_n"])
        self.assertAlmostEqual(sum(r["paired_weight_share_of_national"] for r in rows), 1)
