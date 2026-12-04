from copy import deepcopy
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from institutional_lab import stable_exit_policy_coupling as assay


SNAPSHOT = Path(__file__).resolve().parents[1] / "validation/stable_exit_policy_coupling/report.json"
MODULE = [sys.executable, "-m", "institutional_lab.stable_exit_policy_coupling"]
SHARED = "shared_deterministic_matching_input_only_selector"
SEPARATE = "unrestricted_arm_specific_stable_choices"


def independently_enumerate():
    """Check blockers directly on the unit-capacity fixture, without model code."""
    names = ("flexible", "restricted")
    prefs = {"flexible": ("A", "B", None), "restricted": ("B", "A", None)}
    priority = {"A": ("restricted", "flexible"), "B": ("flexible", "restricted")}
    for f, r in product(("A", "B", None), repeat=2):
        if f is not None and f == r:
            continue
        assignment = dict(zip(names, (f, r), strict=True))
        reverse = {d: i for i, d in assignment.items() if d is not None}
        if any(prefs[i].index(d) < prefs[i].index(assignment[i])
               and (d not in reverse or priority[d].index(i) < priority[d].index(reverse[d]))
               for i, d in product(names, ("A", "B"))):
            continue
        yield assignment


class StableExitPolicyCouplingTest(unittest.TestCase):
    def test_independent_matching_enumeration_and_route_values(self):
        fixture = assay.fixtures()["parallel_receipt_reduction"]
        routes = list(independently_enumerate())
        self.assertEqual(len(routes), 2)
        for arm, gain, a_receipts in (("restraint", 0, {"flexible": 0, "restricted": 8}),
                                      ("extraction", 1, {"flexible": -4, "restricted": 4})):
            by_route = {tuple(sorted(r["assignment"].items())): r for r in fixture[arm]["stable_routings"]}
            self.assertEqual(by_route.keys(), {tuple(sorted(r.items())) for r in routes})
            for matched in routes:
                receiver = next(i for i, d in matched.items() if d == "A")
                row = by_route[tuple(sorted(matched.items()))]
                self.assertEqual(row["origin_loss"], 4+7)
                self.assertEqual(row["portfolio_extraction_advantage"], gain-11+Q(a_receipts[receiver], 2))

    def test_shared_vs_cartesian_support_and_strict_witnesses(self):
        p = assay.fixtures()["parallel_receipt_reduction"]["comparison"]
        self.assertEqual([r["restraint_owner_value"] for r in p["routes"]], [-11, -7])
        self.assertEqual([r["extraction_owner_value"] for r in p["routes"]], [-12, -8])
        self.assertEqual(p[SHARED]["distinct_margins"], [-1])
        self.assertFalse(p[SHARED]["has_opposite_strict_signs"])
        self.assertEqual(p[SEPARATE]["distinct_margins"], [-5, -1, 3])
        self.assertEqual(p[SEPARATE]["extrema"], [-5, 3])
        self.assertEqual(p[SEPARATE]["opposite_strict_sign_witnesses"], {
            "negative": {"restraint_route": 1, "extraction_route": 0, "extract_minus_restrain": -5},
            "positive": {"restraint_route": 0, "extraction_route": 1, "extract_minus_restrain": 3},
        })

    def test_exact_controls_distinguish_payoff_structure_from_matching_coupling(self):
        cases = assay.fixtures()
        equal = cases["equal_receipts_across_arms_control"]["comparison"]
        response = cases["route_specific_receipt_response_control"]["comparison"]
        self.assertEqual(equal[SHARED]["distinct_margins"], [1])
        self.assertEqual(equal[SEPARATE]["distinct_margins"], [-3, 1, 5])
        self.assertEqual(response[SHARED]["distinct_margins"], [-1, 1])
        self.assertTrue(response[SHARED]["has_opposite_strict_signs"])
        base = cases["parallel_receipt_reduction"]["comparison"]
        self.assertEqual([r["assignment"] for r in base["routes"]], [r["assignment"] for r in response["routes"]])

    def test_fail_closed_on_changed_priorities_preferences_capacity_or_route_set(self):
        fixture = assay.fixtures()["parallel_receipt_reduction"]
        r, e = fixture["restraint"], fixture["extraction"]
        for change in (
            lambda a: a["priorities"]["A"].reverse(),
            lambda a: a["residents"][0]["destinations"].reverse(),
            lambda a: a["capacities"].__setitem__("B", 2),
        ):
            bad = deepcopy(e)
            change(bad)
            with self.assertRaisesRegex(ValueError, "identical declared matching inputs"):
                assay.compare_panels(r, bad)
        bad = deepcopy(e)
        bad["stable_routings"].pop()
        with self.assertRaisesRegex(ValueError, "route keys differ"):
            assay.compare_panels(r, bad)
        bad = deepcopy(e)
        bad["stable_routings"].append(bad["stable_routings"][0])
        with self.assertRaisesRegex(ValueError, "duplicate stable route key"):
            assay.compare_panels(r, bad)

    def test_single_route_and_exact_fractional_payoffs(self):
        r = [{"id": "a", "loss": 1, "destinations": ["A"]}]
        result = assay.evaluate(r, {"A": 1}, {"A": ["a"]}, {"A": Q(1, 3)},
                                0, {"a": {"A": 2}}, 0, {"a": {"A": 1}})["comparison"]
        self.assertEqual(result[SHARED], result[SEPARATE])
        self.assertEqual(result[SHARED]["distinct_margins"], [Q(-1, 3)])

    def test_report_cli_replay_no_overwrite(self):
        raw = SNAPSHOT.read_bytes()
        self.assertEqual(subprocess.check_output(MODULE), raw)
        self.assertEqual(json.loads(raw)["schema"], "institutional-lab/stable-exit-policy-coupling/v1")
        refused = subprocess.run(MODULE + ["--output", str(SNAPSHOT)], capture_output=True, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn(b"refusing to overwrite", refused.stderr)
        self.assertEqual(SNAPSHOT.read_bytes(), raw)
