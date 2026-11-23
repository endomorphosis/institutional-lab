from dataclasses import replace
from pathlib import Path
import unittest

from institutional_lab.boundary_claim_channel import cross, disburse, record
from institutional_lab.household_boundary_ledger import quote
from validation.boundary_claim_channel.assay import evaluate, fixture, render


def opened():
    return record(fixture(), issuer=0, batch_id='w1', priority=1, reserve_first=True,
                  require_issuer_residence=False)


class BoundaryClaimChannelTests(unittest.TestCase):
    def test_complete_factorial_against_boolean_oracle(self):
        actual = evaluate()
        ref = Path(__file__).parents[2]/'validation/boundary_claim_channel/report.json'
        self.assertEqual(render(actual)+'\n', ref.read_text())
        self.assertEqual(len(actual['cases']), 16)
        for row in actual['cases']:
            funded, moved, resident, ready = (row[k] for k in
                ('reserve_first','moves','resident_required','channel_open'))
            allowed = not (moved and resident)
            paid = funded and allowed and ready
            self.assertEqual((row['holder_receipt'], row['reserve_remaining'], row['issuer_cash']),
                             (int(paid), int(funded and allowed and not ready),
                              3 if not funded else int(not allowed)))
            self.assertEqual((row['priority_paid'], row['local_receipts'], row['movement_sink']),
                             (int(not funded), 3*funded, int(moved)))
            self.assertEqual(row['return_quote_fundable'], bool(paid) if moved else None)
            self.assertEqual(row['issuer_cash'] + row['priority_paid'] + row['reserve_remaining']
                             + row['holder_receipt'] + row['local_receipts'], 4)

    def test_late_channel_recovery_preserves_person_and_authorizes_separate_return(self):
        start = opened()
        q = quote(start.ledger, event='out', members=(0,1), origin=0, destination=None)
        outside = cross(start, start.ledger, q, route_authorized=True)
        held = disburse(outside, reachable=frozenset((2,3,4)))
        with self.assertRaisesRegex(ValueError, 'cannot fund'):
            quote(held.ledger, event='back', members=(0,1), origin=None, destination=0)
        paid = disburse(held, reachable=frozenset((0,)))
        self.assertEqual(disburse(paid, reachable=frozenset((0,2,3,4))), paid)
        ret = quote(paid.ledger, event='back', members=(0,1), origin=None, destination=0)
        with self.assertRaisesRegex(ValueError, 'separate decision'):
            cross(paid, paid.ledger, ret, route_authorized=False)
        with self.assertRaisesRegex(ValueError, 'stale'):
            cross(paid, held.ledger, ret, route_authorized=True)
        returned = cross(paid, paid.ledger, ret, route_authorized=True)
        people = {p.pid:p for p in returned.ledger.members}
        self.assertEqual((people[0].site,people[0].food,people[1].food,people[1].parents,
                          returned.ledger.sink), (0,2,2,(0,2),2))
        self.assertEqual(returned.ledger.offices, (None,None,None))
        self.assertEqual(returned.ledger.titles, start.ledger.titles)
        self.assertEqual(returned.ledger.bonds, start.ledger.bonds)

    def test_requires_funded_slot_and_valid_registered_channel(self):
        start = opened()
        with self.assertRaisesRegex(ValueError, 'already recorded'):
            record(start.ledger, issuer=0, batch_id='w1', priority=0,
                   reserve_first=True, require_issuer_residence=False)
        with self.assertRaisesRegex(ValueError, 'registered'):
            disburse(start, reachable=frozenset((99,)))
        missing = replace(start.ledger, localized_accounts=tuple(
            (k,n) for k,n in start.ledger.localized_accounts if k != 'claim-reserve:0:w1:0'))
        with self.assertRaisesRegex(ValueError, 'reserve does not match'):
            disburse(replace(start, ledger=missing), reachable=frozenset((0,)))
