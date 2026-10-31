"""Independent audit-only preflight; no held-out tick is executed."""
import unittest
from fractions import Fraction
from types import MappingProxyType
from dataclasses import dataclass
from validation.v15_resource_holdout import runner as r
from institutional_lab import multilevel

class IndependentPreflight(unittest.TestCase):
    def fixture(self,variant='core',probability=1):
        return r.make_world(dict(id='audit_development',seed=0,variant=variant,probability=probability,horizon=480))
    def test_matrix(self):
        cells=r.cells()
        self.assertEqual(len(cells),160)
        self.assertEqual(len({c['id'] for c in cells}),160)
        self.assertEqual(sum(c['variant']=='core' for c in cells),64)
        self.assertNotIn(0,{c['seed'] for c in cells})
        for variant in r.VARIANTS:
            selected=[c for c in cells if c['variant']==variant]
            self.assertEqual({c['probability'] for c in selected},{1,.65})
            self.assertEqual({c['seed'] for c in selected},set(range(1,33 if variant=='core' else 9)))
    def test_exact_initial_funding_and_lowbuffer(self):
        core,_=self.fixture();low,data=self.fixture('buffer75')
        self.assertEqual(core.initial_inventory,1764)
        self.assertEqual(low.initial_inventory,1623)
        for gi in range(3):
            self.assertEqual(core.groups[gi]['biomass'],400)
            self.assertEqual(low.groups[gi]['biomass'],400)
            c=sorted(core.living(group=gi),key=lambda p:p.pid)
            l=sorted(low.living(group=gi),key=lambda p:p.pid)
            original=[p.food for p in c]+[core.societies[gi]['bank']]
            reduced=[p.food for p in l]+[low.societies[gi]['bank']]
            self.assertEqual(sum(original),188);self.assertEqual(sum(reduced),141)
            expected=[n*3//4 for n in original]
            order=sorted(range(25),key=lambda i:(-(original[i]*3%4),i))
            for i in order[:141-sum(expected)]:expected[i]+=1
            self.assertEqual(reduced,expected)
            self.assertEqual([(p.age,p.parents) for p in c],[(p.age,p.parents) for p in l])
            self.assertEqual(core.resource_states[gi].report(),low.resource_states[gi].report())
        self.assertEqual(core.rng.getstate(),low.rng.getstate())
        self.assertEqual(core.reproductive_rng.getstate(),low.reproductive_rng.getstate())
    def test_single_factor_initial_inputs(self):
        base,_=self.fixture()
        for variant in r.VARIANTS[1:]:
            w,_=self.fixture(variant)
            self.assertIs(w.resource_controller,base.resource_controller)
            self.assertEqual([s['regime'] for s in w.societies],[s['regime'] for s in base.societies])
            self.assertEqual([g['biomass'] for g in w.groups],[400]*3)
            self.assertEqual([s.initial_mass for s in w.resource_states],[6]*3)
            self.assertEqual(w.technology.delivered_energy,{'energy1':1,'energy3':3}.get(variant,2))
            self.assertEqual(w.technology.recycle_yield,Fraction(19,20) if variant=='yield95' else 1)
            self.assertEqual(w.config.renewable_regrowth_fraction,{'growth80':.16,'growth120':.24}.get(variant,.2))
            self.assertEqual(w.technology.recipes,base.technology.recipes)
    def test_typed_values_and_unknown_failclosed(self):
        values=[1,True,1.,'1',Fraction(1),[1],(1,),{1},frozenset({1}),{'a':1},MappingProxyType({'a':1})]
        self.assertEqual(len({r.digest(r.typed(x)) for x in values}),len(values))
        with self.assertRaises(TypeError):r.typed(object())
    def test_extra_dataclass_state_not_silent(self):
        @dataclass
        class D: x:int=1
        d=D();before=r.typed(d);d.hidden=[1]
        try:after=r.typed(d)
        except (TypeError,RuntimeError):return
        self.assertNotEqual(before,after,'dataclass extra state silently dropped')
    def test_global_state_mutation_detected(self):
        w,_=self.fixture();before=r.state_hash(w)
        original=multilevel.ECOLOGIES['abundant']
        try:
            multilevel.ECOLOGIES['abundant']=(301,500,120)
            self.assertNotEqual(before,r.state_hash(w),'global configuration mutation missed')
        finally:multilevel.ECOLOGIES['abundant']=original
    def test_report_preserves_state(self):
        w,data=self.fixture();before=r.state_hash(w);r.checked_report(w)
        self.assertEqual(before,r.state_hash(w))
        self.assertEqual(data['state'],r.typed(w.__dict__))

if __name__=='__main__':unittest.main(verbosity=2)
