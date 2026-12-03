import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_deprivation_prospective import execute


DESIGN = json.loads(execute.assay.DESIGN.read_bytes())
BASE = execute.assay.DESIGN.parent
TRACE = BASE / "execution_trace.json"
SCORE = BASE / "execution_score.json"
MODULE = [sys.executable, "-m", "validation.regime_deprivation_prospective.execute"]


def fake_block(**mutations):
    roster = [[pid, pid // 10] for pid in range(30)]
    calls = []

    def cell(env, seed, placement, gate):
        calls.append((env, seed, tuple(placement), gate))
        arm_roster = copy.deepcopy(roster)
        if gate and mutations.get("wrong_roster"):
            arm_roster[-1][0] = 30
        opening = set(pid for pid, _ in arm_roster)
        rows = [(opening, {pid: 0 for pid in opening}) for _ in range(8)]
        # Zero separated by absence is not a streak; the founder still exits alive.
        rows[1][1].pop(0)
        for index in (3, 5, 7):
            rows[index][1][0] = 1
        native = [{
            "tick": tick, "meals": [[pid, reached.get(pid, 0)] for pid in sorted(opening)],
            "living": arm_roster,
        } for tick, (_, reached) in enumerate(rows, 1)]
        sites = [{"site": site, "founders": 10, "founder_meals": 3 if site == 0 else 0,
                  "founder_survivors": 10} for site in range(3)]
        if mutations.get("bad_meals"):
            sites[0]["founder_meals"] += 1
        digest = ("1" if gate and mutations.get("wrong_opening") else "0")*64
        return {"founders": arm_roster, "opening_sha256": digest, "trace_sha256": "3"*64,
                "closing_rng_sha256": "4"*64, "placement": placement, "exit_enabled": gate,
                "sites": sites, "trace": native}, rows

    def fake_classify(founders, rows, alive):
        return {pid: int(pid != 0) for pid in founders}

    def fake_matrices(founders, placement, off, on):
        # Case is invariant across gates and offsets by one only at the first site.
        result = {role: [[0]*4 for _ in range(4)] for role in (*placement, "all_founders")}
        for site, role in enumerate(placement):
            result[role][0][0] = int(site == 0)
            result[role][1][1] = 10 - int(site == 0)
        result["all_founders"][0][0], result["all_founders"][1][1] = 1, 29
        return result

    return execute._build_block(DESIGN, "abundant", DESIGN["seeds"][0], cell, fake_classify, fake_matrices), calls


class FabricatedDriverControl(unittest.TestCase):
    def test_exact_plan_and_fabricated_block_calls_once(self):
        blocks, arms = execute._plan(DESIGN)
        self.assertEqual((len(blocks), len(arms), len(blocks)*len(arms)), (16, 12, 192))
        self.assertEqual(len(set((tuple(p), g) for p, g in arms)), 12)
        block, calls = fake_block()
        self.assertEqual(len(set(calls)), len(calls))
        self.assertEqual(len(calls), 12)
        self.assertEqual(block["arms"][0]["meals"][0], "0-010101")
        self.assertEqual(execute._status("0-010101", "1"), 0)
        self.assertEqual(execute._status("0-001010", "0"), 3)

    def test_native_mismatches_are_rejected_before_receipt(self):
        for key, label in (("wrong_roster", "opening roster"), ("wrong_opening", "opening roster"),
                           ("bad_meals", "native site")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, label):
                fake_block(**{key: True})


class FrozenEvidenceTest(unittest.TestCase):
    def test_scope_and_retained_byte_replay(self):
        raw = TRACE.read_bytes()
        out = subprocess.check_output(MODULE + ["score", str(TRACE)])
        self.assertEqual(out, SCORE.read_bytes())
        receipt = json.loads(out)
        self.assertEqual(receipt["trace"], {"sha256": sha256(raw).hexdigest(), "bytes": len(raw),
                                            "blocks": 16, "arms": 192})
        check = (
            "import sys, pathlib; "
            "from validation.regime_deprivation_prospective.execute import score_trace; "
            "score_trace(pathlib.Path(sys.argv[1]).read_bytes()); "
            "assert not any(k.startswith('institutional_lab.') for k in sys.modules)"
        )
        subprocess.run([sys.executable, "-c", check, str(TRACE)], check=True)

    def test_independent_reconstruction_from_founder_vectors(self):
        raw = json.loads(TRACE.read_bytes())
        scores = json.loads(SCORE.read_bytes())["score"]["comparisons"]
        for role, report in scores.items():
            pool = [0, 0]
            for block, recorded in zip(raw["blocks"], report["by_seed_ecology"], strict=True):
                stats = [0, 0]
                self.assertEqual((block["environment"], block["seed"]),
                                 (recorded["environment"], recorded["seed"]))
                for arm in block["arms"]:
                    for (_, site), meals, alive in zip(block["founders"], arm["meals"], arm["alive"], strict=True):
                        name = arm["placement"][site]
                        sign = 1 if name == "neo_monarchy" else -1 if name == role else 0
                        sign *= 1 if arm["exit_enabled"] else -1
                        stats[0] += sign * any(pair == ("0", "0") for pair in zip(meals, meals[1:]))
                        stats[1] += sign * (alive == "0")
                from fractions import Fraction
                self.assertEqual(Fraction(recorded["streak_only_q0"]), Fraction(stats[0], 60))
                self.assertEqual(Fraction(recorded["death_only_q1"]), Fraction(stats[1], 60))
                pool = [a+b for a, b in zip(pool, stats)]
            self.assertEqual(Fraction(report["primary"]["rate"]), Fraction(sum(pool), 1920))

    def test_invalid_trace_fails_closed(self):
        original = json.loads(TRACE.read_bytes())
        def modify_block(trace, key, value):
            trace["blocks"][0][key] = value

        def modify_arm(trace, key, value):
            trace["blocks"][0]["arms"][0][key] = value

        for edit, expected in (
            (lambda t: t["blocks"].pop(), "block count"),
            (lambda t: t["blocks"][0]["arms"].pop(), "arm count"),
            (lambda t: modify_block(t, "seed", 42), "block"),
            (lambda t: modify_arm(t, "alive", "1"*29), "observation"),
            (lambda t: modify_arm(t, "opening_sha256", "0"*64), "opening digest"),
            (lambda t: modify_arm(t, "trace_sha256", "0"), "arm digest"),
            (lambda t: t["blocks"][0]["arms"][0]["site_totals"][0].__setitem__(1, 999),
             "native site"),
            (lambda t: modify_arm(t, "exit_enabled", 0), "frozen arm"),
        ):
            with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, expected):
                sample = copy.deepcopy(original)
                edit(sample)
                execute.score_trace(json.dumps(sample).encode())

    def test_cli_refuses_overwrite_before_running_engine(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "existing.json"
            path.write_bytes(b"already here")
            paths = [path, Path(tmp) / "dangling"]
            paths[1].symlink_to(Path(tmp) / "absent")
            for target in paths:
                error = subprocess.run(MODULE + ["execute", "--output", str(target)],
                                       capture_output=True, check=False)
                self.assertNotEqual(error.returncode, 0)
                self.assertIn(b"refusing to overwrite", error.stderr)
            self.assertEqual(path.read_bytes(), b"already here")
            self.assertFalse((Path(tmp) / "absent").exists())
