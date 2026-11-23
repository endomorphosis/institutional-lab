import json
from pathlib import Path
import unittest
from unittest.mock import patch

from institutional_lab.multilevel import REGIMES
from validation.persistent_treasury_guard import assay
from validation.treasury_admission_guard.assay import run as run_one_phase


class PersistentTreasuryGuardTests(unittest.TestCase):
    def test_zero_cap_is_native(self):
        r = assay.run('abundant', 739, REGIMES, horizon=3, cap=0, verify_baseline=True)
        for a in assay.ARMS:
            self.assertEqual(r['arms'][a], r['arms']['baseline'])
        self.assertIsNone(r['first_closing_rng_divergence'])

    def test_initial_phase_matches_prior_one_phase_experiment(self):
        new = assay.run('constrained', 743, REGIMES, horizon=1, verify_baseline=True)
        old, = run_one_phase('constrained', 743, REGIMES, horizon=1)
        for a in assay.ARMS:
            self.assertEqual(new['arms'][a]['person_moves'], len(old[a]['moves']))
            self.assertEqual(new['arms'][a]['closed_site_phases'],sum(x<0 for x in old[a]['post'].values()))

    def test_founder_meals_from_native_observations(self):
        captured = []
        original = assay.cohort_summary
        def observe(ids, records, live, ticks):
            captured.append((set(ids), list(records), set(live)))
            return original(ids, records, live, ticks)
        with patch.object(assay, 'cohort_summary', observe):
            r = assay.run('constrained', 743, REGIMES, horizon=3)
        for a,(ids, records, live) in zip(assay.ARMS, captured):
            o = r['arms'][a]
            self.assertEqual(o['founder_meals'],sum(e['consumption'] for e in records if e['pid'] in ids))
            self.assertEqual(o['surviving_founders'],len(ids & live))

    def test_retained_case_and_panel_totals(self):
        path = Path(__file__).resolve().parents[2] / 'validation/persistent_treasury_guard/report.json'
        r = json.loads(path.read_text())
        self.assertEqual(len(r['cases']),24)
        first = r['cases'][0]
        self.assertEqual(assay.run(first['environment'],first['seed'],tuple(first['regimes'])),
                         {k:first[k] for k in ('arms','first_closing_rng_divergence')})
        for a in assay.ARMS:
            self.assertEqual(r['totals'][a], {k:sum(c['arms'][a][k] for c in r['cases'])
                                             for k in assay.FIELDS})
        self.assertEqual(r['totals']['guarded']['grant_induced_closures'],0)


if __name__ == '__main__':
    unittest.main()
