from datetime import date
from fractions import Fraction as F
from itertools import product
import unittest
from empirical.residential_mobility import observe as o, endpoint_bounds as e, roster_bounds as r
from empirical.tests.test_endpoint_bounds import A,B,C,D,X,pair,resident


class RosterBoundsTests(unittest.TestCase):
    def test_all_small_binary_membership_completions(self):
        # Enumerate optional nonmembers, eligible non-events and eligible events.
        for known in range(4):
            for optional in range(4):
                for low in range(known+1):
                    for high in range(low,known+1):
                        got=r.expand_interval({'lower_count':low,'upper_count':high},known,optional)
                        actual=[]
                        for count in range(low,high+1):
                            for completion in product((None,0,1),repeat=optional):
                                den=known+sum(x is not None for x in completion)
                                if den:actual.append(F(count+sum(x==1 for x in completion),den))
                        if actual:
                            self.assertEqual(F(got['lower_share_exact']),min(actual))
                            self.assertEqual(F(got['upper_share_exact']),max(actual))
                        else:self.assertEqual(got,{'lower_share_exact':None,'upper_share_exact':None})

    def test_unknown_member_widens_conditional_bounds(self):
        old=[resident('fixed',A),resident('move',A)]
        new=[resident('fixed',A),resident('move',B),resident('history',C),resident('region',o.Residence(None))]
        result=r.bounds(*pair(old,new))
        self.assertEqual(result['cohort_size'],{'minimum':3,'maximum':4,'empty_completion_possible':False,'nonempty_completion_possible':True})
        self.assertEqual(result['changed_residence_share_bounds'],{'lower_share_exact':'1/4','upper_share_exact':'3/4'})
        self.assertEqual(result['conditional_endpoint_bounds'],e.bounds(*pair(old,new)))
        self.assertNotIn('evaluator_payload',result)

    def test_partition_handles_overlapping_unknowns_and_known_infants(self):
        new=[resident('region',o.Residence(None)),resident('age',A,None),
             resident('both',o.Residence(None),None),
             resident('infant-region',o.Residence(None),date(2024,1,1)),
             resident('abroad-age',X,None),resident('dead',o.Residence(None),None,False)]
        result=r.bounds(*pair([],new))
        self.assertEqual(result['optional_members'],{'unknown_region_only':1,'unknown_age_only':1,'unknown_region_and_age':1})
        self.assertEqual(result['definitely_excluded'],{'dead':1,'known_abroad':1,'known_under_one':1})
        self.assertEqual(result['cohort_size'],{'minimum':0,'maximum':3,'empty_completion_possible':True,'nonempty_completion_possible':True})
        self.assertEqual(result['changed_residence_share_bounds'],{'lower_share_exact':'0','upper_share_exact':'1'})

    def test_no_possible_cohort_means_undefined_shares(self):
        result=r.bounds(*pair([],[resident('dead',A,alive=False)]))
        self.assertFalse(result['cohort_size']['nonempty_completion_possible'])
        self.assertIsNone(result['changed_residence_share_bounds']['lower_share_exact'])
        self.assertIsNone(result['changed_residence_share_bounds']['upper_share_exact'])

    def test_no_optional_members_preserves_original_intervals(self):
        old=[resident('p',A)];new=[resident('p',B),resident('q',C)]
        result=r.bounds(*pair(old,new));conditional=result['conditional_endpoint_bounds']['pooled']
        for cat,interval in result['category_share_bounds'].items():
            for key in interval:self.assertEqual(interval[key],conditional['category_bounds'][cat][key])

    def test_full_completions_are_covered_for_each_category(self):
        old=[resident('fixed',A),resident('unknown',B,birth=None)]
        new=[resident('fixed',A),resident('unknown',o.Residence(None),birth=None)]
        result=r.bounds(*pair(old,new))
        for current in (A,B,C,D,X):
            # Fill the unknown birthday consistently in both recorded waves.
            # A recorded prior resident cannot complete as an unborn infant.
            birth=date(2000,1,1)
            prior=[resident('fixed',A),resident('unknown',B,birth)]
            completed=r.bounds(*pair(prior,[resident('fixed',A),resident('unknown',current,birth)]))
            for cat,interval in completed['category_share_bounds'].items():
                value=F(interval['lower_share_exact']);bound=result['category_share_bounds'][cat]
                self.assertLessEqual(F(bound['lower_share_exact']),value)
                self.assertGreaterEqual(F(bound['upper_share_exact']),value)

    def test_invalid_counts_rejected(self):
        for n,u in ((-1,1),(1,-1),(True,1),(1,1.0)):
            with self.assertRaises(ValueError):r.expand_interval({'lower_count':0,'upper_count':0},n,u)
        for low,high in ((-1,0),(2,1),(0,2),(True,1)):
            with self.assertRaises(ValueError):r.expand_interval({'lower_count':low,'upper_count':high},1,1)

    def test_history_validation_preserved(self):
        with self.assertRaisesRegex(ValueError,'geography'):
            r.bounds(*pair([resident('p',A)],[resident('p',o.Residence(o.DOMESTIC,'a','c1','s2'))]))
