from collections import Counter
from datetime import date
from itertools import combinations, product
import copy
import random
import unittest
from empirical.residential_mobility import observe as o, joint_bounds as j


def counts(values):
    tally=Counter(values)
    return {c:tally[c] for c in o.CATS}


def histograms(n,categories):
    return {tuple(counts(values).values()) for values in product(categories,repeat=n)}


class JointEndpointTests(unittest.TestCase):
    def test_singleton_bounds_do_not_suffice(self):
        a,b,c,d,_=o.CATS
        options=[(a,b),(a,b),(c,d),(c,d)]
        proposal=counts([a,c,c,d])
        report=j.assess(options,proposal)
        self.assertFalse(report['feasible_in_independent_candidate_relaxation'])
        self.assertTrue(all(len(x['categories'])>1 for x in report['violated_subset_constraints']))
        self.assertTrue(j.assess(options,counts([a,b,c,d]))['feasible_in_independent_candidate_relaxation'])

    def test_exhaustive_three_category_assignments(self):
        cats=o.CATS[:3]
        sets=[s for size in range(1,4) for s in combinations(cats,size)]
        targets=histograms(3,cats)
        for options in product(sets,repeat=3):
            feasible={tuple(counts(v).values()) for v in product(*options)}
            for target in targets:
                actual=j.assess(options,dict(zip(o.CATS,target)))
                self.assertEqual(actual['feasible_in_independent_candidate_relaxation'],target in feasible)

    def test_random_five_category_assignments(self):
        rng=random.Random(2301)
        for _ in range(60):
            options=[tuple(rng.sample(list(o.CATS),rng.randrange(1,6))) for _ in range(4)]
            feasible={tuple(counts(v).values()) for v in product(*options)}
            for target in histograms(4,o.CATS):
                self.assertEqual(j.assess(options,dict(zip(o.CATS,target)))['feasible_in_independent_candidate_relaxation'],target in feasible)

    def test_generator_and_empty(self):
        self.assertEqual(j.constraints(iter([iter(o.CATS)])),j.constraints([o.CATS]))
        empty=j.assess([],counts([]))
        self.assertTrue(empty['feasible_in_independent_candidate_relaxation'])
        self.assertEqual(len(empty['subset_count_bounds']),31)
        self.assertTrue(all(x['lower_count']==x['upper_count']==0 for x in empty['subset_count_bounds']))

    def test_bad_inputs(self):
        for options in [[],['invalid'],[o.CATS[0],o.CATS[0]]]:
            with self.assertRaises(ValueError):j.constraints([options])
        for proposal in [{},dict.fromkeys(o.CATS,True),dict.fromkeys(o.CATS,-1),dict.fromkeys(o.CATS,0.0)]:
            with self.assertRaises(ValueError):j.assess([],proposal)
        with self.assertRaises(ValueError):j.assess([o.CATS],counts([]))

    def test_snapshot_cohort_and_immutability(self):
        home=o.Residence(o.DOMESTIC,'secret-dwelling','c','s')
        def resident(name,birth=date(2000,1,1),where=home,alive=True):
            return o.Resident(name,birth,where,alive)
        old=o.Snapshot(date(2023,6,1),(resident('secret-person'),))
        new=o.Snapshot(date(2024,6,1),(resident('secret-person'),resident('missing'),
             resident('unknown-age',None),resident('unknown-region',where=o.Residence(None)),
             resident('baby',date(2024,1,1)),resident('dead',alive=False),
             resident('abroad',where=o.Residence('foreign_country'))))
        before=copy.deepcopy((old,new))
        proposal=counts(['same_house','different_state'])
        report=j.evaluate(old,new,proposal)
        self.assertTrue(report['assessment']['feasible_in_independent_candidate_relaxation'])
        self.assertEqual(report['assessment']['eligible_person_observations'],2)
        self.assertEqual(report['unassigned_potential_cohort_members'],{'unknown_current_region':1,'unknown_age':1})
        self.assertEqual(before,(old,new))
        proposal['same_house']=99
        self.assertEqual(report['assessment']['proposed_counts']['same_house'],1)
        self.assertNotIn('secret',str(report))
        self.assertNotIn('evaluator_payload',report)
        self.assertFalse(report['scientific_validity_established'])

    def test_original_history_validation(self):
        p=o.Resident('p',date(2000,1,1),o.Residence(o.DOMESTIC,'dw','c','s'))
        q=o.Resident('p',date(2000,1,1),o.Residence(o.DOMESTIC,'dw','c','other'))
        with self.assertRaises(ValueError):
            j.evaluate(o.Snapshot(date(2023,6,1),(p,)),o.Snapshot(date(2024,6,1),(q,)),counts(['same_house']))
        with self.assertRaises(ValueError):
            j.evaluate(o.Snapshot(date(2023,6,1),(p,)),o.Snapshot(date(2024,6,2),(p,)),counts(['same_house']))


if __name__=='__main__':unittest.main()
