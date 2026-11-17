"""Joint age-ratio SDR checks; synthetic algebra is not historical evidence."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest
from empirical.pums_mobility import age_profile as a, pilot
from empirical.tests.test_pums_mobility import archive, row

class PumsAgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((pilot.ROOT/'age_aggregates.json').read_text())
        cls.pooled=json.loads((pilot.ROOT/'aggregates.json').read_text())
        cls.report=a.evaluate()
        cls.vectors=[[F(x) for x in cls.report['by_age'][age]['full_and_replicate_ratios']]
                     for age in a.AGES]
        cls.cov=a.covariance(cls.vectors)

    def test_all_age_boundaries(self):
        lower=1
        for label,upper in zip(a.AGES,a.UPPER):
            for age in range(lower,upper+1): self.assertEqual(a.age_bin(age),label)
            lower=upper+1
        for age in (0,100,True,1.,'1'):
            with self.assertRaises(ValueError): a.age_bin(age)

    def test_source_partition_and_signed_replicates(self):
        rows=[row(age=0,mig='',serial='infant')]
        rows += [row(age=upper,serial=str(i),replicate=-1) for i,upper in enumerate(a.UPPER)]
        raw=archive(rows)
        data=a.extract_archive(raw)
        for g in data['groups'].values():
            self.assertEqual(g['sample_records'],1)
            self.assertEqual(g['numerator'],[2]+[-1]*80)
            self.assertEqual(g['denominator'],[2]+[-1]*80)
        with self.assertRaisesRegex(ValueError,'positive replicate'):
            a.validate_aggregates(data,pilot.extract_archive(raw))

    def test_pooled_partition_all_replicates(self):
        groups=a.validate_aggregates(self.data,self.pooled)
        for column,pooled_name in [('numerator','changed_residence'),('denominator','age_1plus')]:
            self.assertEqual([sum(groups[age][column][i] for age in a.AGES) for i in range(81)],
                             self.pooled['groups'][pooled_name]['weighted_sums'])
        self.assertEqual(self.report['pooled_reconstruction'],pilot.evaluate()['changed_residence_share'])

    def test_covariance_diagonal_symmetry_and_contrast(self):
        for i,v in enumerate(self.vectors):
            self.assertEqual(self.cov[i][i],F(pilot.sdr(v)['variance_exact']))
            for j in range(len(self.vectors)):
                self.assertEqual(self.cov[i][j],self.cov[j][i])
        for weights in ([F(1)]*15,[F((-1)**i,i+1) for i in range(15)],
                        [F(1),F(-1)]+[F(0)]*13):
            quadratic=sum(weights[i]*self.cov[i][j]*weights[j] for i in range(15) for j in range(15))
            contrast=[sum(w*v[k] for w,v in zip(weights,self.vectors)) for k in range(81)]
            direct=F(4,80)*sum((v-contrast[0])**2 for v in contrast[1:])
            self.assertEqual(quadratic,direct)
            self.assertGreaterEqual(quadratic,0)

    def test_full_estimate_not_replicate_mean_centering(self):
        vectors=[[F(0)]+[F(1)]*80,[F(1)]+[F(3)]*80]
        self.assertEqual(a.covariance(vectors),[[4,8],[8,16]])
        for bad in ([],[[F(0)]*80],[[0.]*81]):
            with self.assertRaises(ValueError): a.covariance(bad)

    def test_reject_missing_malformed_or_nonpositive_bin(self):
        for change in ('missing','denominator','sample','partition','boolean'):
            data=deepcopy(self.data);g=data['groups'][a.AGES[0]]
            if change=='missing': del data['groups'][a.AGES[0]]
            elif change=='denominator': g['denominator'][1]=0
            elif change=='sample': g['sample_records']=-1
            elif change=='partition': g['numerator'][1]+=1
            else: g['numerator'][1]=True
            with self.subTest(change=change),self.assertRaises(ValueError):
                a.validate_aggregates(data,self.pooled)

    def test_retained_report(self):
        report=Path(__file__).resolve().parents[2]/'validation/pums_mobility_dc_age/report.json'
        self.assertEqual(self.report,json.loads(report.read_text()))
        self.assertEqual(len(self.report['by_age']),15)
        self.assertEqual(len(self.report['covariance']),15)
        self.assertTrue(any(self.cov[i][j]!=0 for i in range(15) for j in range(i)))

    def test_optional_source_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            wrong=Path(directory)/'wrong.zip';wrong.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'integrity'):
                a.evaluate(source_zip=wrong)
