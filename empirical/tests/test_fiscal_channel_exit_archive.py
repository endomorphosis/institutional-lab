"""Only manufactured files; never import the capture engine or run worlds."""
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from empirical.tests.test_fiscal_channel_exit_scorer import fake_trace
from validation.fiscal_channel_exit_prospective import archive as a, execute as e


ACTIVATION = "8" * 40


def fixture_lines(trace):
    for start, row in enumerate(trace["openings"]):
        yield a._line(dict(kind="opening", row=row))
        for arm in trace["arms"][24 * start:24 * (start + 1)]:
            yield a._line(dict(kind="arm", row=arm))


def mark(directory):
    manifest = dict(schema=e.SCHEMA, design_sha256=a.DESIGN_SHA, reviewed_commit="4" * 40,
                    independent_review="manufactured software control", sha256=e._file_hashes(),
                    durable_parent="/example/no-live-execution")
    return e._claim(directory, manifest, ACTIVATION)


class ArchiveTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.run = mark(self.root)
        self.journal = self.run / "captured.jsonl"

    def test_interruption_before_and_after_marker(self):
        empty = self.root / "interrupted-before-marker"
        empty.mkdir()
        self.assertEqual(a.audit(empty)["state"], "claimed_without_receipt")
        state = a.audit(self.run, expected_activation=ACTIVATION)
        self.assertEqual((state["state"], state["verified_openings"], state["verified_arms"]),
                         ("incomplete", 0, 0))
        with self.assertRaisesRegex(ValueError, "wrong activation"):
            a.audit(self.run, expected_activation="1" * 40)
        (empty / "score.json").write_bytes(b"orphaned")
        with self.assertRaisesRegex(ValueError, "without a STARTED"):
            a.audit(empty)

    def test_validated_prefix_and_unfinished_tail_preserved_byte_for_byte(self):
        lines = list(fixture_lines(fake_trace()))
        prefix = b"".join(lines[:11])
        tail = lines[11][:-1]  # Even complete JSON is not a finished record without the delimiter.
        self.journal.write_bytes(prefix + tail)
        state = a.audit(self.run)
        self.assertEqual((state["state"], state["verified_openings"], state["verified_arms"]),
                         ("incomplete", 1, 10))
        self.assertEqual(state["verified_prefix_sha256"], hashlib.sha256(prefix).hexdigest())
        self.assertEqual(state["unfinished_tail_bytes"], len(tail))
        self.assertEqual(state["unfinished_tail_sha256"], hashlib.sha256(tail).hexdigest())
        self.assertEqual(self.journal.read_bytes(), prefix + tail)

    def test_complete_records_out_of_order_deliberately_fail(self):
        lines = list(fixture_lines(fake_trace()))
        self.journal.write_bytes(lines[0] + lines[2])
        with self.assertRaisesRegex(ValueError, "capture line 2.*reordered"):
            a.audit(self.run)
        self.journal.write_bytes(lines[0] + b'{"kind":"arm","row":{},"kind":"arm"}\n')
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            a.audit(self.run)

    def test_completed_group_replays_joint_control_even_with_no_outcome_summary(self):
        trace = fake_trace()
        trace["arms"][7]["native_events"] = [
            dict(tick=4, event="migration_no_application", reason="no_comparable_origin_observations",
                 household=[0], origin=0)]
        self.journal.write_bytes(b"".join(list(fixture_lines(trace))[:9]))
        with self.assertRaisesRegex(ValueError, "capture line 9.*joint standing-channel control"):
            a.audit(self.run)

    def test_archive_offline_replay_and_hashes_not_just_self_report(self):
        trace = fake_trace()
        self.journal.write_bytes(b"".join(fixture_lines(trace)))
        raw = a._line(trace)
        (self.run / "trace.json").write_bytes(raw)
        score = a.pretty(a.score_trace(trace)).encode()
        (self.run / "score.json").write_bytes(score)
        self.assertEqual(a.audit(self.run)["state"], "incomplete")
        completion = self.run / "COMPLETE.json"
        receipt = dict(activation_commit=ACTIVATION, trace_file_sha256=hashlib.sha256(raw).hexdigest(),
                       score_file_sha256=hashlib.sha256(score).hexdigest())
        completion.write_bytes(a._line(receipt))
        state = a.audit(self.run, expected_activation=ACTIVATION)
        self.assertEqual((state["state"], state["verified_openings"], state["verified_arms"]),
                         ("complete", 24, 576))
        # Rehashing a changed score still cannot pass exact report replay.
        fake = score + b" "
        (self.run / "score.json").write_bytes(fake)
        completion.write_bytes(a._line(dict(receipt, score_file_sha256=hashlib.sha256(fake).hexdigest())))
        with self.assertRaisesRegex(ValueError, "score differs"):
            a.audit(self.run)
        (self.run / "score.json").write_bytes(score)
        with self.assertRaisesRegex(ValueError, "completion receipt mismatch"):
            a.audit(self.run)
        completion.write_bytes(a._line(receipt))
        (self.run / "trace.json").write_bytes(raw + b" ")
        with self.assertRaisesRegex(ValueError, "final trace does not match"):
            a.audit(self.run)

    def test_cli_completion_required_and_symlink_refused(self):
        check = subprocess.run([sys.executable, "-m", a.__name__, str(self.run), "--require-complete"],
                               capture_output=True, text=True)
        self.assertEqual(check.returncode, 2, check.stderr)
        other = self.root / "elsewhere"
        other.write_bytes(b"outside archive")
        self.journal.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "symlink refused"):
            a.audit(self.run)

    def test_completion_record_cannot_relabel_incomplete_capture(self):
        (self.run / "COMPLETE.json").write_bytes(a._line(dict(activation_commit=ACTIVATION)))
        with self.assertRaisesRegex(ValueError, "completion without verified"):
            a.audit(self.run)


if __name__ == "__main__":
    unittest.main()
