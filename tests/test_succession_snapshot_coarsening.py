import itertools
import json
from pathlib import Path
import unittest

from validation.succession_snapshot_coarsening import assay


class SuccessionSnapshotCoarseningTests(unittest.TestCase):
    def test_returning_and_initially_empty_office_hide_ends(self):
        roster = [(1, None, 4), (2, 3, 4), (1, None, 4)]
        result = assay.sparse_counts(roster, [0, 2])
        self.assertEqual(result, dict(truth=3, apparent=0, missed=3,
                                     same_identity_return_intervals=1, empty_left_hidden_end_intervals=1))

    def test_every_two_or_three_step_identity_trace_has_lower_sparse_count(self):
        for change in itertools.product((None, 1, 2), repeat=4):
            rows = [(a, 7, 8) for a in change]
            full = assay.sparse_counts(rows, [0, 1, 2, 3])
            self.assertEqual(full["truth"], full["apparent"])
            for ticks in ([0, 3], [0, 1, 3], [0, 2, 3]):
                sparse = assay.sparse_counts(rows, ticks)
                self.assertEqual(sparse["truth"], full["truth"])
                self.assertLessEqual(sparse["apparent"], full["truth"])

    def test_pairwise_sign_can_reverse_even_when_each_count_falls(self):
        # Rotation has two complete ends and misses both; priority has one visible end.
        a = assay.sparse_counts([(1, 4, 5), (2, 4, 5), (1, 4, 5)], [0, 2])
        b = assay.sparse_counts([(1, 4, 5), (1, 4, 5), (2, 4, 5)], [0, 2])
        self.assertEqual(assay.classify(a["truth"]-b["truth"], a["apparent"]-b["apparent"]),
                         "strict_reversal")
        self.assertEqual(assay.classify(1, 0), "lost_to_tie")
        self.assertEqual(assay.classify(0, 1), "created_from_tie")

    def test_locked_archive_and_cadence_parity(self):
        root = Path(assay.__file__).resolve().parent
        report = json.loads((root/"report.json").read_text())
        self.assertEqual(report["source_sha256"], assay.ARCHIVE_SHA)
        self.assertEqual(report["schedules"], assay.schedules(report["steps"]))
        self.assertEqual(tuple(report["seeds"]), assay.holdout.SEEDS)
        self.assertEqual(len(report["schedules"]), 15)
        prior = json.loads(assay.ARCHIVE.read_text())
        for law, choices in report["totals"].items():
            baseline = prior["totals"][law]["open"]
            for arm in assay.experiment.ARMS:
                exact = baseline[arm]["office_ends"]
                self.assertEqual(choices["1:0"]["arms"][arm]["apparent"], exact)
                for cell in choices.values():
                    r = cell["arms"][arm]
                    self.assertEqual(r["truth"], exact)
                    self.assertEqual(r["truth"], r["apparent"]+r["missed"])
