import json
from fractions import Fraction as F
from pathlib import Path
import unittest

from empirical.irs_route_joint_holdout import assay


class JointRouteHoldoutTests(unittest.TestCase):
    def test_frozen_and_diagnostic_cells_use_the_intended_information(self):
        route = ("01", "02")
        train = {route: (2, 2, 1), ("02", "03"): (1, 1, 5)}
        holdout = {route: (3, 3, 2), ("03", "01"): (7, 7, 9)}
        fitted, pooled = assay.forecasts(train)
        self.assertEqual(fitted[route], (2, 50_000))
        self.assertEqual(len(fitted), 2)
        self.assertEqual(pooled, 200_000)  # Includes the training-only route.
        result = assay.study(train, holdout)
        self.assertEqual(result["common_named_routes"], 1)
        self.assertEqual(result["holdout_common_returns"], 3)
        self.assertEqual(result["holdout_named_returns"], 10)
        self.assertEqual(result["frozen_count_state_net_mae_returns"], 1)
        predictions = dict(frozen=100_000, frozen_pooled=400_000, observed_count=150_000,
                           observed_rate=F(400_000, 3), observed_both=200_000)
        for name, amount in predictions.items():
            with self.subTest(name=name):
                cell = result["cells"][name]
                self.assertEqual(cell["state_net_cents"], {"01": -amount, "02": amount})
                self.assertEqual(cell["route_l1_cents"], abs(amount-200_000))
                self.assertEqual(cell["state_net_l1_cents"], 2*abs(amount-200_000))
        self.assertEqual(result["symmetric_loss_reduction_cents"]["route_l1_cents"],
                         {"count": F(175_000, 3), "rate": F(125_000, 3)})

    def test_signed_attribution_can_report_compensating_errors(self):
        self.assertEqual(assay.loss_attribution_twice(
            dict(frozen=1, observed_count=5, observed_rate=2, observed_both=0)), (-2, 4))

    def test_invalid_or_disjoint_support_fails_closed(self):
        train = {("01", "02"): (2, 2, 1)}
        for holdout in ({("02", "01"): (3, 3, 2)}, {("01", "02"): (0, 0, 2)},
                        {("01", "02"): (3, 3, -1)}):
            with self.subTest(holdout=holdout), self.assertRaises(ValueError):
                assay.study(train, holdout)

    def test_committed_count_only_diagnostic_reproduces_previous_holdout(self):
        root = Path(assay.__file__).resolve().parent.parent
        jointly = json.loads((root/"irs_route_joint_holdout"/"report.json").read_text())
        earlier = json.loads((root/"irs_route_income_holdout"/"report.json").read_text())
        for k in ("common_named_routes", "holdout_common_returns", "states"):
            self.assertEqual(jointly[k], earlier[k])
        self.assertEqual(jointly["sources"], earlier["sources"])
        self.assertEqual(jointly["cells"]["observed_both"]["state_net_cents"],
                         earlier["observed_state_net_cents"])
        joint = jointly["cells"]["observed_count"]
        baseline = earlier["models"]["directed_route"]
        for k in ("state_net_cents", "state_net_sign_matches", "state_net_mae_cents"):
            self.assertEqual(joint[k], baseline[k])
        self.assertEqual(F(joint["route_l1_cents"]), baseline["route_l1_cents"])
        self.assertEqual(joint["route_l1_cents_per_holdout_return"],
                         baseline["route_weighted_mae_cents_per_return"])
