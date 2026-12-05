"""Archive-only geography checks for the one retained fixed-total panel."""
from fractions import Fraction
from itertools import product
import unittest

from validation.regime_destination_admission_prospective import geometry as g


class ReceivingEndpointGeometryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trace = (g.HERE / "execution_trace.json.gz").read_bytes()
        cls.score = (g.HERE / "score_report.json.gz").read_bytes()
        cls.report = g.assess(cls.trace, cls.score)

    def test_every_fixed_away_endpoint_has_one_label_per_class(self):
        for home, close in product(range(3), (*range(3), None)):
            parts = [g.endpoint_part(home, close, roomy) for roomy in range(3)]
            if close is None or close == home:
                self.assertEqual(parts, [None, None, None])
            else:
                self.assertEqual(parts[home], "roomier_origin")
                self.assertEqual(parts[close], "roomier_destination")
                self.assertCountEqual(parts, g.PARTS)
        with self.assertRaises(ValueError):
            g.endpoint_part(1, True, 2)

    def test_exact_replay_and_archive_provenance(self):
        self.assertEqual(g.score.base._pretty(self.report), (g.HERE / "geometry_report.json").read_bytes())
        with self.assertRaisesRegex(ValueError, "exact retained"):
            g.assess(self.trace + b"\0", self.score)
        with self.assertRaisesRegex(ValueError, "exact retained"):
            g.assess(self.trace, self.score + b"\0")

    def test_all_scopes_reconcile_and_pooled_anchors(self):
        pooled = self.report["pooled"]
        for comp, expected in (("resident_vote", [-11, -4, -11]), ("hereditary", [-17, -2, -12])):
            rows = pooled["by_comparator"][comp]["mean_contributions"]
            self.assertEqual([Fraction(rows[k]) * 1440 for k in g.PARTS], expected)
        for scope, n in [(pooled, 480), *((x, 240) for x in self.report["by_ecology"].values()),
                         *((x, 60) for x in self.report["by_ecology_seed_block"])]:
            self.assertEqual(scope["founders_per_role_vector_gate"], n)
            self.assertEqual(len(scope["arms"]), 12)
            for comparator in scope["by_comparator"].values():
                actual = {k: 3 * Fraction(comparator["mean_contributions"][k]) for k in g.PARTS}
                expected = {k: sum(Fraction(x[k]) for x in comparator["per_rotation"]) for k in g.PARTS}
                self.assertEqual(actual, expected)
                self.assertEqual(sum(actual.values()), 3 * Fraction(comparator["total"]))
