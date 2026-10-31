import copy
import unittest
from dataclasses import replace
from institutional_lab.reproductive_ecology import ReproductiveConfig, ReproductiveWorld, REPRODUCTIVE_LOCI, run

class ReproductiveTests(unittest.TestCase):
    def world(self, **kw):
        return ReproductiveWorld(config=ReproductiveConfig(environment='abundant',horizon=8,**kw))

    def test_config_rejects_invalid(self):
        for kw in ({'reproductive_mutation':float('nan')},{'bond_maintenance_cost':True},
                   {'partnership_limit':3},{'capital_lifetime':0},{'cross_group_mating':1},
                   {'status_threshold':10001},{'initial_minerals':-1}):
            with self.assertRaises(ValueError):ReproductiveConfig(**kw)

    def test_founder_genomes_independent_override(self):
        a=self.world();b=ReproductiveWorld(config=a.config,reproductive_trait_override={'loci':{'fertility':1}})
        self.assertEqual(a.initial_state_hash,b.initial_state_hash)
        self.assertTrue(all(x['fertility']==1 for x in b.reproductive_genomes.values()))
        for pid in a.people:
            for k in REPRODUCTIVE_LOCI[1:]:self.assertEqual(a.reproductive_genomes[pid][k],b.reproductive_genomes[pid][k])

    def test_mutation_ledger(self):
        w=self.world(reproductive_mutation=1)
        for _ in range(8):w.step()
        for e in w.reproductive_trait_events:
            if e['event']=='reproductive_birth':
                self.assertEqual(len(e['mutations']),5)
                for k in REPRODUCTIVE_LOCI:self.assertEqual(e['genome'][k],1-e['inherited'][k])
        w.check()

    def test_unaudited_swap_rejected(self):
        w=self.world();w.reproductive_genomes[0]['fertility']^=1
        with self.assertRaises(RuntimeError):w.check()

    def test_signed_status_threshold(self):
        w=ReproductiveWorld(config=ReproductiveConfig(status_threshold=-1),reproductive_trait_override={'status_choice':1})
        self.assertFalse(w.accepts_partner(0,1));self.assertFalse(w.accepts_partner(1,0))
        w.people[1].food+=2
        self.assertTrue(w.accepts_partner(0,1));self.assertFalse(w.accepts_partner(1,0))

    def test_cross_group_search(self):
        w=self.world(status_threshold=100)
        self.assertTrue(w.accepts_partner(0,6))
        w.config=replace(w.config,cross_group_mating=False)
        self.assertFalse(w.accepts_partner(0,6))
        self.assertFalse(w.accepts_partner(0,12))

    def test_close_kin_not_tag(self):
        w=self.world();w.people[1].tag=w.people[0].tag
        self.assertFalse(w.close_kin(0,1))
        w.people[1].parents=(0,2)
        self.assertTrue(w.close_kin(0,1))
        w.people[3].parents=(0,4)
        self.assertTrue(w.close_kin(1,3))

    def test_probability_zero_no_birth(self):
        w=self.world(fertility_probability_low=0,fertility_probability_high=0,bond_maintenance_cost=0)
        for _ in range(8):w.step()
        self.assertEqual(w.reproductive_metrics['births'],0)

    def test_costed_bonds_and_birth_spacing(self):
        w=self.world(fertility_probability_low=1,fertility_probability_high=1,bond_maintenance_cost=1)
        for _ in range(8):w.step()
        self.assertGreater(w.reproductive_metrics['bond_food_cost'],0)
        self.assertEqual(w.reproductive_metrics['bond_food_cost'],w.outflows['reproductive_bonds'])
        seen=set()
        for e in w.reproductive_events:
            if e['event']=='birth':
                for pid in e['parents']:
                    self.assertNotIn((e['tick'],pid),seen);seen.add((e['tick'],pid))

    def test_endowments_are_transfers(self):
        w=self.world(investment_endowment=3,bond_maintenance_cost=0)
        for _ in range(8):w.step()
        total=sum(e['endowment'] for e in w.reproductive_events if e['event']=='birth')
        self.assertEqual(total,w.reproductive_metrics['birth_endowment_food']);w.check()

    def test_forecast_pure(self):
        w=self.world();before=copy.deepcopy(w.report());rngs={k:v.getstate() for k,v in w.__dict__.items() if hasattr(v,'getstate')}
        x=w.resource_forecast(0,4,100,None)
        self.assertGreaterEqual(x['stock'],0)
        self.assertEqual(before,w.report());self.assertEqual(rngs,{k:v.getstate() for k,v in w.__dict__.items() if hasattr(v,'getstate')})

    def test_renewable_exact_decimal_and_absorbing(self):
        w=self.world(renewable_regrowth_fraction=.29)
        w.groups[0]['biomass']=100
        self.assertEqual(w.renewable_growth(0),29)
        w.groups[0]['biomass']=0;self.assertEqual(w.renewable_growth(0),0)

    def test_finite_minerals(self):
        w=self.world(initial_minerals=1,capital_lifetime=1)
        for _ in range(8):w.step()
        r=w.report()['mineral_ledger']
        self.assertEqual(r['initial'],r['remaining']+r['active_capital']+r['retired'])
        self.assertLessEqual(len(w.capital),6)

    def test_zero_minerals_no_capital(self):
        w=self.world(initial_minerals=0)
        for _ in range(8):w.step()
        self.assertEqual(w.capital,[])

    def test_origin_labels_no_duplicate_cluster_rows(self):
        w=self.world(reproductive_mutation=0)
        for pid in (0,1,2):w.introduce_reproductive_trait(pid,'investment',w.reproductive_genomes[pid]['investment'],str(pid))
        self.assertEqual(len(w.reproductive_introduction_trajectories),3)
        for _ in range(8):w.step()
        for e in w.reproductive_trait_events:
            if e['event']=='reproductive_birth':
                for label,marker in w._re_origin_markers.items():
                    self.assertEqual(marker['values'][e['pid']],marker['values'].get(e['sources']['investment'],0))

    def test_neutral_introduction_does_not_change_physical_path(self):
        a=self.world();b=self.world()
        b.introduce_reproductive_trait(0,'investment',b.reproductive_genomes[0]['investment'])
        for _ in range(8):a.step();b.step()
        self.assertEqual(a.people,b.people);self.assertEqual(a.groups,b.groups);self.assertEqual(a.minerals,b.minerals)

    def test_complementary_role_constraints(self):
        w=ReproductiveWorld(config=ReproductiveConfig(environment='abundant',reproductive_roles='complementary',
            fertility_probability_low=1,fertility_probability_high=1,bond_maintenance_cost=0,
            status_threshold=100,resource_planning_enabled=False,conflict_enabled=False,resistance_enabled=False),
            reproductive_trait_override={'fertility':1,'pair_capacity':1,'investment':0})
        for p in w.people.values():
            w.groups[p.group]['biomass']-=20;p.food+=20
        for _ in range(4):w.step()
        gestators=set();counts={}
        for e in w.reproductive_events:
            if e['event']!='birth':continue
            a,b=e['parents'];self.assertNotEqual(w.reproductive_roles[a],w.reproductive_roles[b])
            for pid in (a,b):
                key=(e['tick'],pid);counts[key]=counts.get(key,0)+1
                if w.reproductive_roles[pid]==0:
                    self.assertNotIn(key,gestators);gestators.add(key)
        self.assertTrue(any(n==2 for key,n in counts.items() if w.reproductive_roles[key[1]]==1))

    def test_role_initialization_independent_of_loci(self):
        a=self.world();b=ReproductiveWorld(config=a.config,reproductive_trait_override={'fertility':1})
        self.assertEqual(a.reproductive_roles,b.reproductive_roles)
        a.reproductive_roles[0]^=1
        with self.assertRaises(RuntimeError):a.check()

    def test_reserve_enforcement_extremes(self):
        w=ReproductiveWorld(config=ReproductiveConfig(reserve_enforcement_probability=0),reproductive_trait_override={'stewardship':0})
        w.state_reserves[0]=20
        self.assertEqual(w._harvest_reserve(0,0),0)
        w.config=replace(w.config,reserve_enforcement_probability=1)
        self.assertEqual(w._harvest_reserve(0,0),20)
        self.assertEqual(w.reproductive_metrics['reserve_unenforced_actions'],1)
        self.assertEqual(w.reproductive_metrics['reserve_enforced_actions'],1)

    def test_cli(self):
        import subprocess,json,sys
        result=subprocess.run([sys.executable,'-m','institutional_lab.cli','reproductive-ecology','--horizon','1'],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout)['model'],'reproductive_resource_ecology_v0.10')

if __name__=='__main__':unittest.main()
