import json
from pathlib import Path
import unittest
from institutional_lab.migration_fiscal_audit import bank_flows,evaluate,run_case

ROOT=Path(__file__).resolve().parents[1]

class FiscalAuditTests(unittest.TestCase):
    def test_named_flows_only(self):
        events=[dict(source='person:0',destination='bank:0',amount=3,cause='tax'),
                dict(source='bank:0',destination='person:0',amount=2,cause='payout'),
                dict(source='person:0',destination='bank:1',amount=9,cause='other')]
        self.assertEqual(bank_flows(events,0),dict(incoming={'tax':3},outgoing={'payout':2}))
        with self.assertRaises(ValueError):run_case(0,'abundant','invalid')

    def test_reproduction_rollforward_and_frozen_parity(self):
        report=json.loads((ROOT/'validation/migration_fiscal_audit/report.json').read_text())
        self.assertEqual(evaluate(),report)
        old=json.loads((ROOT/'validation/budgeted_migration_policy/report.json').read_text())
        alt=json.loads((ROOT/'validation/budget_allocation_comparator/report.json').read_text())
        for c in report['cases']:
            source=alt if c['policy']=='lowest_private_stock' else old
            pair=next(x for x in source['cases'] if (x['seed'],x['environment'])==(c['seed'],c['environment']))
            arm=pair['arms'][1 if c['policy']!='no_grant' else 0]
            for key in ('person_moves','observation_sha256','final_rng_sha256','released','unused_escrow'):
                self.assertEqual(c[key],arm[key])
            self.assertEqual(c['external_journal_sha256'],arm['journal_sha256'])
            for row in c['site_totals']+[s for t in c['ticks'] for s in t['sites']]:
                self.assertEqual(row['closing'],row['opening']+row['direct_external_bank_grant']+sum(row['incoming'].values())-sum(row['outgoing'].values())+row['inherited_unclassified_net_stock_change'])
            for site in range(3):
                for a,b in zip(c['ticks'],c['ticks'][1:]):
                    self.assertEqual(a['sites'][site]['closing'],b['sites'][site]['opening'])
            self.assertEqual(sum(x['amount'] for x in c['explicit_tax_cells']),sum(x['incoming'].get('explicit_private_tax',0) for x in c['site_totals']))
            self.assertTrue(all(x['cause']!='finite_readiness_release' for x in c['fixed_identity_receipts']))
            for kind in ('executive_stipend','executive_diversion','cash_dividend'):
                self.assertEqual(c['actual_person_receipts'].get(kind,0),sum(s['outgoing'].get(kind,0) for s in c['site_totals']))

if __name__=='__main__':unittest.main()
