from datetime import date
from fractions import Fraction as F
from itertools import product
import unittest
from empirical.residential_mobility import observe as o, endpoint_bounds as b

A=o.Residence(o.DOMESTIC,'a','c1','s1')
B=o.Residence(o.DOMESTIC,'b','c1','s1')
C=o.Residence(o.DOMESTIC,'c','c2','s1')
D=o.Residence(o.DOMESTIC,'d','c1','s2')
X=o.Residence('foreign_country','x')
BIRTH=date(2000,1,1)


def pair(old, new, coverage='households_only'):
    return o.Snapshot(date(2023,6,1),tuple(old),coverage),o.Snapshot(date(2024,6,1),tuple(new),coverage)


def resident(name,where,birth=BIRTH,alive=True):return o.Resident(name,birth,where,alive)


class EndpointBoundsTests(unittest.TestCase):
    def test_every_complete_pair_survives_all_domestic_field_erasures(self):
        for old,current in product((A,B,C,D,X),(A,B,C,D)):
            category=o.classify(old,current)
            for m,n in product(product((False,True),repeat=3),repeat=2):
                def erase(r,mask):
                    fields=(r.dwelling,r.county,r.state)
                    return o.Residence(r.region,*(v if keep else None for v,keep in zip(fields,mask)))
                p,q=erase(old,m),erase(current,n)
                self.assertIn(category,b.feasible_categories(p,q))
            self.assertIn(category,b.feasible_categories(None,current))
            self.assertIn(category,b.feasible_categories(o.Residence(None),current))

    def test_missing_history_retained_in_denominator(self):
        old=[resident('fixed',A),resident('move',A)]
        new=[resident('fixed',A),resident('move',B),resident('missing',C)]
        r=b.bounds(*pair(old,new));p=r['pooled']
        self.assertEqual(p['eligible_person_observations'],3)
        self.assertEqual(p['ambiguous_person_observations'],1)
        self.assertEqual(p['changed_residence_bounds']['lower_share_exact'],'1/3')
        self.assertEqual(p['changed_residence_bounds']['upper_share_exact'],'2/3')
        self.assertEqual(r['original_observation']['counted_person_observations'],2)
        self.assertEqual(r['original_observation']['unresolved']['missing_prior_residence'],1)

    def test_partial_geography_can_identify_category_without_dwelling(self):
        p=o.Residence(o.DOMESTIC,None,None,'s1');q=o.Residence(o.DOMESTIC,None,None,'s2')
        r=b.bounds(*pair([resident('p',p)],[resident('p',q)]))
        self.assertEqual(r['pooled']['category_bounds']['different_state']['lower_share_exact'],'1')
        self.assertEqual(r['original_observation']['unresolved']['unknown_endpoint'],1)
        self.assertEqual(r['original_observation']['counted_person_observations'],0)

    def test_same_county_and_distinct_dwelling_restrictions(self):
        self.assertEqual(b.feasible_categories(A,B),('within_county',))
        self.assertEqual(b.feasible_categories(A,C),('different_county_same_state',))
        self.assertEqual(b.feasible_categories(A,D),('different_state',))
        self.assertEqual(b.feasible_categories(X,A),('from_abroad',))
        self.assertEqual(b.feasible_categories(A,A),('same_house',))
        self.assertNotIn('same_house',b.feasible_categories(o.Residence(o.DOMESTIC,'a'),o.Residence(o.DOMESTIC,'b')))
        self.assertEqual(b.feasible_categories(o.Residence(o.DOMESTIC,None,'c1','s1'),o.Residence(o.DOMESTIC,None,'c1','s1')),('same_house','within_county'))

    def test_unknown_cohort_and_exclusions_explicit(self):
        current=[resident('region',o.Residence(None)),resident('age',A,None),
                 resident('infant',A,date(2024,1,1)),resident('dead',A,alive=False),resident('abroad',X)]
        r=b.bounds(*pair([],current))
        self.assertEqual(r['unassigned_potential_cohort_members'],{'unknown_current_region':1,'unknown_age':1})
        self.assertEqual(r['pooled']['eligible_person_observations'],0)
        self.assertIsNone(r['pooled']['changed_residence_bounds']['lower_share_exact'])
        self.assertEqual(r['original_observation']['excluded'],{'dead':1,'outside_domestic_universe':1,'under_one':1})

    def test_fully_observed_intervals_collapse_and_no_ids_exported(self):
        prior=[resident(str(i),A) for i in range(4)]+[resident('4',X)]
        current=[resident(str(i),r) for i,r in enumerate((A,B,C,D,A))]
        r=b.bounds(*pair(prior,current,'household_and_group_quarters'))
        for interval in r['pooled']['category_bounds'].values():
            self.assertEqual(interval['lower_share_exact'],'1/5')
            self.assertEqual(interval['upper_share_exact'],'1/5')
        self.assertEqual(r['pooled']['changed_residence_bounds']['lower_share_exact'],'4/5')
        self.assertNotIn('evaluator_payload',r)
        self.assertEqual(r['original_observation'],o.observe_year_apart(*pair(prior,current,'household_and_group_quarters')))

    def test_existing_identity_and_date_checks_preserved(self):
        with self.assertRaisesRegex(ValueError,'geography'):
            b.bounds(*pair([resident('p',A)],[resident('p',o.Residence(o.DOMESTIC,'a','c1','s2'))]))
        with self.assertRaisesRegex(ValueError,'birth date changed'):
            b.bounds(*pair([resident('p',A)],[resident('p',A,date(1999,1,1))]))
        for bad in (1,'unknown'):
            with self.assertRaises(ValueError):b.feasible_categories(bad,A)
        with self.assertRaises(ValueError):b.feasible_categories(A,X)

    def test_bounds_cover_each_missing_person_completion(self):
        old=[resident('fixed',A)];new=[resident('fixed',A),resident('missing',A)]
        partial=b.bounds(*pair(old,new))['pooled']
        for endpoint in (A,B,C,D,X):
            full=b.bounds(*pair(old+[resident('missing',endpoint)],new))['pooled']
            for category,interval in full['category_bounds'].items():
                actual=F(interval['lower_share_exact']);bound=partial['category_bounds'][category]
                self.assertLessEqual(F(bound['lower_share_exact']),actual)
                self.assertGreaterEqual(F(bound['upper_share_exact']),actual)
