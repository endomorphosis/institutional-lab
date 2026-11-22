from fractions import Fraction
import hashlib
import json
import unittest

from empirical.irs_county_mobility.benchmark import DESIGN
from empirical.irs_county_mobility.holdout import FROZEN_COMMIT, SOURCE


class IrsCountyHoldoutTests(unittest.TestCase):
    def test_frozen_provenance_and_independent_score(self):
        baseline=DESIGN.with_name('development.json').read_bytes()
        outcome=json.loads(DESIGN.with_name('holdout.json').read_text())
        self.assertEqual(outcome['development_commit'],FROZEN_COMMIT)
        self.assertEqual(outcome['development_sha256'],hashlib.sha256(baseline).hexdigest())
        old=json.loads(baseline)['counties']
        seen=outcome['observed']
        self.assertEqual(seen['source_sha256'],{k:v['sha256'] for k,v in SOURCE.items()})
        new=seen['counties']
        errors=outcome['errors']['cell_absolute_percentage_point_errors']
        scores=[]
        for fips in old:
            a,b=old[fips],new[fips]
            for side in ('outgoing','incoming'):
                at,bt=sum(a[side].values()),sum(b[side].values())
                for cell,v in a[side].items():
                    w=b[side][cell]
                    value=Fraction(abs(v*bt-w*at)*100,at*bt)
                    self.assertEqual(value,Fraction(errors[fips][side][cell]))
                    scores.append(value)
        self.assertEqual(len(scores),24)
        self.assertEqual(sum(scores)/24,
                         Fraction(outcome['errors']['macro_mean_absolute_percentage_point_error']))
        self.assertEqual(sum(r['domestic_net'] for r in new.values()),405)
        self.assertEqual(new['41051']['outgoing']['53011'],2702)
