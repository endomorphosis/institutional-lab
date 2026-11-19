import unittest
from fractions import Fraction
from empirical.sipp_mobility.replicate_join import collapse,summarize
from empirical.tests.test_sipp_ingest import row


def rw(key, numerator=False):
    r=dict(SSUID=key[0],PNUM=key[1],SPANEL='2023',SWAVE='1',MONTHCODE='12')
    r.update({f'REPWGT{i}':str(1 if i==0 or i<=120 else 3 if numerator else 1) for i in range(241)})
    return r


class ReplicateJoinTests(unittest.TestCase):
    def fixture(self):
        records=[]
        for pid in ('101','102'):
            for m in range(1,13):
                records.append(row(m,PNUM=pid,WPFINWGT='1',TAGE_EHC='17' if m<12 else '18',
                                   TMOVER='2' if pid=='101' and m in (2,3) else '1',AMOVER='7'))
        p,excluded=collapse(records)
        self.assertEqual(excluded,{})
        return p,[rw(key,key[1]=='101') for key in p]

    def test_exact_person_sums_without_estimate(self):
        p,r=self.fixture();out=summarize(p,r)
        self.assertEqual(out['matched_stage_people']['complete_history'],2)
        self.assertIsNone(out['ratio'])
        self.assertIsNone(out['standard_error'])
        self.assertEqual(out['matched_complete_denominator_units'][0],200000000)
        self.assertEqual(out['matched_complete_numerator_units'][121],300000000)
        self.assertEqual(out,summarize(p,reversed(r)))
        self.assertTrue(out['strict_join_ready'])

    def test_missing_and_precision_reported_not_imputed(self):
        p,r=self.fixture()
        out=summarize(p,r[:1])
        self.assertEqual(out['unmatched_primary']['people'],1)
        self.assertFalse(out['strict_join_ready'])
        r[0]['REPWGT0']='1.0000005'
        out=summarize(p,r)
        self.assertEqual(out['repwgt0_primary_mismatch_people'],1)
        self.assertEqual(out['maximum_absolute_weight_difference_units'],50)
        self.assertIsNone(out['variance'])

    def test_join_and_weight_guards(self):
        p,r=self.fixture()
        for bad in (r+[r[0]],[r[0]|{'SPANEL':'2022'},r[1]], [r[0]|{'REPWGT3':'NaN'},r[1]],
                    [r[0]|{'REPWGT3':'0.000000001'},r[1]]):
            with self.assertRaises(ValueError):summarize(p,bad)
        self.assertFalse(summarize({},[])['estimation_performed'])
        p[next(iter(p))]['weight']=Fraction(1000000001,1000000000)
        with self.assertRaises(ValueError):summarize(p,r)

    def test_incomplete_domain_not_zero_outcome(self):
        rows=[row(m,WPFINWGT='1',TMOVER='' if m==6 else '1',AMOVER='7') for m in range(1,13)]
        p,_=collapse(rows)
        self.assertTrue(next(iter(p.values()))['eligible'])
        self.assertFalse(next(iter(p.values()))['complete'])
        with self.assertRaises(ValueError):collapse(rows+[rows[0]])
        with self.assertRaises(ValueError):collapse([row(WPFINWGT='1',SPANEL='2020',SWAVE='1')])


if __name__=='__main__':unittest.main()
