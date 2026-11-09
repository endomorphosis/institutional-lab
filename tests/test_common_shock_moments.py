from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.common_shock_moments import survivor_count_moments

P=((F(1,2),F(1,3),F(1,6)),(F(1,3),F(1,6),F(1,2)),(F(1,6),F(1,2),F(1,3)))

def moments(law):
    mean=[sum(p*x[j] for x,p in law.items()) for j in range(3)]
    cov=[[sum(p*(x[j]-mean[j])*(x[k]-mean[k]) for x,p in law.items()) for k in range(3)] for j in range(3)]
    return mean,cov

class CommonMomentsTests(unittest.TestCase):
    def test_exhaustive_ticket_oracles(self):
        def state(origin,ticket):
            cumulative=F(0)
            for j,p in enumerate(P[origin]):
                cumulative+=p
                if F(2*ticket+1,12)<cumulative:return j
        for origins in product(range(3),repeat=3):
            counts=[origins.count(j) for j in range(3)]
            independent={}; common={}
            for tickets in product(range(6),repeat=3):
                states=[state(i,t) for i,t in zip(origins,tickets)]
                x=tuple(states.count(j) for j in range(3))
                independent[x]=independent.get(x,F(0))+F(1,216)
            for ticket in range(6):
                states=[state(i,ticket) for i in origins];x=tuple(states.count(j) for j in range(3))
                common[x]=common.get(x,F(0))+F(1,6)
            result=survivor_count_moments(counts,P)
            for key,law in [('independent',independent),('common',common)]:
                mean,cov=moments(law)
                self.assertEqual(list(map(F,result['expected_counts'])),mean)
                self.assertEqual([list(map(F,row)) for row in result[key+'_count_covariance']],cov)
            self.assertEqual({tuple(r['counts']):F(r['probability']) for r in result['common_count_distribution']},common)

    def test_scaling_and_boundaries(self):
        one=survivor_count_moments((1,0,0),P);hundred=survivor_count_moments((100,0,0),P)
        self.assertEqual(one['common_count_covariance'],one['independent_count_covariance'])
        for j,k in product(range(3),repeat=2):
            v=F(one['common_count_covariance'][j][k])
            self.assertEqual(F(hundred['common_count_covariance'][j][k]),10000*v)
            self.assertEqual(F(hundred['independent_count_covariance'][j][k]),100*v)
        for counts,matrix in [((0,0,0),P),((10,20,30),((1,0,0),(0,1,0),(0,0,1)))]:
            r=survivor_count_moments(counts,matrix)
            self.assertTrue(all(F(x)==0 for row in r['common_count_covariance'] for x in row))
        for counts in [(True,0,0),(-1,0,0),(101,0,0),(1,2),(1.,0,0)]:
            with self.assertRaises(ValueError):survivor_count_moments(counts,P)
        with self.assertRaises(ValueError):survivor_count_moments((1,0,0),((.5,.5,0),)*3)
