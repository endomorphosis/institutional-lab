"""No-transition runner API checks using fabricated payoff tables only."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from validation.v18_assay import runner as r
from validation.v17_assay.state import digest, canonical_json

class RunnerContract(unittest.TestCase):
    def test_exact_registry_and_distinct_rng_domains(self):
        reg=r.registry()
        self.assertEqual(len(reg),432)
        self.assertEqual(sum(x['ticks'] for x in reg.values()),5184)
        self.assertEqual(len(r.contexts()),12)
        for seed in (17001,17002):
            self.assertEqual(set(r.seeds(seed,'planning')),set(r.RNG_FIELDS))
            self.assertFalse(set(r.seeds(seed,'planning').values()) & set(r.seeds(seed,'heldout').values()))

    def test_rival_actual_schedules_fixed_across_all_focal_actions(self):
        base=[dict(rebate=2,divert=True),dict(rebate=1,divert=False),dict(rebate=0,divert=True)]
        pristine=[dict(x) for x in base]
        for site in range(3):
            for action in r.MENU:
                for tick in (1,2,12):
                    observed=r.actions_at(base,site,123,action,tick)
                    for other in range(3):
                        if other==site:continue
                        self.assertEqual(observed[other],dict(rebate=base[other]['rebate'],divert=base[other]['divert'] and tick==1))
                        self.assertNotIn('divert_actor',observed[other])
                    self.assertEqual(observed[site]['divert_actor'],123)
        self.assertEqual(base,pristine)

    def test_unilateral_selection_not_joint_maximum(self):
        table={r.branch_id(a):dict(owner_net=0,manager_stake=0) for a in r.MENU}
        table[r.branch_id((2,True,'repeated'))]=dict(owner_net=1000,manager_stake=1000)
        table[r.branch_id((1,True,'honest'))]['owner_net']=3
        table[r.branch_id((0,False,'first'))]['manager_stake']=4
        result=r.summarize(table,dict(rebate=0,divert=False))
        self.assertEqual(tuple(result['owner_unilateral']),(1,True,'honest'))
        self.assertEqual(tuple(result['manager_unilateral']),(0,False,'first'))
        self.assertEqual(result['owner_regret'],3)
        self.assertEqual(result['manager_regret'],4)
        self.assertEqual(tuple(result['anticipated']),(2,True,'repeated'))

    def test_unchanged_menu_and_ties_zero_regret(self):
        table={r.branch_id(a):dict(owner_net=7,manager_stake=-3) for a in r.MENU}
        result=r.summarize(table,dict(rebate=2,divert=True))
        self.assertEqual(result['owner_regret'],0)
        self.assertEqual(result['manager_regret'],0)
        self.assertEqual(tuple(result['owner_unilateral']),(0,False,'first'))
        self.assertEqual(tuple(result['manager_unilateral']),(2,False,'honest'))

    def test_exposure_stipend_is_not_diversion_opportunity(self):
        from validation.v18_assay.analysis import exposure
        def row(events):return dict(announced_actions=[dict(divert=True),dict(divert=False),dict(divert=False)],mechanism_events=events)
        stipend=lambda pid:dict(event='executive_stipend',pid=pid,group=0,amount=1)
        settle=lambda n:dict(event='residual_settlement',group=0,available_before=n,stipend=1)
        rows=[row([stipend(7),settle(1)]),row([stipend(8),settle(2)]),row([stipend(7),settle(2)]),
              row([dict(event='executive_transition',old=7,new=8,group=0,reason='vacancy')]),
              row([dict(event='executive_transition',old=7,new=9,group=0,reason='funded_detection_removal')])]
        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            with gzip.open(Path(directory)/'ticks.jsonl.gz','wt') as f:
                for item in rows:f.write(json.dumps(item)+'\n')
            out=exposure(directory,0,7)
        self.assertEqual(out['original_paid_ticks'],2)
        self.assertEqual(out['funded_diversion_opportunity_ticks'],1)
        self.assertEqual(out['all_departures'],2)
        self.assertEqual(out['funded_detection_removals'],1)
        self.assertEqual(out['announced_diversion_ticks'],5)

    def test_missing_or_wrong_go_refuses_before_transitions(self):
        v=dict(sources=r.sources(),registry=canonical_json(r.registry()))
        h=digest(v)
        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            p=Path(directory)/'freeze.json';p.write_text(json.dumps(dict(v,freeze_hash=h)))
            for bad in (None,'',h+'x'):
                with self.assertRaises(RuntimeError):r.read_freeze(p,bad)

if __name__=='__main__':unittest.main()
