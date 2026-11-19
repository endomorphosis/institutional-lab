import json
from fractions import Fraction as F
from pathlib import Path
import unittest

from empirical.sipp_mobility.conditional_ratio import calculate, encoded, QA_HASH


def exact(x):
    return F(int(x['numerator']), int(x['denominator']))


class ConditionalRatioTests(unittest.TestCase):
    def test_centering_and_ratio_not_mean_of_weights(self):
        ns=[1]+[1]*120+[3]*120; ds=[2]+[2]*120+[4]*120
        r=calculate(ns,ds,F(11,10),2,2,1,F(1,10))
        self.assertEqual(exact(r['primary_ratio']), F(11,20))
        self.assertEqual(exact(r['replicate_ratio_mean']),F(5,8))
        vp=(120*(F(1,2)-F(11,20))**2+120*(F(3,4)-F(11,20))**2)/60
        self.assertEqual(exact(r['primary_centered_fay_quadratic']),vp)
        self.assertEqual(exact(r['replicate_base_centered_fay_quadratic']), F(1,8))
        self.assertEqual(exact(r['centering_difference']),vp-F(1,8))
        self.assertIsNone(r['population_standard_error'])

    def test_envelope_and_scaling(self):
        r=calculate([2]*241,[10]*241,2,10,5,1,F(1,10))
        low,high=map(exact,r['primary_weight_perturbation_envelope'])
        self.assertEqual(low,F(19,103)); self.assertEqual(high,F(21,97))
        scaled=calculate([20]*241,[100]*241,20,100,5,1,1)
        self.assertEqual(r,scaled)
        self.assertEqual(exact(r['primary_centered_fay_quadratic']),0)

    def test_guards_and_exact_serialization(self):
        args=([1]*241,[2]*241,1,2,2,1,0)
        self.assertEqual(exact(calculate(*args)['primary_ratio']),F(1,2))
        for index,value in [(0,[1]*240),(1,[0]*241),(2,3),(3,0),(4,True),(5,3),(6,-1),(2,1.0)]:
            changed=list(args); changed[index]=value
            with self.assertRaises(ValueError):calculate(*changed)
        with self.assertRaises(ValueError):calculate([1]*241,[2]*241,1,2,2,1,2)
        with self.assertRaises(ValueError):calculate([1]*241,[2]*241,0,2,2,1,0)
        huge=encoded(F(1,10**5000+1))
        self.assertEqual(len(huge['denominator']),5001)
        self.assertEqual(huge['value'],0.0)

    def test_retained_arithmetic(self):
        root=Path(__file__).resolve().parents[2]
        report=json.loads((root/'validation/sipp_conditional_ratio/report.json').read_text())
        qa=json.loads((root/'validation/sipp_replicate_join/report.json').read_text())['result']
        out=calculate([F(n,qa['weight_scale']) for n in qa['matched_complete_numerator_units']],
                      [F(d,qa['weight_scale']) for d in qa['matched_complete_denominator_units']],
                      exact(report['primary_matched_numerator']),exact(report['primary_matched_denominator']),
                      report['domain_people'],report['repeat_people'],
                      exact(report['per_person_primary_base_maximum_difference']))
        self.assertEqual(report['aggregate_source_sha256'],QA_HASH)
        self.assertEqual(out,report['result'])
        self.assertTrue(report['primary_point_invariant_to_zero_weight_exclusions'])
