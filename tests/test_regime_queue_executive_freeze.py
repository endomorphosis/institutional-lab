from hashlib import sha256
import json
from pathlib import Path
import unittest

from validation.regime_queue_executive_freeze import assay


class QueueExecutiveFreezeTests(unittest.TestCase):
    def test_only_executive_matching_bit_is_held(self):
        class RoleFixture(assay.ExecutiveWorld):
            def _migration_claimholder(self, pid):
                return pid in self.claims

        w = RoleFixture.__new__(RoleFixture)
        w.societies = [{"controller": 1}, {"controller": 3}]
        w.claims = {3}
        self.assertEqual(w._migration_class(3), (True, True))
        w.opening_executives = frozenset({2, 3})
        w.societies[1]["controller"] = 4
        w.claims = {2}
        self.assertEqual(w.executives, [1, 4])
        self.assertEqual(w._migration_class(3), (False, True))
        self.assertEqual(w._migration_class(2), (True, True))
        self.assertEqual(w._migration_class(4), (False, False))
        w.opening_executives = frozenset()
        self.assertEqual(w._migration_class(1), (False, False))

    def test_interaction_and_order_sensitive_identity_are_distinct(self):
        def arm(*pids):
            return {"movers": {p: (0, 1) for p in pids}}

        arms = dict(zip(assay.ARMS, [arm(1), arm(2), arm(2), arm(3, 4)], strict=True))
        data = assay.summarize([assay.contrasts(dict.fromkeys(range(1, 5), 0), arms)])
        self.assertEqual(data["crossing_count_interaction"], 1)
        self.assertEqual(data["contrasts"]["order_live"]["identity_changed"], 2)
        self.assertEqual(data["contrasts"]["order_opening"]["identity_changed"], 3)

    def test_route_switches_and_no_crossing_are_kept_distinct(self):
        d = lambda *routes: {"destinations": dict(zip(assay.ARMS, routes, strict=True))}
        result = assay.order_sensitivity([{"differing_founders": [
            d(0, 1, 0, 1), d(1, None, 1, 1), d(None, None, 1, 2), d(1, 1, None, None),
        ]}])
        self.assertEqual(result, dict(persists=1, disappears=1, emerges=1))

    def test_report_links_exact_live_panel_and_reconciles_all_arms(self):
        data = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        raw = (assay.reversal.HERE / "report.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), data["reversal_archive_sha256"])
        old = {(c["environment"], c["seed"], tuple(c["placement"])): c
               for c in json.loads(raw)["cells"]}
        self.assertEqual(len(old), data["worlds"])
        for c in data["cells"]:
            p = old.pop((c["environment"], c["seed"], tuple(c["placement"])))
            self.assertEqual(c["outcomes"]["order_live"], p["all_founders"])
            self.assertEqual(c["arms"]["opening_baseline"]["order_sha256"], p["order_sha256"])
            self.assertEqual(c["arms"]["opening_reverse"]["order_sha256"], p["reverse_order_sha256"])
        self.assertFalse(old)
        self.assertEqual(assay.summarize(c["outcomes"] for c in data["cells"]), data["total"])
        self.assertEqual(assay.order_sensitivity(data["cells"]), data["order_sensitive_identities"])
        self.assertEqual({k: sum(c["arms"][k]["households"] for c in data["cells"]) for k in assay.ARMS},
                         data["all_household_commits"])
