from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

from empirical.policy_exit.wealth_tax_admission_assay import (
    INITIAL, ORIGIN, evaluate, replay, run, run_phase,
)
from empirical.policy_exit.wealth_tax_design import count
from empirical.policy_exit.wealth_tax_target import exact


class WealthTaxAdmissionAssayTests(unittest.TestCase):
    def test_null_and_capacity_change(self):
        r=evaluate()['scenarios']
        for scenario in r.values():
            self.assertEqual(scenario['design']['first_stage'],exact(F(1,200)))
            self.assertTrue(all(c['at_risk']==4 for c in scenario['design']['cells']))
        self.assertEqual(r['capacity_closed_null']['design']['coefficient'],exact(0))
        self.assertEqual(r['capacity_open_responsive']['design']['coefficient'],exact(-50))
        for a,b in zip(r['capacity_closed_null']['paths'],r['capacity_open_responsive']['paths']):
            self.assertEqual(a['policy_input'],b['policy_input'])
            self.assertEqual(a['applications'],b['applications'])
            responsive=a['treated'] and a['year']<2007
            self.assertEqual(b['committed_moves']-a['committed_moves'],int(responsive))
            self.assertEqual(a['denials']-b['denials'],int(responsive))

    def test_endpoint_ledger_parity_and_boundary(self):
        for slots in (0,1):
            for log_net in (F(-3,250),F(-7,1000),F(-1,100)):
                c,p=run(slots,True,2005,log_net)
                final=replay(INITIAL,p['ledger'])
                self.assertEqual(final,{t['person']:t['end'] for t in p['trajectories']})
                ends={r for r,x in INITIAL.items() if x==ORIGIN and final[r]!=ORIGIN}
                self.assertEqual(count(c)['gross_out'],len(ends))
                self.assertEqual(count(c)['overseas_starts'],1)
                self.assertIn('routine',p['start_resident_returned_by_year_end'])
                self.assertNotIn('entrant',ends)
                for phase in p['ledger']:
                    arrivals=Counter(x['destination'] for x in phase['moves'])
                    self.assertTrue(all(n<=phase['capacities'][s] for s,n in arrivals.items()))
                if log_net==F(-1,100):
                    self.assertEqual(p['denials'],0)

    def test_invalid_internal_request_and_ledger(self):
        with self.assertRaisesRegex(ValueError,'leave their current'):
            run_phase(INITIAL,{'routine':['O']},dict(O=1,B=0,C=0),1)
        with self.assertRaisesRegex(ValueError,'valid phase transition'):
            replay(INITIAL,[dict(moves=[dict(person='routine',origin='B',destination='C')])])

    def test_retained_report_and_predecessor_guard(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/wealth_tax_admission_assay/report.json').read_text())
        self.assertEqual(r,json.loads(json.dumps(evaluate())))
        self.assertIsNone(r['owner_loss'])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'validation/wealth_tax_exit_design/report.json'
            p.parent.mkdir(parents=True)
            p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'receipt changed'):
                evaluate(Path(d))
