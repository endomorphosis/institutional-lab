import itertools
import json
from pathlib import Path
import unittest
from empirical.residential_mobility.event_history_identification import history_bounds,compatibility,TARGET_CONTRACT,INTEGRATED_EVENT_CONTRACT,evaluate
ROOT=Path(__file__).resolve().parents[2]

class EventIdentificationTests(unittest.TestCase):
    def test_exhaustive_three_dwelling_histories(self):
        for cap in range(5):
            choices={False:set(),True:set()}
            for length in range(cap+1):
                for suffix in itertools.product(range(3),repeat=length):
                    path=(0,)+suffix
                    if any(a==b for a,b in zip(path,path[1:])):continue
                    choices[path[-1]!=0].add((int(length>0),length))
            for n in range(5):
                for d in range(n+1):
                    if cap==0 and d:
                        with self.assertRaises(ValueError):history_bounds(n,d,cap)
                        continue
                    pairs=[(sum(v[0] for v in case),sum(v[1] for v in case)) for case in itertools.product(*([choices[True]]*d+[choices[False]]*(n-d)))]
                    b=history_bounds(n,d,cap)
                    self.assertEqual(b['ever_moved_persons'],dict(lower=min(x[0] for x in pairs),upper=max(x[0] for x in pairs)))
                    self.assertEqual(b['move_events'],dict(lower=min(x[1] for x in pairs),upper=max(x[1] for x in pairs)))

    def test_guards_and_refusal(self):
        for args in ((2,3,None),(-1,0,None),(2,1,True),(2,1,-1),(True,0,None)):
            with self.assertRaises(ValueError):history_bounds(*args)
        self.assertIsNone(history_bounds(2,1)['move_events']['upper'])
        self.assertEqual(history_bounds(0,0)['move_events']['upper'],0)
        self.assertIsNone(history_bounds(0,0)['ever_moved_share']['lower'])
        self.assertFalse(compatibility(INTEGRATED_EVENT_CONTRACT)['compatible_declared_contract'])
        self.assertEqual(len(compatibility(INTEGRATED_EVENT_CONTRACT)['mismatches']),6)
        self.assertTrue(compatibility(TARGET_CONTRACT)['compatible_declared_contract'])
        for field in TARGET_CONTRACT:
            candidate=dict(TARGET_CONTRACT);del candidate[field]
            self.assertFalse(compatibility(candidate)['compatible_declared_contract'])

    def test_report_and_partitions(self):
        r=json.loads((ROOT/'validation/endpoint_event_identification/report.json').read_text())
        self.assertEqual(evaluate(),r)
        all_age=r['age_panels'][0];ages=r['age_panels'][1:]
        for field in ('total','same_house','different_house'):self.assertEqual(all_age[field],sum(a[field] for a in ages))
        for a in r['age_panels']:
            self.assertEqual(a['different_house'],a['total']-a['same_house'])
            for b in a['scenarios']:self.assertIsNone(b['institutional_feasible_exit_share'])

if __name__=='__main__':unittest.main()
