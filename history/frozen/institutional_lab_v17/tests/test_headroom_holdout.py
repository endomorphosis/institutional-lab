import copy, json, os, tempfile, unittest, multiprocessing, fcntl
from pathlib import Path
from unittest.mock import patch
from fractions import Fraction as F
from validation.v16_headroom import runner as r
from validation.v16_headroom import execution as x

def die_with_lock(root):
    with (Path(root)/'admission.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        os._exit(17)

class HeadroomHoldoutTests(unittest.TestCase):
    def cell(self,v='core'):
        return dict(id='development_seed0',variant=v,probability=1,seed=0,horizon=480)
    def tick(self,v='core'):
        w,initial=r.make_world(self.cell(v));t=r.CohortTracker(w);b=r.capture_before(w);t.step(w)
        return w,initial,t,b,r.row(w,b,t)
    def test_compact_initial_shard_roundtrip(self):
        with tempfile.TemporaryDirectory() as d,patch.object(r,'cells',return_value=[self.cell()]):
            path=Path(d)/'freeze.json';digest=r.freeze(path)
            manifest=r.read_manifest(path,digest)
            initial=r.load_initial(manifest['cells'][0],path.parent)
            self.assertEqual(initial['initial_food']['physical'],[188]*3)
            self.assertEqual(initial['state_hash'],r.digest([initial['state'],initial['globals']]))
            self.assertLess(path.stat().st_size,200000)
    def test_matrix(self):
        cells=r.cells();self.assertEqual(len(cells),36);self.assertEqual(len({c['id'] for c in cells}),36)
        self.assertEqual({c['seed'] for c in cells},set(range(16001,16009)))
        self.assertEqual(sum(c['variant']=='core' for c in cells),16)
    def test_one_factor_inputs(self):
        base,_=r.make_world(self.cell())
        for v in r.VARIANTS:
            w,_=r.make_world(self.cell(v))
            self.assertEqual(w.config,base.config);self.assertEqual(r.food_stocks(w)['physical'],[188]*3)
            self.assertEqual(w.technology.delivered_energy,3 if v=='energy3' else 4)
            self.assertEqual(w.technology.service_per_equipment,3 if v=='service3' else 5)
    def test_exact_reference(self):
        w,i,t,b,row=self.tick();m=row['headroom'][0]
        self.assertEqual([m[k] for k in ('gross_harvest','net_harvest','realized_net_food','governance_food','service_paid')],[72,59,3,2,20])
        self.assertEqual(m['food_outflows'],dict(maintenance=48,effort=13,reproduction=4,governance_activity=2,circular_process=2))
        roles=[set(m[k]) for k in ('care_workers','governance_workers','industry_workers','harvest_workers')]
        self.assertEqual(sum(map(len,roles)),len(set.union(*roles)))
    def test_seed0_twentyfour_ticks_every_variant(self):
        for v in r.VARIANTS:
            w,_=r.make_world(self.cell(v));t=r.CohortTracker(w)
            for _ in range(24):
                b=r.capture_before(w);t.step(w);r.row(w,b,t)
            r.checked_report(w)
    def test_coherent_energy_counter_corruption_rejected(self):
        w,i,t,b,row=self.tick();w.resource_states[0].cumulative_used+=1;w.resource_states[0].cumulative_spill-=1
        with self.assertRaisesRegex(RuntimeError,'process energy'):r.row(w,b,t)
    def test_governance_receipt_corruption_rejected(self):
        w,i,t,b,row=self.tick()
        next(e for e in w.circular_events if e['event']=='governance_committed')['food']+=1
        with self.assertRaises(RuntimeError):r.row(w,b,t)
    def test_report_and_global_hash(self):
        w,_=r.make_world(self.cell());before=r.state_hash(w);r.checked_report(w);self.assertEqual(before,r.state_hash(w))
        from validation.v16_headroom import common_fixture as f
        with patch.object(f,'CONTROLLER_NAME','changed'):self.assertNotEqual(before,r.state_hash(w))
    def test_typed_failclosed(self):
        self.assertNotEqual(r.typed([1]),r.typed((1,)))
        w,_=r.make_world(self.cell());object.__setattr__(w.config,'extra',1)
        with self.assertRaises(RuntimeError):r.typed(w.config)
    def test_summary_site_gates_and_exact_window(self):
        w,i,t,b,row=self.tick();rows=[copy.deepcopy(row) for _ in range(480)]
        for j,entry in enumerate(rows):entry['tick']=j+1
        cohorts=t.report()
        # Synthetic records only test extractor logic, never experimental observations.
        cohorts['records'] += [dict(founder=False,pid=100+i,birth_tick=1,parents=[0,1],birth_group=i,first_positive_harvest_tick=5,first_reproduction_tick=6,alive=True) for i in range(3)]
        s=r.summarize(rows,cohorts)
        self.assertEqual(len(s['rolling24_final120']),97);self.assertTrue(s['criteria']['actual_productive_and_reproductive'])
        rows[-1]['population_by_site'][0]=21
        self.assertFalse(r.summarize(rows,cohorts)['criteria']['population_90pct'])
        rows[-1]['food'][1]-=1
        self.assertFalse(r.summarize(rows,cohorts)['criteria']['final_window_edible_nondepletion'])
    def test_atomic_publish_first_writer(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'STOP.json';self.assertTrue(x.atomic_publish(p,{'first':1}));self.assertFalse(x.atomic_publish(p,{'second':2}));self.assertEqual(json.loads(p.read_text()),{'first':1});self.assertEqual(list(Path(d).glob('*.tmp.*')),[])
    def test_partitions(self):
        a=x.assignments(36,4);self.assertEqual(sorted(sum(a,[])),list(range(36)));self.assertEqual(len(sum(a,[])),len(set(sum(a,[]))))
    def test_process_death_releases_admission_lock(self):
        with tempfile.TemporaryDirectory() as d:
            process=multiprocessing.get_context('spawn').Process(target=die_with_lock,args=(d,))
            process.start();process.join(10);self.assertEqual(process.exitcode,17)
            with (Path(d)/'admission.lock').open('a') as f:
                fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.assertTrue(x.stop(d,'synthetic dead worker'))
            self.assertEqual(json.loads((Path(d)/'STOP.json').read_text())['status'],'correctness_quarantine')
    def test_failure_stops_new_admissions(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'admissions').mkdir()
            manifest=dict(sources={},cells=[dict(cell=dict(id='stub0')),dict(cell=dict(id='stub1'))])
            with patch.object(r,'read_manifest',return_value=manifest),patch.object(r,'sources',return_value={}),patch.object(r,'load_initial',return_value={}),patch.object(r,'run_cell',side_effect=RuntimeError('synthetic correctness failure')) as run:
                with self.assertRaises(RuntimeError):x.child('unused',d,0,[0,1],'unused')
                self.assertEqual(run.call_count,1)
                x.child('unused',d,1,[1],'unused')
            self.assertEqual(len(list((Path(d)/'admissions').glob('*.json'))),1)
            self.assertEqual(json.loads((Path(d)/'worker1.json').read_text())['status'],'halted')
    def test_zero_overhead_coverage_na(self):
        *_,row=self.tick('no_overhead')
        self.assertTrue(all(m['governance_coverage'] is None and m['governance_funded'] for m in row['headroom']))

if __name__=='__main__':unittest.main()
