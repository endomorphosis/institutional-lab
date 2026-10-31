"""Independent accounting and semantic audit of the synthetic v0.10 layer."""
from dataclasses import fields, replace
from random import Random
from unittest.mock import patch
from collections import Counter
import pickle
import unittest

from institutional_lab.multilevel import StressWorld
from institutional_lab.conflict import ConflictWorld
from institutional_lab.strategic import StrategicWorld
from institutional_lab.coevolution import CoevolutionWorld
from institutional_lab.resistance import ResistanceWorld
from institutional_lab.social_genetics import SocialGeneticsConfig, SocialGeneticsWorld
from institutional_lab.reproductive_ecology import (
    REPRODUCTIVE_LOCI, ReproductiveConfig, ReproductiveWorld, _ReproductiveKernel,
)

class ZeroDraw:
    def random(self): return 0.
    def shuffle(self, values): pass

class ReproductiveEcologyAuditTests(unittest.TestCase):
    def test_enabled_mro_calls_every_wrapper_once_and_replaces_only_baseline(self):
        classes = [ReproductiveWorld, SocialGeneticsWorld, ResistanceWorld,
                   CoevolutionWorld, StrategicWorld, ConflictWorld,
                   _ReproductiveKernel, StressWorld]
        world = ReproductiveWorld(17)
        seen = []
        patches = []
        for cls in classes:
            original = cls.__dict__['step']
            def traced(self, original=original, cls=cls):
                seen.append(cls.__name__)
                return original(self)
            patches.append(patch.object(cls, 'step', traced))
        for item in patches: item.start()
        try: world.step()
        finally:
            for item in reversed(patches): item.stop()
        self.assertEqual(seen, [cls.__name__ for cls in classes[:-1]])
        self.assertEqual(world.tick, 1)
        self.assertEqual(len(world.social_selection_decomposition), 5)
        self.assertEqual(len(world.selection_decomposition), 5)

    def test_disabled_layer_preserves_all_old_reports_and_random_streams(self):
        for environment in ('abundant', 'constrained', 'scarce'):
            config = ReproductiveConfig(reproductive_enabled=False,
                                        environment=environment, trace=True)
            old_config = SocialGeneticsConfig(**{
                f.name: getattr(config, f.name) for f in fields(SocialGeneticsConfig)})
            old, new = SocialGeneticsWorld(103, old_config), ReproductiveWorld(103, config)
            for _ in range(14):
                old.step(); new.step()
                for key, value in old.report().items():
                    if key not in ('config', 'model', 'limits'):
                        self.assertEqual(value, new.report()[key], (environment,key))
                for name, rng in vars(old).items():
                    if isinstance(rng, Random):
                        self.assertEqual(rng.getstate(), getattr(new,name).getstate())

    def test_founder_strategy_initialization_is_not_conditioned_on_regime_or_tags(self):
        a = ReproductiveWorld(77)
        b = ReproductiveWorld(77, regimes=('hereditary','neo_monarchy','resident_vote'),
            initial_override={'gene':1,'culture':'D'},
            social_trait_override={k:1 for k in ('marker','recognition','help','exploitation','resistance')})
        self.assertEqual(a.reproductive_genomes,b.reproductive_genomes)
        self.assertNotEqual(a.initial_social_genomes,b.initial_social_genomes)

    def test_zero_fertility_probability_never_births_on_exact_zero_draw(self):
        world = ReproductiveWorld(0, ReproductiveConfig(
            fertility_probability_low=0.,fertility_probability_high=0.,
            resource_planning_enabled=False),
            reproductive_trait_override={k:0 for k in REPRODUCTIVE_LOCI})
        world.reproductive_rng=ZeroDraw()
        world._pair_and_reproduce()
        self.assertEqual(sum(s['births'] for s in world.societies),0)

    def test_conservation_reconstructed_without_trusting_report_balance(self):
        for seed in (3,19):
            for environment in ('abundant','constrained','scarce'):
                world=ReproductiveWorld(seed,ReproductiveConfig(environment=environment,
                    defection_temptation=5,trace=True))
                initial=[g['biomass'] for g in world.groups]
                for _ in range(20):world.step()
                report=world.report()
                self.assertEqual(world.initial_inventory+world.growth_total,
                    world.inventory()+sum(world.outflows.values()))
                stocks=list(initial)
                builds=retirements=0
                for event in report['reproductive_events']:
                    if event['event']=='regrowth':
                        stocks[event['group']]+=event['amount']
                        self.assertEqual(stocks[event['group']],event['stock'])
                    elif event['event']=='harvest':
                        gi=event['group']
                        self.assertEqual(stocks[gi],event['stock_before'])
                        self.assertLessEqual(event['amount'],event['request'])
                        self.assertLessEqual(event['amount'],max(0,stocks[gi]-event['reserve']))
                        stocks[gi]-=event['amount']
                    elif event['event']=='capital_build': builds+=1
                    elif event['event']=='capital_retire': retirements+=1
                self.assertEqual(stocks,[g['biomass'] for g in world.groups])
                self.assertEqual(world.initial_minerals,sum(world.minerals)+builds)
                self.assertEqual(builds,retirements+sum(x['active'] for x in world.capital))
                self.assertEqual(builds*world.config.capital_cost_food,
                                 world.outflows['reproductive_capital'])
                self.assertEqual(sum(s['initial_population']+s['births']-s['deaths'] for s in world.societies),len(world.living()))
                for locus in REPRODUCTIVE_LOCI:
                    counts={0:sum(g[locus]==0 for g in world.initial_reproductive_genomes.values()),
                            1:sum(g[locus]==1 for g in world.initial_reproductive_genomes.values())}
                    for event in report['reproductive_trait_events']:
                        if event['event']=='reproductive_birth':
                            self.assertEqual(event['inherited'][locus],
                                world.reproductive_genomes[event['sources'][locus]][locus])
                            counts[event['genome'][locus]]+=1
                        elif event['event']=='reproductive_death': counts[event['genome'][locus]]-=1
                    self.assertEqual(counts,{a:sum(world.reproductive_genomes[p.pid][locus]==a for p in world.living()) for a in (0,1)})
                for row in world.social_selection_decomposition+world.selection_decomposition:
                    if row['residual'] is not None:self.assertLess(abs(row['residual']),1e-10)

    def test_resource_zero_absorbing_and_regrowth_bounded(self):
        world=ReproductiveWorld(1)
        g=world.groups[0]
        for stock in (0,1,5,g['capacity']-1,g['capacity']):
            g['biomass']=stock
            growth=world.renewable_growth(0)
            self.assertGreaterEqual(growth,0)
            self.assertLessEqual(growth,min(g['growth'],g['capacity']-stock))
            if stock==0:self.assertEqual(growth,0)

    def test_status_acceptance_reads_material_status_not_hidden_recipient_strategy(self):
        world=ReproductiveWorld(5,reproductive_trait_override={k:0 for k in REPRODUCTIVE_LOCI})
        world.reproductive_genomes[0]['status_choice']=1
        before=world.accepts_partner(0,1)
        for locus in REPRODUCTIVE_LOCI:
            world.reproductive_genomes[1][locus]=1
        self.assertEqual(before,world.accepts_partner(0,1))
        # Material loss is a transfer, not a genotype-dependent ability bonus.
        world.people[0].food+=4;world.people[1].food-=4
        self.assertFalse(world.accepts_partner(0,1))

    def test_two_bonds_do_not_double_birth_budget_per_tick(self):
        world=ReproductiveWorld(7,ReproductiveConfig(
            fertility_probability_low=1.,fertility_probability_high=1.,
            investment_endowment=0,resource_planning_enabled=False),
            reproductive_trait_override={'fertility':1,'pair_capacity':1,'status_choice':0,'investment':0})
        world._pair_and_reproduce()
        events=[e for e in world.reproductive_events if e['event']=='birth']
        parents=[pid for e in events for pid in e['parents']]
        self.assertEqual(len(parents),len(set(parents)))
        self.assertTrue(any(sum(pid in pair for pair in world.pairs)==2 for pid in world.people))
        for event in events:
            self.assertEqual(event['endowment'],0)
            self.assertFalse(world.close_kin(*event['parents']))


    def test_partner_and_care_events_respect_individual_budgets(self):
        world=ReproductiveWorld(29,ReproductiveConfig(environment='abundant',
            defection_temptation=5,conflict_enabled=False,initial_food=12))
        initial_ids=set(world.people)
        for _ in range(24):world.step()
        care=Counter(); births_by_parent=Counter(); bonds=Counter(); birth_times={}
        pairs=set()
        for event in world.reproductive_events:
            kind=event['event'];tick=event['tick']
            if kind=='pair_formation':
                pair=tuple(event['parents'])
                self.assertNotIn(pair,pairs);pairs.add(pair)
                for i,pid in enumerate(pair):
                    self.assertLessEqual(sum(pid in x for x in pairs),event['limits'][i])
                    if world.reproductive_genomes[pid]['status_choice']:
                        self.assertGreaterEqual(event['statuses'][1-i]+world.config.status_threshold,event['statuses'][i])
                self.assertFalse(world.close_kin(*pair))
            elif kind=='pair_dissolution':
                pair=tuple(event['parents']);self.assertIn(pair,pairs);pairs.remove(pair)
            elif kind=='bond_maintenance':
                self.assertEqual(event['cost'],2*world.config.bond_maintenance_cost)
                for pid in event['parents']:bonds[tick,pid]+=world.config.bond_maintenance_cost
            elif kind=='birth':
                self.assertIn(tuple(event['parents']),pairs)
                birth_times[event['pid']]=tick
                expected_endowment=sum(world.config.investment_endowment*world.reproductive_genomes[pid]['investment'] for pid in event['parents'])
                self.assertEqual(event['endowment'],expected_endowment)
                for pid in event['parents']:births_by_parent[tick,pid]+=1
            elif kind=='parental_care':
                care[tick,event['pid']]+=event['amount']
                child=world.people[event['child']]
                self.assertIn(event['pid'],child.parents)
                self.assertNotIn(child.pid,initial_ids)
                self.assertLess(tick-birth_times[child.pid]-1,world.config.maturity)
        for (tick,pid),amount in care.items():
            cap=world.config.care_budget_high if world.reproductive_genomes[pid]['investment'] else world.config.care_budget_low
            self.assertLessEqual(amount,cap)
        self.assertTrue(all(count==1 for count in births_by_parent.values()))
        self.assertTrue(all(amount<=2*world.config.bond_maintenance_cost for amount in bonds.values()))
        self.assertEqual(pairs,world.pairs)

    def test_forecast_is_read_only_and_does_not_consume_random_draws(self):
        world=ReproductiveWorld(31)
        before=pickle.dumps(world)
        first=world.resource_forecast(0,3)
        second=world.resource_forecast(0,3)
        self.assertEqual(first,second)
        self.assertEqual(before,pickle.dumps(world))


    def test_forecast_does_not_read_other_hidden_strategy_alleles(self):
        world=ReproductiveWorld(57)
        before=world.resource_forecast(0,4)
        for genome in world.reproductive_genomes.values():
            for locus in REPRODUCTIVE_LOCI:genome[locus]=1-genome[locus]
        self.assertEqual(before,world.resource_forecast(0,4))

    def test_complementary_roles_require_opposite_roles_and_limit_role_zero(self):
        world=ReproductiveWorld(61,ReproductiveConfig(reproductive_roles='complementary',
            initial_food=20,bond_maintenance_cost=0,fertility_probability_low=1.,
            fertility_probability_high=1.,investment_endowment=0,resource_planning_enabled=False),
            reproductive_trait_override={'fertility':1,'pair_capacity':1,'status_choice':0,'investment':0})
        world._pair_and_reproduce()
        counts=Counter()
        for event in world.reproductive_events:
            if event['event']=='birth':
                roles=[world.reproductive_roles[pid] for pid in event['parents']]
                self.assertEqual(set(roles),{0,1})
                counts.update(event['parents'])
        self.assertTrue(counts)
        for pid,count in counts.items():
            self.assertLessEqual(count,1 if world.reproductive_roles[pid]==0 else 2)
        self.assertTrue(any(count==2 for pid,count in counts.items() if world.reproductive_roles[pid]==1))

    def test_role_initialization_independent_of_institution_and_strategy(self):
        a=ReproductiveWorld(91)
        b=ReproductiveWorld(91,regimes=('hereditary',)*3,
            reproductive_trait_override={locus:1 for locus in REPRODUCTIVE_LOCI})
        self.assertEqual(a.reproductive_roles,b.reproductive_roles)
        pid=next(iter(a.people));a.reproductive_roles[pid]=1-a.reproductive_roles[pid]
        with self.assertRaisesRegex(RuntimeError,'role'):a.check()

    def test_public_reserve_can_fail_enforcement_without_overwriting_own_restraint(self):
        world=ReproductiveWorld(13,ReproductiveConfig(reserve_enforcement_probability=0.),
            reproductive_trait_override={'stewardship':0})
        world.state_reserves[0]=125
        self.assertEqual(world._harvest_reserve(0,0),0)
        self.assertEqual(world.reproductive_metrics['reserve_unenforced_actions'],1)
        world.config=replace(world.config,reserve_enforcement_probability=1.)
        self.assertEqual(world._harvest_reserve(0,0),125)
        world.config=replace(world.config,reserve_enforcement_probability=0.)
        world.reproductive_genomes[0]['stewardship']=1
        self.assertEqual(world._harvest_reserve(0,0),int(world.groups[0]['capacity']*world.config.harvest_reserve_fraction))


    def test_child_dying_at_maturity_is_not_counted_as_surviving_mature_offspring(self):
        world=ReproductiveWorld(101,ReproductiveConfig(conflict_enabled=False,
            resource_planning_enabled=False,fertility_probability_low=1.,
            fertility_probability_high=1.,investment_endowment=0),
            reproductive_trait_override={'investment':0,'status_choice':0,'pair_capacity':0})
        world._pair_and_reproduce();world._sync_identities()
        child=next(p for p in world.people.values() if p.parents)
        child.age=world.config.maturity-1;child.hunger=2
        world.societies[child.society]['bank']+=child.food;child.food=0
        prior={pid:world.people[pid].matured_offspring for pid in child.parents}
        with patch.object(world,'_dependent_care',lambda:None), patch.object(world,'_govern',lambda *args:None):
            world.step()
        self.assertFalse(child.alive)
        self.assertEqual(prior,{pid:world.people[pid].matured_offspring for pid in child.parents})


    def test_actual_public_reserve_choice_pays_and_binds_nonsteward_harvest(self):
        world=ReproductiveWorld(41,ReproductiveConfig(environment='constrained',
            planning_horizon=20,private_capital_enabled=False,state_capital_enabled=False,
            initial_food=20,raids_enabled=False,interpersonal_enabled=False,
            reserve_enforcement_probability=1.),regimes=('hereditary',)*3,
            reproductive_trait_override={'stewardship':0})
        # Controlled mechanism test, not a study cell: three planning rulers,
        # thirty-three nonstewards, and stock moved into public stores exactly.
        for si,society in enumerate(world.societies):
            world.introduce_reproductive_trait(society['controller'],'stewardship',1,str(si))
        for group in world.groups:
            world.societies[group['society']]['bank']+=group['biomass']-30
            group['biomass']=30
        world.check();world.step()
        decisions=[e for e in world.strategic_events if e.get('kind')=='renewable_reserve' and e['authorized']]
        funding=[e for e in world.strategic_events if e.get('purpose')=='reproductive_reserve']
        self.assertEqual(len(decisions),6);self.assertEqual(len(funding),6)
        for decision,paid in zip(decisions,funding):
            self.assertFalse(decision['authorization_bypassed'])
            self.assertEqual(decision['plan'],{k:paid[k] for k in ('society','bank','private','amount')})
            self.assertGreater(decision['yes_weight']*2,decision['total_weight'])
        cost=sum(e['amount'] for e in funding)
        self.assertEqual(cost,world.outflows['reproductive_reserve'])
        self.assertEqual(cost,world.reproductive_metrics['reserve_food_cost'])
        binding=[e for e in world.reproductive_events if e['event']=='harvest'
            and e['reserve']>0 and e['amount']<e['request']
            and world.reproductive_genomes[e['pid']]['stewardship']==0]
        self.assertTrue(binding)
        self.assertEqual(world.initial_inventory+world.growth_total,
                         world.inventory()+sum(world.outflows.values()))

if __name__=='__main__':unittest.main()
