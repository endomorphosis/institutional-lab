import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.blend_reference_bins import STATES, _bin_index, _paired_summary, summarize
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate
from empirical.v24.rolling_share_forecast import evaluate as forecast
from institutional_lab.empirical_exit_game import _hash


class ReferenceBinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matched = evaluate(ROOT / 'sources/monthly.csv')
        cls.forecasts = forecast(ROOT / 'sources/monthly.csv')
        cls.result = summarize(cls.matched, cls.forecasts)

    def test_independent_membership_losses_and_accounting(self):
        origins = {r['origin_month']: r for r in self.forecasts['origins']}
        found_different_membership = False
        for i, state in enumerate(STATES):
            for j, dest in enumerate(STATES):
                cell = self.result['cells'][state][dest]
                seen = []
                totals = {m: F(0) for m in BASELINES}
                for k, b in enumerate(cell['bins']):
                    selected = []
                    for e in self.matched['endpoints']:
                        p = F(origins[e['origin_month']]['matrices']['lagged'][i][j])
                        if F(k,10) <= p and (p <= F(k+1,10) if k == 9 else p < F(k+1,10)):
                            selected.append(e)
                    pairs = [dict(origin_month=e['origin_month'], target_month=e['target_month']) for e in selected]
                    self.assertEqual(b['endpoints'], sorted(pairs, key=lambda p: (p['origin_month'], p['target_month'])))
                    self.assertEqual(b['count'], len(selected)); seen.extend((p['origin_month'], p['target_month']) for p in pairs)
                    errors = {}
                    for m in METHODS:
                        ps = [F((e['online_blend_prediction']['transition_matrix'] if m == 'online_blend'
                                 else origins[e['origin_month']]['matrices'][m])[i][j]) for e in selected]
                        qs = [F(e['observed_transition_rows'][i][j]) for e in selected]
                        errors[m] = [p-q for p,q in zip(ps,qs)]
                        found_different_membership |= any(not (F(k,10) <= p and (p <= F(k+1,10) if k == 9 else p < F(k+1,10))) for p in ps)
                        model = b['models'][m]
                        if selected:
                            self.assertEqual(F(model['mean_squared_residual']), sum(e*e for e in errors[m])/len(selected))
                            self.assertEqual(F(model['mean_signed_residual']), sum(errors[m])/len(selected))
                            self.assertEqual(F(model['mean_observed_share']), sum(qs)/len(qs))
                            self.assertEqual(F(model['mean_prediction']), sum(ps)/len(ps))
                        else:
                            self.assertTrue(all(v is None for v in model.values()))
                    for m in BASELINES:
                        ds = [a*a-c*c for a,c in zip(errors['online_blend'], errors[m])]
                        comparison = b['online_blend_minus_baselines'][m]
                        expected = _paired_summary(ds, 24)
                        for key,value in expected.items():
                            self.assertEqual(None if comparison[key] is None else F(comparison[key]), value)
                        totals[m] += F(comparison['contribution_to_full_sample_difference'])
                self.assertEqual(len(seen), 24); self.assertEqual(len(set(seen)), 24)
                for m in BASELINES:
                    self.assertEqual(totals[m], F(cell['full_sample_paired_differences'][m]))
        self.assertTrue(found_different_membership)

    def test_ties_cancellation_and_empty(self):
        self.assertEqual([_bin_index(F(k,10)) for k in range(11)], list(range(10)) + [9])
        self.assertEqual(_bin_index(F(999,10000)), 0)
        for value in (F(-1,10), F(11,10)):
            with self.assertRaises(ValueError): _bin_index(value)
        b = _paired_summary([F(-1,10), F(0), F(1,10)], 6)
        self.assertEqual(b['mean_paired_squared_residual_difference'], 0)
        self.assertEqual(b['contribution_to_full_sample_difference'], 0)
        self.assertEqual([b[k] for k in ('blend_lower_months','tied_months','blend_higher_months')], [1,1,1])
        self.assertEqual(_paired_summary([], 6)['mean_paired_squared_residual_difference'], None)
        self.assertEqual(_paired_summary([], 6)['contribution_to_full_sample_difference'], 0)
        for ds,n in [([],0),([],True),([F(0)] ,0),([0,0],1),([0.1],1),([True],1)]:
            with self.assertRaises(ValueError): _paired_summary(ds,n)

    def test_validation_order_and_nonmutation(self):
        before = copy.deepcopy((self.matched, self.forecasts))
        r = copy.deepcopy(self.matched); r['endpoints'].reverse()
        self.assertEqual(summarize(r,self.forecasts)['cells'], self.result['cells'])
        self.assertEqual((self.matched,self.forecasts), before)
        self.assertEqual(self.result['matched_report_hash'], _hash(self.matched))
        for kind in ('hash','count','duplicate','matrix','score','weight','empty'):
            bad = copy.deepcopy(self.matched)
            if kind == 'hash': bad['forecast_report_hash'] = 'bad'
            if kind == 'count': bad['endpoint_count'] += 1
            if kind == 'duplicate': bad['endpoints'].append(copy.deepcopy(bad['endpoints'][0]))
            if kind == 'matrix': bad['endpoints'][0]['observed_transition_rows'][0] = ['1','1','1']
            if kind == 'score': bad['endpoints'][0]['models']['lagged']['by_state']['E']['excess_brier'] = '1'
            if kind == 'weight': bad['endpoints'][0]['online_blend_prediction']['lagged_weight'] = '1/3'
            if kind == 'empty': bad['endpoints'] = []
            with self.subTest(kind=kind), self.assertRaises(ValueError): summarize(bad,self.forecasts)

    def test_cli_reproduction_and_protection(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as tmp:
            p = Path(tmp)/'report.json'
            command = [sys.executable,'-m','empirical.v24.blend_reference_bins','--output',str(p)]
            subprocess.run(command, check=True, capture_output=True)
            report = json.loads(p.read_text())
            del report['source_verification'], report['labor_csv_sha256']
            self.assertEqual(report, self.result)
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)
            forbidden = ROOT/'sources'/'forbidden-reference-test.json'
            self.assertNotEqual(subprocess.run(command[:-1]+[str(forbidden)],capture_output=True).returncode,0)
            self.assertFalse(forbidden.exists())
