import copy
from fractions import Fraction as F
from hashlib import sha256
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from validation.regime_deprivation_prospective import assay


DESIGN = json.loads(assay.DESIGN.read_bytes())
ROLES = DESIGN["roles"]
MODULE = [sys.executable, "-m", "validation.regime_deprivation_prospective.assay"]


def fixture(mode="tie"):
    rng = random.Random(619)
    pairs = []
    for env, seed, placement in itertools.product(
        DESIGN["environments"], DESIGN["seeds"], DESIGN["placements"],
    ):
        digest = sha256(f"{env}/{seed}".encode()).hexdigest()
        matrices = {}
        for role in ROLES:
            matrix = [[0]*4 for _ in range(4)]
            for _ in range(10):
                if mode == "tie":
                    off, on = 0, 0
                elif mode == "mixed_direction":
                    # Neo worsens on death; resident vote worsens on both dimensions.
                    off = 0
                    on = {"neo_monarchy": 2, "resident_vote": 3, "hereditary": 0}[role]
                else:
                    off, on = rng.randrange(4), rng.randrange(4)
                matrix[off][on] += 1
            matrices[role] = matrix
        matrices["all_founders"] = [[sum(m[i][j] for m in matrices.values()) for j in range(4)]
                                    for i in range(4)]
        pairs.append({"environment": env, "seed": seed, "placement": placement,
                      "opening_sha256": {"off": digest, "on": digest}, "matrix_by_origin": matrices})
    return {"schema": assay.RESULT, "design_sha256": assay.DESIGN_SHA256, "pairs": pairs}


class RegimeDeprivationProspectiveTest(unittest.TestCase):
    def test_preflight_pins_and_cli_replay_without_engine(self):
        command = (
            "import sys; "
            "from validation.regime_deprivation_prospective.assay import preflight; "
            "preflight(); "
            "assert not any(k.startswith('institutional_lab.') for k in sys.modules)"
        )
        subprocess.run([sys.executable, "-c", command], check=True)
        self.assertEqual(subprocess.check_output(MODULE + ["preflight"]),
                         assay.DESIGN.with_name("preflight.json").read_bytes())
        report = assay.preflight()
        self.assertEqual(report["seeds"], [3899425298, 1975801966, 3740559324, 4127216189,
                                           1459607026, 1756159417, 903429319, 1165728921])
        self.assertEqual((report["future_paired_cells"], report["future_worlds"]), (96, 192))
        self.assertEqual(report["development_grid"]["hereditary"]["5/11"], {"rate": "0", "sign": "tie"})
        self.assertEqual(report["development_grid"]["hereditary"]["1/2"]["rate"], "-1/320")
        self.assertEqual(report["development_grid"]["resident_vote"]["1/2"]["rate"], "-79/960")

    def test_every_tie_is_inconclusive_and_development_tie_is_not_directional(self):
        for result in assay.score(fixture())["comparisons"].values():
            self.assertEqual(result["primary"], {"q": "1/2", "rate": "0", "sign": "tie",
                                                  "direction": "inconclusive"})
            self.assertEqual({row["primary_sign"] for row in result["by_seed_ecology"]}, {"tie"})
        grid = assay.score(fixture())["comparisons"]["hereditary"]["secondary_grid"]
        self.assertEqual(grid["5/11"]["relationship"], "development_tie_no_direction")

    def test_exact_opposite_comparator_directions_through_cli(self):
        receipt = fixture("mixed_direction")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "matrices.json"
            raw = json.dumps(receipt).encode()
            path.write_bytes(raw)
            data = json.loads(subprocess.check_output(MODULE + ["score", str(path)]))
            self.assertEqual(data["input_sha256"], sha256(raw).hexdigest())
            for role, expected in [("resident_vote", ("-1", "0", "-1/2", "direction_supported")),
                                   ("hereditary", ("0", "1", "1/2", "direction_contradicted"))]:
                comparison = data["comparisons"][role]
                self.assertEqual((comparison["streak_only_q0"], comparison["death_only_q1"],
                                  comparison["primary"]["rate"], comparison["primary"]["direction"]), expected)
            collision = subprocess.run(MODULE + ["score", str(path), "--output", str(path)],
                                       capture_output=True, check=False)
            self.assertNotEqual(collision.returncode, 0)
            self.assertEqual(path.read_bytes(), raw)

    def test_random_matrix_reconstruction_using_separate_marginals(self):
        receipt = fixture("random")
        result = assay.score(receipt)["comparisons"]
        for role, comparison in result.items():
            pooled = [0, 0]
            for row in comparison["by_seed_ecology"]:
                pairset = [p for p in receipt["pairs"] if
                           (p["environment"], p["seed"]) == (row["environment"], row["seed"])]
                deltas = [0, 0]
                for pair, (origin, coefficient) in itertools.product(pairset, ((ROLES[0], 1), (role, -1))):
                    m = pair["matrix_by_origin"][origin]
                    off, on = list(map(sum, m)), list(map(sum, zip(*m)))
                    deltas[0] += coefficient * (on[1] + on[3] - off[1] - off[3])
                    deltas[1] += coefficient * (on[2] + on[3] - off[2] - off[3])
                for j, delta in enumerate(deltas):
                    pooled[j] += delta
                self.assertEqual(F(row["streak_only_q0"]), F(deltas[0], 60))
                self.assertEqual(F(row["death_only_q1"]), F(deltas[1], 60))
                self.assertEqual(F(row["primary_rate"]), F(sum(deltas), 120))
            self.assertEqual(F(comparison["streak_only_q0"]), F(pooled[0], 960))
            self.assertEqual(F(comparison["death_only_q1"]), F(pooled[1], 960))

    def test_reject_partial_duplicate_extra_fields_and_wrong_design(self):
        receipt = fixture()
        for bad in (dict(receipt, pairs=receipt["pairs"][:-1]),
                    dict(receipt, pairs=receipt["pairs"][:-1] + receipt["pairs"][:1]),
                    dict(receipt, pairs=receipt["pairs"] + receipt["pairs"][:1]),
                    dict(receipt, extra=True), dict(receipt, design_sha256="0"*64)):
            with self.assertRaises(ValueError):
                assay.score(bad)
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            assay._parse('{"seed":1,"seed":2}')

    def test_reject_digest_mismatches_and_nonmatching_or_nonnumeric_matrix(self):
        receipt = fixture()
        for field, mutation, expected in (
            ("opening_sha256", {"off": "0"*64, "on": "1"*64}, "unequal pair"),
            ("opening_sha256", {"off": "0"*64, "on": "0"*64}, "unequal opening"),
            ("opening_sha256", {"off": "x"*64, "on": "x"*64}, "invalid or unequal"),
        ):
            bad = copy.deepcopy(receipt)
            bad["pairs"][0][field] = mutation
            with self.assertRaisesRegex(ValueError, expected):
                assay.score(bad)
        for val, expected in ((True, "exact founder count"), (9, "exact founder count"),
                              (0, "sum of origin matrices")):
            bad = copy.deepcopy(receipt)
            matrix = bad["pairs"][0]["matrix_by_origin"][ROLES[0]]
            matrix[0][0] = val
            if val == 0:
                matrix[0][1] = 10
            with self.assertRaisesRegex(ValueError, expected):
                assay.score(bad)
