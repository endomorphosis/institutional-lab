from decimal import Decimal as D
import json
from pathlib import Path
import unittest

from empirical.nychvs_rental_fit.estimate import WEIGHTS, Unit
from empirical.nychvs_rental_fit.recent_movers import Renter, analyze, join_renters


def weights(full, replicate=None):
    return (D(full),) + (D(full if replicate is None else replicate),) * 80


class NychvsRecentMoversTest(unittest.TestCase):
    def test_cohort_and_price_boundaries(self):
        renters = [Renter(2, 2399, 2022, weights(4)), Renter(2, 2400, 2022, weights(4)),
                   Renter(2, 0, 2022, weights(2)), Renter(3, 900, 2021, weights(20)),
                   Renter(0, 500, 2022, weights(10)), Renter(3, 1000, 2023, weights(6))]
        vacancies = [Unit(2, 1, False, False, weights(5)), Unit(2, 2, False, False, weights(5))]
        r = analyze(renters, vacancies)
        b = r["minimum_bedrooms"]["2"]
        self.assertEqual(r["retained_2022_renter_cohort"]["estimate"], 20)
        self.assertEqual(b["retained_2022_cohort_positive_contract_rent_below_2400"]["estimate"], 4)
        self.assertEqual(b["renter_occupied_positive_contract_rent_below_2400"]["estimate"], 30)
        self.assertEqual(b["cohort_minus_vacancy_share_pp"]["estimate"], -30)

    def test_contrast_uses_covarying_replicates(self):
        r = analyze([Renter(2, 1000, 2022, weights(1, 3)), Renter(2, 3000, 2022, weights(3, 1))],
                    [Unit(2, 1, False, False, weights(2, 6)), Unit(2, 2, False, False, weights(6, 2))])
        b = r["minimum_bedrooms"]["2"]
        self.assertGreater(b["share_of_for_rent_vacancies_pct"]["se"], 0)
        self.assertGreater(b["share_of_prior_year_renter_cohort_pct"]["se"], 0)
        self.assertEqual(b["cohort_minus_vacancy_share_pp"]["se"], 0)

    def test_join_excludes_owners_and_checks_replicates(self):
        w = dict.fromkeys(WEIGHTS, "8")
        a = [dict(CONTROL="r", OCC="1", BEDROOMS="2", **w),
             dict(CONTROL="o", OCC="1", BEDROOMS="3", **w)]
        r = [dict(CONTROL="r", TENURE="1", RENT_AMOUNT="2399", HHFIRSTMOVEIN="2022", **w),
             dict(CONTROL="o", TENURE="2", RENT_AMOUNT="-2", HHFIRSTMOVEIN="2022", **w)]
        self.assertEqual(join_renters(a, r), [Renter(2, 2399, 2022, weights(8))])
        with self.assertRaises(ValueError):
            join_renters(a, r[:1])
        r[0]["FW80"] = "9"
        with self.assertRaises(ValueError):
            join_renters(a, r)

    def test_retained_puf_values(self):
        p = Path(__file__).resolve().parents[1] / "nychvs_rental_fit" / "recent_movers_report.json"
        r = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(round(r["retained_2022_renter_cohort"]["estimate"], -2), 325400)
        b = r["minimum_bedrooms"]["2"]
        self.assertEqual(b["retained_2022_cohort_positive_contract_rent_below_2400"]["sample_n"], 156)
        self.assertAlmostEqual(b["retained_2022_cohort_positive_contract_rent_below_2400"]["estimate"], 63512.5137)
        self.assertAlmostEqual(b["cohort_minus_vacancy_share_pp"]["estimate"], 5.2511)
        self.assertLess(b["cohort_minus_vacancy_share_pp"]["normal95_low"], 0)
