"""Synthetic software receipts, never generated from a society world."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import unittest

from validation.enforcement_split_custody import observer as o


HERE = Path(o.__file__).parent
DRAFT = HERE / "synthetic_trace.json"


class SplitCustodyObserverTest(unittest.TestCase):
    def setUp(self):
        self.trace = json.loads(DRAFT.read_bytes())

    def test_table_and_frozen_vintage_receipts(self):
        expected = json.loads((HERE / "synthetic_report.json").read_bytes())
        for t in (4, 5):
            with self.subTest(as_of=t):
                report = o.assess(dict(self.trace, as_of=t))
                self.assertEqual(report, expected[str(t)])
                self.assertEqual(report["state_at_first_close"], o.CONFIRMED)
                self.assertEqual(report["state_at_last_close"], o.CONFIRMED)
                self.assertEqual(report["confirmed_prefix_closes"], 1)
        self.assertEqual(expected["4"]["continuity_over_requested_closes"], o.UNKNOWN)
        self.assertIsNone(expected["4"]["first_disconfirmed_tick"])
        self.assertEqual(expected["5"]["continuity_over_requested_closes"], o.DISCONFIRMED)
        self.assertEqual(expected["5"]["first_disconfirmed_tick"], 2)
        self.assertEqual(expected["5"]["first_unknown_tick"], 3)

    def test_no_backfill_and_no_future_metadata(self):
        before = o.assess(self.trace)
        changed = deepcopy(self.trace)
        future = changed["treasury"]["observations"][1]
        future.update(holder=204, available_tick=99)
        self.assertEqual(o.assess(changed), before)
        self.assertEqual(before["rows"][1]["treasury"], {"observed": False, "status": o.UNKNOWN})
        self.assertEqual(before["rows"][2]["joint"], o.UNKNOWN)

    def test_explicit_vacancy_disconfirms_even_if_office_unknown(self):
        value = dict(self.trace, first_tick=3, last_tick=3)
        value["office"] = {"source": "office", "observations": []}
        value["treasury"] = {"source": "treasury", "observations": [
            {"effective_tick": 3, "available_tick": 3, "holder": None},
        ]}
        row, = o.assess(value)["rows"]
        self.assertEqual(row["office"]["status"], o.UNKNOWN)
        self.assertEqual(row["treasury"]["holder"], None)
        self.assertTrue(row["treasury"]["observed"])
        self.assertEqual(row["joint"], o.DISCONFIRMED)

    def test_exhaustive_small_joint_histories(self):
        a, b, c = o.CONFIRMED, o.DISCONFIRMED, o.UNKNOWN
        states = (a, b, c)
        to_holder = {a: 2, b: 1}
        for keys in product(states, repeat=6):
            office, custody = keys[:3], keys[3:]
            want = [b if b in x else a if x == (a, a) else c for x in zip(office, custody)]
            value = dict(self.trace, first_tick=1, last_tick=3)
            for name, raw in (("office", office), ("treasury", custody)):
                value[name] = {"source": name, "observations": [
                    {"effective_tick": t, "available_tick": t, "holder": to_holder[s]}
                    for t, s in enumerate(raw, 1) if s in to_holder
                ]}
            r = o.assess(value)
            self.assertEqual([v["joint"] for v in r["rows"]], want)
            count = next((i for i, s in enumerate(want) if s != a), len(want))
            self.assertEqual(r["confirmed_prefix_closes"], count)
            self.assertEqual(r["continuity_over_requested_closes"], b if b in want else c if c in want else a)

    def test_reject_alias_invalid_vintage_and_ambiguity(self):
        for edit in (
            lambda x: x["treasury"].update(source=x["office"]["source"]),
            lambda x: x["treasury"]["observations"].append(x["treasury"]["observations"][0]),
            lambda x: x["treasury"]["observations"][1].update(available_tick=0),
            lambda x: x["office"]["observations"][0].update(holder=True),
            lambda x: x.update(first_tick=5),
            lambda x: x.update(last_tick=5),
        ):
            trace = deepcopy(self.trace)
            edit(trace)
            with self.assertRaises(ValueError):
                o.assess(trace)
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            json.loads('{"holder":2,"holder":null}', object_pairs_hook=o._unique)
