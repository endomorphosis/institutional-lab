import json
from pathlib import Path
import tempfile
import unittest

from empirical.sec_northeast_fair_fund import benchmark as b


class SecNorthEastFairFundTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((b.HERE/'source_rows.json').read_bytes())

    def test_locked_report(self):
        report = b.HERE.parents[1]/'validation/sec_northeast_fair_fund/report.json'
        self.assertEqual(b.encode(b.reconcile(self.rows)), report.read_text())

    def test_reconciled_bridge_and_different_bases(self):
        x = b.reconcile(self.rows)['bridge']
        self.assertEqual(x['original_ordered'], 34613204)
        self.assertEqual(x['closing_receipt_minus_plan_basis_unallocated'], 11128)
        self.assertEqual(x['resources_above_plan_basis'], 72567)
        self.assertEqual(x['expenses_above_reserve'], 111289)
        self.assertEqual(x['authorized_minus_successfully_distributed'], 55400)
        self.assertEqual(x['signed_successful_minus_authorization'], -55400)
        self.assertEqual(self.rows['plan_postjudgment_excluded'], 22061)

    def test_timing_is_administrative_only(self):
        x = b.reconcile(self.rows)['timing']
        self.assertEqual(x['closure_release'], '2026-11-10')
        self.assertEqual(x['closure_archive_listing'], '2026-11-11')
        self.assertEqual(x['authorization_to_closure_days'], 3787)
        self.assertIsNone(x['individual_payout_dates'])

    def test_reject_one_cent_mutations(self):
        for key in ('closing_earnings','closing_residual','plan_reserve',
                    'plan_postjudgment_excluded','closing_tax_admin'):
            with self.subTest(key=key), self.assertRaises(ValueError):
                b.reconcile(dict(self.rows, **{key:self.rows[key]+1}))

    def test_reject_wrong_pdf_and_ambiguous_clauses(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/'33-9442.pdf').write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'digest mismatch'):
                b.load_pdfs(Path(tmp))
        with self.assertRaises(ValueError):
            b.capture('x x', 'x')

    def test_source_pins(self):
        recorded = json.loads((b.HERE/'sources.json').read_bytes())
        self.assertEqual(recorded['archive_listing']['url'], b.ARCHIVE)
        for key,(path,sha) in b.SOURCES.items():
            self.assertEqual(recorded[key]['url'],'https://www.sec.gov/files/litigation/admin/'+path)
            self.assertEqual(recorded[key]['sha256'],sha)
