import unittest
from dataclasses import replace
from empirical.sipp_mobility.observe import Month, observe


def fixture():
    rows = [Month('s', 'return', m, 'B' if m == 6 else 'A', 2 if m in (6, 7) else 1) for m in range(1, 13)]
    rows += [Month('s', 'discordant', m, 'B' if m >= 6 else 'A', 1) for m in range(1, 13)]
    rows += [Month('s', 'lost', m, 'A', 1) for m in range(1, 5)]
    rows += [Month('s', 'child', 1, 'A', None), Month('s', 'entrant', 6, 'A', 1)]
    ages = {('s', p): a for p, a in [('return', 18), ('discordant', 40), ('lost', 60), ('child', 17)]}
    return rows, ages


def run(rows, ages):
    return observe(rows, baseline_ages=ages, reference_year=2022, clock_basis='calendar_month')


class SippTests(unittest.TestCase):
    def test_return_discordance_attrition_denominators(self):
        rows, ages = fixture()
        out = run(rows, ages)
        t = out['totals']
        self.assertEqual((out['baseline_adults'], out['excluded_baseline_children'], out['nonbaseline_people']), (3, 1, 1))
        self.assertEqual((t['observed_person_months'], t['missing_person_months']), (28, 8))
        self.assertEqual((t['residence_comparable_transitions'], t['flag_observed_months']), (25, 25))
        self.assertEqual((t['residence_changes'], t['flagged_move_months'], t['discordant_transitions']), (3, 2, 1))
        self.assertEqual(t['complete_endpoint_return_people'], 1)
        self.assertEqual(out['repeat_residence_share_complete'], dict(numerator=1, denominator=2))
        self.assertEqual(out['repeat_flag_share_complete'], dict(numerator=1, denominator=2))
        self.assertEqual(out, run(iter(reversed(rows)), ages))

    def test_missing_month_not_bridged_and_january_ignored(self):
        rows = [Month('s', 'p', m, 'A' if m < 6 else 'B', 1) for m in range(1, 13) if m != 6]
        out = run(rows, {('s', 'p'): 18})
        self.assertEqual(out['totals']['residence_changes'], 0)
        self.assertEqual(out['totals']['residence_comparable_transitions'], 9)
        self.assertIsNone(out['repeat_residence_share_complete'])
        changed = [replace(r, mover=None) if r.month == 1 else r for r in rows]
        self.assertEqual(out, run(changed, {('s', 'p'): 18}))

    def test_sample_scope_and_unknown_values(self):
        rows = [Month(s, 'p', m, None if m == 5 and s == 'a' else 'A', None if m == 8 and s == 'b' else 1)
                for s in ('a', 'b') for m in range(1, 13)]
        out = run(rows, {('a', 'p'): 18, ('b', 'p'): 20})
        self.assertEqual(out['totals']['complete_residence_histories'], 1)
        self.assertEqual(out['totals']['complete_flag_histories'], 1)
        self.assertEqual(out['totals']['residence_comparable_transitions'], 20)
        self.assertEqual(out['totals']['flag_observed_months'], 21)

    def test_guards_and_empty(self):
        rows, ages = fixture()
        for age in (None, True, -1, 121):
            with self.assertRaises(ValueError):
                run(rows, dict(ages, **{}) | {('s', 'return'): age})
        with self.assertRaises(ValueError): run(rows + [rows[0]], ages)
        with self.assertRaises(ValueError): run(rows, {})
        with self.assertRaises(ValueError): observe(rows, baseline_ages=ages, reference_year=2022, clock_basis='ticks')
        for flag in (0, 8, True, '2'):
            with self.assertRaises(ValueError): Month('s', 'p', 1, 'A', flag)
        self.assertIsNone(run([], {})['repeat_flag_share_complete'])


if __name__ == '__main__': unittest.main()
