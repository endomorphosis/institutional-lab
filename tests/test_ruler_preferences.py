import copy
from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.ruler_preferences import (
    evaluate_frontier, classify_delta, finite_cap_witness, evaluate_exit_scenario)
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import scenario


class RulerPreferenceTests(unittest.TestCase):
    def test_owner_ceo_thresholds(self):
        for alpha, expected in ((1, (360,390)), (F(1,10), (36,39))):
            row = evaluate_frontier(gain=1000, loss=(1360,1390), alpha=alpha)
            self.assertEqual(row['extra_bias_tie_threshold'], expected)
            for bias, classification in ((expected[0]-1,'strict_restraint'),
                    (expected[0],'weak_restraint'),
                    (sum(expected)/F(2),'indeterminate'),
                    (expected[1],'weak_extraction'),
                    (expected[1]+1,'strict_extraction')):
                result = evaluate_frontier(gain=1000,loss=(1360,1390),alpha=alpha,private=(bias,bias))
                self.assertEqual(result['classification'], classification)

    def test_zero_exposure_and_sanction(self):
        row = evaluate_frontier(gain=1000,loss=(-100000,100000),alpha=0,kin=(4,4))
        self.assertEqual(row['delta'], (4,4)); self.assertIsNone(row['loss_threshold'])
        self.assertEqual(evaluate_frontier(gain=1000,loss=(-100000,100000),alpha=0,
            kin=(4,4),sanction=(5,5))['classification'], 'strict_restraint')

    def test_signed_loss_and_preferences(self):
        self.assertEqual(evaluate_frontier(gain=0,loss=(-2,-1))['classification'], 'strict_extraction')
        self.assertEqual(evaluate_frontier(gain=1,loss=(0,0),kin=(-2,-2))['classification'], 'strict_restraint')
        row = evaluate_frontier(gain=0,loss=(1,1),exit_preference=(2,2))
        self.assertEqual(row['delta'],(1,1))

    def test_ties_and_infimum_attainment(self):
        for lo,hi,expected in ((-2,-1,'strict_restraint'),(1,2,'strict_extraction'),
            (0,0,'tie'),(-1,0,'weak_restraint'),(0,1,'weak_extraction'),(-1,1,'indeterminate')):
            self.assertEqual(classify_delta(lo,hi),expected)
        for gain, infimum, attained in ((-1,1,False),(0,0,False),(1,0,True)):
            row = evaluate_frontier(gain=gain,loss=(0,0),product_domain=True)
            threshold = row['extra_nonnegative_bias_strict_extraction']
            self.assertEqual(threshold['guaranteed_infimum'],infimum)
            self.assertEqual(threshold['guaranteed_infimum_attained'],attained)
        row = evaluate_frontier(gain=0,loss=(-1,1))
        self.assertFalse(row['endpoints_jointly_attainable_assumed'])
        self.assertIsNone(row['extra_nonnegative_bias_strict_extraction']['possible_infimum_attained'])
        self.assertIsNone(row['extra_nonnegative_bias_strict_extraction']['possible_on_product_domain_infimum'])
        self.assertIn('false is inconclusive', row['robust_boolean_semantics'])

    def test_all_vertices_exact(self):
        bounds = dict(private=(-2,3),kin=(-1,2),favored_group=(0,4),
                      competition=(-3,1),exit_preference=(-2,5),sanction=(1,3))
        for alpha in (0,F(1,10),1):
            row = evaluate_frontier(gain=2,loss=(-1,7),alpha=alpha,product_domain=True,**bounds)
            deltas=[]
            for loss,*values in product((-1,7),*bounds.values()):
                deltas.append(alpha*(2-loss)+sum(values[:-1])-values[-1])
            self.assertEqual(row['delta'],(min(deltas),max(deltas)))

    def test_threshold_iff_and_finite_cap(self):
        for alpha,gain,loss,benefit,sanction in product((F(1,10),1),(-2,0,3),(-4,0,5),(-3,0,7),(0,2)):
            row=evaluate_frontier(gain=gain,loss=(loss,loss),alpha=alpha,
                                  private=(benefit,benefit),sanction=(sanction,sanction))
            self.assertEqual(row['restraint_weakly_optimal_certified_by_envelope'],loss>=row['loss_threshold'][0])
            witness=finite_cap_witness(gain=gain,loss_cap=loss,alpha=alpha,benefit=benefit,sanction=sanction)
            self.assertGreaterEqual(witness['minimum_delta'],1)
            for actual_loss in (loss-100,loss-1,loss):
                self.assertGreater(alpha*(gain-actual_loss)+benefit+witness['extra_bias']-sanction,0)
        self.assertGreater(finite_cap_witness(gain=0,loss_cap=0,alpha=0)['minimum_delta'],0)

    def test_adapter_nonmutation_and_identity(self):
        profile=load_capacity_profile(); before=copy.deepcopy(profile); config=scenario('adapter')
        row=evaluate_exit_scenario(profile,config,alpha=F(1,10))
        self.assertEqual(row['preference_frontier']['extra_bias_tie_threshold'],(36,39))
        self.assertEqual(row['exit_scenario']['net_owner_loss_pv'],['1360','1390'])
        self.assertEqual(profile,before)
        with self.assertRaises(ValueError): evaluate_exit_scenario(profile,config,gain=0)

    def test_invalid(self):
        for args in (dict(alpha=True),dict(alpha=.5),dict(alpha=2),dict(loss=(2,1)),
                     dict(loss=('0','1')),dict(kin=(0,)),dict(sanction=(-1,0)),
                     dict(product_domain=1),dict(gain=False)):
            kwargs=dict(gain=0,loss=(0,1));kwargs.update(args)
            with self.assertRaises((TypeError,ValueError)):evaluate_frontier(**kwargs)
        for args in (dict(epsilon=0),dict(sanction=-1),dict(alpha=-1)):
            with self.assertRaises(ValueError):finite_cap_witness(gain=0,loss_cap=1,**args)



class ExitFeedbackTests(unittest.TestCase):
    def test_slope_threshold_and_governance(self):
        from institutional_lab.ruler_preferences import evaluate_exit_feedback
        for benefit,slope in ((1,-1),(2,0),(3,1)):
            row=evaluate_exit_feedback(gain=1000,net_value_per_exit=2,
                benefit_per_exit=benefit,mass=(0,1000))
            self.assertEqual(row['slope'],slope)
            self.assertEqual(row['no_nonnegative_exit_mass_disciplines'],slope>=0)
            self.assertEqual(row['more_exit_increases_extraction_incentive'],slope>0)
        row=evaluate_exit_feedback(gain=1000,net_value_per_exit=2,benefit_per_exit=3,
                                   mass=(0,1000),sanction=2001)
        self.assertEqual(row['classification'],'strict_restraint')

    def test_mass_threshold_iff(self):
        from institutional_lab.ruler_preferences import evaluate_exit_feedback
        for benefit,gain,mass in product((-3,0,1,2,3),(-1,0,1),(0,1,2)):
            row=evaluate_exit_feedback(gain=gain,net_value_per_exit=2,
                                      benefit_per_exit=benefit,mass=(mass,mass))
            condition=row['weak_restraint_mass_condition']
            relation,threshold=condition['relation'],condition['threshold']
            result=(mass>=threshold if relation=='at_least' else mass<=threshold
                    if relation=='at_most' else relation=='all')
            self.assertEqual(result,row['delta'][1]<=0)


class PreferenceRunnerTests(unittest.TestCase):
    @staticmethod
    def runner():
        import importlib.util
        from pathlib import Path
        path=Path(__file__).resolve().parents[1]/'validation/ruler_preferences/run_checks.py'
        spec=importlib.util.spec_from_file_location('preference_runner',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module

    def test_output_guard(self):
        import tempfile
        from pathlib import Path
        runner=self.runner()
        for name in ('empirical/v23/manifest.json','validation/empirical_exit/scenario_results.json',
                     'institutional_lab/ruler_preferences.py','validation/ruler_preferences/frozen_design.json'):
            with self.assertRaises(ValueError):runner.safe_output_path(runner.ROOT/name)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); existing=root/'existing.json';existing.write_text('untouched')
            alias=root/'alias.json';alias.symlink_to(runner.ROOT/'empirical/v23/manifest.json')
            for path in (existing,alias,root/'bad.py'):
                with self.assertRaises(ValueError):runner.safe_output_path(path)
            self.assertEqual(existing.read_text(),'untouched')

    def test_verification_failure_and_determinism(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        runner=self.runner()
        with tempfile.TemporaryDirectory() as temp:
            output=Path(temp)/'new'/'result.json'
            with patch('sys.argv',['run_checks.py','--output',str(output)]):
                with patch('empirical.v23.ingest.verify',side_effect=ValueError('tampered')):
                    with self.assertRaisesRegex(ValueError,'tampered'):runner.main()
            self.assertFalse(output.parent.exists())
        first=runner.run();self.assertEqual(first,runner.run())
        self.assertEqual(len(first['cases']),108)
        self.assertEqual(first['favorable_governance']['preference_frontier']['classification'],'strict_restraint')

if __name__ == '__main__': unittest.main()
