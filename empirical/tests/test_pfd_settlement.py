from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from empirical.pfd_settlement.assay import SOURCE, evaluate, overlap_bounds, render


class PFDSettlementTests(unittest.TestCase):
    def test_transcribed_margins_and_report(self):
        report = evaluate()
        self.assertEqual(render(report), SOURCE.with_name('report.json').read_text())
        expect = [
            (2021,623656,613886,[13771,44387],[23541,54157]),
            (2022,621872,619826,[4524,35928],[6570,37974]),
            (2023,620482,617694,[7924,45604],[10712,48392]),
            (2024,621902,611717,[5128,37520],[15313,47705]),
        ]
        keys = ('year','issued_including_offsets','applicant_directed',
                'eligible_not_paid_bounds','eligible_without_applicant_payment_bounds')
        self.assertEqual([tuple(r[k] for k in keys) for r in report['snapshots']],expect)
        self.assertEqual(report['later_issuance_counts_unlinked'][-1]['dividends'],11948)
        self.assertNotIn('later_issuance_counts_unlinked',report['snapshots'][-1])

    def test_sharp_bounds_against_enumeration(self):
        for n in range(7):
            observed = {}
            for left,right in product(range(1<<n),repeat=2):
                key = left.bit_count(),right.bit_count()
                observed.setdefault(key,set()).add((left&right).bit_count())
            for (a,b),overlaps in observed.items():
                lo,hi = overlap_bounds(n,a,b)
                self.assertEqual(set(range(lo,hi+1)),overlaps)

    def test_reject_malformed_partition(self):
        source = json.loads(SOURCE.read_text())
        source['snapshots'][0]['application_status']['eligible'] += 1
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'source.json'
            path.write_text(json.dumps(source))
            with self.assertRaisesRegex(ValueError,'partition'):
                evaluate(path)
        for values in ((2,3,0),(2,0,-1),(True,1,1)):
            with self.assertRaises(ValueError):
                overlap_bounds(*values)
