import copy
import json
import unittest
from validate import ROOT, evaluate
class TestPublishedAggregates(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'observed_aggregates.json').read_text())
    def test_arithmetic_and_intervals(self):
        r=evaluate(self.data)['results']
        self.assertEqual(len(r),5)
        self.assertEqual(r[0]['approx_normal_95_interval_pp'],[29.568,46.032])
        self.assertEqual(r[4]['approx_normal_95_interval_pp'],[27.276,54.324])
        self.assertFalse(r[1]['excludes_zero'])
        self.assertFalse(r[2]['excludes_zero'])
    def test_bad_transcription_rejected(self):
        bad=copy.deepcopy(self.data)
        bad['rows'][0]['adjusted_treated_percent']=54.2
        with self.assertRaises(ValueError): evaluate(bad)
    def test_out_of_range_rejected(self):
        bad=copy.deepcopy(self.data)
        bad['rows'][0]['control_percent']=101
        with self.assertRaises(ValueError): evaluate(bad)
    def test_invalid_numbers_rejected(self):
        for key in ('control_percent', 'adjusted_treated_percent', 'effect_pp', 'robust_se_pp'):
            for value in (True, False, None, '4.2', float('nan'), float('inf'), float('-inf'), 10**400):
                with self.subTest(key=key, value=str(value)):
                    bad=copy.deepcopy(self.data)
                    bad['rows'][0][key]=value
                    with self.assertRaises(ValueError): evaluate(bad)
    def test_required_provenance_rejected(self):
        for key in ('study', 'doi', 'source_url', 'accessed_utc_date', 'provenance', 'units'):
            bad=copy.deepcopy(self.data)
            del bad[key]
            with self.subTest(key=key), self.assertRaises(ValueError): evaluate(bad)
        for key in ('figure', 'pdf_page_1based', 'id'):
            bad=copy.deepcopy(self.data)
            del bad['rows'][0][key]
            with self.subTest(key=key), self.assertRaises(ValueError): evaluate(bad)
    def test_structure_and_standard_error_rejected(self):
        for bad in (None, [], {}, dict(self.data, rows=[]), dict(self.data, rows=[None])):
            with self.subTest(bad=bad), self.assertRaises(ValueError): evaluate(bad)
        for value in (0, -1, 1e308):
            bad=copy.deepcopy(self.data)
            bad['rows'][0]['robust_se_pp']=value
            with self.subTest(value=value), self.assertRaises(ValueError): evaluate(bad)
if __name__=='__main__': unittest.main()
