import unittest
from dataclasses import replace
from institutional_lab.multilevel import StressConfig, StressWorld, run, REGIMES, ECOLOGIES

class MultilevelTests(unittest.TestCase):
    def test_deterministic(self):
        c=StressConfig(horizon=8,trace=True)
        self.assertEqual(run(8,c),run(8,c))
    def test_initial_counterbalance(self):
        c=StressConfig(horizon=1)
        hashes=[run(4,c,REGIMES[i:]+REGIMES[:i])['initial_state_hash'] for i in range(3)]
        self.assertEqual(len(set(hashes)),1)
    def test_all_environment_ledgers(self):
        for environment in ECOLOGIES:
            for seed in range(4):
                r=run(seed,StressConfig(environment=environment,horizon=20,trace=True))
                l=r['ledger'];self.assertEqual(l['initial']+l['renewable_input'],l['remaining']+sum(l['outflows'].values()))
    def test_ownership_not_fixed_to_cooperative_types(self):
        owner_cultures=set()
        for seed in range(12):
            w=StressWorld(seed)
            for ss in w.societies:
                owner_cultures.update(w.people[pid].culture for pid,shares in ss['holdings'].items() if shares)
                self.assertEqual(ss['holdings'][ss['controller']],0)
        self.assertEqual(owner_cultures,{'C','F','D','E'})
    def test_small_founder_controller_fallback(self):
        for n in (1,2):
            w=StressWorld(config=StressConfig(founders_per_group=n));w.step();w.check()
            self.assertTrue(all(s['controller'] is not None for s in w.societies))

    def test_invalid_config(self):
        for kwargs in ({'environment':'unknown'},{'horizon':0},{'genetic_strength':float('nan')},{'reproduction_cost':3},{'accountability':2},{'group_capacity':2},{'trace':1}):
            with self.assertRaises(ValueError):StressConfig(**kwargs)
    def test_initial_override(self):
        r=run(config=StressConfig(horizon=1),initial_override={'gene':0,'culture':'D','flip_gene_ids':[0]})
        self.assertEqual(r['initial_allele_ones'],1)
        self.assertEqual(r['initial_genes'][0],1)
    def test_bad_override(self):
        for override in ({'gene':2},{'culture':'X'},{'flip_gene_ids':[0,0]},{'flip_gene_ids':[999]},{'unknown':1}):
            with self.assertRaises(ValueError):StressWorld(initial_override=override)
    def test_allele_identity(self):
        r=run(3,StressConfig(genetic_mutation=1,defection_temptation=5))
        e=r['gene_events']
        self.assertEqual(r['final_allele_ones'],r['initial_allele_ones']+e['birth_inherited_1']+e['mutation_0_to_1']-e['mutation_1_to_0']-e['deaths_1'])
        self.assertEqual(e['birth_inherited_0'],e['mutation_0_to_1'])
        self.assertEqual(e['birth_inherited_1'],e['mutation_1_to_0'])
    def test_no_mutation(self):
        r=run(config=StressConfig(genetic_mutation=0),initial_override={'gene':1})
        self.assertTrue(all(p['gene']==1 for p in r['individuals']))
    def test_genetic_expression_neutral_control(self):
        c=StressConfig(horizon=10,genetic_strength=0,genetic_mutation=0,trace=True)
        a=run(7,c,initial_override={'gene':0});b=run(7,c,initial_override={'gene':1})
        self.assertEqual(a['ledger'],b['ledger'])
        left=[{k:v for k,v in s.items() if k!='genetic_cooperator_frequency'} for s in a['societies']]
        right=[{k:v for k,v in s.items() if k!='genetic_cooperator_frequency'} for s in b['societies']]
        self.assertEqual(left,right)
        self.assertEqual([s['population'] for s in a['societies']],[s['population'] for s in b['societies']])
    def test_positive_cooperator_viability(self):
        c=StressConfig(environment='abundant',genetic_strength=1,genetic_mutation=0,cultural_mutation=0,cultural_learning=0,accountability=1,exit_probability=0,institutional_learning=0)
        r=run(0,c,('resident_vote',)*3,{'gene':1,'culture':'C'})
        self.assertTrue(all(s['population']>0 for s in r['societies']))
        self.assertGreater(sum(s['offspring_matured'] for s in r['societies']),0)
    def test_no_resource_no_birth(self):
        c=StressConfig(horizon=1,initial_food=0)
        w=StressWorld(config=c)
        for g in w.groups:g['biomass']=0;g['growth']=0
        w.initial_inventory=w.inventory();w.step()
        self.assertEqual(sum(s['births'] for s in w.societies),0)
    def test_newborn_initial_nutrition(self):
        w=StressWorld(config=StressConfig(genetic_strength=1),initial_override={'gene':1,'culture':'C'})
        for _ in range(5):
            w.step()
            self.assertTrue(all(p.nutrition==0 for p in w.living() if p.age==0))
    def test_dead_estates_accounted(self):
        w=StressWorld(config=StressConfig(horizon=1))
        p=w.people[0];p.age=w.config.maximum_age-1
        w.step();self.assertFalse(p.alive);self.assertEqual(p.food,0);w.check()
    def test_monitoring_funded(self):
        r=run(config=StressConfig(horizon=5,accountability=1))
        self.assertGreater(r['ledger']['outflows']['monitoring'],0)
    def test_diversion_activated(self):
        r=run(config=StressConfig(horizon=5,accountability=0))
        self.assertGreater(sum(s['diversion_attempts'] for s in r['societies']),0)
    def test_adoption_cost_positive_fixture(self):
        w=StressWorld(config=StressConfig(institutional_learning=1,adoption_cost=4))
        w.tick=5
        # Transfer existing private food to the treasury, never create resources.
        donor=w.people[0];donor.food-=4;w.societies[0]['bank']+=4
        for p in w.living(society=0):p.nutrition=0
        w._copy_institutions();w.check()
        self.assertEqual(w.societies[0]['institutional_adoptions'],1)
        self.assertEqual(w.outflows['institutional_adoption'],4)
    def test_adoption_cannot_be_free(self):
        w=StressWorld(config=StressConfig(institutional_learning=1));w.tick=5
        for p in w.living(society=0):p.nutrition=0
        w._copy_institutions();self.assertEqual(w.societies[0]['institutional_adoptions'],0)
    def test_capacity_and_share_conservation(self):
        w=StressWorld(config=StressConfig(defection_temptation=5))
        for _ in range(30):w.step();w.check()
    def test_membership_corruption_rejected(self):
        w=StressWorld();w.people[0].society=2
        with self.assertRaises(RuntimeError):w.check()
    def test_ledger_corruption_rejected(self):
        w=StressWorld();w.people[0].food+=1
        with self.assertRaises(RuntimeError):w.check()

if __name__=='__main__':unittest.main()
