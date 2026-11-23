import json
from pathlib import Path
import unittest

from validation.readiness_score_incidence.assay import evaluate, incidence, move_index, score_index


class ReadinessScoreIncidenceTest(unittest.TestCase):
    def test_fixed_labels_and_same_aggregate_move_count(self):
        h1, h2, h3, h4 = tuple(((i,), 0) for i in range(1, 5))
        maps = {h1: ('1', '0'), h2: ('1', '1'), h3: ('0', '-1'), h4: ('0', None)}
        rows = [dict(household=list(h), origin=g, destination=d, margin=m)
                for (h,g), ms in maps.items() for d,m in enumerate(ms, 1)]
        strata, routes = score_index(rows)
        self.assertEqual([strata[h] for h in (h1,h2,h3,h4)],
                         ['strict_advantage','strict_advantage','no_strict_advantage',
                          'incomplete_comparisons'])
        baseline, treated = {h1: 1, h2: 1}, {h2: 2, h3: 1}
        by_stratum, selected = incidence(strata, routes, baseline, treated)
        self.assertEqual(by_stratum['strict_advantage']['lost'], 1)
        self.assertEqual(by_stratum['strict_advantage']['rerouted'], 1)
        self.assertEqual(by_stratum['no_strict_advantage']['added'], 1)
        self.assertEqual(selected['added']['nonpositive'], 1)
        self.assertEqual(selected['lost']['positive'], 1)
        self.assertEqual(selected['rerouted_to']['positive'], 1)
        self.assertEqual(by_stratum['incomplete_comparisons']['stay_both'], 1)

    def test_inconsistent_movement_fails_join(self):
        row = dict(household=[1], origin=0, destination=2, margin='1')
        _, routes = score_index([row])
        for moves in ([row,row], [dict(row,destination=1)], [dict(row,origin=1)],
                      [dict(row,household=[1,2])]):
            with self.subTest(moves=moves), self.assertRaises(ArithmeticError):
                move_index(dict(moves=moves), routes)
        with self.assertRaises(ArithmeticError):
            score_index([row,row])

    def test_retained_replay_and_common_strata(self):
        path = Path(__file__).resolve().parents[2] / 'validation/readiness_score_incidence/report.json'
        report = evaluate()
        self.assertEqual(report, json.loads(path.read_text()))
        self.assertEqual(report['phase_count'], 48)
        for arm in report['arms']:
            self.assertEqual([sum(d.values()) for d in arm['by_opening_score'].values()],
                             [651,949,24])
        arms = report['arms']
        self.assertEqual(arms[0]['by_opening_score'], arms[4]['by_opening_score'])
        self.assertEqual(arms[7]['selected_destination_evidence']['added'],
                         {'positive': 405, 'nonpositive': 37, 'missing': 0})


if __name__ == '__main__':
    unittest.main()
