import copy
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.blend_block_influence import ALL_WEIGHTINGS, BLOCK_LENGTHS, summarize
from empirical.v24.blend_influence_diagnostic import summarize as single_omission
from empirical.v24.online_blend_brier import BASELINES, WEIGHTINGS, evaluate
from institutional_lab.empirical_exit_game import _hash


def fixture(deltas, masses):
    records = []
    for i, (delta, mass) in enumerate(zip(deltas, masses)):
        records.append(dict(
            origin_month=f'2024-{i+1:02}', target_month=f'2024-{i+2:02}',
            realized_core_mass_thousands=str(mass),
            models={method: {weighting: {'excess_brier': str(F(1, 2) +
                    (delta if method == 'online_blend' else 0))} for weighting in WEIGHTINGS}
                    for method in (*BASELINES, 'online_blend')}))
    mean = sum(deltas) / len(deltas)
    pooled = sum(d * w for d, w in zip(deltas, masses)) / sum(masses)
    return dict(endpoints=records, online_blend_vs_baselines={
        w: {b: {'mean_excess_brier_difference': str(mean)} for b in BASELINES} for w in WEIGHTINGS},
        pooled_online_blend_minus_baseline_excess_brier={b: str(pooled) for b in BASELINES})


class BlendBlockInfluenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matched = evaluate(ROOT / 'sources/monthly.csv')
        cls.result = summarize(cls.matched)

    def test_all_blocks_direct_weighted_recomputation_and_support(self):
        """Sum retained endpoints directly, independently of block subtraction."""
        records = self.matched['endpoints']
        self.assertEqual(self.result['endpoint_count'], 24)
        self.assertEqual(self.result['block_lengths'], list(BLOCK_LENGTHS))
        self.assertEqual(self.result['baselines'], list(BASELINES))
        self.assertEqual(self.result['weightings'], list(ALL_WEIGHTINGS))
        pairs = [dict(origin_month=r['origin_month'], target_month=r['target_month']) for r in records]
        self.assertEqual(self.result['endpoints'], pairs)
        for weighting in ALL_WEIGHTINGS:
            row = 'realized_core_origin_weighted_mean' if weighting == 'pooled_realized_core' else weighting
            def weight(r):
                return F(r['realized_core_mass_thousands']) if weighting == 'pooled_realized_core' else F(1)
            for base in BASELINES:
                def direct(rs):
                    return sum(weight(r) * (F(r['models']['online_blend'][row]['excess_brier']) -
                                           F(r['models'][base][row]['excess_brier'])) for r in rs) / sum(weight(r) for r in rs)
                c = self.result['comparisons'][weighting][base]
                full = direct(records)
                self.assertEqual(F(c['full_difference']), full)
                self.assertEqual(F(c['full_evaluation_weight']), sum(weight(r) for r in records))
                for length in BLOCK_LENGTHS:
                    blocks = c['by_block_length'][str(length)]
                    self.assertEqual(blocks['block_count'], 25 - length)
                    self.assertEqual(len(blocks['omissions']), 25 - length)
                    vals = []
                    for start, omission in enumerate(blocks['omissions']):
                        stop = start + length
                        kept, removed = records[:start] + records[stop:], records[start:stop]
                        self.assertEqual(omission['omitted_endpoints'], pairs[start:stop])
                        self.assertEqual(omission['first_omitted_target_month'], pairs[start]['target_month'])
                        self.assertEqual(omission['last_omitted_target_month'], pairs[stop-1]['target_month'])
                        self.assertEqual(omission['omitted_endpoint_count'], length)
                        self.assertEqual(omission['retained_endpoint_count'], 24 - length)
                        self.assertEqual(F(omission['omitted_evaluation_weight']), sum(weight(r) for r in removed))
                        self.assertEqual(F(omission['retained_evaluation_weight']), sum(weight(r) for r in kept))
                        self.assertEqual(F(omission['omitted_difference']), direct(removed))
                        remaining = direct(kept)
                        self.assertEqual(F(omission['remaining_difference']), remaining)
                        direction = 'blend_better' if remaining < 0 else 'baseline_better' if remaining > 0 else 'tie'
                        self.assertEqual(omission['remaining_direction'], direction)
                        a, b = (F(omission[name + '_contribution_to_full_difference'])
                                for name in ('omitted', 'retained'))
                        self.assertEqual(a, direct(removed) * sum(weight(r) for r in removed) / sum(weight(r) for r in records))
                        self.assertEqual(b, remaining * sum(weight(r) for r in kept) / sum(weight(r) for r in records))
                        self.assertEqual(a + b, full)
                        vals.append(remaining)
                    self.assertEqual(F(blocks['minimum_remaining_difference']), min(vals))
                    self.assertEqual(F(blocks['maximum_remaining_difference']), max(vals))
                    self.assertEqual(blocks['remaining_direction_counts'], dict(
                        blend_better=sum(v < 0 for v in vals), tie=sum(v == 0 for v in vals),
                        baseline_better=sum(v > 0 for v in vals)))
                    sign = lambda x: (x > 0) - (x < 0)
                    self.assertEqual(blocks['direction_changes'], sum(sign(v) != sign(full) for v in vals))

    def test_single_month_parity_and_observed_reversals(self):
        original = single_omission(self.matched)
        for weighting in ALL_WEIGHTINGS:
            for base in BASELINES:
                new = self.result['comparisons'][weighting][base]
                old = original['comparisons'][weighting][base]
                for key in ('full_difference', 'full_direction'):
                    self.assertEqual(new[key], old[key])
                one = new['by_block_length']['1']
                for key in ('minimum_remaining_difference', 'maximum_remaining_difference',
                            'remaining_direction_counts', 'direction_changes'):
                    self.assertEqual(one[key], old[key])
                for current, prior in zip(one['omissions'], old['omissions']):
                    self.assertEqual(current['remaining_difference'], prior['remaining_difference'])
                    self.assertEqual(current['omitted_difference'], prior['omitted_endpoint_difference'])
        for weighting in ALL_WEIGHTINGS[1:]:
            comparison = self.result['comparisons'][weighting]['lagged']
            self.assertEqual(comparison['full_direction'], 'blend_better')
            self.assertEqual([comparison['by_block_length'][str(k)]['direction_changes']
                              for k in BLOCK_LENGTHS], [0, 0, 2, 5])
        sample = self.result['comparisons']['origin_stock_weighted_mean']['lagged']['by_block_length']['6']
        largest = max(sample['omissions'], key=lambda r: F(r['remaining_difference']))
        self.assertEqual((largest['first_omitted_target_month'], largest['last_omitted_target_month']),
                         ('2023-08', '2024-01'))

    def test_exact_ties_unequal_weights_and_largest_allowed_block(self):
        report = fixture([F(-1, 10), F(1, 10), F(0), F(0)], [1, 2, 3, 4])
        result = summarize(report, [3, 1, 2])
        self.assertEqual(result['block_lengths'], [1, 2, 3])
        equal = result['comparisons']['equal_row_mean']['lagged']
        self.assertEqual(equal['full_direction'], 'tie')
        self.assertEqual(equal['by_block_length']['1']['remaining_direction_counts'],
                         {'blend_better': 1, 'tie': 2, 'baseline_better': 1})
        self.assertEqual(equal['by_block_length']['1']['direction_changes'], 2)
        pooled = result['comparisons']['pooled_realized_core']['lagged']
        self.assertEqual(F(pooled['full_difference']), F(1, 100))
        self.assertEqual([F(r['remaining_difference']) for r in pooled['by_block_length']['3']['omissions']],
                         [F(0), F(-1, 10)])
        self.assertEqual([r['retained_endpoint_count'] for r in pooled['by_block_length']['3']['omissions']], [1, 1])

    def test_input_guards_are_active(self):
        sample = fixture([F(0)] * 4, [1] * 4)
        for lengths in ([], (), '1', [True], [1.0], [0], [-1], [4], [1, 1], [None]):
            with self.subTest(lengths=lengths), self.assertRaises(ValueError):
                summarize(sample, lengths)
        variants = []
        for month in ('2024-00', '2024-13', '0000-01', '2024-2', '2024/02', 202402):
            bad = copy.deepcopy(sample)
            bad['endpoints'][0]['target_month'] = month
            variants.append(bad)
        for mode in ('empty', 'single', 'duplicate', 'gap', 'wrong_origin', 'wrong_target', 'aggregate', 'pooled_aggregate'):
            bad = copy.deepcopy(sample)
            if mode == 'empty': bad['endpoints'] = []
            elif mode == 'single': bad['endpoints'] = bad['endpoints'][:1]
            elif mode == 'duplicate': bad['endpoints'][1] = copy.deepcopy(bad['endpoints'][0])
            elif mode == 'gap': bad['endpoints'].pop(1)
            elif mode == 'wrong_origin': bad['endpoints'][0]['origin_month'] = '2023-12'
            elif mode == 'wrong_target': bad['endpoints'][0]['target_month'] = '2024-03'
            elif mode == 'aggregate': bad['online_blend_vs_baselines']['equal_row_mean']['lagged']['mean_excess_brier_difference'] = '1'
            else: bad['pooled_online_blend_minus_baseline_excess_brier']['lagged'] = '1'
            variants.append(bad)
        for count in (0, 3, 5, '4', 4.0, True):
            bad = copy.deepcopy(sample)
            bad['endpoint_count'] = count
            variants.append(bad)
        for value in ('0', '-1', True, 1.0, 'NaN', '1/0'):
            bad = copy.deepcopy(sample)
            bad['endpoints'][0]['realized_core_mass_thousands'] = value
            variants.append(bad)
        for value in ('-1', '3', False, .5, 'Infinity', '1/0'):
            bad = copy.deepcopy(sample)
            bad['endpoints'][0]['models']['online_blend']['equal_row_mean']['excess_brier'] = value
            variants.append(bad)
        for i, bad in enumerate(variants):
            with self.subTest(variant=i), self.assertRaises(ValueError):
                summarize(bad, [1])

    def test_nonmutation_provenance_and_reordering(self):
        original = copy.deepcopy(self.matched)
        summarize(self.matched)
        self.assertEqual(original, self.matched)
        self.assertEqual(self.result['matched_report_hash'], _hash(original))
        reversed_input = copy.deepcopy(original)
        reversed_input['endpoints'].reverse()
        changed = summarize(reversed_input)
        self.assertEqual(changed['comparisons'], self.result['comparisons'])
        self.assertEqual(changed['endpoints'], self.result['endpoints'])
        self.assertNotEqual(changed['matched_report_hash'], self.result['matched_report_hash'])

    def test_cli_reproduction_and_output_guards(self):
        with tempfile.TemporaryDirectory(dir=ROOT.parents[1] / 'runs') as tmp:
            output = Path(tmp) / 'report.json'
            cmd = [sys.executable, '-m', 'empirical.v24.blend_block_influence', '--output', str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            result = json.loads(output.read_text())
            self.assertFalse(result.pop('source_verification')['external_source_authentication'])
            self.assertEqual(result.pop('labor_csv_sha256'),
                             hashlib.sha256((ROOT / 'sources/monthly.csv').read_bytes()).hexdigest())
            self.assertEqual(result, self.result)
            before = output.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(output.read_bytes(), before)
            guarded = ROOT / 'sources' / 'forbidden-block-influence-test.json'
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(guarded)], capture_output=True).returncode, 0)
            self.assertFalse(guarded.exists())
            alias = Path(tmp) / 'source-alias'
            alias.symlink_to(ROOT)
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(alias / 'forbidden.json')], capture_output=True).returncode, 0)
            self.assertFalse((ROOT / 'forbidden.json').exists())


if __name__ == '__main__':
    unittest.main()
