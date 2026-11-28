from copy import deepcopy
from fractions import Fraction
import json
import unittest

from empirical.partial_recovery.assay import INPUT, analyze, report, timing_sensitivity


class PartialRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(INPUT.read_bytes())

    def test_replay(self):
        self.assertEqual(report(), json.loads(INPUT.with_name("report.json").read_bytes()))

    def test_filing_cutoffs_and_provenance(self):
        for cutoff in ("2026-08-19", "2026-10-09", "2026-11-09"):
            self.assertEqual(len(report(cutoff)["restatement_events"]), 1)
            self.assertFalse(report(cutoff)["balance_snapshots"])
        self.assertFalse(report("2026-08-18")["restatement_events"])
        before, after = (report(cutoff) for cutoff in ("2026-11-10", "2026-11-16"))
        for r, n in ((before, 2), (after, 3)):
            self.assertEqual(len(r["balance_snapshots"]), 1)
            snap, = r["balance_snapshots"]
            balance, = snap["asserted_balances"]
            self.assertEqual(len(balance["accessions"]), n)
            self.assertEqual(snap["status"], "reported_partial")
            self.assertEqual(snap["observed_as_of"], "2026-10-09")
            self.assertEqual(snap["first_visible_in_pinned_sources"], "2026-11-10")
            self.assertEqual((snap["days_since_restatement"], snap["days_until_first_pinned_filing"]), (53, 32))
            self.assertEqual((balance["gross_usd"], balance["recovered_usd"], balance["outstanding_usd"]),
                             (252785, 94338, 158447))
            self.assertIsNone(snap["collection_date"])
            self.assertEqual(snap["conditional_timing_sensitivity"]["value_milli_usd"], [89338086, 94338000])
            self.assertEqual([row["amount_usd"] for row in r["accounting_only_receivables"]], [111000])
            self.assertEqual(len(r["accounting_only_receivables"][0]["accessions"]), 2)

    def test_conflict_is_not_resolved_by_latest_or_added(self):
        proxy = deepcopy(self.data["assertions"][-1])
        proxy["balance"]["recovered_usd"] += 1
        proxy["balance"]["outstanding_usd"] -= 1
        self.data["assertions"][-1] = proxy
        old, = analyze(self.data, "2026-11-15")["balance_snapshots"]
        new, = analyze(self.data, "2026-11-16")["balance_snapshots"]
        self.assertEqual(old["status"], "reported_partial")
        self.assertEqual(new["status"], "conflicting_reports")
        self.assertIsNone(new["conditional_timing_sensitivity"])
        self.assertEqual([r["recovered_usd"] for r in new["asserted_balances"]], [94338, 94339])

    def test_fail_closed_invalid_balance_or_source(self):
        for mutation in ({"outstanding_usd": 0}, {"recovered_usd": 111000},
                         {"as_of": "2026-11-17"}, {"as_of": "2026-08-16"}, {"gross_usd": True}):
            data = deepcopy(self.data)
            data["assertions"][1]["balance"].update(mutation)
            with self.assertRaisesRegex(ValueError, "partial balance"):
                analyze(data, "2026-11-16")
        self.data["assertions"].append(self.data["assertions"][1])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            analyze(self.data, "2026-11-16")

    def test_independent_exact_tranche_oracle(self):
        # Exhaust two-tranche splits at every pair of dates for a small grid.
        for qty, horizon in ((0, 4), (7, 0), (7, 9), (13, 12)):
            grid = [sum((Fraction(piece) * (1 - Fraction(t, 1000)) for piece, t in terms),
                        start=Fraction())
                    for a in range(qty + 1) for t0 in range(horizon + 1)
                    for t1 in range(horizon + 1) for terms in [((a, t0), (qty - a, t1))]]
            self.assertEqual([min(grid) * 1000, max(grid) * 1000],
                             timing_sensitivity(qty, horizon)["value_milli_usd"])
