import json
from pathlib import Path
import unittest

from validation.regime_queue_gate_audit import assay
from validation.regime_queue_gate_audit.assay import compare_request, reconcile


def event(h, origin, dest, rejected=False):
    return dict(event="migration_rejected" if rejected else "migration_committed",
                tick=3, household=h, origin=origin, destination=dest,
                reason="admission:capacity" if rejected else "accepted",
                admission=(dict(reason="capacity", accepted=False)
                           if rejected else dict(reason="accepted", accepted=True)))


class QueueGateAuditTests(unittest.TestCase):
    def test_departure_opens_slot_and_ledger_counts_people(self):
        start = {1: 0, 2: 1}
        journal = [event([2], 1, 2), event([1], 0, 1)]
        paths = reconcile(start, {1: 1, 2: 2}, [(2,), (1,)], journal, 1,
                          {((2,), 2): (0, [[False, False]]), ((1,), 1): (0, [[False, False]])})
        r = paths[(1,)]["requests"][0]
        self.assertEqual((r["occupied_before"], r["prior_arrivals"], r["prior_departures"]), (0, 0, 1))
        losing = reconcile(start, {1: 0, 2: 2}, [(1,), (2,)],
                           [event([1], 0, 1, True), journal[0]], 1, {((1,), 1): (1, [[False, False]]), ((2,), 2): (0, [[False, False]])})
        self.assertEqual(compare_request(paths[(1,)], losing[(1,)], "baseline", 1),
                         "admission:capacity")

    def test_incorrect_capacity_receipt_fails_closed(self):
        e = event([1], 0, 1, True)
        with self.assertRaisesRegex(ArithmeticError, "prefix ledger"):
            reconcile({1: 0, 2: 1}, {1: 0, 2: 1}, [(1,)], [e], 1, {((1,), 1): (0, [[False, False]])})

    def test_not_requested_does_not_impute_gate(self):
        winning = {"requests": [{"destination": 1, "result": "accepted"}]}
        losing = {"requests": [{"destination": 2, "result": "accepted"}]}
        self.assertEqual(compare_request(winning, losing, "baseline", 1), "not_requested")

    def test_checked_report_reconciles_changed_identity_count_and_capacity(self):
        archived = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        reversal = json.loads((assay.reversal.HERE / "report.json").read_text())
        self.assertEqual(archived["changed_founders"], reversal["total"]["identity_changed"])
        self.assertEqual(archived["changed_households"], len(archived["changed"]))
        for row in archived["changed"]:
            for comp in row["comparisons"]:
                if comp["other_result"] != "admission:capacity":
                    continue
                clear = comp["accepted_in"]
                blocked = "baseline" if clear == "reverse" else "reverse"
                dst = comp["destination"]
                a, b = [next(r for r in row[arm]["requests"] if r["destination"] == dst)
                        for arm in (clear, blocked)]
                incoming = len(row["household"])
                self.assertEqual(a["opening_occupied"], b["opening_occupied"])
                self.assertEqual(a["capacity"], b["capacity"])
                self.assertLessEqual(a["occupied_before"] + incoming, a["capacity"])
                self.assertGreater(b["occupied_before"] + incoming, b["capacity"])
                self.assertLess(a["prior_arrivals"] - a["prior_departures"],
                                b["prior_arrivals"] - b["prior_departures"])
