from itertools import product
import json
from pathlib import Path
import unittest

from empirical.rental_capacity.assay import evaluate, overlap, subtract_marginal, witness


class RentalCapacityTest(unittest.TestCase):
    def test_sharp_binary_bounds_against_exhaustive_tables(self):
        for total in range(7):
            feasible = {}
            for x,y,z,w in product(range(total+1), repeat=4):
                if x+y+z+w == total:
                    feasible.setdefault((x+y,x+z), set()).add(x)
            for (a,b), values in feasible.items():
                lo,hi = overlap(total,a,b)
                self.assertEqual(values,set(range(lo,hi+1)))
                self.assertEqual(sum(witness(total,a,b,lo)),total)
                self.assertEqual(sum(witness(total,a,b,hi)),total)

    def test_published_margin_is_not_an_estimated_covariance(self):
        self.assertEqual(subtract_marginal([41,3],[49,6]),
                         {'point':-8,'marginal_rectangle':[-17,1]})
        with self.assertRaises(ValueError):
            overlap(8,9,4)
        with self.assertRaises(ValueError):
            witness(6,4,4,1)

    def test_report_and_different_denominators(self):
        p = Path(__file__).resolve().parents[1] / 'rental_capacity/report.json'
        r = evaluate()
        self.assertEqual(r,json.loads(p.read_text()))
        self.assertEqual(r['national']['total_vacancies'],14003818)
        self.assertEqual(r['national']['for_rent_three_plus'],701000)
        self.assertEqual(r['county']['division_minus_central_three_plus_average_count']['marginal_rectangle'],[760,992])
        self.assertEqual(r['county']['division_minus_central_three_plus_rate_in_tenths_pp']['marginal_rectangle'],[-12,-2])


if __name__ == '__main__':
    unittest.main()
