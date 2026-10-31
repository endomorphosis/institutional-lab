"""Independent v0.11 controls and viability tests."""
import copy
import unittest
from itertools import product
from institutional_lab.viability_baselines import profiles,food_demand,budget_margin,viability_gate,select_profiles,snapshot
from institutional_lab.reproductive_ecology import ReproductiveConfig,ReproductiveWorld
from institutional_lab import viable_invasion_experiments as E

def valid_snapshots():
    resource=dict(tick=0,population=16,adults=8,matured=0,adult_deaths=0,
        biomass=[40,40],group_populations=[8,8],growth=0,harvest=0,
        group_growth=[0,0],group_harvest=[0,0],inventory=200,food_inventory=120,total_food_inventory=120,
        food_by_society=[60,60,0],site_populations=[8,8,0],founder_survivors=0,site_adults=[4,4,0])
    start=dict(tick=12,population=16,adults=8,matured=0,adult_deaths=0,
        biomass=[50,50],group_populations=[8,8],growth=100,harvest=80,
        group_growth=[50,50],group_harvest=[40,40],inventory=230,food_inventory=130,total_food_inventory=130,
        food_by_society=[65,65,0],site_populations=[8,8,0],founder_survivors=0,site_adults=[4,4,0])
    end=dict(tick=24,population=12,adults=6,matured=6,adult_deaths=6,
        biomass=[40,40],group_populations=[6,6],growth=180,harvest=180,
        group_growth=[90,90],group_harvest=[90,90],inventory=200,food_inventory=120,total_food_inventory=120,
        food_by_society=[60,60,0],site_populations=[6,6,0],founder_survivors=0,site_adults=[3,3,0])
    return [resource,start,end]
def discovery_rows():
    return [dict(environment=e,profile_id=p['profile_id'],resident=r,seed=s,gate={'passed':False}) for e,p,r,s in product(('abundant','constrained','scarce'),profiles(),('00','01','10','11'),range(100,104))]

class IndependentViabilityAudit(unittest.TestCase):
    def test_budget_counts_transfers_only_once(self):
        self.assertEqual(food_demand(12,8,5,2,bond_cost=1,reproduction_cost=4,other_outflows=3),53)
        self.assertEqual(budget_margin(40,12,8,5,2,other_outflows=3,net_imports=7),-6)
        with self.assertRaises(TypeError):food_demand(12,8,5,2,parental_care=4)
    def test_budget_exact_enumeration_and_boundaries(self):
        for n,a,b,k in product(range(4),repeat=4):self.assertEqual(food_demand(n,a,b,k),2*n+a+2*b+4*k)
        for v in (True,-1,.5):
            with self.assertRaises(ValueError):food_demand(v,0,0,0)
        with self.assertRaises(ValueError):budget_margin(2,0,0,0,0,net_imports=True)
    def test_gate_boundaries_are_inclusive(self):
        rows=valid_snapshots();result=viability_gate(rows);self.assertTrue(result['passed']);self.assertEqual(result['metrics']['growth_harvest_ratio'],.8)
        for field,value,reason in [('growth',179,'occupied_resource_nondepletion'),('matured',5,'adult_replacement')]:
            changed=copy.deepcopy(rows);changed[-1][field]=value
            if field=='growth':changed[-1]['group_growth']=[89,90]
            self.assertFalse(viability_gate(changed)['passed']);self.assertIn(reason,viability_gate(changed)['failure_reasons'])
    def test_extinction_never_passes_even_with_stock(self):
        rows=valid_snapshots();rows[-1].update(population=0,adults=0,group_populations=[0,0],site_populations=[0,0,0],site_adults=[0,0,0])
        result=viability_gate(rows);self.assertFalse(result['passed']);self.assertIn('population_floor',result['failure_reasons']);self.assertIn('adult_floor',result['failure_reasons'])
    def test_positive_population_is_not_replacement(self):
        rows=valid_snapshots();rows[-1]['matured']=0;rows[-1]['adult_deaths']=0
        self.assertIn('recent_maturation_positive',viability_gate(rows)['failure_reasons'])
    def test_empty_group_growth_cannot_mask_occupied_depletion(self):
        rows=valid_snapshots();rows[-1].update(group_populations=[12,0],group_growth=[80,100],group_harvest=[100,80],biomass=[20,60])
        result=viability_gate(rows)
        self.assertFalse(result['passed']);self.assertIn('occupied_resource_nondepletion',result['failure_reasons'])
        self.assertEqual(result['metrics']['occupied_group_resource_balance'],-20)
    def test_empty_site_food_cannot_mask_occupied_drawdown(self):
        rows=valid_snapshots();rows[-1].update(site_populations=[12,0,0],site_adults=[6,0,0],group_populations=[12,0],food_by_society=[59,61,0])
        result=viability_gate(rows)
        self.assertFalse(result['passed']);self.assertIn('occupied_food_nondepletion',result['failure_reasons'])
        self.assertEqual(result['metrics']['global_food_change_24'],0)
        self.assertEqual(result['metrics']['occupied_society_food_change_24'],-1)
    def test_actual_funded_escrow_release_cannot_hide_food_consumption(self):
        w=ReproductiveWorld(1702,ReproductiveConfig(treaty_mode='escrow',treaty_bond=2,
            treaty_negotiation_cost=0,treaty_duration=4,security_horizon=3,raid_loot_cap=100))
        for policy in w.conflict_policy:policy['threat']=1.
        w._negotiate_treaties();w.check()
        self.assertGreater(len(w.treaties),0)
        before=snapshot(w)
        locked=sum(sum(t['escrow'].values()) for t in w.treaties)
        self.assertGreater(locked,0)
        self.assertEqual(before['total_food_inventory']-before['food_inventory'],locked)
        returned={si:sum(t['escrow'].get(si,0) for t in w.treaties) for si in range(3)}
        w._phase_tick=max(t['expires'] for t in w.treaties);w._settle_treaties()
        # A declared consumption sink spends exactly the released escrow; no
        # simulation outcome is claimed for this controlled accounting fixture.
        for si,amount in returned.items():
            w.societies[si]['bank']-=amount;w.societies[si]['food_consumed']+=amount
            w.outflows['maintenance']+=amount
        w.check();after=snapshot(w)
        self.assertEqual(after['food_inventory'],before['food_inventory'])
        self.assertEqual(after['total_food_inventory'],before['total_food_inventory']-locked)
        rows=valid_snapshots()
        for row in rows:
            row['food_inventory']=before['food_inventory'];row['food_by_society']=list(before['food_by_society'])
            row['total_food_inventory']=before['total_food_inventory']
            row['inventory']=sum(row['biomass'])+row['total_food_inventory']
        rows[-1]['total_food_inventory']=after['total_food_inventory']
        rows[-1]['inventory']=sum(rows[-1]['biomass'])+after['total_food_inventory']
        gate=viability_gate(rows)
        self.assertTrue(gate['checks']['occupied_food_nondepletion'])
        self.assertFalse(gate['checks']['global_total_food_nondepletion'])
        self.assertFalse(gate['passed'])
    def test_global_screen_does_not_require_each_society_alive(self):
        rows=valid_snapshots();rows[-1]['site_adults']=[6,0,0]
        self.assertTrue(viability_gate(rows)['passed'])
    def test_config_cannot_silently_relax_gate(self):
        rows=valid_snapshots();self.assertEqual(viability_gate(rows),viability_gate(rows,{'population_floor':0,'window':1}))
        rows[-1]['matured']=0;self.assertFalse(viability_gate(rows,{'minimum_maturation':0})['passed'])
    def test_invalid_snapshot_domain_rejected(self):
        for field,value in [('population',True),('population',-1),('adults',13),('growth',-1),('group_populations',[5,6])]:
            rows=valid_snapshots();rows[-1][field]=value
            with self.assertRaises(ValueError):viability_gate(rows)
        rows=valid_snapshots();rows[0]['tick']=11
        with self.assertRaises(ValueError):viability_gate(rows)
    def test_snapshot_readonly_and_actual_roles(self):
        w=ReproductiveWorld(420,ReproductiveConfig(reproductive_roles='complementary'));before=E.state_digest(w);result=snapshot(w)
        self.assertEqual(result['population'],36);self.assertEqual(sum(sum(x.values()) for x in result['site_adult_roles']),36);self.assertEqual(E.state_digest(w),before)
    def test_selector_first_fixed_rank_not_best_rate(self):
        rows=discovery_rows();pids=[p['profile_id'] for p in profiles()]
        for row in rows:row['gate']['passed']=row['profile_id']==pids[1] or (row['profile_id']==pids[0] and row['resident']=='10' and row['seed']!=103)
        result=select_profiles(list(reversed(rows)));self.assertEqual(set(result['selected'].values()),{pids[0]});self.assertEqual(len(result['pass_rates']),24);self.assertEqual(len(rows),384)
    def test_selector_does_not_pool_residents_to_pass(self):
        rows=discovery_rows()
        for row in rows:row['gate']['passed']=(row['resident']=='00' and row['seed'] in (100,101)) or (row['resident']=='11' and row['seed']==102)
        self.assertTrue(all(v is None for v in select_profiles(rows)['selected'].values()))
    def test_selector_retains_no_pass_rejects_bad_grid(self):
        rows=discovery_rows();self.assertEqual(select_profiles(rows)['selected'],dict.fromkeys(('abundant','constrained','scarce')))
        for bad in (rows[:-1],rows+[rows[0]],rows+[dict(rows[0],seed=104)]):
            with self.assertRaises(ValueError):select_profiles(bad)

class IndependentInterventionAudit(unittest.TestCase):
    def world(self):
        return ReproductiveWorld(1701,ReproductiveConfig(environment='abundant',initial_minerals=0))
    def test_complete_digest_includes_unobserved_rng_state(self):
        w=self.world();before_report=E.digest(w.report());before_state=E.state_digest(w)
        w.reproductive_rng.random()
        self.assertEqual(E.digest(w.report()),before_report)
        self.assertNotEqual(E.state_digest(w),before_state)
    def test_neutral_does_not_restore_initial_constitution(self):
        w=self.world();w.societies[0]['regime']='resident_vote'
        self.assertEqual(w.societies[0]['initial_regime'],'neo_monarchy')
        before=copy.deepcopy(w.__dict__);meta=E.apply_institution_intervention(w,0)
        self.assertEqual(meta['actual_incumbent'],'resident_vote');self.assertFalse(meta['changed']);self.assertTrue(meta['control'])
        self.assertEqual(meta['pre_regimes'],meta['post_regimes'])
        for si in range(3):self.assertEqual(w.societies[si]['controller'],before['societies'][si]['controller'])
        self.assertEqual(w.societies[0]['regime'],'resident_vote')
    def test_same_rule_challenger_is_behaviorally_no_change(self):
        neutral=self.world();neutral.societies[0]['regime']='resident_vote';same=copy.deepcopy(neutral)
        E.apply_institution_intervention(neutral,0)
        result=E.apply_institution_intervention(same,0,'resident_vote')
        self.assertFalse(result['changed']);self.assertFalse(result['control'])
        self.assertEqual(E.state_digest(same),E.state_digest(neutral))
    def test_treatment_changes_only_focal_rule_and_origin_labels(self):
        w=self.world();before=copy.deepcopy(w);E.apply_institution_intervention(w,1,'hereditary')
        before.societies[1]['regime']='hereditary'
        for si,site in enumerate(before.societies):site['institution_lineage']=si
        self.assertEqual(E.state_digest(w),E.state_digest(before))
    def test_invalid_institution_arguments_rejected(self):
        w=self.world()
        for site in (True,-1,3,1.5):
            with self.assertRaises(ValueError):E.apply_institution_intervention(w,site)
        with self.assertRaises(ValueError):E.apply_institution_intervention(w,0,'invented')
    def test_origin_relabeling_never_changes_continuation_behavior(self):
        untouched=self.world()
        for si,site in enumerate(untouched.societies):site['institution_lineage']=(si+1)%3
        tagged=copy.deepcopy(untouched);E.apply_institution_intervention(tagged,0)
        def strip(x):
            if isinstance(x,dict):return {k:strip(v) for k,v in x.items() if k not in ('institution_lineage','lineages')}
            if isinstance(x,list):return [strip(v) for v in x]
            return x
        for _ in range(18):
            untouched.step();tagged.step()
            self.assertEqual(strip(E._state_value(vars(untouched))),strip(E._state_value(vars(tagged))))
    def test_strategy_and_joint_ancestry_are_distinct(self):
        from types import SimpleNamespace
        # A coherent helper-level segregation fixture: fertility origin retained,
        # same care allele obtained from a resident source, so phenotype is 10.
        person=SimpleNamespace(pid=1,age=3)
        world=SimpleNamespace(living=lambda:[person],config=SimpleNamespace(maturity=2),
            reproductive_genomes={1:{'fertility':1,'investment':0}},
            _re_origin_markers={'f':{'values':{1:1}},'i':{'values':{1:0}}})
        self.assertEqual(E.all_strategy_counts(world)['10'],1)
        origin=E._origin_snapshot(world,{'fertility':'f','investment':'i'})
        self.assertEqual(origin['fertility']['mass'],1);self.assertEqual(origin['joint']['mass'],0)
    def test_all_four_vectors_and_twelve_directed_mutants(self):
        design=E.challenge_design([{'environment':'abundant','profile_id':profiles()[0]['profile_id']}])
        cells=design['joint'];self.assertEqual(len(cells),16)
        mutations={(c['resident'],c['challenger']) for c in cells if c['arm']=='mutant'}
        self.assertEqual(mutations,{(a,b) for a,b in product(E.STRATEGIES,repeat=2) if a!=b})
        self.assertEqual(E.changed_loci('00','10'),('fertility',));self.assertEqual(E.changed_loci('01','10'),('fertility','investment'))
        self.assertFalse(set(E.DISCOVERY_SEEDS)&set(E.HELDOUT_SEEDS))

if __name__=='__main__':unittest.main()
