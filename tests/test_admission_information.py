from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest
from institutional_lab.admission_information import information_value,evaluate

class InformationTests(unittest.TestCase):
    def test_all_conditional_policies(self):
        for losses in product(range(-2,3),repeat=3):
            for weights in ((1,1,1),(0,2,3),(4,0,0)):
                draws=list(zip(weights,losses));mass=sum(weights)
                r=information_value(draws,0)
                values=[F(sum(w*(-loss)*a for (w,loss),a in zip(draws,actions)),mass)
                        for actions in product((0,1),repeat=3)]
                self.assertEqual(r['after_value'],max(values))
                self.assertEqual(r['before_value'],max(values[0],values[-1]))
                self.assertEqual(r['information_value'],max(values)-max(values[0],values[-1]))
                self.assertEqual(r['strict_value'],any(w and loss<0 for w,loss in draws) and any(w and loss>0 for w,loss in draws))
    def test_ties_degenerate_and_scaling(self):
        self.assertEqual(information_value([(0,-9),(2,3)],3)['common_weak_optimal_action'],'either')
        self.assertEqual(information_value([(3,-2)],0)['information_value'],0)
        self.assertEqual(information_value([(1,2),(1,10)],5)['information_value'],F(3,2))
        a=information_value([(1,2),(3,10)],5);b=information_value([(2,2),(6,10)],5)
        for key in a:
            if key!='total_weight':self.assertEqual(a[key],b[key])
    def test_invalid(self):
        for draws,gain in (([],0),([(0,2)],0),([(-1,2)],0),([(True,2)],0),([(1,2)],True)):
            with self.assertRaises(ValueError):information_value(draws,gain)
    def test_retained(self):
        self.assertEqual(evaluate(),json.loads((Path(__file__).resolve().parents[1]/'validation/admission_information/report.json').read_text()))
