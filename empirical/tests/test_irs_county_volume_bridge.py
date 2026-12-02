from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from empirical.irs_county_mobility import county_volume_bridge as assay


class CountyVolumeBridgeTests(unittest.TestCase):
    def test_scaling_preserves_direction_totals_in_a_reallocation_fixture(self):
        keys = list(product(("a", "b"), assay.DIRECTIONS))
        old = dict(zip(keys, ({"n1": n, "agi_kusd": a} for n, a in
                             [(1, 10), (3, 24), (3, 60), (1, 12)]), strict=True))
        new = {**old, ("a", "incoming"): {"n1": 3, "agi_kusd": 31}}
        policies = assay.count_policies(old, new, keys)
        rates = {k: assay.rate(old, (k,)) for k in keys}
        incoming = [k for k in keys if k[1] == "incoming"]
        self.assertEqual([policies["observed_direction_totals"][k] for k in incoming],
                         [F(3, 2), F(9, 2)])
        self.assertEqual(sum(policies["observed_direction_totals"][k] * rates[k] for k in incoming),
                         6 * assay.rate(old, incoming))
        self.assertNotEqual(
            sum(policies["observed_county_direction_counts"][k] * rates[k] for k in incoming),
            6 * assay.rate(old, incoming),
        )

    def test_prior_conditional_forecasts_reconcile(self):
        raw = assay.SOURCE.read_bytes()
        s = json.loads(raw)
        report = assay.build(raw)
        all_policies = report["count_policies"]
        for name, methods in all_policies.items():
            self.assertEqual(methods["forecast"], name == "frozen")
            if name != "observed_county_direction_counts":
                rules = methods["rules"]
                self.assertEqual(rules["direction_only"]["predicted_panel_direction_agi_kusd"],
                                 rules["county_by_direction"]["predicted_panel_direction_agi_kusd"])
        for rule, metrics in all_policies["observed_county_direction_counts"]["rules"].items():
            for k in metrics.keys() & s["conditional_transfer"]["rules"][rule].keys():
                self.assertEqual(metrics[k], F(s["conditional_transfer"]["rules"][rule][k]))

    def test_exact_receipt_and_source_pin(self):
        raw = assay.SOURCE.read_bytes()
        claimed = Path(assay.__file__).with_name("volume_bridge.json").read_text()
        self.assertEqual(json.dumps(assay.build(raw), default=str, sort_keys=True, indent=2) + "\n",
                         claimed)
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(raw + b"\n")
