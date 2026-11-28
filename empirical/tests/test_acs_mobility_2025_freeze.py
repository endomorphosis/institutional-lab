import json
import unittest

from empirical.residential_mobility.geographic import extract_panel
from empirical.residential_mobility.ingest import ROOT, load_verified
from validation.acs_mobility_2025.freeze import (
    HERE, PRIOR_TABLE, digest, encoded, freeze, predictions, score_frozen,
)
from validation.acs_mobility_2025.independent_review import review


class MobilityTransferFreezeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = json.loads((HERE/"packet.json").read_text())
        blobs = load_verified(ROOT)
        cls.prior = extract_panel(blobs[PRIOR_TABLE], blobs["B07001.json"])
        cls.rows = predictions(cls.prior)

    def test_frozen_packet_bytes_and_independent_review(self):
        self.assertEqual(encoded(freeze()), (HERE/"packet.json").read_bytes())
        self.assertEqual(digest(encoded(self.rows)), self.packet["prediction_rows_sha256"])
        self.assertEqual(review(), 11475)

    def test_scorer_on_same_year_identity_fixture(self):
        # 2024 is a synthetic-use target fixture for plumbing only.
        r = score_frozen(self.rows, self.packet, self.prior)
        self.assertEqual(r["metrics"]["state_age"]["population_weighted_within_cell"], 0.0)
        self.assertEqual(r["metrics"]["national_age"]["nationally_pooled"], 0.0)
        self.assertGreater(r["metrics"]["frozen_blend"]["population_weighted_within_cell"], 0)
        self.assertEqual(len(r["by_state"]), 51)

    def test_reject_unmatched_packet_rows_and_incomplete_outcome(self):
        with self.assertRaises(ValueError):
            score_frozen(self.rows[:-1], self.packet, self.prior)
        with self.assertRaises(ValueError):
            score_frozen(self.rows, {**self.packet, "outcome_year": 2026}, self.prior)
        with self.assertRaises(ValueError):
            score_frozen(self.rows, self.packet, {**self.prior, "extra": []})
