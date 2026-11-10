import copy
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.v22.evaluate import ROOT
from empirical.v24.forecast_packet import freeze, score
from empirical.v24.forecast_panel import evaluate, plan, _summary
from empirical.v24.online_blend_brier import evaluate as brier_evaluate, METHODS, WEIGHTINGS
from empirical.v24.online_blend_log_score import evaluate as log_evaluate, POS_INF, NEG_INF, UNDEFINED
from institutional_lab.empirical_exit_game import _hash


class ForecastPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.lines = (ROOT / 'sources/monthly.csv').read_text().splitlines()
        cls.inventory = []
        for index in range(13, len(cls.lines) - 1):
            origin = cls.lines[index].split(',')[0]
            history, packet, outcome = (cls.root / f'{origin}-{suffix}' for suffix in ('history.csv', 'packet.json', 'outcome.csv'))
            history.write_text('\n'.join(cls.lines[:index + 1]) + '\n')
            outcome.write_text(cls.lines[0] + '\n' + cls.lines[index + 1] + '\n')
            packet.write_text(json.dumps(freeze(history, origin)))
            cls.inventory.append(dict(origin_month=origin, forecast=str(packet), outcome=str(outcome),
                forecast_sha256=hashlib.sha256(packet.read_bytes()).hexdigest()))
        cls.brier = brier_evaluate(ROOT / 'sources/monthly.csv')
        cls.logs = log_evaluate(ROOT / 'sources/monthly.csv')

    def setUp(self):
        self.local = tempfile.TemporaryDirectory()
        self.addCleanup(self.local.cleanup)
        self.work = Path(self.local.name)
        self.plan_path = self.work / 'plans/plan.json'
        self.inventory_path = self.work / 'inputs/inventory.json'
        self.plan_path.parent.mkdir()
        self.inventory_path.parent.mkdir()
        self.saved_plan = plan('2022-12', '2024-11')
        self.save()

    def save(self, declared=None, inventory=None):
        self.plan_path.write_text(json.dumps(self.saved_plan if declared is None else declared))
        self.digest = hashlib.sha256(self.plan_path.read_bytes()).hexdigest()
        self.inventory_path.write_text(json.dumps(self.inventory if inventory is None else inventory))

    def evaluate(self):
        return evaluate(self.plan_path, self.inventory_path, self.digest)

    def test_complete_panel_reconciles_every_endpoint_and_historical_summary(self):
        result = self.evaluate()
        self.assertTrue(result['complete'])
        self.assertEqual(result['endpoint_count'], 24)
        self.assertEqual(result['summary']['realized_core_mass_thousands'], self.brier['pooled_realized_core_mass_thousands'])
        for entry, endpoint in zip(self.inventory, result['endpoints']):
            self.assertEqual(endpoint, score(entry['forecast'], entry['outcome'], entry['forecast_sha256']))
        for method in METHODS:
            summary = result['summary']['models'][method]
            for weighting in WEIGHTINGS:
                self.assertEqual(summary['equal_month'][weighting]['brier'], self.brier['summary'][weighting][method])
                self.assertEqual(summary['equal_month'][weighting]['log_score'], self.logs['summary'][weighting][method])
            self.assertEqual(summary['pooled_realized_core']['brier'], self.brier['pooled_realized_core_weighted_summary'][method])
            self.assertEqual(summary['pooled_realized_core']['log_score'], self.logs['pooled_realized_core_weighted_summary'][method])
            self.assertEqual(F(summary['equal_month_stock_share_tv']), sum(F(r['models'][method]['stock_share_total_variation']) for r in result['endpoints']) / 24)
        for method in METHODS[:-1]:
            comparison = result['summary']['online_blend_minus_baselines'][method]
            for weighting in WEIGHTINGS:
                self.assertEqual(comparison['equal_month'][weighting]['excess_brier_difference'], self.brier['online_blend_vs_baselines'][weighting][method]['mean_excess_brier_difference'])
                self.assertEqual(comparison['equal_month'][weighting]['excess_log_loss_difference'], self.logs['online_blend_vs_baselines'][weighting][method]['mean_excess_log_loss_difference'])
        self.assertFalse(result['held_out_validation_established'])
        self.assertFalse(result['external_source_authentication'])

    def test_plan_opens_no_forecast_or_outcome_and_handles_year_rollover(self):
        with patch('empirical.v24.forecast_panel._read', side_effect=AssertionError('data read')):
            result = plan('2024-12', '2025-01')
        self.assertEqual(result['endpoints'], [dict(origin_month='2024-12', target_month='2025-01'), dict(origin_month='2025-01', target_month='2025-02')])
        result['limitations'].clear()
        self.assertTrue(plan('2024-12', '2025-01')['limitations'])

    def test_plan_calendar_bounds(self):
        for first, last in [('2022-11', '2023-01'), ('2023-02', '2023-01'), ('2023-01', '2033-01'), ('2100-12', '2100-12'), (False, '2023-01'), ('2023-1', '2023-01')]:
            with self.subTest(first=first, last=last), self.assertRaises(ValueError):
                plan(first, last)
        self.assertEqual(plan('2023-01', '2032-12')['endpoint_count'], 120)
        self.assertEqual(plan('2100-11', '2100-11')['endpoints'][0]['target_month'], '2100-12')

    def test_missing_duplicate_extra_and_wrong_origins_fail_before_scoring(self):
        wrong = copy.deepcopy(self.inventory)
        wrong[-1]['origin_month'] = '2024-12'
        for inventory in ([], self.inventory[:-1], self.inventory + self.inventory[:1], self.inventory[:-1] + self.inventory[:1], wrong):
            self.save(inventory=inventory)
            with patch('empirical.v24.forecast_panel.score', side_effect=AssertionError('should not score')):
                with self.assertRaises(ValueError):
                    self.evaluate()

    def test_inventory_order_is_not_a_selection_rule(self):
        expected = self.evaluate()
        self.save(inventory=list(reversed(self.inventory)))
        result = self.evaluate()
        self.assertEqual(result['endpoints'], expected['endpoints'])
        self.assertEqual(result['summary'], expected['summary'])
        self.assertNotEqual(result['inventory_file_sha256'], expected['inventory_file_sha256'])

    def test_tampered_plan_even_with_new_hash_rejected_before_inventory(self):
        for key, value in [('endpoint_count', 24.0), ('held_out_validation_established', 0), ('methods', ['online_blend']), ('limitations', []), ('implementation_sha256', '0' * 64), ('extra', True)]:
            declared = copy.deepcopy(self.saved_plan)
            declared[key] = value
            declared.pop('content_sha256')
            declared['content_sha256'] = _hash(declared)
            self.save(declared=declared)
            with patch('empirical.v24.forecast_panel._inventory', side_effect=AssertionError('should not read inventory')):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    self.evaluate()

    def test_changed_file_digest_and_duplicate_json_keys(self):
        self.plan_path.write_text(self.plan_path.read_text() + ' ')
        with self.assertRaises(ValueError):
            self.evaluate()
        for text in ('[]', '{"schema":1,"schema":2}'):
            self.plan_path.write_text(text)
            self.digest = hashlib.sha256(self.plan_path.read_bytes()).hexdigest()
            with self.assertRaises(ValueError):
                self.evaluate()
        self.save()
        self.inventory_path.write_text('[{"origin_month":"2022-12","origin_month":"2023-01"}]')
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_inventory_schema_types_and_bad_digests(self):
        for key, value in [('forecast', None), ('outcome', ''), ('outcome', 'bad\x00path'), ('forecast_sha256', 'a' * 63), ('forecast_sha256', 'F' * 64), ('origin_month', 202212), ('extra', True)]:
            inventory = copy.deepcopy(self.inventory)
            inventory[0][key] = value
            self.save(inventory=inventory)
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.evaluate()

    def test_no_partial_result_on_missing_file_bad_forecast_or_wrong_slot(self):
        cases = []
        for key, value in [('outcome', str(self.work / 'absent.csv')), ('forecast_sha256', '0' * 64), ('outcome', self.inventory[-2]['outcome'])]:
            inventory = copy.deepcopy(self.inventory)
            inventory[-1][key] = value
            cases.append(inventory)
        inventory = copy.deepcopy(self.inventory)
        inventory[-1] = dict(inventory[-2], origin_month=inventory[-1]['origin_month'])
        cases.append(inventory)
        for inventory in cases:
            self.save(inventory=inventory)
            with self.assertRaises((ValueError, OSError)):
                self.evaluate()

    def test_single_endpoint_relative_paths_and_cold_start_tie(self):
        inventory = [dict(self.inventory[0])]
        # Relative references are relative to the inventory, not the process cwd.
        for key in ('forecast', 'outcome'):
            source = Path(inventory[0][key])
            target = self.inventory_path.parent / source.name
            target.write_bytes(source.read_bytes())
            inventory[0][key] = source.name
        self.save(declared=plan('2022-12', '2022-12'), inventory=inventory)
        result = self.evaluate()
        comparison = result['summary']['online_blend_minus_baselines']['expanding_pooled']
        self.assertEqual(F(comparison['equal_month_stock_share_tv_difference']), 0)
        for weighting in WEIGHTINGS:
            self.assertEqual(F(comparison['equal_month'][weighting]['excess_brier_difference']), 0)
            self.assertEqual(comparison['equal_month'][weighting]['excess_log_loss_difference'], 0)

    def test_unequal_mass_pooling_and_infinity_are_not_finite_only_means(self):
        first = score(self.inventory[0]['forecast'], self.inventory[0]['outcome'], self.inventory[0]['forecast_sha256'])
        second = copy.deepcopy(first)
        first['realized_core_mass_thousands'], second['realized_core_mass_thousands'] = '1', '9'
        for method in METHODS:
            for weighting in WEIGHTINGS:
                first['models'][method]['brier'][weighting]['excess_brier'] = '0'
                second['models'][method]['brier'][weighting]['excess_brier'] = '1'
        for weighting in WEIGHTINGS:
            first['models']['online_blend']['log_score'][weighting]['excess_log_loss'] = POS_INF
            second['models']['online_blend']['log_score'][weighting]['excess_log_loss'] = 1.0
        result = _summary([first, second])
        for method in METHODS:
            self.assertEqual(result['models'][method]['pooled_realized_core']['brier']['excess_brier'], F(9, 10))
            self.assertEqual(result['models'][method]['equal_month'][WEIGHTINGS[2]]['brier']['excess_brier'], F(1, 2))
        self.assertEqual(result['models']['online_blend']['equal_month'][WEIGHTINGS[0]]['log_score']['excess_log_loss'], POS_INF)
        self.assertEqual(result['online_blend_minus_baselines']['persistence']['equal_month'][WEIGHTINGS[0]]['excess_log_loss_difference'], UNDEFINED)
        result = _summary([score(self.inventory[0]['forecast'], self.inventory[0]['outcome'], self.inventory[0]['forecast_sha256'])])
        self.assertEqual(result['online_blend_minus_baselines']['persistence']['equal_month'][WEIGHTINGS[0]]['excess_log_loss_difference'], NEG_INF)

    def cli(self, *args):
        return subprocess.run([sys.executable, '-m', 'empirical.v24.forecast_panel', *map(str, args)], text=True, capture_output=True)

    def test_cli_plan_score_hashes_exclusive_output_and_protected_input_trees(self):
        planned = self.work / 'planned/plan.json'
        response = self.cli('plan', '--first-origin', '2022-12', '--last-origin', '2022-12', '--output', planned)
        self.assertEqual(response.returncode, 0, response.stderr)
        digest = response.stdout.strip()
        self.assertEqual(digest, hashlib.sha256(planned.read_bytes()).hexdigest())
        self.save(inventory=self.inventory[:1])
        args = ['score', '--plan', planned, '--plan-sha256', digest, '--inventory', self.inventory_path, '--output']
        output = self.work / 'reports/score.json'
        response = self.cli(*args, output)
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertEqual(response.stdout.strip(), hashlib.sha256(output.read_bytes()).hexdigest())
        output_digest = response.stdout.strip()
        for path in (output, self.inventory_path.parent / 'report.json', Path(self.inventory[0]['forecast']).parent / 'panel-test-output.json', ROOT / 'panel-test-output.json'):
            response = self.cli(*args, path)
            self.assertNotEqual(response.returncode, 0)
        link = self.work / 'link'
        link.symlink_to(Path(self.inventory[0]['forecast']).parent, target_is_directory=True)
        self.assertNotEqual(self.cli(*args, link / 'panel-test-output.json').returncode, 0)
        self.assertEqual(hashlib.sha256(output.read_bytes()).hexdigest(), output_digest)


if __name__ == '__main__':
    unittest.main()
