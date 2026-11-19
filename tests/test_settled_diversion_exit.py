import json
from pathlib import Path
from dataclasses import replace
import unittest
from institutional_lab.settled_diversion_exit import prepare,evaluate,cash_summary

ROOT=Path(__file__).resolve().parents[1]

class SettledDiversionTests(unittest.TestCase):
    def test_dry_cash_control(self):
        w,actor,_=prepare()
        # Constructed cash test only: transfer excess bank to an existing person.
        bank=w.societies[0]['bank'];reserve=w.config.treasury_reserve
        w.people[actor].food+=bank-reserve;w.societies[0]['bank']=reserve
        w.config=replace(w.config,private_tax_per_adult=0);w.mechanism_config=w.config
        w.set_actions([dict(divert=True,divert_actor=actor),{},{}])
        cursor=len(w.adapter_ledger.events);w._tax_and_settle();w.check()
        self.assertEqual(cash_summary(w.adapter_ledger.events[cursor:],actor)['source_diversion'],0)
        self.assertNotIn(0,w.pending_removals)

    def test_report_first_stages_and_contrasts(self):
        r=json.loads((ROOT/'validation/settled_diversion_exit/report.json').read_text())
        self.assertEqual(evaluate(),r)
        for offset in (0,2):
            a,b=r['arms'][offset:offset+2]
            self.assertEqual(a['after_settlement_sha256'],b['after_settlement_sha256'])
            for arm in (a,b):
                self.assertEqual(arm['onset_settlement']['source_diversion'],offset//2)
                self.assertEqual(arm['total']['source_diversion'],offset//2)
            self.assertFalse(a['migration_result']['accepted']);self.assertTrue(b['migration_result']['accepted'])
            self.assertEqual(a['migration_food_cost'],0);self.assertEqual(b['migration_food_cost'],1)
        for a in r['arms']:
            if a['request']:
                self.assertEqual(a['onset_pending_removals']['0']['pid'],r['executive'])
                self.assertTrue(any(e['event']=='audit_removal' and e['pid']==r['executive'] for e in a['audit_events']))
            for k in a['total']:self.assertEqual(a['total'][k],a['onset_settlement'][k]+a['followup'][k])
        for k,v in r['interaction'].items():
            y=[a['total'][k] for a in r['arms']];self.assertEqual(v,y[3]-y[1]-y[2]+y[0])

if __name__=='__main__':unittest.main()
