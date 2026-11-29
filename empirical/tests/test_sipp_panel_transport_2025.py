import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import tempfile
import unittest

from empirical.sipp_mobility.panel_transport_2025 import (
    ROOT, compare, frozen_models, panel_for, records, select,
)
from empirical.sipp_mobility.propensity_counts import _decode


def records_for(panel, unit, release=2025, person='101'):
    return [dict(SSUID=f'{unit:014}', PNUM=person, SPANEL=str(panel), SWAVE=str(release + 1 - panel),
                 MONTHCODE=str(m), TEHC_ST='41', RIN_UNIV='1', THHLDSTATUS='1', TAGE_EHC='18',
                 TMOVER='0' if m == 1 else '2' if m in (2, 3) else '1',
                 AMOVER='0' if m == 1 else '7', WPFINWGT='1.25' if m == 12 else '9')
            for m in range(1, 13)]


def inputs():
    target = [r for p in range(2022, 2026) for r in records_for(p, p)]
    old = {y: {p: {(f'{p:014}', '101')} for p in range(y - 3, y + 1)} for y in (2023, 2024)}
    return target, old


class Incoming2025TransportTests(unittest.TestCase):
    def test_prior_receipts_are_fixed(self):
        m, pins = frozen_models(ROOT)
        self.assertEqual(m['independence'], 1)
        self.assertGreater(m['all_panels_2022'], m['incoming_2023'])
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / pins['all_panels_2022']['path']
            p.parent.mkdir(parents=True)
            p.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'frozen source receipt changed'):
                frozen_models(root)

    def test_primary_hash_guard(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'pu2025_csv.zip').write_bytes(b'not the primary file')
            with self.assertRaisesRegex(ValueError, 'primary source hash mismatch'):
                next(records(d, 2025))

    def test_only_incoming_scores_and_both_prior_controls(self):
        target, old = inputs()
        rows, audit = select(target, old, expected_count=1)
        self.assertEqual(rows, [([1, 1] + [0] * 9, F(5, 4))])
        self.assertEqual(audit['prior_releases']['2023']['continuing_panels']['2022']['matching_people'], 1)
        self.assertNotIn('2024', audit['prior_releases']['2023']['continuing_panels'])
        self.assertEqual(len(audit['prior_releases']['2024']['continuing_panels']), 3)

    def test_reject_missing_release_false_control_and_unit_overlap(self):
        target, old = inputs()
        with self.assertRaisesRegex(ValueError, 'both prior releases'):
            select(target, {2023: old[2023]}, expected_count=1)
        old[2023][2022] = old[2023][2023].copy()
        with self.assertRaisesRegex(ValueError, 'positive control'):
            select(target, old, expected_count=1)
        target, old = inputs()
        old[2023][2020].add((f'{2025:014}', '102'))  # same unit, not same person
        with self.assertRaisesRegex(ValueError, 'overlaps'):
            select(target, old, expected_count=1)

    def test_target_codebook_and_count_guards(self):
        target, old = inputs()
        with self.assertRaisesRegex(ValueError, 'documented incoming count'):
            select(target, old)
        with self.assertRaisesRegex(ValueError, 'invalid primary panel/wave'):
            panel_for({**target[-1], 'SWAVE': '2'}, 2025)
        feb = -11
        with self.assertRaisesRegex(ValueError, 'unsupported value for allocation'):
            select(target[:feb] + [{**target[feb], 'AMOVER': '10'}] + target[feb + 1:], old, expected_count=1)
        patched = target[:feb] + [{**target[feb], 'AMOVER': '0'}] + target[feb + 1:]
        rows, audit = select(patched, old, expected_count=1)
        self.assertEqual(rows, [])
        self.assertEqual(audit['incomplete_history'], 1)

    def test_exact_accounting_and_fixed_marginal_predictions(self):
        models = dict(independence=F(1), alternate=F(2))
        a = compare([([0]*11, 1), ([1, 1] + [0]*9, 1)], models)
        b = compare([([1] + [0]*10, 1), ([0, 1] + [0]*9, 1)], models)
        self.assertEqual(a['target_month_rates'], b['target_month_rates'])
        for name in models:
            self.assertEqual(a['predictions'][name]['values'], b['predictions'][name]['values'])
        self.assertNotEqual(a['observed']['values'], b['observed']['values'])
        rows = [(flags, 1 + i % 5) for i, flags in enumerate(product((0, 1), repeat=11))]
        z = compare(rows, dict(independence=F(1)))
        count_moment = _decode(z['observed']['counts']['moments']['factorial_second'])
        self.assertEqual(2 * _decode(z['observed']['values']['pair_sum']), count_moment)
        tie = compare(rows, dict(independence=F(1), duplicate=F(1)))
        self.assertEqual(tie['closest']['pair_sum'], ['duplicate', 'independence'])

    def test_retained_aggregate_receipt(self):
        r = json.loads((ROOT / 'validation/sipp_panel_transport_2025/report.json').read_text())
        audit, result = r['source_audit'], r['result']
        self.assertEqual(audit['incoming_people'], 9490)
        self.assertEqual(sum(audit[k] for k in ('no_december', 'outside_december_adult_domain',
                                               'incomplete_history', 'complete_history')), 9490)
        self.assertEqual(audit['complete_history'], result['target_domain_people'])
        self.assertEqual(r['primary_metric'], 'pair_sum')
        self.assertIsNone(r['design_based_p_value'])
        self.assertEqual(r['prior_receipts'], frozen_models(ROOT)[1])
        for check in audit['prior_releases'].values():
            self.assertEqual(check['incoming_matching_people'], 0)
            self.assertEqual(check['incoming_matching_sample_units'], 0)
        for metric, observed in result['observed']['values'].items():
            exact = {name: abs(_decode(p['values'][metric]) - _decode(observed))
                     for name, p in result['predictions'].items()}
            self.assertEqual(result['closest'][metric], sorted(n for n in exact if exact[n] == min(exact.values())))
            for name, error in exact.items():
                self.assertEqual(_decode(result['predictions'][name]['absolute_errors'][metric]), error)
