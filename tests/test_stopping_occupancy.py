from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.stopping_occupancy import audit
from institutional_lab.stopping_exit import solve

P=((F(4,5),F(1,10),F(1,10)),(F(1,5),F(3,5),F(1,5)),(F(1,10),F(1,5),F(7,10)))
Q=((F(1,2),F(1,2),0),(0,F(1,2),F(1,2)),(F(1,2),0,F(1,2)))
INITIAL=(F(1,2),F(1,3),F(1,6))


class OccupancyTests(unittest.TestCase):
    def test_explicit_trajectory_cashflows(self):
        path=(P,Q,P);receipts=(6,1,2);discount=F(19,20);gain=4
        for bits in product(('retain','extract'),repeat=3):
            policy=(bits,tuple(reversed(bits)),bits)
            result=audit(path,receipts,gain,policy,INITIAL,discount=discount)
            value=F(0);terminal=F(0);stops=[F(0)]*3;opening=[[F(0)]*3 for _ in range(3)]
            def visit(time,state,mass,payoff):
                nonlocal value,terminal
                if time==3:
                    value+=mass*payoff;terminal+=mass;return
                opening[time][state]+=mass
                if policy[2-time][state]=='extract':
                    value+=mass*(payoff+discount**time*gain);stops[time]+=mass;return
                for target,p in enumerate(path[time][state]):
                    visit(time+1,target,mass*p,payoff+discount**(time+1)*receipts[target])
            for s,m in enumerate(INITIAL):visit(0,s,m,F(0))
            self.assertEqual(result['value'],value)
            self.assertEqual(result['terminal_unextracted_mass'],terminal)
            self.assertEqual([sum(l['extracted_mass']) for l in result['layers']],stops)
            self.assertEqual([list(l['opening_mass']) for l in result['layers']],opening)

    def test_unvisited_bad_action_and_ties(self):
        identity=((1,0,0),(0,1,0),(0,0,1))
        result=audit((identity,),(6,1,2),3,(('retain','retain','retain'),),(1,0,0),discount=1)
        self.assertEqual(result['regret'],0)
        self.assertGreater(result['layers'][0]['one_step_hindsight_gaps'][1],0)
        self.assertEqual(result['layers'][0]['positive_gap_mass'],0)
        tie=audit((identity,),(3,3,3),3,(('extract',)*3,),(1,0,0),discount=1)
        self.assertEqual(tie['layers'][0]['disagreeing_mass'],1)
        self.assertEqual(tie['layers'][0]['positive_gap_mass'],0)

    def test_terminal_mass_and_discount_zero(self):
        r=audit((P,Q),(6,1,2),4,(('retain',)*3,)*2,INITIAL)
        self.assertEqual(r['terminal_unextracted_mass'],1);self.assertEqual(r['discounted_extraction'],0)
        r=audit((P,Q),(6,1,2),4,(('extract',)*3,)*2,INITIAL)
        self.assertEqual(r['discounted_extraction'],4);self.assertEqual(r['discounted_receipts'],0)
        self.assertEqual(sum(r['layers'][1]['opening_mass']),0)
        r=audit((P,Q),(6,1,2),4,(('retain',)*3,)*2,INITIAL,discount=0)
        self.assertEqual(r['value'],0);self.assertEqual(r['regret'],4)

    def test_invalid(self):
        for initial in ((0,0,0),(1,1,0),(True,0,0),(1,0)):
            with self.assertRaises(ValueError):audit((P,),(6,1,2),3,(('retain',)*3,),initial)
        with self.assertRaises(ValueError):audit((P,),(6,1,2),3,(('invalid',)*3,),INITIAL)


    def test_uniform_preterminal_wait_condition(self):
        # This guarantee is row/radius independent, not learned from target data.
        for gain in range(20):
            for radius in (0,F(1,10),1):
                result=solve(P,(6,1,2),gain,horizon=4,radius=radius)
                self.assertGreaterEqual(F(19,20)*(1+gain)-gain,0)
                for layer in result['layers'][1:]:
                    self.assertEqual(layer['actions'],('retain',)*3)
        # Beyond the sufficient bound early extraction is possible, not required.
        identity=((1,0,0),(0,1,0),(0,0,1))
        result=solve(identity,(1,1,1),20,horizon=2)
        self.assertEqual(result['layers'][1]['actions'],('extract',)*3)
