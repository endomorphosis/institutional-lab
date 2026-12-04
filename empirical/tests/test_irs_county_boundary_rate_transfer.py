import json
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.irs_county_mobility import boundary_rate_transfer as transfer


class BoundaryRateTransferTest(unittest.TestCase):
    def setUp(self):
        self.result = transfer.replay()

    def test_exact_published_replay(self):
        receipt = Path(transfer.__file__).with_suffix(".json")
        self.assertEqual(self.result, json.loads(receipt.read_bytes()))

    def test_reject_unpinned_bytes(self):
        with TemporaryDirectory() as directory:
            other = Path(directory) / "substitute.json"
            other.write_bytes(transfer.SOURCE.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "donor SHA256"):
                transfer.replay(other)

    def test_shared_error_shift_and_reciprocal_complement(self):
        by_members = {tuple(row["members"]): row for row in self.result["subsets"]}
        self.assertEqual(len(by_members), 7)
        for members, row in by_members.items():
            fixed, own = (row["scopes"][scope] for scope in transfer.SCOPES)
            bridge = Fraction(row["cross_subset_net_error_kusd"])
            for method in transfer.METHODS:
                self.assertEqual(Fraction(own["methods"][method]["signed_net_error_kusd"]),
                                 Fraction(fixed["methods"][method]["signed_net_error_kusd"]) + bridge)
            complement = tuple(sorted(set(transfer.PANEL) - set(members)))
            if complement:
                self.assertEqual(bridge, -Fraction(by_members[complement]["cross_subset_net_error_kusd"]))
            else:
                self.assertEqual(fixed, own)
                self.assertEqual(bridge, 0)

    def test_method_rank_and_wrong_sign_depend_on_boundary(self):
        switches, wrong = [], []
        for row in self.result["subsets"]:
            fixed, own = (row["scopes"][scope] for scope in transfer.SCOPES)
            if fixed["lowest_absolute_net_error"] != own["lowest_absolute_net_error"]:
                switches.append((row["members"], fixed["lowest_absolute_net_error"],
                                 own["lowest_absolute_net_error"]))
            for scope, observation in row["scopes"].items():
                for method, metrics in observation["methods"].items():
                    if metrics["strict_wrong_net_sign"]:
                        wrong.append((row["members"], scope, method))
        self.assertEqual(switches, [(["41051"], ["county_direction"], ["direction"])])
        self.assertEqual(wrong, [
            (["53011"], "fixed_exterior_only", "direction"),
            (["41067", "53011"], "own_boundary", "county_direction"),
        ])

    def test_tie_and_zero_not_strictly_wrong(self):
        self.assertEqual(
            transfer._winners({"first": {"x": "2/3"}, "second": {"x": "4/6"}}, "x"),
            ["first", "second"],
        )
        score = transfer._measure({"incoming": 4, "outgoing": 4}, {"incoming": 5, "outgoing": 4})
        self.assertFalse(score["strict_wrong_net_sign"])
