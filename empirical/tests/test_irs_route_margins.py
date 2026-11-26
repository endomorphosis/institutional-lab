import csv
from itertools import product
import json
import unittest

from empirical.irs_route_margins import replay


def score(t):
    return sum(t[i][(i + 1) % 3] - t[(i + 1) % 3][i] for i in range(3))


def gross_count(t):
    return sum(t[i][j] for i in range(3) for j in range(3) if i != j)


def partitions(n):
    return [(a, b, n - a - b) for a in range(n + 1) for b in range(n - a + 1)]


class IrsRouteMarginsTest(unittest.TestCase):
    def check_witness(self, t, row, col, gross, v):
        self.assertEqual(tuple(map(sum, t)), tuple(row))
        self.assertEqual(tuple(map(sum, zip(*t))), tuple(col))
        self.assertEqual(gross_count(t), gross)
        self.assertEqual(score(t), v)
        self.assertTrue(all(n >= 0 for line in t for n in line))

    def test_empirical_holdback(self):
        r = replay.report()
        self.assertEqual((r["gross_between_state"], r["observed_directional_difference"]), (97181, 2769))
        b = r["sharp_support_without_route_cells"]
        self.assertEqual((b["min"], b["max"], b["step"], b["support_size"]),
                         (-97179, 97179, 6, 32394))
        for end in ("min", "max"):
            self.check_witness(b[end + "_witness"], r["origin_totals"],
                               r["destination_totals"], r["gross_between_state"], b[end])

    def test_exhaustive_small_tables(self):
        for row in product(range(4), repeat=3):
            expected = {}
            for t in product(*(partitions(n) for n in row)):
                col, g = tuple(map(sum, zip(*t))), gross_count(t)
                if g <= min(row + col):
                    expected.setdefault((col, g), set()).add(score(t))
            for col in product(range(sum(row) + 1), repeat=3):
                if sum(col) != sum(row):
                    continue
                for g in range(min(row + col) + 1):
                    want = expected.get((col, g), set())
                    b = replay.bounds(row, col, g)
                    if not want:
                        self.assertIsNone(b)
                        continue
                    self.assertEqual(set(range(b["min"], b["max"] + 1, b["step"])), want)
                    self.assertEqual(b["support_size"], len(want))
                    for end in ("min", "max"):
                        self.check_witness(b[end + "_witness"], row, col, g, b[end])

    def test_inputs_and_source_validation(self):
        for row, col, g in [((1, 2, 2), (2, 2, 2), 0), ((1, 1, 1), (1, 1, 1), 2),
                            ((2, 2, 2), (2, 2, 2), True), ((2, 2), (2, 2), 0)]:
            with self.assertRaises(ValueError):
                replay.bounds(row, col, g)
        with self.assertRaises(ValueError):
            replay.witness((3, 3, 3), (3, 3, 3), 2, 1)
        raw = (replay.HERE / "irs2223_extract.csv").read_text().splitlines()
        with self.assertRaises(ValueError):
            replay.matrix(csv.DictReader(raw[:-1]))
        with self.assertRaises(ValueError):
            replay.matrix(csv.DictReader(raw + raw[-1:]))
        with self.assertRaises(ValueError):
            replay.verify_raw(replay.HERE / "irs2223_extract.csv", replay.HERE / "irs2223_extract.csv")

    def test_pinned_report(self):
        expected = json.dumps(replay.report(), indent=1, sort_keys=True) + "\n"
        self.assertEqual((replay.HERE / "report.json").read_text(), expected)
