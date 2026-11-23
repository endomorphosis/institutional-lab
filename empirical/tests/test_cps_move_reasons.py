from fractions import Fraction as F
import unittest

from empirical.cps_move_reasons import report as cps


class CPSMoveReasonsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (cps.HERE/'table13.csv').read_bytes()
        cls.by_year = {row['year']:row for row in cps.report()['panel']}

    def test_report_reproduces_pinned_bytes(self):
        self.assertEqual(cps.render(), (cps.HERE/'report.json').read_text())

    def test_populations_and_direction(self):
        self.assertEqual(self.by_year['2023']['intercounty_share'][0], F(10480,24331))
        self.assertEqual(self.by_year['2022']['intercounty_share'][0], F(11741,26809))
        for row in self.by_year.values():
            self.assertGreater(row['reasons']['employment']['intercounty_minus_intracounty'][1],F(15,100))
            self.assertLess(row['reasons']['housing']['intercounty_minus_intracounty'][2],F(-20,100))
            self.assertLess(row['reasons']['new_job_or_transfer']['pooled_minus_intercounty'][2],F(-8,100))

    def test_2023_exact_mixture_error_and_midpoint(self):
        p = self.by_year['2023']['reasons']['employment']
        self.assertEqual(p['pooled_domestic'][0],F(4959,24331))
        a,b = p['intracounty'][0],p['domestic_intercounty'][0]
        mid = (a+b)/2
        self.assertEqual(max(abs(a-mid),abs(b-mid)),p['shared_target_error_floor'][0])
        lower = p['shared_target_error_floor'][1]
        self.assertGreater(lower,F(1179,10000))
        for target in (F(0),F(1),mid + F(1,100),mid - F(1,100)):
            self.assertGreaterEqual(max(abs(a-target),abs(b-target)), lower)

    def test_rounding_corner_enclosure(self):
        p = self.by_year['2023']['reasons']['employment']
        _,lo,hi = p['intercounty_minus_intracounty']
        deviations = (F(-1,2), F(1,2))
        corners = [ (3544+w)/(10480+x)-(1415+y)/(13851+z)
                   for w in deviations for x in deviations for y in deviations for z in deviations ]
        self.assertEqual((lo,hi),(min(corners),max(corners)))

    def test_missing_withheld_invalid_or_duplicate_rows_are_rejected(self):
        for raw in (
                    self.raw.replace(b',1415,',b',S,',1),
                    self.raw.replace(b',1415,',b',99999,',1),
                    self.raw.replace(b',79,11741,',b',78,11741,',1),
                    b'\n'.join(self.raw.splitlines()[:-1])+b'\n',
                    self.raw+self.raw.splitlines()[-1]+b'\n'):
            with self.assertRaises(ValueError):
                cps.load(raw)
