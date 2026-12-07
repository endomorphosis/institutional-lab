"""Reproduce the original public NHS pathway margins and sharp endpoints."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'empirical'/'nhs_rtt_age_bands'
SPEC=importlib.util.spec_from_file_location('nhs_rtt_age_report',HERE/'report.py')
STUDY=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)
EXPECTED=json.loads((HERE/'report.json').read_text())


class RttAgeBandsTests(unittest.TestCase):
    def test_rounding_interval_literal(self):
        for n in (1,9,23,100,999,2000):
            for p in (0,1,5,50,250,499,500,582,999,1000):
                valid=[x for x in range(n+1) if abs(2000*x-2*p*n)<=n]
                if not valid:
                    with self.assertRaises(ValueError):
                        STUDY.rounding_interval(n,p)
                else:
                    self.assertEqual(STUDY.rounding_interval(n,p),[min(valid),max(valid)])

    def test_inclusive_ties_and_edges(self):
        self.assertEqual(STUDY.rounding_interval(2000,582),[1163,1165])
        self.assertEqual(STUDY.rounding_interval(2000,0),[0,1])
        self.assertEqual(STUDY.rounding_interval(2000,1000),[1999,2000])

    def test_exact_frozen_report(self):
        self.assertEqual(STUDY.add_bounds(EXPECTED['observed']),EXPECTED)

    def test_source_exact_when_present(self):
        src=ROOT.parent/'source'
        path=src/'nhs_oct2023_press.pdf'
        if not path.exists():
            self.skipTest('Original national press notice unavailable')
        self.assertEqual(STUDY.report(src),EXPECTED)

    def test_source_fails_closed(self):
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)
            (folder/'nhs_oct2023_press.pdf').write_bytes(b'changed source')
            with self.assertRaisesRegex(ValueError,'Wrong original press notice'):
                STUDY.extract(folder)

    def test_threshold_witnesses(self):
        observed=EXPECTED['observed']
        for k,r in EXPECTED['witnesses'].items():
            self.assertEqual(sum(r.values()),observed['total'])
            self.assertEqual(sum(v for w,v in r.items() if int(w)<=18),4480771)
            for week,tail in observed['over_weeks'].items():
                self.assertEqual(sum(v for w,v in r.items() if int(w)>int(week)),tail)
            out=sum(v for w,v in r.items() if int(w)>=40)
            expected={'primary_low':377618,'primary_high':3224768,'conditional_low':616444}
            self.assertEqual(out,expected[k])
            if k=='conditional_low':
                self.assertGreater(25*out,2*observed['total'])
                self.assertLessEqual(25*(out-1),2*observed['total'])

    def test_reject_inconsistent_margins_and_nesting(self):
        for control in ('duplicate','sum','nesting','p92'):
            observed=deepcopy(EXPECTED['observed'])
            if control=='duplicate':
                observed['specialties'][1]['name']=observed['specialties'][0]['name']
            elif control=='sum':
                observed['specialties'][0]['total']+=1
            elif control=='nesting':
                observed['over_weeks']['52']=0
            else:
                observed['p92_weeks_tenths']=400
            with self.assertRaises(ValueError):
                STUDY.add_bounds(observed)

    def test_specialties_tighten_only_inactive_side(self):
        m,b=EXPECTED['margins'],EXPECTED['bounds']
        self.assertLess(m['joint_within18'][1],m['national_within18'][1])
        self.assertEqual(b['joint_at_least40'],b['national_only_at_least40'])


if __name__=='__main__':
    unittest.main()
