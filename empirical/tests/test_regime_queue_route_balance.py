from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_queue_route_balance import assay

REPORT = Path(assay.__file__).with_name("report.json")


def donor(panel):
    return json.loads((assay.ROOT / "validation" / f"regime_queue_executive_{panel}" / "report.json").read_bytes())


class QueueRouteBalanceTest(unittest.TestCase):
    def test_independent_route_tally_and_all_churn_norms(self):
        for name, panel in json.loads(REPORT.read_bytes())["panels"].items():
            source = donor(name)
            aggregate = {s: Counter() for s in ("live", "opening", "interaction")}
            churn, events, active = Counter(), Counter(), Counter()
            for cell in source["cells"]:
                counts = {s: Counter() for s in aggregate}
                placement = cell["placement"]
                for item in cell["differing_founders"]:
                    origin = placement[item["origin"]]
                    for score in ("live", "opening"):
                        old = item["destinations"][score + "_baseline"]
                        new = item["destinations"][score + "_reverse"]
                        if old == new:
                            continue
                        for direction, target in ((-1, old), (1, new)):
                            if target is not None:
                                counts[score][f"{origin}->{placement[target]}"] += direction
                                events[score] += 1
                for route in counts["live"].keys() | counts["opening"].keys():
                    counts["interaction"][route] = counts["opening"][route] - counts["live"][route]
                for score, tally in counts.items():
                    aggregate[score].update(tally)
                    churn[score] += sum(map(abs, tally.values()))
                    active[score] += bool(any(tally.values()))
            for score, tally in aggregate.items():
                result = (panel["order_by_score_interaction"] if score == "interaction"
                          else panel["order_effects"]["order_" + score])
                matrix = result["signed_route_deltas"]
                self.assertEqual(len(matrix), 6)
                self.assertEqual(matrix, {k: tally[k] for k in matrix})
                self.assertEqual(result["crossing_count_delta"], sum(tally.values()))
                self.assertEqual(result["sum_cell_absolute_signed_route_deltas_before_pooling"], churn[score])
                self.assertEqual(result["cells_with_nonzero_signed_route_vector"], active[score])
                self.assertEqual(result["absolute_signed_route_delta_sum"], sum(map(abs, tally.values())))
                if score != "interaction":
                    self.assertEqual(result["route_event_l1_before_cell_netting"], events[score])
                for r in assay.REGIMES:
                    incoming = sum(v for k, v in tally.items() if k.split("->")[1] == r)
                    outgoing = sum(v for k, v in tally.items() if k.split("->")[0] == r)
                    self.assertEqual(result["queue_attributed_occupancy_delta_by_regime"][r], incoming-outgoing)

    def test_retained_interaction_and_identity_landmarks(self):
        a, b = (json.loads(REPORT.read_bytes())["panels"][name] for name in ("freeze", "replication"))
        interaction = a["order_by_score_interaction"]
        self.assertEqual(interaction["crossing_count_delta"], 0)
        self.assertEqual({k: v for k, v in interaction["signed_route_deltas"].items() if v},
                         {"hereditary->neo_monarchy": -1, "resident_vote->neo_monarchy": 1})
        self.assertEqual(interaction["cells_with_nonzero_signed_route_vector"], 1)
        self.assertEqual(b["order_by_score_interaction"]["cells_with_nonzero_signed_route_vector"], 0)
        for mode in ("order_live", "order_opening"):
            r = b["order_effects"][mode]
            self.assertEqual((r["gains"], r["losses"], r["switches"]), (7, 3, 2))
            self.assertEqual((r["route_event_l1_before_cell_netting"],
                              r["sum_cell_absolute_signed_route_deltas_before_pooling"],
                              r["absolute_signed_route_delta_sum"]), (14, 8, 4))

    def test_origin_or_founder_route_tampering_fails(self):
        case = next(c for c in donor("freeze")["cells"] if c["differing_founders"])
        changed = deepcopy(case)
        changed["differing_founders"].append(deepcopy(changed["differing_founders"][0]))
        with self.assertRaisesRegex(ValueError, "repeated differing"):
            assay._cell(changed, origins_present=True)
        changed = deepcopy(case)
        changed["differing_founders"][0]["destinations"]["live_baseline"] = changed["differing_founders"][0]["origin"]
        with self.assertRaisesRegex(ValueError, "differing founder"):
            assay._cell(changed, origins_present=True)
        changed = deepcopy(case)
        changed["origins"]["neo_monarchy"]["order_live"]["baseline_only"] += 1
        with self.assertRaisesRegex(ValueError, "archived paired counts"):
            assay._cell(changed, origins_present=True)

    def test_panel_support_and_source_drift_fail(self):
        source = donor("replication")
        source["cells"][-1] = source["cells"][0]
        with self.assertRaisesRegex(ValueError, "incomplete or repeated"):
            assay.analyze(source, "replication", 96)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "validation/regime_queue_executive_freeze/report.json"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                assay.replay(root)

    def test_cli_byte_replay_without_engine_no_overwrite(self):
        cmd = [sys.executable, "-m", "validation.regime_queue_route_balance.assay"]
        options = dict(cwd=assay.ROOT, capture_output=True)
        self.assertEqual(subprocess.run(cmd, check=True, **options).stdout, REPORT.read_bytes())
        check = "import sys; from validation.regime_queue_route_balance import assay; assay.replay(); assert not any(n.startswith('institutional_lab') for n in sys.modules)"
        subprocess.run([sys.executable, "-c", check], check=True, **options)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "existing"
            target.write_bytes(b"keep")
            self.assertNotEqual(subprocess.run(cmd + ["--output", str(target)], **options).returncode, 0)
            self.assertEqual(target.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
