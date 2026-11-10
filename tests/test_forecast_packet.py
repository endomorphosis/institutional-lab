import csv
from fractions import Fraction as F
import hashlib
import json
import random
from pathlib import Path
import tempfile
import unittest

from empirical.v22.evaluate import CORE, FIELDS, ROOT
from empirical.v24.forecast_packet import freeze, score, write_report
from empirical.v24.online_transition_blend import evaluate as blend_evaluate
from empirical.v24.online_blend_brier import evaluate as brier_evaluate
from empirical.v24.online_blend_log_score import evaluate as log_evaluate
from institutional_lab.empirical_exit_game import _hash


class ForecastPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = (ROOT / 'sources/monthly.csv').read_text().splitlines()
        cls.blend = blend_evaluate(ROOT / 'sources/monthly.csv')['endpoints']
        cls.brier = brier_evaluate(ROOT / 'sources/monthly.csv')['endpoints']
        cls.logs = log_evaluate(ROOT / 'sources/monthly.csv')['endpoints']

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.history = self.root / 'inputs/history.csv'
        self.outcome = self.root / 'outcomes/month.csv'
        self.packet = self.root / 'packets/forecast.json'
        self.history.parent.mkdir()
        self.outcome.parent.mkdir()

    def inputs(self, index=13):
        self.history.write_text('\n'.join(self.lines[:index + 1]) + '\n')
        self.outcome.write_text(self.lines[0] + '\n' + self.lines[index + 1] + '\n')
        return self.lines[index].split(',')[0]

    def saved(self, packet):
        self.packet.parent.mkdir(exist_ok=True)
        self.packet.write_text(json.dumps(packet))
        return hashlib.sha256(self.packet.read_bytes()).hexdigest()

    def test_all_historical_endpoints_match_unchanged_forecasts_and_scores(self):
        for index, expected in enumerate(self.blend, 13):
            with self.subTest(origin=expected['origin_month']):
                origin = self.inputs(index)
                packet = freeze(self.history, origin)
                forecast = packet['forecast']
                for key in ('lagged_weight', 'training_pairs', 'training_pair_count', 'training_numerator', 'training_denominator'):
                    self.assertEqual(forecast[key], expected[key])
                self.assertEqual(forecast['matrices']['online_blend'], expected['transition_matrix'])
                self.assertEqual(forecast['one_month_shares']['online_blend'], expected['one_month_shares'])
                result = score(self.packet, self.outcome, self.saved(packet))
                for method, model in result['models'].items():
                    self.assertEqual(model['stock_share_total_variation'], expected['stock_total_variation'][method])
                    for weighting in model['brier']:
                        self.assertEqual(model['brier'][weighting], self.brier[index - 13]['models'][method][weighting])
                        self.assertEqual(model['log_score'][weighting], self.logs[index - 13]['models'][method][weighting])

    def test_year_boundary_cold_start_and_outcome_independence(self):
        origin = self.inputs()
        packet = freeze(self.history, origin)
        self.assertEqual(packet['forecast']['target_month'], '2023-01')
        self.assertEqual(packet['forecast']['training_pairs'], [])
        self.assertEqual(F(packet['forecast']['lagged_weight']), 0)
        self.outcome.unlink()
        self.assertEqual(freeze(self.history, origin), packet)

    def test_new_year_beyond_retained_snapshot_and_defensive_metadata(self):
        self.history.write_text('\n'.join(self.lines) + '\n')
        self.outcome.write_text(self.lines[0] + '\n' + self.lines[-1].replace('2024-12', '2025-01') + '\n')
        packet = freeze(self.history, '2024-12')
        self.assertEqual(packet['forecast']['target_month'], '2025-01')
        result = score(self.packet, self.outcome, self.saved(packet))
        self.assertEqual(result['target_month'], '2025-01')
        self.assertFalse(result['held_out_validation_established'])
        packet['limitations'].clear()
        result['limitations'].clear()
        self.assertTrue(freeze(self.history, '2024-12')['limitations'])

    def test_long_high_precision_history_rejected_before_packet_issuance(self):
        # Valid source cells can combine into >128-bit blended denominators.
        # Reproduce the independent review's seeded 939-row counterexample.
        raw = list(csv.DictReader(self.lines))
        rng = random.Random(13)
        rows = []
        for index in range(939):
            number = 2021 * 12 + 11 + index
            row = dict(raw[index % len(raw)], month=f'{number // 12:04}-{number % 12 + 1:02}')
            for key in CORE:
                row[key] = f'{9000000000 + int(row[key]) * 5000}.{rng.randrange(1000000):06}'
            rows.append(row)
        with self.history.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaisesRegex(ValueError, 'exact bit budget'):
            freeze(self.history, rows[-1]['month'])
        self.assertFalse(self.packet.exists())

    def test_future_rows_and_wrong_origins_rejected(self):
        self.inputs(14)
        for origin in ('2022-12', '2023-02', '2023-13', None, '2101-01'):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                freeze(self.history, origin)

    def test_csv_schema_chronology_and_values(self):
        self.inputs()
        original = self.history.read_text()
        cases = [original.replace('2022-02', '2022-01'),
                 '\n'.join(original.splitlines()[:3] + original.splitlines()[4:]),
                 original.replace('156053', '-1'), original.replace('156053', 'NaN'),
                 original.replace('156053', '1e4'), original.replace('156053', '12345678901'),
                 original.replace('156053', '1.0000001'), original.replace('month,E', 'month,E,E'),
                 original.replace('156053,6413', '156053'), original + '2023-01,1\n',
                 original.replace('149602,1290,4596', '0,0,0'),
                 original.replace('156053,6413,99670', '0,0,0')]
        for content in cases:
            with self.subTest(content=content[:80]), self.assertRaises(ValueError):
                self.history.write_text(content)
                freeze(self.history, '2022-12')

    def test_packet_tampering_including_rehashed_rules_fails(self):
        origin = self.inputs()
        packet = freeze(self.history, origin)
        for key, value in [('algorithm', 'new-rule'), ('schema', 'v2'),
                           ('held_out_validation_established', True), ('whole_society_validated', 0), ('extra', 1),
                           ('external_source_authentication', True), ('limitations', []),
                           ('implementation_sha256', {})]:
            changed = dict(packet)
            changed[key] = value
            changed.pop('content_sha256')
            changed['content_sha256'] = _hash(changed)
            with self.subTest(key=key), self.assertRaises(ValueError):
                score(self.packet, self.outcome, self.saved(changed))
        changed = json.loads(json.dumps(packet))
        changed['forecast']['lagged_weight'] = '1'
        changed.pop('content_sha256')
        changed['content_sha256'] = _hash(changed)
        with self.assertRaises(ValueError):
            score(self.packet, self.outcome, self.saved(changed))
        digest = self.saved(packet)
        with self.assertRaises(ValueError):
            score(self.packet, self.outcome, '0' * 64)
        self.packet.write_text(self.packet.read_text() + ' ')
        with self.assertRaises(ValueError):
            score(self.packet, self.outcome, digest)

    def test_outcome_must_be_exact_target_only(self):
        origin = self.inputs()
        digest = self.saved(freeze(self.history, origin))
        original = self.outcome.read_text()
        for data in (original.replace('2023-01', '2023-02'), self.history.read_text(),
                     original + self.lines[15] + '\n'):
            self.outcome.write_text(data)
            with self.assertRaises(ValueError):
                score(self.packet, self.outcome, digest)

    def test_duplicate_json_and_invalid_shape_rejected(self):
        self.inputs()
        for data in ('[]', '{"schema":"x","schema":"y"}'):
            self.packet.parent.mkdir(exist_ok=True)
            self.packet.write_text(data)
            with self.assertRaises(ValueError):
                score(self.packet, self.outcome, hashlib.sha256(self.packet.read_bytes()).hexdigest())

    def test_output_exclusivity_and_protected_tree_symlinks(self):
        self.inputs()
        payload = freeze(self.history, '2022-12')
        digest = write_report(self.packet, payload, [self.history])
        self.assertEqual(digest, hashlib.sha256(self.packet.read_bytes()).hexdigest())
        with self.assertRaises(FileExistsError):
            write_report(self.packet, payload, [self.history])
        for target in (self.history, self.history.parent / 'new.json', ROOT.parent / 'new.json'):
            with self.assertRaises(ValueError):
                write_report(target, payload, [self.history])
        link = self.root / 'link'
        link.symlink_to(self.history.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            write_report(link / 'new.json', payload, [self.history])
        link.unlink()
        for target in (self.packet, self.root / 'missing.json'):
            link.symlink_to(target)
            with self.assertRaises(FileExistsError):
                write_report(link, payload, [self.history])
            link.unlink()


if __name__ == '__main__':
    unittest.main()
