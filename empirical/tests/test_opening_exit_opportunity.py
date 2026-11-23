import json
from pathlib import Path
import unittest

from validation.opening_exit_opportunity.assay import classify, evaluate, run, summarize
from validation.opening_exit_opportunity.independent_review import review


class OpeningExitOpportunityTest(unittest.TestCase):
    def test_distinct_evidence_classes(self):
        def candidates(*margins):
            return [{'margin': m} for m in margins]

        self.assertEqual(classify(candidates()), 'no_other_site')
        self.assertEqual(classify(candidates('0', '-1/999')), 'no_strict_advantage')
        self.assertEqual(classify(candidates('0', None)), 'incomplete_comparisons')
        self.assertEqual(classify(candidates('1/999', None)), 'strict_advantage')

    def test_retries_aging_in_and_later_commits(self):
        def row(t, p, d, m, r):
            return dict(tick=t, household=[p, p+100], destination=d, margin=m, request=r)

        rows = [row(1, 1, 1, '1', 'moving_food'), row(1, 1, 2, '2', 'moving_food'),
                row(2, 1, 1, '0', 'accepted'), row(1, 2, 1, None, None),
                row(2, 2, 1, '1', 'admission:capacity'),
                row(2, 3, 1, '1', 'accepted')]
        s = summarize(rows, {1, 2}, {1, 3})
        self.assertEqual(s['opening_adults_alive_at_close'], 1)
        self.assertEqual(s['unique_positive_adults_never_moved'], 1)
        self.assertEqual(s['unique_adults_ever_moved'], 1)
        self.assertEqual(s['unique_movers_positive_in_a_commit_phase'], 0)
        self.assertEqual(s['positive_adult_phases_without_commit'], 2)
        self.assertEqual(s['requests_by_opening_destination_evidence']['strict_advantage']['moving_food'], 2)
        self.assertEqual(s['observed_adult_phases'], 4)

    def test_closed_still_has_scores_but_no_requests(self):
        case = run(seed=0, environment='abundant', ticks=2, exit_enabled=False, control=True)
        self.assertTrue(any(classify([r]) == 'strict_advantage' for r in case['rows']))
        self.assertTrue(all(r['request'] is None for r in case['rows']))

    def test_independent_plain_world_reconstruction(self):
        self.assertGreater(review(seed=1, environment='constrained', ticks=3), 0)

    def test_full_report_and_path_invariance(self):
        fixture = Path(__file__).resolve().parents[2] / 'validation/opening_exit_opportunity/report.json'
        self.assertEqual(evaluate(), json.loads(fixture.read_text()))


if __name__ == '__main__':
    unittest.main()
