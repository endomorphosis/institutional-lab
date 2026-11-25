from fractions import Fraction as F
import unittest

from validation.audit_silence_attention.assay import replay_table, report, sweep


class TestAuditSilenceAttention(unittest.TestCase):
    def test_published_reconstruction(self):
        data = replay_table()
        a, b = data["treatments"].values()
        self.assertEqual(a["silent_by_state"], (507, 317, 112, 40, 38))
        self.assertEqual(b["silent_by_state"], (374, 202, 61, 17, 21))
        self.assertEqual(a["silent_lowest_two_share"], F(824, 1014))
        self.assertEqual(b["silent_lowest_two_share"], F(576, 675))
        self.assertEqual(data["rounded_guess_mean_change"], F("-0.386"))
        self.assertEqual(data["rounded_overguess_gap_change"], F("-0.264"))
        self.assertEqual(data["rounded_realized_silent_score_mean_change"], F("-0.122"))

    def test_strict_exit_cutoff(self):
        s = report()["synthetic"]
        w = F(31, 70)
        self.assertEqual(s["strict_attention_cutoff"], w)
        for x in (w - F(1, 10000), w):
            self.assertEqual(sweep(((x, 1),))["lawful_split_receipt_losses"], (0, 0))
        z = sweep(((w + F(1, 10000), 1),))
        self.assertEqual(z["lawful_split_receipt_losses"], (F(48, 31), F(76, 31)))
        self.assertEqual(z["split_advantage"], F(-16, 155))

    def test_identical_mean_different_choice(self):
        s = report()["synthetic"]
        homogeneous, mixed = s["homogeneous"]["1/2"], s["polarized_same_mean_as_half"]
        self.assertEqual(homogeneous["mean_attention_weight"], mixed["mean_attention_weight"])
        self.assertEqual(homogeneous["strict_choice"], "lawful")
        self.assertEqual(mixed["strict_choice"], "split")
        self.assertEqual(mixed["split_advantage"], F(54, 155))
        self.assertEqual(mixed["lawful_split_receipt_losses"], (F(24, 31), F(38, 31)))

    def test_cohort_cutoff(self):
        s = report()["synthetic"]
        q = F(31, 35)
        self.assertEqual(s["strict_passing_cohort_mass_cutoff_with_two_vacancies"], q)
        self.assertEqual(s["cohort_mass_exactly_indifferent"]["strict_choice"], "tie")
        for r, choice in ((q - F(1, 10000), "split"), (q + F(1, 10000), "lawful")):
            self.assertEqual(sweep(((0, 1-r), (1, r)))["strict_choice"], choice)

    def test_capacity_control(self):
        r = report()["synthetic"]["no_vacancies_full_attention"]
        self.assertEqual(r["apply_probability_by_signal"]["silence"], 1)
        self.assertEqual(r["lawful_split_moves"], (0, 0))
        self.assertEqual(r["split_advantage"], F(4, 5))

    def test_invalid_mass(self):
        with self.assertRaises(ValueError):
            sweep(((F(1, 2), F(3, 4)),))
