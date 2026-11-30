from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

from empirical.ui_issued_payment_lapse.lapse import (
    BINS, DEFAULT_EXTRACT, GROUPS, KEYS, STATES, build, export, extract, late_counts, load,
)


def decimal_interval(report):
    return tuple(map(F, report))


class UiIssuedPaymentLapseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(DEFAULT_EXTRACT)
        cls.report = build(cls.data)

    def test_each_bin_attains_both_cutoff_endpoints(self):
        for cutoff in range(105):
            for j, (a, b) in enumerate(BINS):
                feasible = {int(day > cutoff) for day in range(a, (b if b is not None else 106)+1)}
                counts = [int(i == j) for i in range(len(BINS))]
                self.assertEqual(late_counts(counts, cutoff), (min(feasible), max(feasible)))

    def test_only_29_to_35_is_ambiguous_at_thirty(self):
        counts = tuple(range(1, 12))
        self.assertEqual(late_counts(counts, 30), (sum(counts[5:]), sum(counts[4:])))
        self.assertEqual(late_counts(counts, 35), (sum(counts[5:]),)*2)
        self.assertEqual(late_counts(counts, 70), (11, 11))

    def test_invalid_exact_inputs_and_raw_digest(self):
        for bad in (True, -1, 30.0):
            with self.assertRaises(ValueError):
                late_counts([0]*11, bad)
        for bad in ([0]*10, [0]*10 + [False], [0]*10 + [-1]):
            with self.assertRaises(ValueError):
                late_counts(bad, 30)
        with self.assertRaisesRegex(ValueError, "digest"):
            extract(b"not the historical vintage")

    def test_extract_canonical_bytes_and_strict_coverage(self):
        self.assertEqual(tuple(self.data), KEYS)
        self.assertEqual(export(self.data).encode("ascii"), DEFAULT_EXTRACT.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "missing.csv"
            p.write_text("\n".join(export(self.data).splitlines()[:-1])+"\n")
            with self.assertRaisesRegex(ValueError, "frame"):
                load(p)

    def test_standardization_weights_identical_across_classes(self):
        weights = {s: sum(self.data[2019, s, g][0] for g in GROUPS) for s in STATES}
        n = sum(weights.values())
        for group in GROUPS:
            expected = sum(F(weights[s]*sum(self.data[2025, s, group][6:]),
                             self.data[2025, s, group][0]) for s in STATES) / n
            result = self.report["years"]["2025"][group]["deadlines"]["35"]
            self.assertEqual(decimal_interval(result["fixed_2019_state_mix_fraction"]),
                             (expected, expected))

    def test_absolute_change_identified_but_recent_claim_class_gap_is_not(self):
        for y in ("2020", "2024", "2025"):
            for group in GROUPS:
                p = self.report["contrast_vs_2019"][y][group]["30"]
                self.assertTrue(all(decimal_interval(v)[0] > 0 for v in p.values()))
        for mode in self.report["interstate_minus_intrastate"]["2025"]["30"].values():
            lo, hi = decimal_interval(mode)
            self.assertLess(lo, 0)
            self.assertGreater(hi, 0)
        self.assertEqual(self.report["years"]["2025"]["intrastate"]["first_payments"], 4759320)
        self.assertEqual(self.report["years"]["2025"]["interstate"]["first_payments"], 126718)

    def test_byte_replay_of_retained_report(self):
        expected = (DEFAULT_EXTRACT.parent / "report.json").read_text()
        self.assertEqual(expected, json.dumps(self.report, indent=2, sort_keys=True)+"\n")
        self.assertFalse(self.report["whole_society_validated"])
