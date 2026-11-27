"""Check grouped accounting and fixtures without downloading live sources."""

import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.colorado_audit_exports.audit import FIELDS, PINNED_SHA256, read_export, reconcile


REPORT = Path(__file__).resolve().parents[1] / "colorado_audit_exports" / "report.json"


def row(county, contest, card, cvr, board="A"):
    return (county, contest, card, "mail", "A", board, "YES",
            "uploaded", "", "timestamp", cvr, "")


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([FIELDS, *rows])


class TestColoradoAuditExports(unittest.TestCase):
    def test_new_contest_old_card_is_not_a_new_card(self):
        with TemporaryDirectory() as tmp:
            p, q = Path(tmp) / "r1.csv", Path(tmp) / "r2.csv"
            old = [row("A", "t", "1", "a1"), row("B", "t", "1", "b1")]
            write_rows(p, old)
            write_rows(q, [*old, row("A", "u", "1", "a1"), row("A", "t", "2", "a2")])
            expected = tuple(hashlib.sha256(x.read_bytes()).hexdigest() for x in (p, q))
            r = reconcile(p, q, expected_sha256=expected)
            self.assertEqual(r["round_2"]["distinct_county_card_keys"], 3)
            self.assertEqual(r["round_2"]["cards_by_number_of_comparison_rows"], {1: 2, 2: 1})
            self.assertEqual(r["round_1_to_round_2"], {
                "retained_keys": 2, "retained_rows_with_changed_fields": 0,
                "new_comparison_keys": 2, "dropped_comparison_keys": 0,
                "new_card_keys": 1, "dropped_card_keys": 0,
                "new_rows_on_previously_seen_card_keys": 1,
                "round_2_contains_all_round_1_rows_unchanged": True,
            })
            write_rows(q, [row("A", "t", "1", "a1", board="B")])
            r = reconcile(p, q)["round_1_to_round_2"]
            self.assertEqual(r["retained_rows_with_changed_fields"], 1)
            self.assertEqual(r["dropped_comparison_keys"], 1)
            self.assertFalse(r["round_2_contains_all_round_1_rows_unchanged"])

    def test_invalid_export_rejected(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.csv"
            a = row("A", "t", "1", "a1")
            for rows in ([a, a], [], [a, row("A", "u", "1", "bad")], [a[:-1]]):
                with self.subTest(rows=rows), self.assertRaises(ValueError):
                    write_rows(p, rows)
                    read_export(p)
            write_rows(p, [a])
            with self.assertRaises(ValueError):
                read_export(p, PINNED_SHA256[0])

    def test_pinned_public_histogram_reconciles(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        for i, (rows, cards) in enumerate(((190781, 5538), (191363, 5553)), start=1):
            r = report[f"round_{i}"]
            self.assertEqual(r["sha256"], PINNED_SHA256[i-1])
            hist = r["cards_by_number_of_comparison_rows"]
            self.assertEqual(sum(hist.values()), cards)
            self.assertEqual(sum(int(k)*v for k, v in hist.items()), rows)
            self.assertEqual(sum((int(k)-1)*v for k, v in hist.items()), rows-cards)
        deltas = report["round_1_to_round_2"]
        self.assertEqual(deltas["new_comparison_keys"], 582)
        self.assertEqual(deltas["new_card_keys"], 15)
        self.assertEqual(deltas["new_rows_on_previously_seen_card_keys"], 0)
        self.assertTrue(deltas["round_2_contains_all_round_1_rows_unchanged"])
