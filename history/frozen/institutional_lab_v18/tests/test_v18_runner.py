import tempfile, unittest
from fractions import Fraction as F
from pathlib import Path
from validation.v18_assay import runner as r

class V18RunnerTests(unittest.TestCase):
    def test_exact_registry(self):
        reg=r.registry();self.assertEqual(len(reg),432);self.assertEqual(sum(v['ticks'] for v in reg.values()),5184)
        self.assertEqual(len(r.contexts()),12);self.assertEqual(len(set(r.MENU)),18)
    def test_rng_domains(self):
        a=r.seeds(0,'planning');b=r.seeds(0,'heldout')
        self.assertEqual(set(a),set(r.RNG_FIELDS));self.assertFalse(set(a.values())&set(b.values()))
        self.assertEqual(a,r.seeds(0,'planning'))
    def test_rivals_legacy_and_focal_person(self):
        base=[dict(rebate=i,divert=True) for i in range(3)]
        a=r.actions_at(base,1,17,(2,True,'repeated'),1)
        self.assertNotIn('divert_actor',a[0]);self.assertNotIn('divert_actor',a[2]);self.assertEqual(a[1]['divert_actor'],17)
        b=r.actions_at(base,1,17,(2,True,'repeated'),2)
        self.assertFalse(b[0]['divert']);self.assertTrue(b[1]['divert']);self.assertEqual(base[1]['rebate'],1)
    def test_componentwise_and_anticipation(self):
        table={r.branch_id(a):dict(owner_net=10*a[0]+int(a[1]),manager_stake=r.SCHEDULES.index(a[2])) for a in r.MENU}
        x=r.summarize(table,dict(rebate=0,divert=False))
        self.assertEqual(x['owner_unilateral'],(2,True,'honest'));self.assertEqual(x['manager_unilateral'],(0,False,'repeated'))
        self.assertEqual(x['anticipated'],(2,True,'repeated'))
    def test_tie_order(self):
        table={r.branch_id(a):dict(owner_net=0,manager_stake=0) for a in r.MENU}
        x=r.summarize(table,dict(rebate=2,divert=True));self.assertEqual(x['anticipated'],r.MENU[0])
        self.assertEqual(x['owner_unilateral'],(0,False,'first'));self.assertEqual(x['manager_unilateral'],(2,False,'honest'))
    def test_exposure_requires_funds_after_stipend(self):
        import gzip,json
        from validation.v18_assay.analysis import exposure
        with tempfile.TemporaryDirectory() as d:
            rows=[]
            for tick,available in ((1,1),(2,2)):
                rows.append(dict(announced_actions=[dict(divert=True)],mechanism_events=[
                    dict(event='executive_stipend',pid=17,group=0,amount=1),
                    dict(event='residual_settlement',group=0,available_before=available,stipend=1)]))
            with gzip.open(Path(d)/'ticks.jsonl.gz','wt') as f:
                for row in rows:f.write(json.dumps(row)+'\n')
            x=exposure(d,0,17)
            self.assertEqual(x['original_paid_ticks'],2)
            self.assertEqual(x['funded_diversion_opportunity_ticks'],1)
            self.assertEqual(x['announced_diversion_ticks'],2)
            self.assertEqual(x['original_diversion_ticks'],0)
    def test_manifest_requires_matching_go(self):
        from validation.v17_assay.state import write_json,digest
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'freeze.json';value={'sources':{}};value['freeze_hash']=digest(value);write_json(p,value)
            with self.assertRaisesRegex(RuntimeError,'GO'):r.read_freeze(p,'wrong')
    def test_invalid_rng_domain(self):
        with self.assertRaises(RuntimeError):r.seeds(0,'extra')
if __name__=='__main__':unittest.main()
