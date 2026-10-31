import json, random, unittest, tempfile, hashlib
from pathlib import Path
from fractions import Fraction as F
from types import MappingProxyType
from validation.v15_resource_holdout import runner as r

class HoldoutTests(unittest.TestCase):
    def cell(self,variant='core'):return dict(seed=0,probability=1,variant=variant,horizon=480)
    def test_matrix(self):
        cells=r.cells();self.assertEqual(len(cells),160);self.assertEqual(len({c['id'] for c in cells}),160)
        self.assertEqual(sum(c['variant']=='core' for c in cells),64);self.assertTrue(all(c['seed']>0 for c in cells))
    def test_buffer_and_no_free_assets(self):
        a,ia=r.make_world(self.cell());b,ib=r.make_world(self.cell('buffer75'))
        self.assertEqual(a.inventory()-b.inventory(),141)
        self.assertEqual(a.initial_inventory-b.initial_inventory,141)
        self.assertEqual([g['biomass'] for g in b.groups],[400]*3)
        self.assertEqual([sum(x['personal'])+x['bank'] for x in ib['allocation']],[141]*3)
        self.assertEqual(r.typed(a.resource_states),r.typed(b.resource_states))
        self.assertEqual(a.rng.getstate(),b.rng.getstate())
    def test_one_factor_configs(self):
        a,_=r.make_world(self.cell())
        for variant in r.VARIANTS[1:]:
            b,_=r.make_world(self.cell(variant))
            changed={k for k,v in vars(a.config).items() if getattr(b.config,k)!=v}
            self.assertEqual(changed,{'renewable_regrowth_fraction'} if variant.startswith('growth') else set())
    def test_typed_state(self):
        self.assertNotEqual(r.typed(F(1,2)),r.typed('1/2'))
        self.assertNotEqual(r.typed((1,)),r.typed([1]))
        self.assertNotEqual(r.typed(MappingProxyType({'x':1})),r.typed({'x':1}))
        with self.assertRaises(TypeError):r.typed(object())
        with self.assertRaises(RuntimeError):r.typed(lambda:None)
        w,_=r.make_world(self.cell());before=r.state_hash(w);r.checked_report(w);self.assertEqual(before,r.state_hash(w))
        w.rng.random();self.assertNotEqual(before,r.state_hash(w))
    def test_seed0_ticks(self):
        # Development seed only; never examine a held-out transition before freeze.
        for variant in ('core','energy1','buffer75','yield95'):
            w,_=r.make_world(self.cell(variant));t=r.CohortTracker(w)
            for _ in range(24):
                before=r.capture_before(w);t.step(w);w.check();row=r.row(w,before,t)
                self.assertTrue(row['invariants_pass'])
            r.checked_report(w)
    def test_corruption_rejected(self):
        w,_=r.make_world(self.cell());t=r.CohortTracker(w);b=r.capture_before(w);t.step(w)
        w.resource_states[0].refined+=1
        with self.assertRaisesRegex(RuntimeError,'material'):r.row(w,b,t)
    def test_summary_boundaries_and_exact_intervals(self):
        w,_=r.make_world(self.cell());tracker=r.CohortTracker(w);before=r.capture_before(w);tracker.step(w);template=r.row(w,before,tracker)
        rows=[]
        for tick in range(1,481):
            x=r.deepcopy(template);x['tick']=tick;x['food']=[188]*3;x['biomass']=[400]*3;rows.append(x)
        cohorts={'records':[dict(founder=False,pid=72,birth_tick=1,parents=[0,1],first_positive_harvest_tick=5,first_reproduction_tick=9,alive=False)]}
        summary=r.summarize(rows,cohorts)
        self.assertTrue(summary['pass_core_criteria']);self.assertEqual(len(summary['rolling24_final120']),97)
        self.assertEqual(summary['rolling24_final120'][0]['start'],361);self.assertEqual(summary['rolling24_final120'][-1]['end'],480)
        rows[-1]['food']=[187,189,188];self.assertFalse(r.summarize(rows,cohorts)['criteria']['endpoint_edible_funded']);rows[-1]['food']=[188]*3
        rows[360]['biomass'][0]=399;self.assertFalse(r.summarize(rows,cohorts)['criteria']['biomass_reserve'])
        lo,hi=r.exact_binomial_interval(0,32);self.assertEqual(lo,0);self.assertAlmostEqual(hi,1-.025**(1/32))

    def test_owned_escrow_is_physical_not_available(self):
        w,_=r.make_world(self.cell());baseline=r.food_stocks(w)
        w.societies[0]['bank']-=2;w.treaties.append({'escrow':{0:2}})
        after=r.food_stocks(w)
        self.assertEqual(after['physical'],baseline['physical']);self.assertEqual(after['available'][0],baseline['available'][0]-2)
        self.assertEqual(after['escrow'],[2,0,0])

    def test_compact_shard_roundtrip_and_corruption(self):
        cell=self.cell();cell['id']='development_seed0';w,initial=r.make_world(cell);initial=r.exact_json(initial)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'initial_shards/00.json.gz'
            r.write_json(path,{'schema':'resource-initial-shard/v1','entries':[{'cell_id':cell['id'],'initial':initial}]})
            entry=dict(cell=cell,initial_ref=dict(path='initial_shards/00.json.gz',sha256=hashlib.sha256(path.read_bytes()).hexdigest(),index=0,state_hash=initial['state_hash'],globals_hash=r.digest(initial['globals']),initial_hash=r.digest(initial)),**{k:initial[k] for k in ('config','technology','allocation','initial_food')})
            self.assertEqual(r.load_initial(entry,directory),initial)
            path.write_bytes(path.read_bytes()+b'corruption')
            with self.assertRaisesRegex(RuntimeError,'byte hash'):r.load_initial(entry,directory)

    def test_legacy_seed0_trajectory(self):
        w,_=r.make_world(self.cell());old,_=r.development_world(1,2)
        for _ in range(24):
            w.step();old.step()
            self.assertEqual(w.reproductive_events,old.reproductive_events)
            self.assertEqual(w.circular_events,old.circular_events)
            self.assertEqual(r.typed(w.resource_states),r.typed(old.resource_states))
            self.assertEqual(w.rng.getstate(),old.rng.getstate())

if __name__=='__main__':unittest.main()
