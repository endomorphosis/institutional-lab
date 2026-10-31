import unittest
from fractions import Fraction as F
from institutional_lab.institutional_stationarity import (
    OwnerGame, SCENARIOS, transitions, stationary, fixation, rare_mutation)


class ExactStationarityTests(unittest.TestCase):
    def test_rows_and_irreducibility(self):
        for game in SCENARIOS.values():
            for n in (2, 10, 20, 30):
                for mu in (F(0), F(1,1000), F(1,2), F(9,10)):
                    rows = transitions(game,n,mu)
                    for i, row in enumerate(rows):
                        self.assertEqual(sum(row), 1)
                        self.assertTrue(all(0 <= p <= 1 for p in row))
                        if mu > 0:
                            self.assertGreater(row[1], 0)
                            if i > 0: self.assertGreater(row[0], 0)
                            if i < n: self.assertGreater(row[2], 0)
                    self.assertEqual(rows[0][0], 0)
                    self.assertEqual(rows[n][2], 0)
                    if mu == 0:
                        self.assertEqual(rows[0][1],1)
                        self.assertEqual(rows[n][1],1)

    def test_stationarity_and_detailed_balance(self):
        for game in SCENARIOS.values():
            for n in (2, 20, 30):
                for mu in (F(1,100), F(1,1000)):
                    pi = stationary(game,n,mu)
                    rows = transitions(game,n,mu)
                    self.assertEqual(sum(pi),1)
                    self.assertTrue(all(p > 0 for p in pi))
                    for i in range(n+1):
                        incoming = pi[i]*rows[i][1]
                        if i > 0: incoming += pi[i-1]*rows[i-1][2]
                        if i < n: incoming += pi[i+1]*rows[i+1][0]
                        self.assertEqual(incoming,pi[i])
                        if i < n:
                            self.assertEqual(pi[i]*rows[i][2],pi[i+1]*rows[i+1][0])

    def test_neutral_fixation_and_harmonicity(self):
        for n in (2, 10, 20, 30):
            self.assertEqual(fixation(SCENARIOS['ties'],n),tuple(F(i,n) for i in range(n+1)))
            for game in SCENARIOS.values():
                fix = fixation(game,n)
                rows = transitions(game,n,0)
                for i in range(1,n):
                    down,stay,up = rows[i]
                    self.assertEqual(fix[i], down*fix[i-1]+stay*fix[i]+up*fix[i+1])
                rare = rare_mutation(game,n)
                self.assertTrue(0 < rare['all_H_weight'] < 1)
                self.assertEqual(rare['all_H_weight']+rare['all_D_weight'],1)

    def test_ess_and_ties(self):
        for name, expected in [('favorable_exit',(True,False)),('blocked_exit',(False,True)),
                               ('bistability',(True,True)),('ties',(False,False))]:
            result = SCENARIOS[name].deterministic()
            self.assertEqual((result['H_ESS'],result['D_ESS']),expected)
        self.assertTrue(SCENARIOS['ties'].deterministic()['neutral'])
        self.assertEqual(SCENARIOS['bistability'].deterministic()['interior'],
                         {'h_fraction': F(1,2),'stability':'unstable'})
        # Boundary equality invokes the second ESS condition.
        self.assertTrue(OwnerGame(S=2,B=1,lost_value=0).deterministic()['H_ESS'])
        self.assertTrue(OwnerGame(S=0,B=2,lost_value=0).deterministic()['D_ESS'])
        self.assertEqual(OwnerGame(B=3,lost_value=0).deterministic()['interior']['stability'],'stable')

    def test_rare_mutation_convergence(self):
        for game in SCENARIOS.values():
            expected = rare_mutation(game,20)['all_H_weight']
            pi = stationary(game,20,F(1,10**9))
            self.assertLess(abs(pi[-1]-expected),F(1,10**5))
            self.assertLess(sum(pi[1:-1]),F(1,10**5))

    def test_invalid_inputs(self):
        for mu in (-1,1,F(3,2)):
            with self.assertRaises(ValueError): transitions(OwnerGame(),20,mu)
        for n in (1,31,True,2.5):
            with self.assertRaises(ValueError): transitions(OwnerGame(),n,0)
        with self.assertRaises(ValueError): stationary(OwnerGame(),20,0)
        with self.assertRaises(TypeError): transitions(OwnerGame(),20,0.1)
        with self.assertRaises(ValueError): OwnerGame(L=-100)


if __name__ == '__main__': unittest.main()
