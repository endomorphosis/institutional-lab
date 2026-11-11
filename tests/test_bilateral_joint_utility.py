from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from institutional_lab.bilateral_joint_distribution import _forward_distribution
from institutional_lab.bilateral_joint_residents import solve_bilateral_joint_residents as solve
from institutional_lab.bilateral_joint_utility import (
    analyze_bilateral_joint_utility as analyze, _utility_distribution, _marginal_summary)
from validation.bilateral_joint_residents.run_checks import residents, evaluate as equilibria
from validation.bilateral_joint_distribution.run_checks import dependence_examples
from validation.bilateral_joint_utility.run_checks import evaluate


def enumerate_utilities(solution):
    """Unmerged path oracle, reconstructing realized allocation and net utility."""
    nodes = {n['id']: n for n in solution['nodes']}
    inputs = solution['inputs']
    people = sorted(inputs['residents'], key=lambda r: r['id'])
    joint = defaultdict(F)
    supports = [set() for _ in range(inputs['horizon']+1)]

    def visit(state, probability, utilities):
        node = nodes[state]
        elapsed = inputs['horizon']-node['remaining_periods']
        supports[elapsed].add((state, utilities))
        if not node['remaining_periods']:
            joint[(state, utilities)] += probability
            return
        p, q = map(F, node['owner_equilibrium']['second_action_probabilities'])
        for policy, owner_weight in zip(('RR', 'RX', 'XR', 'XX'),
                                       ((1-p)*(1-q), (1-p)*q, p*(1-q), p*q)):
            outcome = node['outcomes'][policy]
            a, b = map(F, outcome['resident_equilibrium']['second_action_probabilities'])
            for application, app_weight in zip(('SS', 'SA', 'AS', 'AA'),
                                               ((1-a)*(1-b), (1-a)*b, a*(1-b), a*b)):
                weight = probability*owner_weight*app_weight
                if not weight:
                    continue
                current = node['jurisdictions']
                admitted = set()
                for d in (0, 1):
                    queue = sorted((i for i in (0, 1) if application[i]=='A' and current[i]!=d),
                                   key=lambda i: people[i]['priority'])
                    admitted.update(queue[:inputs['admission_slots'][d]])
                locations = tuple(1-current[i] if i in admitted else current[i] for i in (0, 1))
                costs = tuple(F(people[i]['moving_cost']) if i in admitted else F(0) for i in (0, 1))
                funds = tuple(F(node['liquid_resources'][i])-costs[i] for i in (0, 1))
                successor = next(n for n in nodes.values() if n['remaining_periods']==node['remaining_periods']-1
                    and tuple(n['jurisdictions'])==locations and tuple(map(F, n['liquid_resources']))==funds)
                next_utilities = tuple(utilities[i]+F(inputs['resident_discount'])**elapsed*
                    (F(people[i]['utility'][locations[i]][policy[locations[i]]=='X'])-costs[i]) for i in (0, 1))
                visit(successor['id'], weight, next_utilities)

    visit(solution['root'], F(1), (F(0), F(0)))
    return joint, list(map(len, supports))


class JointUtilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solutions = equilibria()['scenarios']
        cls.solutions.update({name: solve(people, **args)
            for name, (people, args) in dependence_examples().items()})

    def check_replay(self, solution, alpha):
        report = _utility_distribution(solution, alpha)
        expected, supports = enumerate_utilities(solution)
        actual = {(r['terminal_state'], tuple(map(F, r['resident_discounted_utilities']))): F(r['probability'])
                  for r in report['joint_terminal_utility_distribution']}
        self.assertEqual(actual, expected)
        self.assertEqual(report['accumulated_utility_support_sizes'], supports)
        self.assertEqual(sum(actual.values()), 1)
        self.assertTrue(all(report['reconciliation'].values()))
        terminal = _forward_distribution(solution)
        self.assertEqual({r['state']: F(r['probability']) for r in report['terminal_state_probabilities']},
                         {r['state']: F(r['probability']) for r in terminal['terminal_states']})
        for i, summary in enumerate(report['resident_utility_summaries']):
            law = defaultdict(F)
            for (_, values), probability in expected.items():
                law[values[i]] += probability
            self.assertEqual({F(r['value']): F(r['probability']) for r in summary['distribution']}, law)
            mean = sum(p*x for x, p in law.items())
            self.assertEqual(F(summary['mean']), mean)
            self.assertEqual(F(summary['variance']), sum(p*(x-mean)**2 for x, p in law.items()))
            q = F(summary['lower_quantile'])
            below = sum(p for x, p in law.items() if x < q)
            self.assertLess(below, alpha)
            self.assertGreaterEqual(below+law[q], alpha)
            lower_mean = (sum(p*x for x, p in law.items() if x < q)+(alpha-below)*q)/alpha
            self.assertEqual(F(summary['lower_tail_mean']), lower_mean)
            self.assertLessEqual(F(summary['minimum']), lower_mean)
            self.assertLessEqual(lower_mean, q)
            self.assertLessEqual(lower_mean, mean)
            cumulative = F(0)
            for row in summary['distribution']:
                cumulative += F(row['probability'])
                self.assertEqual(F(row['cumulative_probability']), cumulative)
        means = [F(s['mean']) for s in report['resident_utility_summaries']]
        self.assertEqual(F(report['resident_utility_covariance']),
            sum(p*(u[0]-means[0])*(u[1]-means[1]) for (_, u), p in expected.items()))
        return report

    def test_all_retained_scenarios_and_tail_levels(self):
        for name, solution in self.solutions.items():
            for alpha in (F(1,10), F(1,2), F(1)):
                with self.subTest(name=name, alpha=alpha):
                    self.check_replay(solution, alpha)

    def test_same_terminal_state_conceals_distinct_path_utilities(self):
        report = self.check_replay(self.solutions['mixed_owners_scarce'], F(1,10))
        self.assertEqual(len(report['terminal_state_probabilities']), 2)
        self.assertEqual(len(report['joint_terminal_utility_distribution']), 4)
        rows = report['joint_terminal_utility_distribution']
        ending_together = [r for r in rows if r['jurisdictions']==[1,1]]
        self.assertEqual({tuple(r['liquid_resources']) for r in ending_together}, {('2','3')})
        self.assertEqual({tuple(r['resident_discounted_utilities']) for r in ending_together},
                         {('1','1'), ('3','2'), ('3','5')})
        first, second = report['resident_utility_summaries']
        self.assertEqual((first['mean'], first['lower_quantile'], first['lower_tail_mean']),
                         ('149/56','1','3/28'))
        self.assertEqual((second['mean'], second['lower_quantile'], second['lower_tail_mean']),
                         ('15/4','1','1'))
        self.assertEqual(report['resident_utility_covariance'], '209/224')

    def test_fractional_boundary_atom_and_equal_means_hide_risk(self):
        law = {F(-2): F(1,4), F(2): F(3,4)}
        self.assertEqual(_marginal_summary(law, F(1,2))['lower_tail_mean'], 0)
        self.assertEqual(_marginal_summary(law, F(1,4))['lower_quantile'], -2)
        self.assertEqual(_marginal_summary(law, F(1,8))['lower_tail_mean'], -2)
        self.assertEqual(_marginal_summary(law, F(1))['lower_tail_mean'], 1)
        constant = _marginal_summary({F(1): F(1)}, F(1,10))
        risky = _marginal_summary(law, F(1,10))
        self.assertEqual(constant['mean'], risky['mean'])
        self.assertNotEqual(constant['lower_tail_mean'], risky['lower_tail_mean'])

    def test_discount_zero_and_negative_utility(self):
        people, args = dependence_examples()['reachable_resident_mixing']
        for discount in (0, F(1,3), 1):
            report = self.check_replay(solve(people, **dict(args, resident_discount=discount)), F(1,10))
            if discount==0:
                self.assertEqual(report['accumulated_utility_support_sizes'][1:],
                                 [report['accumulated_utility_support_sizes'][1]]*3)
        negative = [dict(r, utility=((-4,-5),(-3,-6)), departure_allowed=False) for r in residents()]
        report = analyze(negative, horizon=2, admission_slots=(1,1), extraction_gains=(1,1), resident_discount=F(1,2))
        for summary in report['resident_utility_summaries']:
            self.assertEqual(summary['lower_tail_mean'], '-15/2')

    def test_zero_horizon_and_tail_mass_one(self):
        report = analyze(residents(), horizon=0, admission_slots=(0,0), extraction_gains=(0,0), tail_mass=1)
        self.assertEqual(report['accumulated_utility_support_sizes'], [1])
        for summary in report['resident_utility_summaries']:
            self.assertEqual(summary['distribution'], [dict(value='0', probability='1', cumulative_probability='1')])
            self.assertEqual(summary['lower_tail_mean'], summary['mean'])

    def test_bounded_randomized_independent_path_replay(self):
        rng = random.Random(71495)
        for case in range(75):
            people = residents(4)
            for r in people:
                utility=[]
                for _ in (0,1):
                    x=rng.randrange(-4,6); utility.append((x,x-rng.randrange(4)))
                r.update(origin=rng.randrange(2), utility=utility, moving_cost=rng.randrange(3),
                         owner_net_receipts=(rng.randrange(-3,5),rng.randrange(-3,5)))
            args = dict(horizon=case%5, admission_slots=(rng.randrange(3),rng.randrange(3)),
                        extraction_gains=(rng.randrange(4),rng.randrange(4)),
                        resident_discount=(0,F(1,2),1)[case%3], owner_discounts=(F(2,3),1))
            with self.subTest(case=case):
                self.check_replay(solve(people, **args), F(case%7+1,7))

    def test_input_guards_immutability_and_order(self):
        people = residents(); before = deepcopy(people); state = random.getstate()
        args = dict(horizon=2, admission_slots=(1,1), extraction_gains=(1,1))
        report = analyze(people, **args)
        self.assertEqual(report, analyze(list(reversed(people)), **args))
        self.assertEqual(people, before); self.assertEqual(random.getstate(), state)
        for bad in (True, '1/2', 0.5, 0, -1, F(11,10), F(1,2**513)):
            with self.subTest(tail_mass=bad), self.assertRaises(ValueError):
                analyze(people, tail_mass=bad, **args)
        for bad in (True, 5, -1, 1.0):
            with self.assertRaises(ValueError): analyze(people, **dict(args, horizon=bad))
        with self.assertRaises(ValueError): analyze([people[0]], **args)
        with self.assertRaises(ValueError):
            _marginal_summary({F(-(2**8190)):F(1,2), F(2**8190):F(1,2)}, F(1,2))
        self.assertFalse(report['empirical_data_used'])
        self.assertFalse(report['complete_dynamic_equilibrium_set'])
        self.assertFalse(report['whole_society_validated'])

    def test_saved_report_cli_and_output_guards(self):
        expected = evaluate()
        self.assertEqual(json.loads(Path('validation/bilateral_joint_utility/examples.json').read_text()), expected)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'report.json'
            command = [sys.executable, '-m', 'validation.bilateral_joint_utility.run_checks', '--output']
            result = subprocess.run(command+[str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(path.read_text()), expected)
            self.assertNotEqual(subprocess.run(command+[str(path)], capture_output=True).returncode, 0)
            link = Path(tmp)/'link.json'; link.symlink_to(Path(tmp)/'missing.json')
            self.assertNotEqual(subprocess.run(command+[str(link)], capture_output=True).returncode, 0)
            self.assertFalse((Path(tmp)/'missing.json').exists())
            for protected in ('empirical/_utility_forbidden.json', 'history/_utility_forbidden.json'):
                self.assertNotEqual(subprocess.run(command+[protected], capture_output=True).returncode, 0)
                self.assertFalse(Path(protected).exists())


if __name__ == '__main__':
    unittest.main()
