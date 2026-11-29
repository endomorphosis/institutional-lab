from fractions import Fraction as F
import json
import unittest

from empirical.succession import successor_polity_sensitivity as assay


def group(n, lo, hi):
    return dict(accession_reigns=n, delays={
        str(d): {"policies": {m: {"loss_minus_gain_bounds": [lo, hi]}
                             for m in assay.delay.MODES}}
        for d in assay.delay.DELAYS})


class SuccessorPolitySensitivityTests(unittest.TestCase):
    def test_reign_weight_and_equal_weight_target_different_populations(self):
        rows = [group(2, -3, -2), group(1, 7, 8)]
        out = assay.weighted(rows, lambda r: r["accession_reigns"])
        balanced = assay.weighted(rows, lambda _: 1)
        mode = assay.delay.MODES[0]
        self.assertEqual(out["0"][mode]["loss_minus_gain_bounds"], [F(1, 3), F(4, 3)])
        self.assertEqual(balanced["0"][mode]["loss_minus_gain_bounds"], [F(2), F(3)])

    def test_invalid_group_weights_or_completion_bounds_fail(self):
        with self.assertRaises(ValueError):
            assay.weighted([group(1, 0, 1)], lambda _: 0)
        with self.assertRaises(ValueError):
            assay.weighted([group(1, 2, 1)], lambda _: 1)
        with self.assertRaises(ValueError):
            assay.weighted([group(1, 0, 1), group(2, 0, 2)],
                           lambda r: 3 * r["accession_reigns"] - 4)

    def test_omission_renormalizes_the_gain_benchmark(self):
        rows = [group(1, 100, 120), group(3, -5, 3)]
        mode = assay.delay.MODES[0]
        self.assertEqual(assay.weighted(rows, lambda r: r["accession_reigns"])["0"][mode]["outcome"],
                         "strict_restraint_for_all_completions")
        deleted = assay.weighted(rows[1:], lambda r: r["accession_reigns"])["0"][mode]
        self.assertEqual(deleted["loss_minus_gain_bounds"], [-5, 3])
        self.assertEqual(deleted["outcome"], "no_uniform_strict_decision")

    def test_report_replays_and_each_omitted_frame_reconstructs(self):
        tracked = json.loads((assay.clock.HERE/"successor_polity_sensitivity_report.json").read_text())
        self.assertEqual(json.loads(json.dumps(assay.report(), default=str)), tracked)
        for c in tracked["cases"].values():
            n = c["accession_reigns"]
            mode = assay.delay.MODES[0]
            pooled = list(map(F, c["by_weighting"]["reign"]["delays"]["0"][mode]["loss_minus_gain_bounds"]))
            leaves = c["leave_one_polity_out"]
            self.assertEqual(len(leaves), c["polities"])
            self.assertEqual(sum(r["omitted_accessions"] for r in leaves.values()), n)
            for r in leaves.values():
                k = r["omitted_accessions"]
                own, rest = (list(map(F, r[name])) for name in (
                    "within_polity_margin_at_zero", "omit_polity_margin_at_zero"))
                self.assertEqual([k*x+(n-k)*y for x, y in zip(own, rest, strict=True)],
                                 [n*x for x in pooled])
