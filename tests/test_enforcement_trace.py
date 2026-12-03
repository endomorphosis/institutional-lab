"""Tests for the read-only frozen v25 enforcement observer."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from institutional_lab.enforcement_trace import observe, replay


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "validation/v25_enforcement/integrated_trajectories.json"
REPORT = ROOT / "validation/enforcement_trace/report.json"


def load_source():
    return json.loads(SOURCE.read_bytes())


def case(source, name):
    return next(row for row in source["cases"] if row["case"] == name)


class EnforcementTraceTest(unittest.TestCase):
    def test_distinct_due_episode_and_exposure_counts(self):
        report = replay(SOURCE)
        self.assertEqual(report["totals"]["due_episodes"], 6)
        self.assertEqual(report["totals"]["due_exposure_ticks"], 15)
        self.assertEqual(report["totals"]["due_exposure_outcomes"], {
            "no_executor": 5, "budget_blocked_stand_down": 3,
            "funded_stand_down": 4, "legal_execution": 3,
        })
        blocked = case(report, "no_accessible_budget")
        self.assertEqual(blocked["episode_count"], 1)
        self.assertEqual([e["outcome"] for e in blocked["episodes"][0]["exposures"]],
                         ["budget_blocked_stand_down"] * 3 + ["no_executor"])

    def test_legal_installations_and_contiguous_censored_retention(self):
        report = replay(SOURCE)
        controls = {"lawful_transfer": (1, None, 4, True),
                    "successor_capture": (1, 2, 1, False),
                    "actual_diversion": (3, None, 2, True)}
        self.assertEqual(report["totals"]["legal_executions"], 3)
        self.assertEqual(report["totals"]["executions_right_censored"], 2)
        for name, expected in controls.items():
            summary = case(report, name)
            self.assertEqual(len(summary["executions"]), 1)
            legal = summary["executions"][0]
            self.assertEqual(legal["installed"], 2)
            self.assertEqual(tuple(legal[field] for field in (
                "tick", "first_lost_tick", "contiguous_joint_control_closes", "right_censored"
            )), expected)
        capture = case(report, "successor_capture")["captures"][0]
        self.assertEqual(capture, {"tick": 2, "displaced": 2, "captor": 1, "with_due_audit": False})

    def test_diversion_journal_and_next_tick_audit(self):
        report = replay(SOURCE)
        actual = case(report, "actual_diversion")
        self.assertEqual(actual["diversions"], [{
            "tick": 2, "source": "bank:0", "destination": "person:0", "amount": 1,
            "snapshot_next_audit_effective_tick": 3,
        }])
        self.assertIsNone(actual["ticks"][1]["opening_pending_audit"])
        self.assertEqual(actual["ticks"][2]["opening_pending_audit"], {"target": 0, "effective_tick": 3})
        self.assertEqual(report["totals"]["focal_diverted_amount"], 1)
        self.assertEqual(report["totals"]["focal_operation_spent"], 4)

    def test_fails_closed_on_due_key_control_custody_or_installation_mismatch(self):
        edits = [
            ("actual_diversion", 2, lambda r: r["pending_audits"]["0"].update(effective_tick=2)),
            ("actual_diversion", 2, lambda r: r["pending_audits"].update({0: {"pid": 0, "effective_tick": 3}})),
            ("actual_diversion", 2, lambda r: r["pending_audits"]["0"].update(pid=2)),
            ("actual_diversion", 3, lambda r: r["events"][0].update(observed_harm=False)),
            ("lawful_transfer", 1, lambda r: r["state"].update(legal_removal_target=2)),
            ("lawful_transfer", 1, lambda r: r["state"].update(treasury_custodian=0)),
            ("lawful_transfer", 1, lambda r: r["state"].update(actual_controller=0)),
            ("lawful_transfer", 1, lambda r: r["events"][0].update(legal_successor=1)),
            ("lawful_transfer", 1, lambda r: r["events"][0].update(successful=False)),
            ("lawful_transfer", 1, lambda r: r["pending_audits"].update({"0": {"pid": 0, "effective_tick": 1}})),
            ("successor_capture", 2, lambda r: r["state"].update(capture_count=0)),
        ]
        for name, tick, edit in edits:
            with self.subTest(name=name, tick=tick, edit=edit), self.assertRaises(ValueError):
                source = load_source()
                edit(case(source, name)["rows"][tick-1])
                observe(source)

    def test_money_mutations_refused_and_other_group_flows_not_counted(self):
        amounts = [
            ("actual_diversion", 2, "executive_diversion", "source", "bank:1"),
            ("actual_diversion", 2, "executive_diversion", "destination", "person:1"),
            ("actual_diversion", 2, "executive_diversion", "amount", 2),
            ("actual_diversion", 2, "executive_diversion", "tick", 3),
            ("lawful_transfer", 1, "enforcement_operation", "source", "person:5"),
            ("lawful_transfer", 1, "enforcement_operation", "destination", "sink:effort"),
            ("lawful_transfer", 1, "enforcement_operation", "amount", 2),
        ]
        for name, tick, cause, field, value in amounts:
            with self.subTest(name=name, tick=tick, field=field), self.assertRaises(ValueError):
                source = load_source()
                rows = case(source, name)["rows"]
                matching = next(e for e in rows[tick-1]["journal"] if e["cause"] == cause)
                matching[field] = value
                observe(source)
        source = load_source()
        baseline = observe(source)
        rows = case(source, "actual_diversion")["rows"]
        original = next(e for e in rows[1]["journal"] if e["cause"] == "executive_diversion")
        rows[1]["journal"].append({**original, "id": 9000, "source": "bank:1", "amount": 1000})
        rows[1]["events"].append({"event": "executive_diversion", "group": 1, "tick": 2, "pid": 0, "amount": 1000})
        other_operation = deepcopy(rows[2]["journal"][0])
        rows[2]["journal"].append({**other_operation, "id": 9001, "source": "person:9", "amount": 1000})
        self.assertEqual(observe(source), baseline)

    def test_nonzero_focal_sanction_or_prepaid_wage_rejected(self):
        report = replay(SOURCE)
        self.assertEqual(report["totals"]["focal_recorded_sanction_collection"], 0)
        self.assertEqual(report["totals"]["focal_recorded_prepaid_wage"], 0)
        for key in ("collected", "prepaid_wage"):
            source = load_source()
            case(source, "lawful_transfer")["rows"][0]["events"][0][key] = 1
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "nonzero"):
                observe(source)
        for cause in ("enforcement_seizure", "enforcement_prepaid_offer"):
            source = load_source()
            journal = case(source, "lawful_transfer")["rows"][0]["journal"]
            journal.append(dict(id=9000, tick=1, source="person:0", destination="person:1",
                                amount=1, cause=cause))
            with self.subTest(cause=cause), self.assertRaisesRegex(ValueError, "journal"):
                observe(source)

    def test_report_replay_and_pin_rejects_same_length_mutation(self):
        data = replay(SOURCE)
        self.assertEqual(json.dumps(data, indent=2, sort_keys=True) + "\n",
                         REPORT.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            altered = Path(tmp) / SOURCE.name
            raw = SOURCE.read_bytes()
            altered.write_bytes(raw[:-1] + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                replay(altered)
