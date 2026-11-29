from copy import deepcopy
import json
import unittest

from validation.regime_crossing_timing import assay


class QueueTimingTests(unittest.TestCase):
    def test_link_current_cross_death_and_second_queue(self):
        case = {"founders": [[1, 0], [2, 0], [3, 0], [4, 0]],
                "trace": [{},
                    {"tick": 2, "living": [[1, 1], [2, 0], [3, 0], [4, 0]],
                     "moves": [{"people": [1], "origin": 0, "destination": 1}]},
                    {"tick": 3, "living": [[3, 2], [4, 0]],
                     "moves": [{"people": [3], "origin": 0, "destination": 2}]}]}
        snapshots = {2: ({1: 0, 2: 0, 3: 0, 4: 0}, {1: (None, 1), 4: (None, 2)}),
                     3: ({3: 0, 4: 0}, {3: (None, 2)})}
        row = assay.one_timing(case, snapshots, 2)
        self.assertEqual(row["on"]["current_cross"], 1)
        self.assertEqual(row["on"]["next"]["off"]["alive_noncross"], 1)
        self.assertEqual(row["off"]["death_before_next_queue"], 1)
        self.assertEqual(row["off"]["next"]["on"]["next_cross"], 1)
        self.assertEqual(assay.summarize([row])["off"]["rates"],
                         {"current": "0", "two_queue": "1/2", "next_given_still_at_risk": "1"})
        snapshots[3][0][1] = 1
        with self.assertRaisesRegex(ArithmeticError, "subset"):
            assay.one_timing(case, snapshots, 2)

    def test_death_before_next_queue_must_not_be_live_at_close(self):
        case = {"founders": [[1, 0]], "trace": [{},
                {"tick": 2, "living": [[1, 0]], "moves": []},
                {"tick": 3, "living": [[1, 0]], "moves": []}]}
        snapshots = {2: ({1: 0}, {}), 3: ({}, {})}
        with self.assertRaisesRegex(ArithmeticError, "not a death"):
            assay.one_timing(case, snapshots, 2)

    def test_flow_guards_and_undefined_empty_rates(self):
        env = assay.empty_bins()
        self.assertIsNone(assay.summarize([env])["on"]["rates"]["next_given_still_at_risk"])
        corrupt = deepcopy(env)
        corrupt["on"]["exposures"] = 1
        with self.assertRaisesRegex(ArithmeticError, "risk flow"):
            assay.check_flow(corrupt)
        with self.assertRaisesRegex(ArithmeticError, "adjacent"):
            assay.check_landmark_bridge(env, corrupt)

    def test_fresh_engine_replay_collapse_and_adjacent_clocks(self):
        raw = (assay.HERE / "report.json").read_bytes()
        self.assertEqual(assay.risk.base.encode(assay.report()), raw)
        d = json.loads(raw)
        self.assertEqual((d["seeds"], d["worlds"]), ([904, 905, 906, 907], 48))
        self.assertEqual(d["prior_forecast_sha256"],
                         "72bbcbf23f9b5ea3be70a153b3bb2653ce6d4ee588e7ee146e137cb5d2fe78a7")
        for c in d["cells"]:
            assay.check_landmark_bridge(c["timing"]["2"], c["timing"]["3"])
            for t, bins in c["timing"].items():
                assay.reconcile(bins, c["rows"][t])
