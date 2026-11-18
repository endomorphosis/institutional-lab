from copy import deepcopy
import json
from pathlib import Path
import unittest
from institutional_lab.institutional_boundaries import BoundaryAudit
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.exit_boundary_assay import evaluate


def label(site,regime,alive=True):return dict(site=site,regime=regime,alive=alive)
def row(pid,group,meal=2):return dict(pid=pid,group=group,tick=1,consumption=meal,scope='final_after_migration')


class BoundaryTests(unittest.TestCase):
    def test_movement_rule_change_death_and_newborn(self):
        a,b=REGIMES[:2];audit=BoundaryAudit()
        opening={0:label(0,a),1:label(1,b),2:label(0,a)}
        closing={0:label(1,b),1:label(1,a),2:label(0,a,False),3:label(2,b)}
        audit.advance(1,opening,closing,[row(0,0),row(1,1),row(2,0,1)],{0,2})
        totals=audit.summary()['totals']
        self.assertEqual(totals['all']['person_ticks'],3);self.assertEqual(totals['all']['meals'],5)
        self.assertEqual(totals['all']['different_site_rows'],1)
        self.assertEqual(totals['all']['different_regime_rows'],2)
        self.assertEqual(totals['all']['same_site_changed_regime_rows'],1)
        self.assertEqual(totals['founders']['death_tick_rows'],1)
        self.assertEqual(totals['entrants']['person_ticks'],1)

    def test_invalid_atomic_and_opening_group_contract(self):
        a=REGIMES[0];opening={0:label(0,a)};closing={0:label(1,a)}
        audit=BoundaryAudit()
        bad=[[],[row(0,1)],[row(0,False)],[row(0,0,3)],[row(0,0),row(0,0)],
             [dict(row(0,0),scope='decision_before_migration')]]
        for rows in bad:
            before=deepcopy(vars(audit))
            with self.assertRaises(ValueError):audit.advance(1,opening,closing,rows,{0})
            self.assertEqual(vars(audit),before)
        with self.assertRaises(ValueError):audit.advance(2,opening,closing,[row(0,0)],{0})
        with self.assertRaises(ValueError):audit.advance(1,opening,{},[row(0,0)],{0})

    def test_opt_in_does_not_change_dynamics(self):
        for protocol in ('continuous','tick_stream_keyed'):
            a=run_pair(seed=0,ticks=3,randomization=protocol)
            b=run_pair(seed=0,ticks=3,randomization=protocol,track_institutional_boundaries=True)
            for arm in b['arms']:del arm['institutional_boundaries']
            self.assertEqual(a,b)
        with self.assertRaises(ValueError):run_pair(track_institutional_boundaries=1)

    def test_report(self):
        retained=json.loads((Path(__file__).resolve().parents[1]/'validation/exit_boundaries/report.json').read_text())
        self.assertEqual(evaluate(),retained)
        self.assertEqual(len(retained['cases']),24)
        for c in retained['cases']:
            for arm in c['arms']:
                t=arm['audit']['totals']
                for key in t['all']:self.assertEqual(t['all'][key],t['founders'][key]+t['entrants'][key])
                if not arm['exit_enabled']:self.assertEqual(t['all']['different_site_rows'],0)
