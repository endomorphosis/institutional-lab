import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from institutional_lab.coalition_outcome_support import observe, replay


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "validation/v26_coalition/integrated_trajectories.json"
REPORT = ROOT / "validation/coalition_outcome_support/report.json"


def load():
    return json.loads(SOURCE.read_bytes())


def source_round(x, case, tick):
    row = next(c for c in x["cases"] if c["case"] == case)["rows"][tick-1]
    event = next(e for e in row["events"] if e["group"] == 0 and e["event"] == "executive_enforcement")
    return row, event


class CoalitionOutcomeSupportTest(unittest.TestCase):
    def test_due_bounds_and_separate_unplayed_no_signal(self):
        r = replay(SOURCE)
        self.assertEqual((r["total_recorded_rounds"], r["due_rounds"]["rounds"],
                          r["no_due_signal_rounds"]["rounds"]), (24, 13, 11))
        self.assertEqual(r["distinct_case_scoped_due_target_effective_tick_keys"], 7)
        self.assertEqual(r["due_rounds"]["lawful_support_counts"], {
            "all_lawful": 1, "optional_lawful": 3, "no_lawful": 6, "empty_pure": 3,
        })
        self.assertEqual(r["due_rounds"]["selected_status_counts"], {"lawful": 3, "nonlawful": 7, "unplayed": 3})
        self.assertEqual(r["fixed_record_nonempty_due_selection_envelope"], {
            "eligible_nonempty_due_rounds": 10, "excluded_empty_due_rounds": 3,
            "lawful_round_count_lower": 1, "lawful_round_count_upper": 4,
            "lawful_round_share_lower": "1/10", "lawful_round_share_upper": "2/5",
            "lawful_round_count_selected": 3, "lawful_round_share_selected": "3/10",
        })

    def test_paired_selection_differs_at_same_observed_support(self):
        r = replay(SOURCE)
        pair = r["paired_tick_3_archive_control"]
        self.assertTrue(pair["same_observed_history_inputs_and_archived_profiles"])
        self.assertEqual(pair["classified_profile_counts"], {"incumbent": 1, "lawful": 1, "capture": 0})
        self.assertEqual((pair["paired_refusal_selected"], pair["paired_removal_selected"]), ("incumbent", "lawful"))
        refuse, remove = r["cases"][:2]
        self.assertEqual(refuse["rounds"][2]["opening_due_audit"], {"target": 0, "effective_tick": 3})
        self.assertEqual(refuse["rounds"][3]["opening_due_audit"], {"target": 0, "effective_tick": 4})
        self.assertIsNone(remove["rounds"][3]["opening_due_audit"])

    def test_no_pure_repeats_and_capture_are_not_lawful_replacement(self):
        r = replay(SOURCE)
        no_pure = next(c for c in r["cases"] if c["case"] == "no_pure")["rounds"]
        self.assertEqual([row["selected_administrative_outcome"] for row in no_pure],
                         ["unplayed", "unplayed", "unplayed", "lawful"])
        self.assertEqual([row["opening_due_audit"]["effective_tick"] for row in no_pure], [1]*4)
        costly = next(c for c in r["cases"] if c["case"] == "costly_standoff")["rounds"]
        self.assertEqual([row["selected_administrative_outcome"] for row in costly],
                         ["incumbent", "incumbent", "incumbent", "capture"])
        self.assertTrue(all(row["selected_involved_attempt"] for row in costly))

    def test_due_and_snapshot_mutations_fail_closed(self):
        for name, tick, edit in (
            ("paired_refusal", 2, lambda r, e: r["pending_audits"]["0"].update(effective_tick=4)),
            ("paired_refusal", 2, lambda r, e: r["pending_audits"]["0"].update(effective_tick=2)),
            ("paired_refusal", 3, lambda r, e: e.update(observed_harm=False)),
            ("paired_removal", 3, lambda r, e: r["state"].update(treasury_custodian=0)),
            ("capture", 1, lambda r, e: r["state"].update(capture_count=0)),
            ("free_rider", 1, lambda r, e: r["state"].update(legal_removal_target=4)),
        ):
            with self.subTest(name=name, tick=tick, edit=edit), self.assertRaises(ValueError):
                raw = load()
                edit(*source_round(raw, name, tick))
                observe(raw)

    def test_archive_and_outcome_mutations_fail_closed(self):
        for name, tick, edit in (
            ("paired_removal", 3, lambda r, e: e.update(equilibrium_count=3)),
            ("paired_removal", 3, lambda r, e: e["all_history_equilibria"]["harm"].append(e["selected"])),
            ("paired_removal", 3, lambda r, e: e.update(selected=["stand_down", "support_order"])),
            ("paired_removal", 3, lambda r, e: e["actors"][0].update(available=False)),
            ("paired_removal", 3, lambda r, e: e.update(actor_payoffs=["0", "0"])),
            ("no_pure", 1, lambda r, e: e.update(selected=["stand_down", "stand_down"])),
        ):
            with self.subTest(name=name, tick=tick, edit=edit), self.assertRaises(ValueError):
                raw = load()
                edit(*source_round(raw, name, tick))
                observe(raw)

    def test_pin_and_report_reproduction(self):
        with TemporaryDirectory() as temp:
            p = Path(temp)/"wrong.json"
            p.write_bytes(SOURCE.read_bytes()[:-1] + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                replay(p)
        data = json.dumps(replay(SOURCE), sort_keys=True, indent=2) + "\n"
        self.assertEqual(data, REPORT.read_text(encoding="utf-8"))
