from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import unittest
from institutional_lab.migration_readiness_factorial import fund,effects,ReadinessWorld,evaluate,run
from institutional_lab.integrated_society import IntegratedConfig,IntegratedSocietyWorld
from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.paired_exit_assay import _rng_states
from institutional_lab.multilevel import REGIMES

class ReadinessTests(unittest.TestCase):
    def test_declared_grants_and_no_unrelated_state_change(self):
        base=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(**dict(SETTINGS,horizon=2,exit_enabled=False)),regimes=REGIMES)
        base.step()
        for public,private in product((False,True),repeat=2):
            w=deepcopy(base,{id(base.technology):base.technology});old=w._accounts();rng=_rng_states(w)
            observations=deepcopy(w.observations);funded=[w.governance_funded(i) for i in range(3)]
            out=fund(w,public,private);new=w._accounts()
            delta={g['account']:g['amount'] for g in out['grants']}
            for key in set(old)|set(new):self.assertEqual(new.get(key,0)-old.get(key,0),delta.get(key,0))
            self.assertEqual(sum(delta.values()),out['total'])
            self.assertEqual(w.initial_inventory-base.initial_inventory,out['total'])
            self.assertEqual(w.inventory()-base.inventory(),out['total'])
            self.assertEqual(_rng_states(w),rng);self.assertEqual(w.observations,observations)
            self.assertEqual([w.governance_funded(i) for i in range(3)],funded)
            self.assertEqual(w.resource_states,base.resource_states);w.check()
            if not public:self.assertEqual(out['public'],0)
            if not private:self.assertEqual(out['private'],0)
        with self.assertRaises(ValueError):fund(base,1,False)

    def test_factorial_contrast_arithmetic(self):
        arms=[]
        for c,p,i in product((False,True),repeat=3):
            arms.append(dict(toggles=[c,p,i],outcome={'person_moves':2*c+3*p+5*i+7*c*p*i}))
        out=effects(arms,'person_moves')
        self.assertEqual(out['three_way_interaction'],7)
        self.assertEqual([r['difference'] for r in out['conditional_differences'] if r['factor']=='capacity'],[2,2,2,9])

    def test_baseline_tick_parity(self):
        cfg=IntegratedConfig(**dict(SETTINGS,horizon=2,exit_enabled=True))
        a=ReadinessWorld(seed=0,config=cfg,regimes=REGIMES);b=IntegratedSocietyWorld(seed=0,config=cfg,regimes=REGIMES)
        for _ in range(2):
            a.step();b.step();self.assertEqual(a.report(),b.report());self.assertEqual(a.people,b.people)
            self.assertEqual(_rng_states(a),_rng_states(b))

    def test_report_and_prior_capacity_parity(self):
        root=Path(__file__).resolve().parents[1];result=evaluate()
        self.assertEqual(result,json.loads((root/'validation/migration_readiness_factorial/report.json').read_text()))
        prior=json.loads((root/'validation/migration_capacity_intervention/report.json').read_text())
        for c,old in zip(result['cases'],prior['cases']):
            self.assertEqual(c['baseline_observation_sha256'],old['baseline_observation_sha256'])
            for p,q in zip(c['phases'],old['pairs']):
                for index,key in ((0,'baseline'),(4,'expanded')):
                    arm=p['arms'][index]
                    for field in ('moves','person_moves','household_moves','food_cost','rejection_reasons','closing_rng_sha256'):
                        self.assertEqual(arm['outcome'][field],q[key][field])
                    self.assertEqual(arm['funding']['total'],0)
                for arm in p['arms']:
                    f=arm['funding'];self.assertEqual(f['public']+f['private'],f['total'])
                    self.assertEqual(f['total'],sum(g['amount'] for g in f['grants']))
                    self.assertEqual(arm['outcome']['closing_rng_sha256'],p['opening_rng_sha256'])
                    d=arm['versus_baseline'];self.assertEqual(d['person_move_difference'],len(d['added_movers'])-len(d['lost_movers']))

    def test_invalid(self):
        for args in ((True,'abundant',1),(0,'other',1),(0,'abundant',0)):
            with self.assertRaises(ValueError):run(*args)
