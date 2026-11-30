from hashlib import sha256
import json
from pathlib import Path
import unittest

from validation.regime_founder_deprivation import assay


class FounderDeprivationTests(unittest.TestCase):
    def test_zero_meal_streak_requires_actual_adjacent_phases(self):
        self.assertEqual(assay.outcome([0, None, 0], True), 0)
        self.assertEqual(assay.outcome([0, 0, None], False), 3)
        self.assertEqual(assay.outcome([None, None], False), 2)
        self.assertEqual(assay.outcome([1, 0, 0, 2], True), 1)

    def test_match_founders_not_current_site_and_preserve_opposite_outcomes(self):
        founders = {3: 0, 7: 1, 9: 2}
        placement = ("neo_monarchy", "hereditary", "resident_vote")
        off, on = {3: 2, 7: 0, 9: 1}, {3: 1, 7: 3, 9: 0}
        result = assay.matrices(founders, placement, off, on)
        self.assertEqual(result["neo_monarchy"][2][1], 1)
        pool = assay.summarize(result["all_founders"])
        self.assertEqual(pool["changes"], dict(death=0, streak=1, either=0, both=1))
        self.assertEqual(pool["ordered_pair_counts"],
            dict(same=0, opposite=1, better_on_at_least_one=1, worse_on_at_least_one=1))
        self.assertEqual(pool["both_survive"], dict(n=1, off_with_streak=1, on_with_streak=0))
        self.assertEqual(pool["additive_harm_change_bounds"], [0, 1])
        with self.assertRaisesRegex(ValueError, "same founding"):
            assay.matrices(founders, placement, {3: 2}, on)

    def test_report_reconciles_deaths_to_pinned_native_survivors(self):
        report = json.loads(Path(assay.__file__).with_name("report.json").read_bytes())
        phase_source = assay.SOURCE.parent.parent/"regime_meal_exposure"/"report.json"
        self.assertEqual(report["exposure_sha256"], sha256(phase_source.read_bytes()).hexdigest())
        native = assay.SOURCE.read_bytes()
        self.assertEqual(report["source_sha256"], sha256(native).hexdigest())
        c = {(b["environment"], b["seed"], tuple(x["placement"]), x["exit_enabled"]): x
             for b in json.loads(native)["blocks"] for x in b["cells"]}
        self.assertEqual(len(report["pairs"])*2, len(c))
        seen = set()
        for pair in report["pairs"]:
            key = (pair["environment"], pair["seed"], tuple(pair["placement"]))
            self.assertNotIn(key, seen)
            seen.add(key)
            m = pair["matrix_by_origin"]
            for role in assay.SCOPES:
                value = assay.summarize(m[role])
                for gate, arm in ((False, "off"), (True, "on")):
                    sites = [s for s in c[key + (gate,)]["sites"]
                             if role == "all_founders" or role == s["initial_regime"]]
                    self.assertEqual(value["n"], sum(s["founders"] for s in sites))
                    self.assertEqual(sum(value[arm+"_counts"][:2]),
                                     sum(s["founder_survivors"] for s in sites))
        summaries = report["summary"]
        neo = summaries["pooled"]["neo_monarchy"]
        self.assertEqual(neo["changes"], dict(death=-4, streak=22, either=13, both=5))
        self.assertEqual(neo["additive_harm_change_bounds"], [-4, 22])
        self.assertEqual(summaries["constrained"]["all_founders"]["additive_harm_change_bounds"], [48, 88])
