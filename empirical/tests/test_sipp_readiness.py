import itertools
import unittest
from empirical.sipp_mobility.readiness import repeat_bounds, audit, weight
from empirical.tests.test_sipp_ingest import row


class ReadinessTests(unittest.TestCase):
    def test_exhaustive_binary_completions(self):
        for size in range(7):
            for pattern in itertools.product((0,1,None),repeat=size):
                ones=pattern.count(1); seen=size-pattern.count(None)
                actual=[int(ones+sum(fill)>=2) for fill in itertools.product((0,1),repeat=size-seen)]
                self.assertEqual(repeat_bounds(ones,seen,size),(min(actual),max(actual)))
        for args in [(True,1),(2,1),(-1,0),(0,12)]:
            with self.assertRaises(ValueError):repeat_bounds(*args)

    def test_weight_person_unit_and_partial_flags(self):
        records=[row(m,WPFINWGT='2.125',TMOVER='2' if m==2 else '' if m in (1,3) else '1') for m in range(1,13)]
        records.append(row(12,SSUID='00000000000002',SPANEL='2022',SWAVE='2',WPFINWGT='3.250'))
        out=audit(records)
        self.assertEqual(out['december_weight_audit']['2023']['weight_sum'],dict(numerator=17,denominator=8))
        self.assertEqual(out['fixed_cohort']['baseline_adults'],1)
        self.assertEqual(out['repeat_flag_share_bounds'],[dict(numerator=0,denominator=1),dict(numerator=1,denominator=1)])
        self.assertEqual(out,audit(iter(reversed(records))))
        self.assertFalse(out['population_estimation_ready'])
        with self.assertRaises(ValueError):audit(records+[records[-1]])

    def test_invalid_weights_and_empty(self):
        for x in ('NaN','Infinity','-1','garbage',''):
            with self.assertRaises(ValueError):weight(x)
        self.assertEqual(audit([])['repeat_flag_share_bounds'],[None,None])


if __name__=='__main__':unittest.main()
