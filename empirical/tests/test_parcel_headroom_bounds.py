from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import parcel_headroom_bounds as r


def compositions(n, total):
    """Independent exhaustive enumeration over a small integer grid."""
    if n == 1:
        yield (total,)
    else:
        for x in range(total+1):
            for suffix in compositions(n-1, total-x):
                yield (x,)+suffix


class ParcelHeadroomBoundsTest(unittest.TestCase):
    def test_exact_endpoints_against_enumeration(self):
        for n in range(1, 5):
            for total in range(9):
                for lift in range(6):
                    costs = [sum(min(s, lift) for s in row) for row in compositions(n, total)]
                    out = r.bounds(n, total, lift, 0)
                    for edge, value in (("lower", min(costs)), ("upper", max(costs))):
                        w = out[edge+"_slack_witness"]
                        self.assertEqual((len(w), sum(w)), (n, total))
                        self.assertEqual(r.captured(lift, w), value)
                    self.assertEqual(out["minimum_net_increment"], min(costs))
                    self.assertEqual(out["maximum_net_increment"], max(costs))

    def test_fractional_dollars_and_thresholds(self):
        x = r.bounds(3, F("2.05"), F(".75"), F("2.05"))
        self.assertEqual(x["minimum_net_increment"], F(".75"))
        self.assertEqual(r.captured(".75", x["upper_slack_witness"]), F("2.05"))
        self.assertEqual(x["funding_class"], "distribution_dependent")
        for t, expected in ((60, "guaranteed"), (70, "distribution_dependent"),
                            (80, "distribution_dependent"), (81, "impossible")):
            self.assertEqual(r.bounds(2, 80, 60, t)["funding_class"], expected)

    def test_prior_portland_synthetic_cases_attain_bounds(self):
        d = r.report()
        out = d["synthetic_aggregate_only_identification"]["70"]
        rows = d["synthetic_cases_no_baseline_compression"]
        for key, extremum in (("balanced", "maximum"), ("uneven", "minimum")):
            row = rows[key]
            slack = row["slack_above_unchanged_baseline"]
            self.assertEqual(sum(slack), out["known_total_slack"])
            self.assertEqual(r.captured(60, slack), row["net_parks_increment_after_reimbursement"])
            self.assertEqual(r.captured(60, slack), out[extremum+"_net_increment"])

    def test_guards_and_committed_report(self):
        for args in ((0, 0, 0, 0), (1.5, 0, 0, 0), (1, -1, 0, 0), (1, 0, -1, 0),
                     (1, 0, 0, -1)):
            with self.assertRaises(ValueError):
                r.bounds(*args)
        with self.assertRaises(ValueError):
            r.captured(3, [-1, 2])
        expected = json.dumps(r.report(), indent=1, sort_keys=True, default=str)+"\n"
        self.assertEqual(Path(r.__file__).with_name("parcel_headroom_bounds_report.json").read_text(),
                         expected)
