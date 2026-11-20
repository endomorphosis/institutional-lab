from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import unittest

from empirical.sipp_mobility.exit_history_witness import (
    CANDIDATE, DESTINATION, EXTRACTION, ORIGIN, RESTRAINT, ROUTINE,
    World, evaluate, history, leaves, observed, payoff,
)


class ExitHistoryWitnessTests(unittest.TestCase):
    def test_every_observed_row_equal_and_nontrivial(self):
        closed, opened = World(False), World(True)
        self.assertEqual(observed(closed), observed(opened))
        o = observed(closed)
        self.assertEqual(o['policy'], RESTRAINT)
        self.assertEqual(len(o['rows']), 24)
        route = [r for r in o['rows'] if r['person'] == ROUTINE]
        self.assertEqual([r['residence'] for r in route],
                         [ORIGIN] + [DESTINATION]*5 + [ORIGIN]*6)
        self.assertEqual([(r['month'],r['mover']) for r in route if r['mover'] == 3],
                         [(2,3),(7,3)])
        self.assertEqual({r['residence'] for r in o['rows'] if r['person'] == CANDIDATE}, {ORIGIN})

    def test_only_counterfactual_december_row_changes(self):
        a,b = (history(World(slot), EXTRACTION) for slot in (False,True))
        self.assertEqual(a[:-1], b[:-1])
        self.assertEqual(a, history(World(False), RESTRAINT))
        self.assertEqual(asdict(b[-1]),dict(sample='synthetic',person=CANDIDATE,month=12,
                                          residence=DESTINATION,mover=3))
        self.assertFalse(leaves(World(True), RESTRAINT))
        self.assertTrue(leaves(World(True), EXTRACTION))
        with self.assertRaises(ValueError):leaves(World(False),'unknown')

    def test_signed_threshold_and_payoff_invariant(self):
        for baseline in (-10,0,10):
            for gain in range(1,9):
                for contribution in range(-7,11):
                    for slot in (False,True):
                        p=payoff(World(slot),baseline=baseline,gain=gain,contribution=contribution)
                        self.assertEqual(p['signed_loss'],contribution if slot else 0)
                        self.assertEqual(p['extraction_return'], baseline+gain-p['signed_loss'])
                        self.assertEqual(p['weak_restraint'],slot and contribution>=gain)
                        self.assertEqual(p['strict_restraint'],slot and contribution>gain)

    def test_synthetic_observer_is_same_on_realized_log(self):
        r=evaluate()
        common=r['common_synthetic_observer']
        t=common['totals']
        self.assertEqual((common['baseline_adults'],t['observed_person_months'],
                          t['residence_changes'],t['flagged_move_months'],
                          t['complete_endpoint_return_people'],t['discordant_transitions']),
                         (2,24,2,2,1,0))
        self.assertFalse(common['institutional_feasible_exit_identified'])
        self.assertEqual(r['worlds']['closed']['counterfactual_synthetic_observer'],common)
        self.assertEqual(r['worlds']['open']['counterfactual_synthetic_observer']['totals']['flagged_move_months'],3)

    def test_retained_report_and_hash(self):
        root=Path(__file__).resolve().parents[2]
        r=evaluate()
        self.assertEqual(r,json.loads((root/'validation/exit_history_witness/report.json').read_text()))
        material=json.dumps(r['common_observation'],sort_keys=True,separators=(',',':')).encode()
        self.assertEqual(r['canonical_observation_sha256'],sha256(material).hexdigest())
        self.assertEqual([r['worlds'][w]['net_extraction_incentive'] for w in ('closed','open')],[3,-2])
