import json
from pathlib import Path
import unittest

from institutional_lab.household_migration import MigrationMixin
from validation.regime_queue_reversal import assay


class QueueReversalTests(unittest.TestCase):
    def test_default_rotation_is_unchanged(self):
        class SizedQueue(MigrationMixin):
            tick = 3

        q = SizedQueue()
        order = [(1,), (2,), (3,), (4,), (5,)]
        self.assertEqual(q._order_migration_queue(order), order[3:]+order[:3])
        self.assertEqual(q._order_migration_queue([]), [])
        self.assertEqual(q._order_migration_queue([(9,)]), [(9,)])

    def test_identity_changes_can_cancel_in_total(self):
        origins = {1: 0, 2: 0, 3: 0, 4: 0}
        base = {1: (0, 1), 3: (0, 1)}
        alt = {2: (0, 1), 3: (0, 2)}
        t = assay.summarize([assay.paired_outcomes(origins, base, alt)])
        self.assertEqual(t, dict(both=1, baseline_only=1, reverse_only=1, neither=1,
                                 destination_switched=1, baseline=2, reversed=2, net=0, identity_changed=3))
        with self.assertRaisesRegex(ArithmeticError, "opening origin"):
            assay.paired_outcomes(origins, {1:(1,0)}, alt)

    def test_reverse_one_fresh_case_preserves_archived_baseline(self):
        r = assay.risk
        environment, seed, placement, case, snapshots = next(r.observed_panel(assay.forecast.TARGET_SEEDS, assay.QueueWorld))
        d = snapshots[assay.TICK][2]
        self.assertEqual(d["base"]["movers"], assay.timing.movers(case["trace"][2]))
        self.assertEqual(d["base"]["rng_sha256"], d["alt"]["rng_sha256"])
        self.assertGreater(d["queue_households"], 1)
        self.assertNotEqual(d["order_sha256"], d["reverse_order_sha256"])

    def test_report_has_exact_baseline_and_stratification(self):
        path = Path(assay.__file__).with_name("report.json")
        data = json.loads(path.read_text())
        archive = json.loads((assay.forecast.HERE/"report.json").read_text())
        old = {(r["environment"],r["seed"],tuple(r["placement"])):r for r in archive["cells"]}
        self.assertEqual(len(data["cells"]),48)
        for cell in data["cells"]:
            prior = old.pop((cell["environment"],cell["seed"],tuple(cell["placement"])))
            self.assertEqual(cell["baseline_trace_sha256"],prior["trace_sha256"])
            self.assertEqual(assay.summarize(cell["origins"].values()),assay.summarize([cell["all_founders"]]))
            tally = assay.summarize([cell["all_founders"]])
            self.assertEqual(tally["baseline"],prior["counts"]["3"]["baseline"]["all"][1])
            self.assertEqual(tally["identity_changed"],len(cell["changed"]))
        self.assertFalse(old)
        self.assertEqual(data["total"],assay.summarize([c["all_founders"] for c in data["cells"]]))
