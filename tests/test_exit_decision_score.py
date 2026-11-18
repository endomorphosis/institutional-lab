from fractions import Fraction as F
import unittest
from institutional_lab.exit_decision_score import score


class DecisionTests(unittest.TestCase):
    def test_ties_and_wrong_sides(self):
        r=score(3,4,gains=(2,3,4,5))
        self.assertEqual([x['forecast_action'] for x in r['points']],['retain','retain','extract_and_depart','extract_and_depart'])
        self.assertEqual([x['regret'] for x in r['points']],[0,0,0,0])
        self.assertEqual(r['uniform_gain_mean_regret'],F(1,12))
        self.assertEqual(score(2,4,gains=(3,))['points'][0]['regret'],1)
        self.assertEqual(score(4,2,gains=(3,))['points'][0]['regret'],1)

    def test_exact_piecewise_integration(self):
        # Integrate regret independently over intervals separated by both
        # thresholds. Regret is linear on each open interval: midpoint is exact.
        for predicted in range(7):
            for observed in range(7):
                cuts=sorted({F(0),F(6),F(predicted),F(observed)})
                integral=F(0)
                for lo,hi in zip(cuts,cuts[1:]):
                    gain=(lo+hi)/2;payoff=F(observed) if predicted>=gain else gain
                    integral+=(hi-lo)*(max(F(observed),gain)-payoff)
                r=score(predicted,observed)
                self.assertEqual(r['uniform_gain_mean_regret'],integral/6)
                self.assertEqual(score(6,observed)['uniform_gain_mean_regret'],r['always_retain_uniform_gain_mean_regret'])
                self.assertEqual(score(0,observed)['uniform_gain_mean_regret'],r['always_extract_uniform_gain_mean_regret'])

    def test_outcome_does_not_choose_action(self):
        left=score(F(5,2),0);right=score(F(5,2),6)
        self.assertEqual([x['forecast_action'] for x in left['points']],[x['forecast_action'] for x in right['points']])

    def test_invalid(self):
        for p,q,g,c in [(True,1,(0,1),6),(1.,1,(0,1),6),(1,7,(0,1),6),
                         (-1,1,(0,1),6),(1,1,(),6),(1,1,(1,1),6),(1,1,(2,1),6),
                         (1,1,(0,7),6),(0,0,(0,),0)]:
            with self.assertRaises(ValueError):score(p,q,g,gain_cap=c)
