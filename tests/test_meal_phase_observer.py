from copy import deepcopy
import json
from pathlib import Path
import unittest
from institutional_lab.meal_phase_observer import MealAttributionAudit
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.exit_meal_phase_assay import evaluate


def label(regime,alive=True):return dict(site=0,regime=regime,alive=alive)
def row(pid,meal):return dict(tick=1,pid=pid,group=0,consumption=meal,scope='final_after_migration')


class PhaseTests(unittest.TestCase):
    def test_three_labels_and_missing_phase(self):
        a,b,c=REGIMES;audit=MealAttributionAudit()
        opening={0:label(a),1:label(a)};closing={0:label(c,False),1:label(a,False)}
        phase=[dict(tick=1,pid=0,site=0,regime=b,consumption=2,alive_after_meal_mortality=False)]
        audit.advance(1,opening,closing,[row(0,2),row(1,0)],phase,{0,1})
        total=audit.summary()['totals']
        self.assertEqual(total['opening_person_ticks'],2)
        self.assertEqual(total['not_reached_meal_phase_rows'],1)
        self.assertEqual(total['opening_label_differs_from_meal_meals'],2)
        self.assertEqual(total['closing_label_differs_from_meal_meals'],2)

    def test_atomic_failures(self):
        a=REGIMES[0];opening={0:label(a)};closing={0:label(a)}
        valid=dict(tick=1,pid=0,site=0,regime=a,consumption=2,alive_after_meal_mortality=True)
        audit=MealAttributionAudit()
        for phases in ([],[valid,valid],[dict(valid,consumption=1)],[dict(valid,tick=2)],
                       [dict(valid,alive_after_meal_mortality=False)],[dict(valid,pid=1)]):
            before=deepcopy(vars(audit))
            with self.assertRaises(ValueError):audit.advance(1,opening,closing,[row(0,2)],phases,{0})
            self.assertEqual(vars(audit),before)
        with self.assertRaises(ValueError):audit.advance(1,opening,closing,[row(0,0)],[],{0})

    def test_observational_only_both_protocols_and_boundary_option(self):
        for protocol in ('continuous','tick_stream_keyed'):
            a=run_pair(seed=0,ticks=4,randomization=protocol,track_institutional_boundaries=True)
            b=run_pair(seed=0,ticks=4,randomization=protocol,track_institutional_boundaries=True,track_meal_phase=True)
            for arm in b['arms']:
                del arm['meal_phase_audit'];del arm['meal_phase_sha256']
            self.assertEqual(a,b)
        with self.assertRaises(ValueError):run_pair(track_meal_phase=1)

    def test_snapshot(self):
        r=json.loads((Path(__file__).resolve().parents[1]/'validation/exit_meal_phase/report.json').read_text())
        self.assertEqual(evaluate(),r)
        self.assertEqual(len(r['cases']),24)
        for c in r['cases']:
            for arm in c['arms']:
                cells=arm['audit']['cells']
                self.assertEqual(sum(x['meals'] for x in cells),arm['audit']['totals']['realized_meals'])
                self.assertTrue(all(x['meals']==0 for x in cells if x['meal_regime'] is None))
