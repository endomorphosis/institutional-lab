"""Controlled synthetic fixtures, not viable-population or human evidence."""
import inspect
import unittest
from copy import deepcopy
from dataclasses import asdict
from institutional_lab.reproductive_ecology import ReproductiveConfig, ReproductiveWorld
from institutional_lab.recruitment_ecology import RecruitmentConfig, RecruitmentWorld, CohortTracker
from institutional_lab.viable_invasion_experiments import _state_value


class HouseholdFixture(RecruitmentWorld):
    """One birth at tick1; no public distribution; finite parental reserve.

    Override matching/distribution only for isolation, not production or hunger.
    All extra private food is taken from initial biomass, never minted.
    """
    def accepts_partner(self,a,b):
        return {a,b}=={0,1} and super().accepts_partner(a,b)

    def _govern(self,si,detected):
        pass

    def _pair_and_reproduce(self):
        if self.tick==1: super()._pair_and_reproduce()


def household(**kwargs):
    settings=dict(environment='abundant',maturity=2,maximum_age=24,
        resource_planning_enabled=False,conflict_enabled=False,resistance_enabled=False,
        social_genetics_enabled=False,initial_minerals=0,exit_probability=0,
        institutional_learning=0,monitoring_cost=0,genetic_strength=1,
        fertility_probability_low=1,fertility_probability_high=1,
        bond_maintenance_cost=0,bond_reserve_food=0,
        reproductive_mutation=0,investment_endowment=0,care_budget_low=0,care_budget_high=0)
    settings.update(kwargs)
    w=HouseholdFixture(config=RecruitmentConfig(**settings),
        initial_override={'gene':0,'culture':'D'},
        reproductive_trait_override={'fertility':1,'investment':1,'status_choice':0,'pair_capacity':0,'stewardship':0})
    for pid in (0,1):
        p=w.people[pid]; w.groups[p.group]['biomass']-=30;p.food+=30
    return w


class RecruitmentTests(unittest.TestCase):
    def test_reserve_validation(self):
        for value in (-1,True,2.0,10001):
            with self.assertRaises(ValueError): RecruitmentConfig(bond_reserve_food=value)

    def test_pair_method_only_one_expression_differs(self):
        old=inspect.getsource(ReproductiveWorld._pair_and_reproduce)
        new=inspect.getsource(RecruitmentWorld._pair_and_reproduce)
        self.assertEqual(old,new.replace('food<c.bond_reserve_food+c.bond_maintenance_cost',
                                        'food<2+c.bond_maintenance_cost'))

    def test_legacy_reserve_all_old_state_exact_parity(self):
        for enabled in (False,True):
            for seed in (0,9):
                c=RecruitmentConfig(reproductive_enabled=enabled,trace=True)
                args=asdict(c);args.pop('bond_reserve_food')
                a=ReproductiveWorld(seed,ReproductiveConfig(**args));b=RecruitmentWorld(seed,c)
                for _ in range(12):
                    a.step();b.step()
                    aa=_state_value(vars(a));bb=_state_value(vars(b))
                    bb['config'].pop('bond_reserve_food')
                    self.assertEqual(aa,bb)
                    ar=a.report();br=b.report();br['config'].pop('bond_reserve_food')
                    self.assertEqual(ar,br)

    def test_observer_exact_state_neutral_and_reports_detached(self):
        a=household(care_budget_high=1);b=household(care_budget_high=1)
        before=_state_value(vars(b));t=CohortTracker(b)
        self.assertEqual(before,_state_value(vars(b)))
        for _ in range(8):
            a.step();t.step(b)
            self.assertEqual(_state_value(vars(a)),_state_value(vars(b)))
            report=t.report();report['records'][0]['children'].append(-1)
            self.assertNotIn(-1,t.report()['records'][0]['children'])

    def test_unfed_maturation_not_recruitment(self):
        w=household();t=CohortTracker(w)
        for _ in range(4): t.step(w)
        r=next(r for r in t.report()['records'] if not r['founder'])
        self.assertEqual(r['mature_tick'],3)
        self.assertEqual(r['death_tick'],4)
        self.assertEqual(r['death_cause'],'starvation')
        self.assertIsNone(r['first_work_capable_tick'])
        self.assertEqual(r['adult_ticks_survived'],0)
        self.assertEqual(r['endpoint_status']['first_reproduction_tick'],'competing_death')
        w.check()

    def test_care_budget_and_endowment_distinct(self):
        outcomes=[]
        for maturity,endowment,budget in ((2,0,0),(2,2,0),(2,0,1),(4,2,0),(4,0,1)):
            w=household(maturity=maturity,investment_endowment=endowment,care_budget_high=budget)
            t=CohortTracker(w)
            for _ in range(1+maturity+1):t.step(w)
            r=next(r for r in t.report()['records'] if not r['founder'])
            outcomes.append(r)
            self.assertEqual(w.initial_inventory+w.growth_total,w.inventory()+sum(w.outflows.values()))
        none,endowed,cared,long_endowed,long_cared=outcomes
        self.assertIsNone(none['first_work_capable_tick'])
        self.assertEqual(endowed['birth_endowment'],4);self.assertEqual(endowed['care_received'],0)
        self.assertEqual(endowed['first_work_capable_tick'],4)
        self.assertEqual(cared['birth_endowment'],0);self.assertEqual(cared['care_received'],4)
        self.assertEqual(cared['first_work_capable_tick'],4)
        self.assertEqual(long_endowed['mature_tick'],5)
        self.assertIsNone(long_endowed['first_work_capable_tick'])
        self.assertEqual(long_cared['care_received'],8)
        self.assertEqual(long_cared['first_work_capable_tick'],6)

    def test_free_bond_not_free_birth(self):
        for reserve in (0,2):
            w=household(bond_reserve_food=reserve)
            # Direct bonding fixture: no debit/credit and no pre-bond meal here.
            for p in w.people.values():
                w.societies[p.society]['bank']+=p.food;p.food=0;p.nutrition=2
            before=w.inventory();w.tick=1;w._pair_and_reproduce()
            self.assertEqual(w.inventory(),before)
            self.assertEqual(w.reproductive_metrics['births'],0)
            self.assertEqual(len(w.pairs),int(reserve==0))
            self.assertEqual(w.reproductive_metrics['birth_unaffordable'],int(reserve==0))

    def test_cohort_endpoint_partition_and_exact_inherited_sources(self):
        w=household(care_budget_high=1);t=CohortTracker(w)
        for _ in range(4):t.step(w)
        r=t.report();self.assertEqual(r['totals']['births'],1)
        self.assertEqual(r['totals']['child_parent_credits'],2)
        self.assertEqual(set(r['totals']['inherited_copies'].values()),{1})
        for cohort in r['cohorts']:
            self.assertEqual(cohort['births'],cohort['alive']+sum(cohort['deaths_by_cause'].values()))
            for counts in cohort['endpoint_counts'].values():
                self.assertEqual(sum(counts.values()),cohort['births'])
        child=next(x for x in r['records'] if not x['founder'])
        self.assertEqual(child['endpoint_status']['first_reproduction_tick'],'right_censored')
        self.assertEqual(child['first_survived_adult_tick'],4)
        for transmission in r['transmissions']:
            self.assertIn(transmission['parent'],child['parents'])
        with self.assertRaises(ValueError):t.observe(w)
        w.step();w.step()
        with self.assertRaises(ValueError):t.observe(w)
