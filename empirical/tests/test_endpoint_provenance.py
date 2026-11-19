import unittest
from dataclasses import replace
from datetime import date

from empirical.residential_mobility.observe import Residence, Resident, Snapshot, DOMESTIC
from empirical.residential_mobility.provenance import Provenance, audit_bundle, snapshot_digest


P = Provenance('synthetic-fixture-v1', 'native_calendar', 'fixture calendar dates',
               'stable_physical_dwelling', 'fixture dwelling registry', 'fixture complete roster')
A = Residence(DOMESTIC, 'A', 'C', 'S')
B = Residence(DOMESTIC, 'B', 'C', 'S')


def fixture(coverage='household_and_group_quarters'):
    old = (Resident('return', date(2000, 1, 1), A),
           Resident('dead', date(2000, 1, 1), A),
           Resident('one', date(2023, 6, 1), A))
    now = (old[0], replace(old[1], alive=False), replace(old[2], residence=B),
           Resident('infant', date(2024, 1, 1), A),
           Resident('arrival', date(2000, 1, 1), B))
    return Snapshot(date(2023, 6, 1), old, coverage), Snapshot(date(2024, 6, 1), now, coverage)


class ProvenanceTests(unittest.TestCase):
    def test_endpoint_denominator_and_incomplete_baseline(self):
        result = audit_bundle([fixture()], provenance=P, benchmark_use='unknown')
        wave = result['observation']['waves'][0]
        self.assertEqual(wave['counted_person_observations'], 2)
        self.assertEqual(sum(r['same_house'] for r in wave['counts'].values()), 1)
        self.assertEqual(sum(r['within_county'] for r in wave['counts'].values()), 1)
        self.assertEqual(wave['excluded']['dead'], 1)
        self.assertEqual(wave['excluded']['under_one'], 1)
        self.assertEqual(wave['unresolved']['missing_prior_residence'], 1)
        self.assertIsNone(result['evaluator_payload'])
        self.assertFalse(result['institutional_exit_identified'])

    def test_return_not_event_count_and_hash_integrity(self):
        old, now = fixture()
        # Intermediate residence B does not alter the A -> A endpoint category.
        middle = Snapshot(date(2023, 12, 1), (replace(old.residents[0], residence=B),))
        self.assertNotEqual(snapshot_digest(old), snapshot_digest(middle))
        self.assertEqual(snapshot_digest(now), snapshot_digest(replace(now, residents=tuple(reversed(now.residents)))))
        self.assertNotEqual(snapshot_digest(now), snapshot_digest(replace(now, residents=now.residents[:-1])))
        self.assertEqual(audit_bundle([(old, now)], provenance=P, benchmark_use='unknown')['snapshot_sha256'],
                         [[snapshot_digest(old), snapshot_digest(now)]])

    def test_refuses_assumptions_and_requires_references(self):
        for clock in ('unknown', 'assumed_tick_mapping'):
            r = audit_bundle([fixture()], provenance=replace(P, clock_basis=clock), benchmark_use='unknown')
            self.assertIsNone(r['observation'])
            self.assertIsNone(r['evaluator_payload'])
            self.assertTrue(r['provenance_blockers'])
        for basis in ('unknown', 'assumed_site_mapping'):
            r = audit_bundle([fixture()], provenance=replace(P, dwelling_basis=basis), benchmark_use='unknown')
            self.assertIsNone(r['observation'])
        with self.assertRaises(ValueError):
            replace(P, clock_reference='')
        with self.assertRaises(ValueError):
            audit_bundle([fixture()], provenance=None, benchmark_use='unknown')
        old, now = fixture()
        with self.assertRaises(ValueError):
            audit_bundle([(old, replace(now, observed_on=date(2024, 7, 1)))], provenance=P, benchmark_use='unknown')

    def test_full_export_still_only_declared_readiness(self):
        from empirical.tests.test_residential_mobility_observation import annual_pairs
        pairs = annual_pairs()
        r = audit_bundle(pairs, provenance=P, benchmark_use='used_for_tuning')
        self.assertIsNotNone(r['evaluator_payload'])
        self.assertEqual(r['evaluator_payload']['benchmark_use'], 'used_for_tuning')
        self.assertFalse(r['scientific_validity_established'])
        self.assertEqual(r['evidence_status'], 'caller_declared_not_authenticated')
        self.assertEqual(len(r['snapshot_sha256']), 12)
        old, now = pairs[0]
        pairs[0] = old, replace(now, residents=now.residents + (Resident('missing', date(2000, 1, 1), A),))
        self.assertIsNone(audit_bundle(pairs, provenance=P, benchmark_use='unknown')['evaluator_payload'])

    def test_household_only_and_generator(self):
        r = audit_bundle((pair for pair in [fixture('households_only')]), provenance=P, benchmark_use='unknown')
        self.assertIn('household-only coverage does not match ACS', r['observation']['export_blockers'])
        self.assertIsNone(r['evaluator_payload'])
        self.assertFalse(r['scientific_validity_established'])


if __name__ == '__main__':
    unittest.main()
