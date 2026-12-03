from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from validation.regime_deprivation_transfer.assay import SOURCE, build, compare_affine, replay


REPORT = SOURCE.parent.parent / "regime_deprivation_transfer/report.json"


class RegimeDeprivationTransferTest(unittest.TestCase):
    def test_raw_independent_split_reconstruction_all_endpoints(self):
        raw = json.loads(SOURCE.read_bytes())
        counts = defaultdict(lambda: [0, 0])
        for row in raw["pairs"]:
            for regime, matrix in row["matrix_by_origin"].items():
                values = counts[row["environment"], row["seed"], regime]
                for opening in range(4):
                    for closing in range(4):
                        # Bit 1 = death; bit 0 = streak. Row=exit-off, column=exit-on.
                        for bit_index, bit in enumerate((1, 2)):
                            values[bit_index] += matrix[opening][closing] * (
                                bool(closing & bit) - bool(opening & bit)
                            )
        for comparator, records in replay()["comparisons"].items():
            self.assertEqual(len(records["splits"]), 16)
            self.assertEqual({tuple(row["held_seeds"][e] for e in ("abundant", "constrained"))
                              for row in records["splits"]}, set(product(range(880, 884), repeat=2)))
            for row in records["splits"]:
                inputs = {"fit": [0, 0], "held": [0, 0]}
                for env, held_seed in row["held_seeds"].items():
                    self.assertIn(env, ("abundant", "constrained"))
                    for seed in range(880, 884):
                        delta = [a-b for a, b in zip(counts[env, seed, "neo_monarchy"], counts[env, seed, comparator])]
                        dest, denom = ("held", 120) if seed == held_seed else ("fit", 360)
                        for i in (0, 1):
                            inputs[dest][i] += Fraction(delta[i], denom)
                for branch, (streak, death) in inputs.items():
                    with self.subTest(comparator=comparator, held=row["held_seeds"], branch=branch):
                        self.assertEqual(Fraction(row[branch]["streak_only_q0"]), streak)
                        self.assertEqual(Fraction(row[branch]["death_only_q1"]), death)

    def test_pinned_observed_shapes_and_reference_weight_tallies(self):
        comparisons = replay()["comparisons"]
        vote, hereditary = [comparisons[key]["summary"] for key in ("resident_vote", "hereditary")]
        self.assertEqual(vote["fit_shapes"], {"strictly_negative": 16})
        self.assertEqual(vote["held_shapes"], {"strictly_negative": 13, "interior_sign_crossing": 3})
        self.assertEqual(hereditary["fit_shapes"], {"interior_sign_crossing": 16})
        self.assertEqual(hereditary["held_shapes"],
                         {"interior_sign_crossing": 7, "strictly_positive": 4, "strictly_negative": 3,
                          "negative_except_endpoint_tie": 2})
        self.assertEqual(hereditary["reference_weight_relationship_counts"]["1/2"],
                         {"strict_opposite_signs": 13, "fit_tie_only": 1, "held_tie_only": 2})
        self.assertEqual(vote["reference_weight_relationship_counts"]["1/2"], {"strict_same_sign": 16})
        self.assertEqual(vote["strict_opposition_length_across_splits"],
                         {"minimum": "0", "maximum": "3/7", "arithmetic_mean": "17/336"})
        self.assertEqual(hereditary["strict_opposition_length_across_splits"],
                         {"minimum": "3/50", "maximum": "22/25", "arithmetic_mean": "68191162843/149757379200"})

    def test_full_zero_function_is_not_agreement(self):
        absent = compare_affine((0, 0), (2, -2))
        self.assertEqual(absent["fit"]["shape_on_closed_weight_domain"], "identically_zero")
        self.assertIsNone(absent["fit"]["unique_root_in_domain"])
        self.assertEqual(absent["weight_domain_lengths_by_relationship"]["fit_tie_only"], "1")
        self.assertEqual(absent["at_reference_weights"]["1/2"]["relationship"], "both_tie")
        reversed_order = compare_affine((2, -2), (0, 0))
        self.assertEqual(reversed_order["weight_domain_lengths_by_relationship"]["held_tie_only"], "1")
        both = compare_affine((0, 0), (0, 0))
        self.assertEqual(both["weight_domain_lengths_by_relationship"]["both_tie"], "1")
        self.assertEqual(both["weight_domain_lengths_by_relationship"]["strict_same_sign"], "0")

    def test_endpoint_and_shared_interior_ties_have_zero_length(self):
        edge = compare_affine((0, 1), (-1, 0))
        self.assertEqual([row["relationship"] for row in edge["point_cells"]], ["fit_tie_only", "held_tie_only"])
        self.assertEqual(edge["weight_domain_lengths_by_relationship"]["strict_opposite_signs"], "1")
        shared = compare_affine((-1, 1), (2, -2))
        self.assertEqual([row["q"] for row in shared["point_cells"]], ["0", "1/2", "1"])
        self.assertEqual(shared["point_cells"][1]["relationship"], "both_tie")
        self.assertEqual(shared["weight_domain_lengths_by_relationship"]["both_tie"], "0")
        self.assertEqual(shared["weight_domain_lengths_by_relationship"]["strict_opposite_signs"], "1")

    def test_partition_exactness_with_two_distinct_interior_roots(self):
        got = compare_affine((-1, 2), (-2, 1))
        self.assertEqual([row["q"] for row in got["point_cells"]], ["0", "1/3", "2/3", "1"])
        self.assertEqual(got["weight_domain_lengths_by_relationship"]["strict_opposite_signs"], "1/3")
        self.assertEqual(got["weight_domain_lengths_by_relationship"]["strict_same_sign"], "2/3")
        self.assertEqual([row["relationship"] for row in got["open_interval_cells"]],
                         ["strict_same_sign", "strict_opposite_signs", "strict_same_sign"])
        with self.assertRaises(ValueError):
            compare_affine((0.5, 1), (1, 0))

    def test_parent_pin_shape_guards_and_byte_replay(self):
        original = SOURCE.read_bytes()
        with TemporaryDirectory() as temp:
            altered = Path(temp)/"other.json"
            altered.write_bytes(original[:-1] + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                replay(altered)
        parent = json.loads(original)
        parent["pairs"].append(parent["pairs"][0])
        with self.assertRaisesRegex(ValueError, "duplicated"):
            build(parent)
        generated = json.dumps(replay(SOURCE), sort_keys=True, indent=2) + "\n"
        self.assertEqual(REPORT.read_text(encoding="utf-8"), generated)
