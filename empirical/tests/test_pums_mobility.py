"""Synthetic edge cases and retained public aggregate source regression."""
import csv
from fractions import Fraction as F
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from empirical.pums_mobility import pilot as p

FIELDS=['RT','SERIALNO','SPORDER','STATE','AGEP','MIG',*p.WEIGHTS]

def row(age=20,mig='3',serial='synthetic',replicate=2):
    return dict(zip(FIELDS,['P',serial,'1','11',str(age),mig,'2',*[str(replicate)]*80]))

def archive(rows,fields=FIELDS):
    content=io.StringIO(newline='')
    writer=csv.DictWriter(content,fieldnames=fields)
    writer.writeheader();writer.writerows(rows)
    result=io.BytesIO()
    with zipfile.ZipFile(result,'w') as z: z.writestr('psam_p11.csv',content.getvalue())
    return result.getvalue()

class PumsMobilityTests(unittest.TestCase):
    def test_signed_replicates_and_age_universe(self):
        data=p.extract_archive(archive([row(replicate=-1),row(0,'','infant')]))
        groups=data['groups']
        self.assertEqual(groups['all_persons']['sample_records'],2)
        self.assertEqual(groups['all_persons']['weighted_sums'],[4]+[1]*80)
        self.assertEqual(groups['age_1plus']['weighted_sums'],[2]+[-1]*80)
        self.assertEqual(groups['changed_residence']['weighted_sums'],[2]+[-1]*80)
        self.assertEqual(groups['same_house']['weighted_sums'],[0]*81)
        p.validate_aggregates(data)

    def test_mig_categories_partition(self):
        rows=[row(1,'1','a'),row(2,'2','b'),row(20,'3','c')]
        g=p.extract_archive(archive(rows))['groups']
        self.assertEqual(g['same_house']['sample_records'],1)
        self.assertEqual(g['changed_residence']['sample_records'],2)
        self.assertEqual(g['age_1plus']['sample_records'],3)

    def test_invalid_rows_rejected(self):
        for changes in ({'STATE':'12'},{'RT':'H'},{'MIG':''},{'AGEP':'0'},
                        {'AGEP':'100'},{'PWGTP':'0'},{'PWGTP':'1.5'},
                        {'PWGTP80':''},{'SPORDER':'0'},{'SERIALNO':''}):
            r=row();r.update(changes)
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                p.extract_archive(archive([r]))
        with self.assertRaises(ValueError): p.extract_archive(archive([row(),row()]))
        with self.assertRaises(ValueError): p.extract_archive(archive([]))
        with self.assertRaises(ValueError): p.extract_archive(archive([row()],FIELDS+['MIG']))
        reduced={k:v for k,v in row().items() if k!='PWGTP80'}
        with self.assertRaises(ValueError): p.extract_archive(archive([reduced],FIELDS[:-1]))

    def test_exact_sdr(self):
        r=p.sdr([10]+[9,11]*40)
        self.assertEqual(r['variance_exact'],'4')
        self.assertEqual(r['standard_error'],2)
        self.assertEqual(r['moe_90'],3.29)
        self.assertEqual(p.sdr([10]*81,allow_zero=True)['standard_error'],0)
        with self.assertRaises(ValueError): p.sdr([10]*81)
        with self.assertRaises(ValueError): p.sdr([F(10)]*80)
        with self.assertRaises(ValueError): p.sdr([10.]*81)

    def test_ratio_replicates_recompute_denominator(self):
        result=p.ratio_sdr([10]*81,[100]+[80]*80)
        self.assertEqual(result['variance_exact'],'1/400')
        self.assertEqual(result['standard_error'],.05)
        with self.assertRaises(ValueError): p.ratio_sdr([10]*81,[100]+[0]*80)
        with self.assertRaises(ValueError): p.ratio_sdr([10]*81,[100]+[-80]*80)
        with self.assertRaises(ValueError): p.ratio_sdr([10]+[8]*80,[100]+[80]*80)

    def test_integrity_and_partition_rejection(self):
        data=p.extract_archive(archive([row()]))
        data['groups']['age_1plus']['weighted_sums'][1]+=1
        with self.assertRaises(ValueError): p.validate_aggregates(data)
        with self.assertRaises(ValueError): p.verified(b'changed',dict(bytes=7,sha256='0'*64))

    def test_retained_report_and_official_verification(self):
        result=p.evaluate()
        report=Path(__file__).resolve().parents[2]/'validation/pums_mobility_dc/report.json'
        self.assertEqual(result,json.loads(report.read_text()))
        self.assertEqual(result['sample_records'],6547)
        self.assertEqual(len(result['verification']),3)
        for check in result['verification'].values():
            self.assertEqual(check['computed']['estimate'],check['published_estimate'])
            self.assertLessEqual(abs(check['computed']['standard_error']-check['published_se']),.5)
            self.assertLessEqual(abs(check['computed']['moe_90']-check['published_moe_90']),.5)

    def test_optional_source_hash_checked_before_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'wrong.zip';path.write_bytes(b'not expected source')
            with self.assertRaisesRegex(ValueError,'integrity'):
                p.evaluate(source_zip=path)
