import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from validation.succession_incumbent_mobility.assay import OfficeholderFilter, summarize
from validation.succession_incumbent_mobility.independent_review import check


class SuccessionIncumbentMobilityTests(unittest.TestCase):
    def test_filter_does_not_split_households_or_change_other_applications(self):
        class Base:
            executives = [None,5]
            people = {2: SimpleNamespace(group=0)}
            def apply_migration(self, household, destination, require_advantage=True):
                return household,destination,require_advantage
            def _mevent(self,event,**fields):
                self.emitted = (event,fields)

        class Filtered(OfficeholderFilter, Base):
            pass

        w = Filtered()
        rejected = w.apply_migration((2,5), 1)
        self.assertFalse(rejected["accepted"])
        self.assertEqual(rejected["household"], [2,5])
        self.assertEqual(w.emitted[0], "migration_rejected")
        self.assertEqual(w.apply_migration((2,4), 1, False), ((2,4),1,False))

    def test_holdout_receipt_and_controls(self):
        v = Path(__file__).resolve().parents[2] / "validation"
        r, old = [json.loads((v / f / "report.json").read_text()) for f in
                  ("succession_incumbent_mobility", "succession_exit_holdout")]
        check(r, old)
        self.assertEqual(summarize(r["rows"], old), r)
