import gzip,json,random,tempfile,unittest
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
from validation.v17_assay import state,design,branches,execution,ledgers,analysis
from validation.v17_mechanisms.common_fixture import make_world

class AssayRunnerTests(unittest.TestCase):
    def world(self):
        return make_world(seed=0,probability=.65,ceiling=72,exit_enabled=False,horizon=36,movement_fee_per_adult=0)[0]
    def test_exact_matrix(self):
        contexts=design.contexts();self.assertEqual(len(contexts),30)
        self.assertEqual(sum(len(design.branches(c)) for c in contexts),900)
        self.assertEqual(len(design.joint_cells()),60)
        self.assertEqual(sum(sum(b['horizon'] for b in design.branches(c)) for c in contexts)+720,15840)
        self.assertEqual(len(execution.registry()),962)
    def test_artifact_hash_integer_keys_roundtrip(self):
        value={2:{10:F(1,3),2:[F(4),True]},10:{False:2,True:3}}
        retained=json.loads(json.dumps(state.canonical_json(value)))
        self.assertEqual(state.digest(value),state.digest(retained))
        with self.assertRaises(RuntimeError):state.digest({1:'a','1':'b'})
        self.assertNotEqual(state.digest(state.typed({1:'a'})),state.digest(state.typed({'1':'a'})))
    def test_canonical_optimization_equivalence(self):
        from institutional_lab.circular_recruitment import exact_json
        def slow(value):
            value=exact_json(value)
            if isinstance(value,dict):
                result={}
                for k,v in value.items():
                    name=k if type(k) is str else 'true' if k is True else 'false' if k is False else 'null' if k is None else str(k)
                    if name in result:raise RuntimeError('collision')
                    result[name]=slow(v)
                return result
            if isinstance(value,(tuple,list)):return [slow(v) for v in value]
            return value
        w=self.world();fixtures=[state.typed(w.__dict__),{2:[F(5,7),{10:None}],10:{False:True}},state.global_state()]
        for value in fixtures:self.assertEqual(slow(value),state.canonical_json(value))
    def test_initial_contract(self):
        w=self.world();self.assertEqual(w.config.fertility_probability_high,.65);self.assertEqual(w.config.group_capacity,26)
        self.assertEqual(w.mechanism_config.global_birth_ceiling,72);self.assertEqual(ledgers.food_stocks(w)['physical'],[188]*3)
    def test_clone_isolates_nested_mutability(self):
        w=self.world();before=state.state_hash(w);clone=state.clone_world(w)
        clone.people[0].food+=1;clone.claim_escrow[0][0]+=1;clone.pending_removals[0]=dict(pid=4,effective_tick=1);clone.rng.random()
        self.assertEqual(state.state_hash(w),before)
    def test_planning_ignores_evaluation_future(self):
        w=self.world();seeds=state.planning_seeds(0,0);a=state.clone_world(w,seeds)
        for name in state.RNG_FIELDS:getattr(w,name).random()
        b=state.clone_world(w,seeds)
        a.step();b.step();self.assertEqual(state.state_hash(a),state.state_hash(b))
    def test_no_future_getstate_in_planning_clone(self):
        w=self.world()
        # Patch at class level: cloning planning state must not ask any RNG state.
        with patch.object(random.Random,'getstate',side_effect=AssertionError('evaluation future inspected')):
            state.clone_world(w,state.planning_seeds(0,1))
    def test_declared_case_change_only(self):
        w=self.world();h=branches.physical_hash(w)
        for condition in design.CONDITIONS:
            clone=branches.configure(w,condition)
            self.assertEqual(branches.physical_hash(clone),h)
            self.assertEqual(clone.mechanism_config.movement_fee_per_adult,1 if condition=='fee1' else 0)
    def test_seed0_two_tick_retention(self):
        w=self.world();before=state.state_hash(w)
        context=dict(id='unit_seed0',seed=0,condition='blocked_exit',site=0)
        spec=dict(id='unit_neutral_h2',kind='planning',horizon=2,stream=0,rebate=0,divert=False)
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'branch';branches.run_branch(w,context,spec,target,before,'unit_source')
            done=json.loads((target/'completion.json').read_text())
            with gzip.open(target/'payoffs.json.gz','rt') as f:payoff=json.load(f)
            self.assertEqual(done['payoff_hash'],state.digest(payoff));self.assertEqual(done['ticks'],2)
            self.assertEqual(done['report_check']['before'],done['report_check']['after'])
        self.assertEqual(state.state_hash(w),before)
    def test_atomic_first_writer(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.json';self.assertTrue(execution.atomic_publish(p,{'x':1}));self.assertFalse(execution.atomic_publish(p,{'x':2}));self.assertEqual(json.loads(p.read_text()),{'x':1})
    def test_admission_guards_synthetic(self):
        with tempfile.TemporaryDirectory() as d,patch.object(execution,'registry',return_value={'unit':dict(kind='planning',ticks=12)}),patch.object(execution,'MANIFEST',{'sources':{}}),patch.object(execution.runner,'sources',return_value={}),patch.object(execution,'SUPERVISOR_PID',None):
            (Path(d)/'admissions').mkdir();self.assertTrue(execution.admit(d,'unit'))
            with self.assertRaises(RuntimeError):execution.admit(d,'unit')
            with self.assertRaises(RuntimeError):execution.admit(d,'other')
            execution.stop(d,'synthetic correctness fault');self.assertFalse(execution.admit(d,'unit'))

if __name__=='__main__':unittest.main()
