import itertools
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from validation.acs_route_identification import assay


class ACSRouteIdentification(unittest.TestCase):
    def test_published_witnesses(self):
        report = json.loads(Path(assay.__file__).with_name("report.json").read_bytes())
        self.assertEqual(report, assay.build_report())
        self.assertEqual(report["national_interstate"], 7_025_589)
        self.assertEqual(report["origin_net_fixed"], 5_522)
        self.assertEqual(report["sharp_forward_bounds"], [0, 105_107])
        self.assertEqual(report["sharp_reverse_bounds"], [0, 110_629])
        self.assertEqual(report["sharp_net_toward_destination_bounds"], [-110_629, 105_107])
        self.assertEqual(
            {(c["forward"], c["reverse"]) for c in report["corners"]},
            set(itertools.product((0, 105_107), (0, 110_629))),
        )

    def test_forced_support_and_network_infeasibility(self):
        outbound = {"a": 2, "b": 1, "c": 0}
        inbound = {"a": 1, "b": 2, "c": 0}
        self.assertEqual(assay.witness(outbound, inbound, {}),
                         [["a", "b", 2], ["b", "a", 1]])
        with self.assertRaisesRegex(ValueError, "no feasible table"):
            assay.witness(outbound, inbound, {("a", "b"): 1})
        with self.assertRaisesRegex(ValueError, "exceed"):
            assay.witness(outbound, inbound, {("a", "b"): 3})

    def test_solver_matches_enumeration_of_small_integer_tables(self):
        states = ("a", "b", "c")
        routes = [(i, j) for i in states for j in states if i != j]
        known = {}
        for counts in itertools.product(range(3), repeat=6):
            if sum(counts) > 2:  # With total <= 2, enumeration is complete.
                continue
            out = tuple(sum(n for (i, _), n in zip(routes, counts) if i == s) for s in states)
            inc = tuple(sum(n for (_, j), n in zip(routes, counts) if j == s) for s in states)
            known.setdefault((out, inc), set()).add(counts[0])
        small = [m for m in itertools.product(range(3), repeat=3) if sum(m) <= 2]
        for out, inc in itertools.product(small, repeat=2):
            if sum(out) != sum(inc):
                continue
            for a in range(min(out[0], inc[1]) + 1):
                args = (dict(zip(states, out)), dict(zip(states, inc)), {("a", "b"): a})
                if a in known.get((out, inc), set()):
                    rows = assay.witness(*args)
                    assay.verify_witness(*args, rows)
                else:
                    with self.assertRaisesRegex(ValueError, "no feasible table"):
                        assay.witness(*args)

    def test_rejects_changed_input_bytes(self):
        with patch.object(assay, "SOURCE") as source:
            source.read_bytes.return_value = b"{}"
            with self.assertRaisesRegex(ValueError, "input hash"):
                assay.build_report()

    def test_rejects_corrupt_certificate_and_non_integer_input(self):
        margins = {"a": 1, "b": 1}
        valid = [["a", "b", 1], ["b", "a", 1]]
        for rows in (valid + [valid[0]], [["a", "a", 1], ["b", "b", 1]],
                     [["a", "b", True], valid[1]], [valid[0]]):
            with self.assertRaises(ValueError):
                assay.verify_witness(margins, margins, {}, rows)
        with self.assertRaisesRegex(ValueError, "fixed cells"):
            assay.verify_witness(margins, margins, {("a", "b"): 0}, valid)
        with self.assertRaisesRegex(ValueError, "integer margins"):
            assay.witness({"a": True}, {"a": 1}, {})
        with self.assertRaisesRegex(ValueError, "invalid fixed"):
            assay.witness(margins, margins, {("a", "a"): 0})
