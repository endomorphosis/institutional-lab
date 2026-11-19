import json
from pathlib import Path
import unittest
from institutional_lab.diversion_exit_factorial import evaluate,FIELDS
from institutional_lab.integrated_society import IntegratedConfig,IntegratedSocietyWorld

ROOT=Path(__file__).resolve().parents[1]

class DiversionExitTests(unittest.TestCase):
    def test_actual_settlement_controls(self):
        for bank,expected in ((4,0),(20,1)):
            w=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(private_tax_per_adult=0,distribution_cash_limit=4))
            actor=w.executives[0];w.societies[0]['bank']=bank
            w.circular_events.append(dict(tick=w.tick,event='governance_committed',group=0,reserved_shifts=1,food=2))
            w.set_actions([dict(divert=True,divert_actor=actor),{},{}])
            w._tax_and_settle()
            transfers=[e for e in w.adapter_ledger.events if e['cause']=='executive_diversion']
            self.assertEqual(sum(e['amount'] for e in transfers),expected)
            if expected:
                self.assertEqual(transfers[0]['destination'],f'person:{actor}')
                self.assertEqual(w.pending_removals[0]['pid'],actor)

    def test_snapshot_and_factorial(self):
        report=json.loads((ROOT/'validation/diversion_exit_factorial/report.json').read_text())
        self.assertEqual(evaluate(),report)
        for c in report['cases']:
            for i,a in enumerate(c['arms']):
                self.assertEqual(a['exit_enabled'],bool(i//2))
                self.assertEqual(a['diversion_request'],bool(i%2))
                if not a['exit_enabled']:self.assertEqual(a['outcomes']['person_moves'],0)
                if not a['diversion_request']:self.assertEqual(a['outcomes']['source_diversion'],0)
                for r in a['source_cash_events']:
                    if r['cause']=='executive_diversion':self.assertEqual(r['destination'],f"person:{c['original_source_executive']}")
            for f in FIELDS:
                y=[a['outcomes'][f] for a in c['arms']]
                self.assertEqual(c['interaction'][f],y[3]-y[2]-y[1]+y[0])

if __name__=='__main__':unittest.main()
