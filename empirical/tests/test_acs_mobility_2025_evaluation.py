from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.residential_mobility.ingest import ROOT, load_verified
from validation.acs_mobility_2025.evaluate import HERE, OBSERVED, TABLE, evaluate, load_target
from validation.acs_mobility_2025.freeze import encoded
from validation.acs_mobility_2025.independent_score import review


class Mobility2025EvaluationTests(unittest.TestCase):
    def test_replay_and_independent_score(self):
        r = evaluate()
        self.assertEqual(encoded(r), (HERE/"report.json").read_bytes())
        self.assertEqual(review(), 765)
        self.assertEqual(Counter(tuple(v["winners"]) for v in r["by_state"].values()),
                         {("frozen_blend",): 40, ("state_age",): 10, ("national_age",): 1})

    def test_archived_target_does_not_accept_tampered_file(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for p in OBSERVED.iterdir():
                data = p.read_bytes()
                (root/p.name).write_bytes(data + b"\n" if p.name == TABLE else data)
            packet = json.loads((HERE/"packet.json").read_text())
            with self.assertRaisesRegex(ValueError, "integrity"):
                load_target(packet, load_verified(ROOT)["B07001.json"], root)
