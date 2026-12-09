from datetime import date
import hashlib
from html import unescape
import json
import os
from pathlib import Path
import re
import tempfile
import unittest

from empirical.commons_oath_clock import replay
from institutional_lab.commons_oath_clock import Transition, interior_sittings


class OathClockTests(unittest.TestCase):
    def setUp(self):
        self.rows = replay.chronology(replay.HERE / "events.csv")
        self.sittings = replay.sitting_dates(replay.HERE / "sittings.csv")

    def test_exact_cohort_and_components(self):
        self.assertEqual(len(self.rows),3)
        self.assertEqual(tuple(self.rows), replay.COHORT)
        self.assertEqual(self.rows["Somerton and Frome"].calendar_day_parts, (0,31,46))
        for name in ("Selby and Ainsty","Uxbridge and South Ruislip"):
            self.assertEqual(self.rows[name].calendar_day_parts,(2,36,46))
        for row in self.rows.values():
            self.assertEqual(sum(row.calendar_day_parts),(row.oath-row.vacancy).days)
            self.assertTrue(row.poll_by(row.poll))
            self.assertFalse(row.oath_by(row.poll))
            self.assertTrue(row.oath_by(row.oath))

    def test_calendar_cutoff_compares_distinct_starts(self):
        offsets = {r["days"]:r for r in replay.report()["documentary_clock"]["calendar_cutoffs_inclusive"]}
        self.assertEqual(offsets[36]["poll_by_from_motion"],3)
        self.assertEqual(offsets[36]["poll_by_from_vacancy"],1)
        self.assertEqual(offsets[42]["poll_by_from_vacancy"],3)
        self.assertEqual(offsets[42]["oath_by_from_vacancy"],0)
        self.assertEqual(offsets[46]["oath_by_from_poll"],3)
        self.assertEqual(offsets[76]["oath_by_from_vacancy"],0)
        self.assertEqual(offsets[77]["oath_by_from_vacancy"],1)
        self.assertEqual(offsets[83]["oath_by_from_vacancy"],1)
        self.assertEqual(offsets[83]["oath_by_from_motion"],3)
        self.assertEqual(offsets[84]["oath_by_from_vacancy"],3)

    def test_actual_sittings_exclude_ambiguous_endpoint_days(self):
        self.assertEqual(len(self.sittings),25)
        self.assertIn(replay.POLL,self.sittings)
        self.assertIn(replay.FIRST_OATH,self.sittings)
        for name,row in self.rows.items():
            n=len(interior_sittings(self.sittings,row.vacancy,row.poll))
            self.assertEqual(n,18 if name == "Somerton and Frome" else 22)
            self.assertEqual(interior_sittings(self.sittings,row.poll,row.oath),())

    def test_same_elapsed_days_with_synthetic_intermediate_sitting(self):
        timing = replay.report()["synthetic_calendar_stress"]
        self.assertEqual([timing["unchanged_calendar_gap_days"],timing["observed_strict_interior_count"],
                          timing["hypothetical_strict_interior_count"]],[46,0,1])
        extra = date.fromisoformat(timing["hypothetical_added_sitting"])
        self.assertNotIn(extra,self.sittings)
        self.assertEqual(interior_sittings([replay.FIRST_OATH,extra,replay.POLL],
                                          replay.POLL,replay.FIRST_OATH),(extra,))

    def test_bad_chronology_and_duplicate_dates_rejected(self):
        a,b = date(2023,6,12),date(2023,6,13)
        with self.assertRaises(ValueError):
            Transition(b,a,b,b)
        with self.assertRaises(ValueError):
            interior_sittings([a,a],a,b)
        with self.assertRaises(ValueError):
            interior_sittings([a],b,a)
        raw = (replay.HERE/"events.csv").read_text()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"events.csv"
            for bad in ("",raw.replace("2023-06-14","2023-06-11",1),
                        raw+raw.splitlines()[1]+"\n",raw.replace("2023-07-20","2023-07-19",1)):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    replay.chronology(path)

    def test_report_exact_replay(self):
        value = json.dumps(replay.report(),indent=2,sort_keys=True)+"\n"
        self.assertEqual(value,(replay.HERE/"report.json").read_text())

    @unittest.skipUnless(os.environ.get("COMMONS_OATH_SOURCE_DIR"),"optional raw appointment notices")
    def test_appointment_originals_preserve_event_date_not_publish_date(self):
        root = Path(os.environ["COMMONS_OATH_SOURCE_DIR"])
        pins = json.loads((replay.HERE/"sources.json").read_text())["appointment_sources"]
        literal = {"Selby and Ainsty":("nigel adams","12 june 2023"),
                   "Somerton and Frome":("david john warburton","19 june 2023"),
                   "Uxbridge and South Ruislip":("alexander boris","12 june 2023")}
        for name,(person,day) in literal.items():
            ref = pins[name]
            b=(root/ref["local_name"]).read_bytes()
            self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(ref["bytes"],ref["sha256"]))
            txt=" ".join(unescape(re.sub(r"<[^>]*>"," ",b.decode())).lower().split())
            self.assertIn(person,txt)
            self.assertIn(day,txt)
            self.assertIn("appointed",txt)
            self.assertEqual(self.rows[name].vacancy,date(2023,6,int(day[:2])))
