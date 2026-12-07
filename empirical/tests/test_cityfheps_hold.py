"""Historical source gates and exact synthetic voucher timing."""
import hashlib
import importlib.util
import itertools
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "empirical" / "cityfheps_hold"
SPEC = importlib.util.spec_from_file_location("cityfheps_hold_report", HERE / "report.py")
STUDY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)


class CityFhepsHoldTests(unittest.TestCase):
    def test_exact_frozen_report(self):
        self.assertEqual(STUDY.build(), STUDY.read("report.json"))

    def test_checked_sources_when_present(self):
        source = ROOT.parent / "source"
        if all((source / p["local_name"]).is_file() for p in STUDY.read("sources.json").values()):
            self.assertEqual(STUDY.verify_sources(source), 3)
        else:
            # Hermetic checkout replays registered features, not raw upstream bytes.
            self.assertTrue(all(len(p["sha256"]) == 64 for p in STUDY.read("sources.json").values()))

    def test_changed_source_fails_closed(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            first = next(iter(STUDY.read("sources.json").values()))
            p = folder / first["local_name"]
            p.write_bytes(b"not the voucher")
            self.assertNotEqual(hashlib.sha256(p.read_bytes()).hexdigest(), first["sha256"])
            with self.assertRaisesRegex(ValueError, "source pin mismatch"):
                STUDY.verify_sources(folder)

    def test_additional_hold_band(self):
        for case in STUDY.cases():
            w,k,i,_,branch,_ = case
            p = STUDY.pair(case)
            extra = p["advance"]["held"] and not p["signing"]["held"]
            self.assertEqual(extra, w < k <= w+i)
            self.assertEqual(p["advance"]["moved"] and not p["signing"]["moved"],
                             extra and branch == "move")

    def test_principal_and_cash_never_negative(self):
        for case in STUDY.cases():
            w,k,i,x,branch,clock = case
            for r in STUDY.pair(case).values():
                self.assertEqual(r["collected"]+r["outstanding"], r["refund_face"])
                self.assertEqual(r["landlord_cash"]+r["collected"], r["recovery_cash"])
                self.assertGreaterEqual(r["landlord_cash"], 0)

    def test_funded_failure_gap_and_late_clock(self):
        for x, clock in itertools.product(range(6), STUDY.CLOCKS):
            r = STUDY.ledger(2, 4, 3, x, "no_move", clock, True)
            self.assertEqual(r["outstanding"], max(0, 2-x) if clock == "by_cutoff" else 3)

    def test_no_sign_has_no_signing_payment(self):
        self.assertEqual(STUDY.ledger(5, 1, 3, 0, "no_sign", "by_cutoff", False)["refund_face"], 0)
        self.assertEqual(STUDY.ledger(5, 1, 3, 0, "no_sign", "by_cutoff", True)["refund_face"], 3)

    def test_rejects_non_cash_or_unknown_clock(self):
        for w, clock in ((True, "by_cutoff"), (-1, "by_cutoff"), (0, "unknown")):
            with self.assertRaises(ValueError):
                STUDY.ledger(w, 0, 0, 0, "move", clock, False)
