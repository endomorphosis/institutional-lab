from itertools import product
from fractions import Fraction
import unittest

from institutional_lab.open_endpoint_observer import observe
from empirical.irs_county_mobility.simulation_bridge import score_shadow


class OpenEndpointObserverTests(unittest.TestCase):
    def test_returns_and_coverage_are_not_crossings(self):
        # "return" could travel A→outside→A; only its endpoints are observed.
        start=[('return','A'),('exit','A'),('enter','outside'),('ext','outside'),
               ('internal','B'),('lost','A')]
        end=[('return','A'),('exit','outside'),('enter','B'),('ext','outside'),
             ('internal','A'),('new','B')]
        result=observe(['A','B','C'],start,end,unit_kind='simulated_filing_unit')
        self.assertEqual(result['matched_endpoint_units'],5)
        self.assertEqual(result['excluded_outside_to_outside'],1)
        self.assertEqual(result['counties']['A']['stay'],1)
        self.assertEqual(result['counties']['A']['outgoing']['outside'],1)
        self.assertEqual(result['counties']['B']['incoming']['outside'],1)
        self.assertEqual(result['start_only']['A'],1)
        self.assertEqual(result['finish_only']['B'],1)
        self.assertEqual(sum(r['domestic_net'] for r in result['counties'].values()),0)

    def test_independent_exhaustion_of_single_unit_endpoints(self):
        regions=('A','B','C','outside')
        for a,b in product((*regions,None),repeat=2):
            begin=[('x',a)] if a is not None else []
            end=[('x',b)] if b is not None else []
            seen=observe(regions[:3],begin,end,unit_kind='simulated_person')
            for k,c in seen['counties'].items():
                self.assertEqual(c['stay'],int(a==b==k))
                self.assertEqual(c['domestic_out'],int(a==k and b not in (k,None)))
                self.assertEqual(c['domestic_in'],int(b==k and a not in (k,None)))
                self.assertEqual(seen['start_only'][k],int(a==k and b is None))
                self.assertEqual(seen['finish_only'][k],int(b==k and a is None))

    def test_unrecognized_location_duplicate_and_incommensurate_units(self):
        for rows in ([('x',None)],[('x','Z')],[('x','A'),('x','A')]):
            with self.subTest(rows=rows),self.assertRaises(ValueError):
                observe(('A',),rows,[],unit_kind='simulated_person')
        payload=dict(start=[('a','A'),('b','B'),('c','C')],finish=[('a','A'),('b','B'),('c','C')],
                     unit_kind='simulated_filing_unit',window='one_year')
        ref=observe(('A','B','C'),payload['start'],payload['finish'],
                    unit_kind='simulated_filing_unit')['counties']
        self.assertEqual(score_shadow(payload,ref)['comparison']['macro_mean_absolute_percentage_point_error'],'0')
        altered=dict(payload,start=payload['start']+[('p','outside')],finish=payload['finish']+[('p','A')])
        self.assertEqual(Fraction(score_shadow(altered,ref)['comparison']['macro_mean_absolute_percentage_point_error']),
                         Fraction(100,24))
        for broken in (dict(payload,unit_kind='simulated_person'),dict(payload,window='ten_sim_ticks'),
                       dict(payload,finish=[])):
            with self.assertRaises(ValueError):
                score_shadow(broken,ref)

    def test_native_endpoint_replay_is_not_event_counting(self):
        import json
        from pathlib import Path
        from validation.open_endpoint_observer import assay

        artifact=Path(assay.__file__).with_name('report.json')
        rows=assay.evaluate()
        self.assertEqual(rows,json.loads(artifact.read_text()))
        for row in rows:
            changes=row['matched_location_changes']
            self.assertEqual(row['distinct_movers'],
                             changes+row['completed_returners']+row['unmatched_people_moved'])
            self.assertLessEqual(row['distinct_movers'],row['person_move_events'])
        self.assertEqual(sum(r['person_move_events'] for r in rows),248)
        self.assertEqual(sum(r['matched_location_changes'] for r in rows),161)
