from copy import deepcopy
import json
from pathlib import Path
import unittest
from institutional_lab.migration_capacity_intervention import CapacityInterventionWorld,run,evaluate,controls,contrast
from institutional_lab.integrated_society import IntegratedConfig,IntegratedSocietyWorld
from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _rng_states

class CapacityTests(unittest.TestCase):
    def test_positive_and_nonbinding_controls(self):
        result=controls();a,b,c=result['arms']
        self.assertEqual(result['governance_funded'],[True,True])
        self.assertEqual(a['result']['reason'],'admission:capacity')
        self.assertTrue(b['result']['accepted']);self.assertTrue(c['result']['accepted'])
        self.assertEqual(b['result'],c['result'])
        self.assertEqual([x['inventory_loss'] for x in result['arms']],[0,1,1])
        self.assertEqual([x['closing_location'] for x in result['arms']],[0,1,1])
        self.assertEqual(a['result']['scores'],b['result']['scores'])

    def test_unchanged_baseline_and_zero_intervention(self):
        cfg=IntegratedConfig(**dict(SETTINGS,horizon=3,exit_enabled=True))
        audited=CapacityInterventionWorld(seed=0,config=cfg,regimes=REGIMES,extra_seats=0)
        ordinary=IntegratedSocietyWorld(seed=0,config=cfg,regimes=REGIMES)
        for _ in range(3):
            audited.step();ordinary.step()
            self.assertEqual(audited.report(),ordinary.report())
            self.assertEqual(_rng_states(audited),_rng_states(ordinary))
            self.assertEqual(audited.people,ordinary.people)
            pair=audited.capacity_pairs[-1]
            self.assertEqual(pair['baseline'],pair['expanded'])

    def test_substitution_accounting(self):
        def arm(moves):
            return dict(moves=[dict(household=ids,destination=d) for ids,d in moves],
                person_moves=sum(len(ids) for ids,d in moves),household_moves=len(moves),food_cost=len(moves))
        out=contrast(arm([([1,2],0),([3],1)]),arm([([2],1),([4,5],2)]))
        self.assertEqual(out['added_movers'],[4,5]);self.assertEqual(out['lost_movers'],[1,3])
        self.assertEqual(out['switched_destinations'],[dict(pid=2,baseline=0,expanded=1)])
        self.assertEqual(out['person_move_difference'],0)

    def test_retained_and_baseline_prior_parity(self):
        result=evaluate()
        root=Path(__file__).resolve().parents[1]
        self.assertEqual(result,json.loads((root/'validation/migration_capacity_intervention/report.json').read_text()))
        prior=json.loads((root/'validation/migration_admission_audit/report.json').read_text())
        for case,old in zip(result['cases'],prior['cases']):
            self.assertEqual(case['baseline_observation_sha256'],old['observation_sha256'])
            self.assertEqual(sum(p['baseline']['person_moves'] for p in case['pairs']),old['summary']['committed_person_moves'])
            for p in case['pairs']:
                self.assertEqual(p['baseline']['closing_rng_sha256'],p['opening_rng_sha256'])
                self.assertEqual(p['expanded']['closing_rng_sha256'],p['opening_rng_sha256'])
                d=p['difference'];self.assertEqual(d['person_move_difference'],len(d['added_movers'])-len(d['lost_movers']))

    def test_invalid(self):
        for args in ({'ticks':0},{'seed':True},{'environment':'other'},{'extra_seats':True},{'extra_seats':-1}):
            with self.assertRaises(ValueError):run(**args)
