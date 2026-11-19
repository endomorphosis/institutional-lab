from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations,product
import json
from pathlib import Path
import unittest
from institutional_lab.joint_admission_policy import compare
from institutional_lab.joint_admission_examples import evaluate


class PolicyTests(unittest.TestCase):
    def test_small_graphs_against_recursive_priority_lottery(self):
        for masks in product(range(4),repeat=3):
            rows=[dict(id=str(i),loss=(-3,2,8)[i],destinations=[d for j,d in enumerate(('A','B')) if masks[i] & (1<<j)]) for i in range(3)]
            prefs={r['id']:list(reversed(r['destinations'])) for r in rows};caps={'A':1,'B':1}
            result=compare(rows,caps,prefs,['2','0','1'],gain=3)
            outcomes={};marginals={r['id']:F(0) for r in rows}
            def visit(remaining,available,admitted,prob):
                if not remaining:
                    key=(len(admitted),sum(rows[int(i)]['loss'] for i in admitted))
                    outcomes[key]=outcomes.get(key,F(0))+prob
                    for i in admitted:marginals[i]+=prob
                    return
                for i in remaining:
                    destination=next((d for d in prefs[i] if available[d]>0),None)
                    new=dict(available)
                    if destination is not None:new[destination]-=1
                    visit([x for x in remaining if x!=i],new,admitted+([] if destination is None else [i]),prob/len(remaining))
            visit(['0','1','2'],caps,[],F(1))
            self.assertEqual(outcomes,{(r['count'],r['loss']):r['probability'] for r in result['random_priority']['distribution']})
            self.assertEqual(marginals,result['random_priority']['admission_probabilities'])
            self.assertEqual(sum(outcomes.values(),F(0)),1)

    def test_priority_preferences_and_information_distinction(self):
        result=evaluate();cases={r['name']:r for r in result['cases']}
        gap=cases['rerouting_gap']
        self.assertEqual(gap['feasible_certificate']['maximum_exit_count'],2)
        self.assertEqual(gap['fixed_priority']['count'],1)
        self.assertEqual(F(gap['random_priority']['expected_count']),F(3,2))
        self.assertEqual(F(gap['random_priority']['probability_below_maximum_count']),F(1,2))
        self.assertFalse(gap['random_priority']['ex_ante_weak_restraint'])
        self.assertTrue(cases['preferences_remove_gap']['random_priority']['ex_ante_weak_restraint'])
        split=cases['expected_not_every_draw']['random_priority']
        self.assertTrue(split['ex_ante_weak_restraint'])
        self.assertEqual(F(split['probability_weak_restraint']),F(1,2))

    def test_input_order_invariance_and_preservation(self):
        rows=[dict(id='a',loss=4,destinations=['A','B']),dict(id='b',loss=-2,destinations=['A'])]
        caps={'A':1,'B':1};prefs={'a':['A','B'],'b':['A']};priority=['b','a']
        saved=deepcopy((rows,caps,prefs,priority));one=compare(rows,caps,prefs,priority,gain=1)
        self.assertEqual((rows,caps,prefs,priority),saved)
        self.assertEqual(one,compare(list(reversed(rows)),dict(reversed(list(caps.items()))),prefs,priority,gain=1))

    def test_eight_residents_and_empty(self):
        rows=[dict(id=str(i),loss=i-4,destinations=['A']) for i in range(8)]
        result=compare(rows,{'A':3},{r['id']:['A'] for r in rows},[r['id'] for r in rows],gain=0)
        self.assertEqual(result['random_priority']['total_orders'],40320)
        self.assertTrue(all(p==F(3,8) for p in result['random_priority']['admission_probabilities'].values()))
        empty=compare([],{'A':1},{},[],gain=0)
        self.assertEqual(empty['random_priority']['total_orders'],1)
        self.assertEqual(empty['random_priority']['expected_count'],0)
        self.assertTrue(empty['random_priority']['ex_ante_weak_restraint'])

    def test_invalid(self):
        rows=[dict(id='a',loss=1,destinations=['A'])]
        for prefs,priority,gain in (({},['a'],1),({'a':[]},['a'],1),({'a':['A','A']},['a'],1),
                                    ({'a':['A']},[],1),({'a':['A']},['a'],True)):
            with self.assertRaises(ValueError):compare(rows,{'A':1},prefs,priority,gain=gain)
        rows=[dict(id=str(i),loss=1,destinations=['A']) for i in range(9)]
        with self.assertRaises(ValueError):compare(rows,{'A':1},{r['id']:['A'] for r in rows},[r['id'] for r in rows],gain=1)

    def test_retained(self):
        self.assertEqual(evaluate(),json.loads((Path(__file__).resolve().parents[1]/'validation/joint_admission_policy/report.json').read_text()))
