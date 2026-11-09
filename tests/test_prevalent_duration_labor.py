from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.duration_labor import duration_labor
from institutional_lab.prevalent_duration_labor import prevalent_duration_labor


class PrevalentDurationLaborTests(unittest.TestCase):
    def test_degenerate_age_one_reduces_to_original(self):
        m = ((F(1,2),F(1,3),F(1,6)), (F(1,4),F(1,2),F(1,4)), (F(1,3),F(1,3),F(1,3)))
        for s in 'EUN':
            for h in (0, 1, 5, 12):
                old = duration_labor(s, (m,)*12, h)
                new = prevalent_duration_labor(s, (1,), (m,)*12, h)
                for field in ('history', 'endpoint_shares', 'expected_state_periods'):
                    self.assertEqual(new[field], old[field])

    def test_mixture_against_independent_path_enumeration(self):
        m1 = ((F(1,2),F(1,2),0), (F(1,3),F(1,3),F(1,3)), (0,F(1,4),F(3,4)))
        m2 = ((F(1,3),F(2,3),0), (F(1,2),F(1,4),F(1,4)), (F(1,2),0,F(1,2)))
        ms = (m1, m2, m1, m2, m1, m2)
        weights = (F(1,4), F(1,2), F(1,4)); h = 4
        for origin in range(3):
            result = prevalent_duration_labor('EUN'[origin], weights, ms, h)
            joint = {}; occ = [F(0)]*3; survival = F(0)
            for initial_age, weight in enumerate(weights, 1):
                for tail in product(range(3), repeat=h):
                    path = (origin,)+tail; age = initial_age; p = weight
                    for a, b in zip(path, path[1:]):
                        p *= ms[age-1][a][b]
                        age = age+1 if a == b else 1
                    joint[(path[-1], age)] = joint.get((path[-1], age), F(0)) + p
                    for state in range(3):
                        occ[state] += p * sum(x == state for x in path[:-1])
                    if all(x == origin for x in path): survival += p
            actual = {('EUN'.index(x['state']),x['consecutive_periods']):F(x['mass']) for x in result['history'][-1]['state_age_mass']}
            self.assertEqual(actual, {k:v for k,v in joint.items() if v})
            self.assertEqual(list(map(F,result['expected_state_periods'])), occ)
            self.assertEqual(F(result['history'][-1]['uninterrupted_initial_state']), survival)

    def test_first_exit_destinations_against_all_paths_each_step(self):
        # Age- and state-specific transitions include exits, returns and repeat exits.
        m1 = ((F(1,2),F(1,2),0), (F(1,3),F(1,3),F(1,3)), (0,F(1,4),F(3,4)))
        m2 = ((F(1,3),F(2,3),0), (F(1,2),F(1,4),F(1,4)), (F(1,2),0,F(1,2)))
        matrices = (m1, m2, m1, m2, m1, m2)
        weights = (F(1,4), F(1,2), F(1,4))
        for origin in range(3):
            out = prevalent_duration_labor('EUN'[origin], weights, matrices, 4)
            previous_survival = F(1)
            for t, entry in enumerate(out['first_exit_history'], 1):
                exits = [F(0)] * 3; cumulative = [F(0)] * 3; survivor = F(0)
                destination_endpoint = [[F(0)] * 3 for _ in range(3)]
                uninterrupted_destination = [F(0)] * 3
                joint = {}; occ = [F(0)] * 3
                for initial_age, weight in enumerate(weights, 1):
                    for tail in product(range(3), repeat=t):
                        path = (origin,) + tail; age = initial_age; p = weight
                        for a, b in zip(path, path[1:]):
                            p *= matrices[age-1][a][b]
                            age = age+1 if a == b else 1
                        first = next((i for i, state in enumerate(path[1:], 1) if state != origin), None)
                        if first is None: survivor += p
                        else:
                            cumulative[path[first]] += p
                            destination_endpoint[path[first]][path[-1]] += p
                            if all(state == path[first] for state in path[first:]):
                                uninterrupted_destination[path[first]] += p
                            if first == t: exits[path[first]] += p
                        joint[(path[-1], age)] = joint.get((path[-1], age), F(0)) + p
                        for state in range(3): occ[state] += p * sum(x == state for x in path[:-1])
                self.assertEqual(list(map(F, entry['destination_mass'])), exits)
                self.assertEqual(list(map(F, entry['cumulative_destination_mass'])), cumulative)
                actual_endpoint = [list(map(F, row)) for row in entry['destination_endpoint_mass']]
                self.assertEqual(actual_endpoint, destination_endpoint)
                self.assertEqual(list(map(F, entry['uninterrupted_first_destination_mass'])),
                                 uninterrupted_destination)
                self.assertEqual([F(x) if x is not None else None
                                  for x in entry['conditional_uninterrupted_first_destination']],
                                 [value / total if total else None
                                  for value, total in zip(uninterrupted_destination, cumulative)])
                conditional = entry['conditional_endpoint_shares_by_destination']
                self.assertEqual([list(map(F, row)) if row is not None else None for row in conditional],
                                 [[value / total for value in row] if total else None
                                  for row, total in zip(destination_endpoint, cumulative)])
                self.assertEqual([sum(row) for row in actual_endpoint], cumulative)
                self.assertEqual([sum(row[s] for row in actual_endpoint)
                                  + (survivor if s == origin else 0) for s in range(3)],
                                 list(map(F, out['history'][t-1]['state_shares'])))
                self.assertEqual(F(entry['uninterrupted_initial_state']), survivor)
                self.assertEqual(F(entry['at_risk_mass']), previous_survival)
                expected_hazards = [v / previous_survival for v in exits] if previous_survival else None
                actual_hazards = entry['conditional_destination_hazards']
                self.assertEqual(list(map(F, actual_hazards)) if actual_hazards is not None else None,
                                 expected_hazards)
                if previous_survival:
                    self.assertEqual(sum(expected_hazards), 1 - survivor / previous_survival)
                previous_survival = survivor
                self.assertEqual(sum(cumulative) + survivor, 1)
                state_age = out['history'][t-1]['state_age_mass']
                actual = {('EUN'.index(x['state']),x['consecutive_periods']):F(x['mass']) for x in state_age}
                self.assertEqual(actual, {k:v for k,v in joint.items() if v})
                prefix = prevalent_duration_labor('EUN'[origin], weights, matrices, t)
                self.assertEqual(list(map(F, prefix['expected_state_periods'])), occ)

    def test_fixed_entry_destination_cohorts_against_paths(self):
        m1 = ((F(1,2),F(1,2),0), (F(1,3),F(1,3),F(1,3)), (0,F(1,4),F(3,4)))
        m2 = ((F(1,3),F(2,3),0), (F(1,2),F(1,4),F(1,4)), (F(1,2),0,F(1,2)))
        matrices = (m1, m2, m1, m2, m1, m2)
        weights = (F(1,4), F(1,2), F(1,4))
        for origin in range(3):
            result = prevalent_duration_labor('EUN'[origin], weights, matrices, 4)
            previous = {}
            for t, entry in enumerate(result['first_exit_history'], 1):
                entrants = [[F(0)]*3 for _ in range(t)]
                survivors = [[F(0)]*3 for _ in range(t)]
                for initial_age, weight in enumerate(weights, 1):
                    for tail in product(range(3), repeat=t):
                        path = (origin,) + tail
                        age, probability = initial_age, weight
                        for source, destination in zip(path, path[1:]):
                            probability *= matrices[age-1][source][destination]
                            age = age + 1 if source == destination else 1
                        first = next((i for i in range(1, t+1) if path[i] != origin), None)
                        if first is not None:
                            d = path[first]
                            entrants[first-1][d] += probability
                            if all(x == d for x in path[first:]):
                                survivors[first-1][d] += probability
                cohorts = entry['first_destination_spell_cohorts']
                self.assertEqual(len(cohorts), t)
                for k, cohort in enumerate(cohorts, 1):
                    self.assertEqual((cohort['entry_step'], cohort['spell_age']), (k, t-k+1))
                    self.assertEqual(list(map(F, cohort['destination_mass'])), entrants[k-1])
                    self.assertEqual(list(map(F, cohort['uninterrupted_mass'])), survivors[k-1])
                    expected = [survivors[k-1][d] / entrants[k-1][d]
                                if entrants[k-1][d] else None for d in range(3)]
                    actual = [F(x) if x is not None else None for x in cohort['conditional_survival']]
                    self.assertEqual(actual, expected)
                    for d in range(3):
                        if actual[d] is not None:
                            if k == t:
                                self.assertEqual(actual[d], 1)
                            else:
                                self.assertLessEqual(actual[d], previous[(k, d)])
                            previous[(k, d)] = actual[d]
                self.assertEqual([sum(F(c['uninterrupted_mass'][d]) for c in cohorts)
                                  for d in range(3)],
                                 list(map(F, entry['uninterrupted_first_destination_mass'])))

    def test_cohort_competing_exits_against_paths(self):
        a = ((F(1,4),F(1,2),F(1,4)), (F(1,2),F(1,2),0), (0,0,1))
        b = ((F(3,4),0,F(1,4)), (F(1,2),F(1,2),0), (0,1,0))
        matrices = (a,b,a,b,a,b)
        weights = (F(1,4), F(1,2), F(1,4))
        for origin in range(3):
            out = prevalent_duration_labor('EUN'[origin], weights, matrices, 4)
            for t, record in enumerate(out['first_exit_history'], 1):
                for k, cohort in enumerate(record['first_destination_spell_cohorts'], 1):
                    entrants = [F(0)]*3
                    risks = [F(0)]*3
                    survivors = [F(0)]*3
                    exits = [[F(0)]*3 for _ in range(3)]
                    cumulative = [[F(0)]*3 for _ in range(3)]
                    for age0, weight in enumerate(weights, 1):
                        for tail in product(range(3), repeat=t):
                            path = (origin,) + tail
                            age, p = age0, weight
                            for source, dest in zip(path, path[1:]):
                                p *= matrices[age-1][source][dest]
                                age = age+1 if source == dest else 1
                            first = next((i for i in range(1,t+1) if path[i] != origin), None)
                            if first != k:
                                continue
                            d = path[k]
                            entrants[d] += p
                            end = next((i for i in range(k+1,t+1) if path[i] != d), None)
                            if end is None:
                                survivors[d] += p
                            else:
                                cumulative[d][path[end]] += p
                            if k < t and (end is None or end == t):
                                risks[d] += p
                            if end == t:
                                exits[d][path[end]] += p
                    self.assertEqual(list(map(F, cohort['destination_mass'])), entrants)
                    self.assertEqual(list(map(F, cohort['uninterrupted_mass'])), survivors)
                    self.assertEqual(list(map(F, cohort['pre_transition_risk_mass'])), risks)
                    self.assertEqual([list(map(F,row)) for row in cohort['exit_mass']], exits)
                    self.assertEqual([list(map(F,row)) for row in cohort['cumulative_exit_mass']], cumulative)
                    for d in range(3):
                        hazard = cohort['conditional_exit_hazards'][d]
                        incidence = cohort['conditional_cumulative_exit_incidence'][d]
                        self.assertEqual([F(x) for x in hazard] if hazard is not None else None,
                                         [x/risks[d] for x in exits[d]] if risks[d] else None)
                        self.assertEqual([F(x) for x in incidence] if incidence is not None else None,
                                         [x/entrants[d] for x in cumulative[d]] if entrants[d] else None)

    def test_cohort_hazards_separate_changing_risk_composition(self):
        a = ((F(1,4),F(1,2),F(1,4)), (F(1,2),F(1,2),0), (0,0,1))
        b = ((F(3,4),0,F(1,4)), (F(1,2),F(1,2),0), (0,0,1))
        entry = prevalent_duration_labor('U', (1,), (a,b,a), 3)['first_exit_history'][-1]
        c1, c2, c3 = entry['first_destination_spell_cohorts']
        self.assertEqual([c['pre_transition_risk_mass'][0] for c in (c1,c2,c3)], ['1/8','1/4','0'])
        self.assertEqual([c['conditional_exit_hazards'][0] for c in (c1,c2,c3)],
                         [['0','0','1/4'], ['0','1/2','1/4'], None])
        self.assertEqual(entry['conditional_first_destination_spell_exit_hazards'][0],
                         ['0','1/3','1/4'])
        self.assertEqual(c3['conditional_cumulative_exit_incidence'][0], ['0','0','0'])

    def test_extinct_cohort_retains_incidence_but_has_no_risk(self):
        cycle = ((0,0,1), (1,0,0), (0,1,0))
        c = prevalent_duration_labor('U', (1,), (cycle,)*4, 4)['first_exit_history'][-1]['first_destination_spell_cohorts'][0]
        self.assertIsNone(c['conditional_exit_hazards'][0])
        self.assertEqual(c['conditional_cumulative_exit_incidence'][0], ['0','0','1'])
        self.assertEqual(c['uninterrupted_mass'][0], '0')
        self.assertIsNone(c['conditional_cumulative_exit_incidence'][1])

    def test_fixed_cohort_mixture_uses_entry_mass_weights(self):
        m = ((0,0,1), (F(1,2),F(1,2),0), (0,0,1))
        later = ((0,0,1), (1,0,0), (0,0,1))
        matrices = (m, m, later)
        first = prevalent_duration_labor('U', (1,), matrices, 2)['first_exit_history'][-1]
        second = prevalent_duration_labor('U', (0,1), matrices, 2)['first_exit_history'][-1]
        mixed = prevalent_duration_labor('U', (F(1,4), F(3,4)), matrices, 2)['first_exit_history'][-1]
        for a, b, c in zip(first['first_destination_spell_cohorts'],
                           second['first_destination_spell_cohorts'],
                           mixed['first_destination_spell_cohorts']):
            for d in range(3):
                for key in ('destination_mass', 'uninterrupted_mass'):
                    self.assertEqual(F(c[key][d]), F(a[key][d])/4 + 3*F(b[key][d])/4)
                if F(c['destination_mass'][d]):
                    self.assertEqual(F(c['conditional_survival'][d]),
                                     F(c['uninterrupted_mass'][d]) / F(c['destination_mass'][d]))
                else:
                    self.assertIsNone(c['conditional_survival'][d])

    def test_fixed_cohorts_not_replenished_or_revived(self):
        age1 = ((0,0,1), (F(1,2),F(1,2),0), (0,0,1))
        age2 = ((0,0,1), (0,1,0), (0,0,1))
        age3 = ((0,0,1), (1,0,0), (0,0,1))
        entries = prevalent_duration_labor('U', (1,), (age1,age2,age3), 3)['first_exit_history']
        cohorts = entries[-1]['first_destination_spell_cohorts']
        self.assertEqual([c['destination_mass'][0] for c in cohorts], ['1/2','0','1/2'])
        self.assertEqual([c['conditional_survival'][0] for c in cohorts], ['0',None,'1'])
        self.assertEqual(entries[-1]['conditional_uninterrupted_first_destination'][0], '1/2')
        cycle = ((0,0,1), (1,0,0), (0,1,0))
        entries = prevalent_duration_labor('U', (1,), (cycle,)*4, 4)['first_exit_history']
        self.assertEqual(entries[-1]['first_destination_spell_cohorts'][0]['conditional_survival'],
                         ['0',None,None])
        self.assertEqual(prevalent_duration_labor('U', (1,), (), 0)['first_exit_history'], [])

    def test_fixed_cohort_age_product_and_maximum_horizon(self):
        a = ((F(1,2),F(1,2),0), (1,0,0), (0,0,1))
        b = ((F(1,3),F(2,3),0), (1,0,0), (0,0,1))
        matrices = (a,b) + (a,)*21
        out = prevalent_duration_labor('U', (0,)*11+(1,), matrices, 12)
        for t, entry in enumerate(out['first_exit_history'], 1):
            cohort = entry['first_destination_spell_cohorts'][0]
            expected = F(1) if t == 1 else F(1,2) if t == 2 else F(1,6)*F(1,2)**(t-3)
            self.assertEqual(F(cohort['conditional_survival'][0]), expected)
            self.assertEqual(cohort['conditional_survival'][1:], [None,None])

    def test_same_exit_and_endpoint_marginals_can_have_different_joint_mass(self):
        # Both first-exit destinations and endpoint states are half E, half N.
        # Retaining those destinations versus swapping them changes the joint.
        retain = ((1,0,0), (F(1,2),0,F(1,2)), (0,0,1))
        swap = ((0,0,1), (F(1,2),0,F(1,2)), (1,0,0))
        a = prevalent_duration_labor('U', (1,), (retain,)*2, 2)
        b = prevalent_duration_labor('U', (1,), (swap,)*2, 2)
        self.assertEqual(a['endpoint_shares'], b['endpoint_shares'])
        self.assertEqual(a['expected_state_periods'], b['expected_state_periods'])
        for x, y in zip(a['first_exit_history'], b['first_exit_history']):
            for field in ('at_risk_mass', 'conditional_destination_hazards', 'destination_mass',
                          'cumulative_destination_mass', 'uninterrupted_initial_state'):
                self.assertEqual(x[field], y[field])
        self.assertEqual(a['first_exit_history'][-1]['destination_endpoint_mass'],
                         [['1/2','0','0'], ['0','0','0'], ['0','0','1/2']])
        self.assertEqual(b['first_exit_history'][-1]['destination_endpoint_mass'],
                         [['0','0','1/2'], ['0','0','0'], ['1/2','0','0']])

    def test_destination_spell_ends_on_departure_and_does_not_restart_on_return(self):
        # U -> E -> N -> U -> E: endpoint E returns but first E spell ended.
        cycle = ((0,0,1), (1,0,0), (0,1,0))
        entries = prevalent_duration_labor('U', (1,), (cycle,)*4, 4)['first_exit_history']
        self.assertEqual([e['uninterrupted_first_destination_mass'][0] for e in entries],
                         ['1', '0', '0', '0'])
        self.assertEqual(entries[-1]['destination_endpoint_mass'][0][0], '1')
        self.assertEqual([e['conditional_uninterrupted_first_destination'][0] for e in entries],
                         ['1', '0', '0', '0'])
        self.assertEqual(entries[-1]['conditional_uninterrupted_first_destination'][1:], [None, None])

    def test_destination_spell_uses_age_dependent_stay_probability(self):
        # First exit at step 1; destination stays with 1/2 at age one and
        # 1/3 at age two. The conditional survivor is 1/6 by step three.
        a = ((F(1,2),F(1,2),0), (1,0,0), (0,0,1))
        b = ((F(1,3),F(2,3),0), (1,0,0), (0,0,1))
        entries = prevalent_duration_labor('U', (1,), (a,b,a), 3)['first_exit_history']
        self.assertEqual([e['uninterrupted_first_destination_mass'][0] for e in entries],
                         ['1','1/2','1/6'])
        self.assertEqual([e['conditional_uninterrupted_first_destination'][0] for e in entries],
                         ['1','1/2','1/6'])

    def test_destination_spell_conditioning_changes_with_new_first_exits(self):
        age1 = ((0,0,1), (F(1,2),F(1,2),0), (0,0,1))
        age2 = ((0,0,1), (0,1,0), (0,0,1))
        age3 = ((0,0,1), (1,0,0), (0,0,1))
        entries = prevalent_duration_labor('U', (1,), (age1,age2,age3), 3)['first_exit_history']
        self.assertEqual([e['uninterrupted_first_destination_mass'][0] for e in entries],
                         ['1/2', '0', '1/2'])
        self.assertEqual([e['conditional_uninterrupted_first_destination'][0] for e in entries],
                         ['1', '0', '1/2'])

    def test_first_destination_label_survives_returns_and_repeat_departures(self):
        # U -> E -> N -> U -> E: endpoint E need not mean continuous E residence.
        cycle = ((0,0,1), (1,0,0), (0,1,0))
        result = prevalent_duration_labor('U', (0,1), (cycle,)*5, 4)
        for entry, endpoint in zip(result['first_exit_history'], (0,2,1,0)):
            row = [str(int(s == endpoint)) for s in range(3)]
            self.assertEqual(entry['destination_endpoint_mass'], [row, ['0']*3, ['0']*3])
            self.assertEqual(entry['conditional_endpoint_shares_by_destination'], [row, None, None])
        self.assertEqual(result['first_exit_history'][-1]['at_risk_mass'], '0')
        self.assertEqual(result['history'][-1]['state_age_mass'],
                         [dict(state='E', consecutive_periods=1, mass='1')])

    def test_conditional_endpoint_mix_weights_by_cumulative_exit_mass(self):
        m = ((0,0,1), (F(1,2),F(1,2),0), (0,0,1))
        later = ((0,0,1), (1,0,0), (0,0,1))
        matrices = (m, m, later)
        a = prevalent_duration_labor('U', (1,), matrices, 2)['first_exit_history'][-1]
        b = prevalent_duration_labor('U', (0,1), matrices, 2)['first_exit_history'][-1]
        mixed = prevalent_duration_labor('U', (F(1,2),F(1,2)), matrices, 2)['first_exit_history'][-1]
        self.assertEqual(a['cumulative_destination_mass'][0], '3/4')
        self.assertEqual(b['cumulative_destination_mass'][0], '1')
        self.assertEqual(mixed['conditional_endpoint_shares_by_destination'][0], ['3/7','0','4/7'])
        naive = [(F(x) + F(y))/2 for x, y in zip(a['conditional_endpoint_shares_by_destination'][0],
                                               b['conditional_endpoint_shares_by_destination'][0])]
        self.assertNotEqual(list(map(F, mixed['conditional_endpoint_shares_by_destination'][0])), naive)
        self.assertEqual(mixed['conditional_uninterrupted_first_destination'][0], '3/7')
        naive_survival = (F(a['conditional_uninterrupted_first_destination'][0]) +
                          F(b['conditional_uninterrupted_first_destination'][0])) / 2
        self.assertNotEqual(F(mixed['conditional_uninterrupted_first_destination'][0]), naive_survival)

    def test_first_exit_zero_horizon_and_return_never_restarts_spell(self):
        # U -> E -> U -> E deterministically, with all ages using the same matrix.
        m = ((0,1,0), (1,0,0), (0,0,1))
        self.assertEqual(prevalent_duration_labor('U',(1,),(),0)['first_exit_history'], [])
        out = prevalent_duration_labor('U',(0,1),(m,)*4,3)
        self.assertEqual([x['destination_mass'] for x in out['first_exit_history']],
                         [['1','0','0'],['0','0','0'],['0','0','0']])
        self.assertEqual([x['cumulative_destination_mass'] for x in out['first_exit_history']],
                         [['1','0','0']]*3)
        self.assertEqual([x['uninterrupted_initial_state'] for x in out['first_exit_history']], ['0']*3)
        self.assertEqual(out['history'][1]['state_shares'], ['0','1','0'])

    def test_conditional_first_exit_hazards_select_surviving_ages(self):
        # Only U -> E exits. Survival reweights the age mix between steps.
        def matrix(stay):
            return ((1, 0, 0), (1-stay, stay, 0), (0, 0, 1))
        matrices = tuple(map(matrix, (F(1,2), F(3,4), F(1,4))))
        out = prevalent_duration_labor('U', (F(1,2), F(1,2)), matrices, 2)
        first, second = out['first_exit_history']
        self.assertEqual(first['at_risk_mass'], '1')
        self.assertEqual(first['conditional_destination_hazards'], ['3/8', '0', '0'])
        self.assertEqual(second['at_risk_mass'], '5/8')
        self.assertEqual(second['destination_mass'], ['11/32', '0', '0'])
        self.assertEqual(second['conditional_destination_hazards'], ['11/20', '0', '0'])
        for entry in (first, second):
            self.assertEqual(F(entry['at_risk_mass']) * F(entry['conditional_destination_hazards'][0]),
                             F(entry['destination_mass'][0]))

    def test_conditional_hazard_zero_risk_is_undefined_after_exit_and_return(self):
        m = ((0,1,0), (1,0,0), (0,0,1))
        entries = prevalent_duration_labor('U', (1,), (m,)*3, 3)['first_exit_history']
        self.assertEqual(entries[0]['conditional_destination_hazards'], ['1','0','0'])
        self.assertEqual([e['at_risk_mass'] for e in entries], ['1','0','0'])
        self.assertEqual([e['conditional_destination_hazards'] for e in entries[1:]], [None, None])
        absorbing = ((1,0,0),(0,1,0),(0,0,1))
        entries = prevalent_duration_labor('U', (1,), (absorbing,)*2, 2)['first_exit_history']
        self.assertEqual([e['conditional_destination_hazards'] for e in entries], [['0','0','0']]*2)
        self.assertEqual([e['destination_endpoint_mass'] for e in entries], [[['0']*3 for _ in range(3)]]*2)
        self.assertEqual([e['conditional_endpoint_shares_by_destination'] for e in entries], [[None]*3]*2)
        self.assertEqual([e['uninterrupted_first_destination_mass'] for e in entries], [['0']*3]*2)
        self.assertEqual([e['conditional_uninterrupted_first_destination'] for e in entries], [[None]*3]*2)
        self.assertEqual(prevalent_duration_labor('U', (1,), (), 0)['first_exit_history'], [])

    def test_maximum_age_horizon_and_mixture_linearity(self):
        m = ((F(1,2),F(1,2),0), (F(1,3),F(1,3),F(1,3)), (0,F(1,4),F(3,4)))
        weights = (F(1,4),) + (0,)*10 + (F(3,4),)
        mixed = prevalent_duration_labor('U', weights, (m,)*23, 12)
        one = prevalent_duration_labor('U', (1,), (m,)*23, 12)
        twelve = prevalent_duration_labor('U', (0,)*11+(1,), (m,)*23, 12)
        for t in range(12):
            for j in range(3):
                self.assertEqual(F(mixed['history'][t]['state_shares'][j]),
                                 F(one['history'][t]['state_shares'][j])/4 + 3*F(twelve['history'][t]['state_shares'][j])/4)
            self.assertEqual(F(mixed['history'][t]['uninterrupted_initial_state']),
                             F(one['history'][t]['uninterrupted_initial_state'])/4 + 3*F(twelve['history'][t]['uninterrupted_initial_state'])/4)
            for d in range(3):
                self.assertEqual(F(mixed['first_exit_history'][t]['uninterrupted_first_destination_mass'][d]),
                                 F(one['first_exit_history'][t]['uninterrupted_first_destination_mass'][d])/4
                                 + 3*F(twelve['first_exit_history'][t]['uninterrupted_first_destination_mass'][d])/4)
                for s in range(3):
                    self.assertEqual(F(mixed['first_exit_history'][t]['destination_endpoint_mass'][d][s]),
                                     F(one['first_exit_history'][t]['destination_endpoint_mass'][d][s])/4
                                     + 3*F(twelve['first_exit_history'][t]['destination_endpoint_mass'][d][s])/4)
        self.assertEqual(mixed['endpoint_shares'], one['endpoint_shares'])
        with self.assertRaises(ValueError):
            prevalent_duration_labor('U', weights, (m,)*22, 12)
        varied = list((m,)*23)
        varied[1] = ((1,0,0), (F(1,2),F(1,2),0), (0,0,1))
        varied[11] = ((1,0,0), (F(3,4),F(1,4),0), (0,0,1))
        varied = tuple(varied)
        mixed = prevalent_duration_labor('U', weights, varied, 12)
        one = prevalent_duration_labor('U', (1,), varied, 12)
        twelve = prevalent_duration_labor('U', (0,)*11+(1,), varied, 12)
        self.assertNotEqual(one['history'][0]['state_shares'], twelve['history'][0]['state_shares'])
        for t in range(12):
            for j in range(3):
                self.assertEqual(F(mixed['history'][t]['state_shares'][j]),
                                 F(one['history'][t]['state_shares'][j])/4 + 3*F(twelve['history'][t]['state_shares'][j])/4)
            self.assertEqual(F(mixed['history'][t]['uninterrupted_initial_state']),
                             F(one['history'][t]['uninterrupted_initial_state'])/4 + 3*F(twelve['history'][t]['uninterrupted_initial_state'])/4)
            for d in range(3):
                self.assertEqual(F(mixed['first_exit_history'][t]['uninterrupted_first_destination_mass'][d]),
                                 F(one['first_exit_history'][t]['uninterrupted_first_destination_mass'][d])/4
                                 + 3*F(twelve['first_exit_history'][t]['uninterrupted_first_destination_mass'][d])/4)
                for s in range(3):
                    self.assertEqual(F(mixed['first_exit_history'][t]['destination_endpoint_mass'][d][s]),
                                     F(one['first_exit_history'][t]['destination_endpoint_mass'][d][s])/4
                                     + 3*F(twelve['first_exit_history'][t]['destination_endpoint_mass'][d][s])/4)

    def test_identical_first_step_can_hide_prevalent_age_effect(self):
        # E is absorbing; ages one and two share the U row, age three differs.
        m = ((1,0,0),(F(1,2),F(1,2),0),(0,0,1))
        later = ((1,0,0),(F(1,4),F(3,4),0),(0,0,1))
        a = prevalent_duration_labor('U',(1,), (m,m,later),2)
        b = prevalent_duration_labor('U',(0,1), (m,m,later),2)
        self.assertEqual(a['history'][0]['state_shares'], b['history'][0]['state_shares'])
        self.assertEqual(a['endpoint_shares'][1], '1/4')
        self.assertEqual(b['endpoint_shares'][1], '3/8')

    def test_bounds_and_invalid_inputs(self):
        m = ((1,0,0),(0,1,0),(0,0,1))
        self.assertEqual(prevalent_duration_labor('U',(0,1),(m,)*13,12)['endpoint_shares'], ['0','1','0'])
        self.assertEqual(prevalent_duration_labor('U',(1,0),(),0)['history'], [])
        tiny = F(1, 2**129)
        oversized_matrix = ((1-tiny,tiny,0),(0,1,0),(0,0,1))
        for args in [('U',(tiny,1-tiny),(m,)*2,1),('U',(1,),(oversized_matrix,),1),('X',(1,),(m,),1),('U',(),(m,),1),('U',(F(1,2),),(m,),1),
                     ('U',(-1,2),(m,)*2,1),('U',(True,),(m,),1),('U',(1,),(),1),
                     ('U',(0,1),(m,),1),('U',(1,),(m,),True),('U',(1,),(m,)*24,1),
                     ('U',(1,),(((1,1,1),)*3,),1)]:
            with self.assertRaises(ValueError): prevalent_duration_labor(*args)
