from copy import deepcopy
import json
from pathlib import Path
import unittest
from institutional_lab.entry_cohorts import EntryCohortLedger
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.exit_population_assay import evaluate


def rows(tick,ids):return [dict(tick=tick,pid=p,consumption=2) for p in ids]


class EntryTests(unittest.TestCase):
    def test_entry_and_death_timing(self):
        l=EntryCohortLedger([0,1])
        l.advance(1,[0,1,2],[1,2],rows(1,[0,1]))
        l.advance(2,[0,1,2,3],[2,3],rows(2,[1,2]))
        s=l.summary();f,a,b=s['cohorts']
        self.assertEqual((f['registered_people'],f['living_people'],f['realized_meals'],f['opening_alive_person_ticks'],f['closing_alive_person_ticks']),(2,0,6,3,1))
        self.assertEqual((a['realized_meals'],a['opening_alive_person_ticks'],a['closing_alive_person_ticks'],a['potential_post_entry_person_ticks']),(2,1,2,1))
        self.assertEqual((b['realized_meals'],b['potential_post_entry_person_ticks']),(0,0))
        self.assertIsNone(b['meals_per_opening_alive_person_tick_exact'])
        self.assertIsNone(b['meals_per_potential_post_entry_person_tick_exact'])
        self.assertEqual(s['total']['registered_people'],s['total']['living_people']+s['total']['dead_people'])

    def test_invalid_atomic(self):
        l=EntryCohortLedger([0,1]);l.advance(1,[0,1],[1],rows(1,[0,1]))
        for args in [(3,[0,1],[1],rows(3,[1])),(2,[1],[1],rows(2,[1])),
                     (2,[0,1],[0,1],rows(2,[1])),(2,[0,1,2],[1],rows(2,[1])),
                     (2,[0,1],[1],rows(2,[1,1])),(2,[0,1],[1],[]),
                     (2,[0,1],[1],[dict(tick=2,pid=1,consumption=3)]),
                     (2,[0,1],[1],[dict(tick=True,pid=1,consumption=2)])]:
            before=deepcopy(vars(l))
            with self.assertRaises(ValueError):l.advance(*args)
            self.assertEqual(vars(l),before)

    def test_all_dead_empty_tick(self):
        l=EntryCohortLedger([0]);l.advance(1,[0],[],rows(1,[0]));l.advance(2,[0],[],[])
        self.assertEqual(l.summary()['total']['opening_alive_person_ticks'],1)
        self.assertEqual(l.summary()['total']['potential_post_entry_person_ticks'],2)
        with self.assertRaises(ValueError):EntryCohortLedger([])
        with self.assertRaises(ValueError):EntryCohortLedger([0,0])
        with self.assertRaises(ValueError):EntryCohortLedger([0]).summary()

    def test_opt_in_is_observational(self):
        for protocol in ('continuous','tick_stream_keyed'):
            old=run_pair(seed=0,ticks=4,randomization=protocol)
            new=run_pair(seed=0,ticks=4,randomization=protocol,track_entry_cohorts=True)
            for a in new['arms']:del a['entry_cohorts']
            self.assertEqual(old,new)
        with self.assertRaises(ValueError):run_pair(track_entry_cohorts=1)

    def test_snapshot(self):
        retained=json.loads((Path(__file__).resolve().parents[1]/'validation/exit_population/report.json').read_text())
        self.assertEqual(evaluate(),retained)
        self.assertEqual(len(retained['cases']),16)
        for case in retained['cases']:
            d=case['enabled_minus_disabled']
            for k in d['total']:self.assertEqual(d['total'][k],d['founders'][k]+d['entrants'][k])
            for arm in case['arms']:
                for c in arm['entry_cohorts']['cohorts']:
                    if c['entry_tick']==0:
                        self.assertEqual(c['opening_alive_person_ticks']-c['closing_alive_person_ticks'],c['dead_people'])
                    else:
                        self.assertEqual(c['closing_alive_person_ticks']-c['opening_alive_person_ticks'],c['living_people'])
