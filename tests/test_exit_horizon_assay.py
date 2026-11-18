import json
from pathlib import Path
import unittest
from institutional_lab.exit_horizon_assay import summarize_path, summarize_pair, evaluate
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.exit_placement_assay import SETTINGS


def path(alive,meals):
    return [dict(tick=i,surviving_initial_people=a,initial_cohort_meals=m)
            for i,(a,m) in enumerate(zip(alive,meals),1)]


class HorizonTests(unittest.TestCase):
    def test_death_tick_and_extinction(self):
        result=summarize_path(path([2,1,0,0],[5,8,9,9]),3,[1,2,4])
        self.assertEqual([r['opening_alive_person_ticks'] for r in result],[3,5,6])
        self.assertEqual([r['closing_alive_person_ticks'] for r in result],[2,3,3])
        self.assertEqual(result[-1]['meals_per_initial_person_tick_exact'],'3/4')
        self.assertEqual(result[-1]['meals_per_opening_alive_person_tick_exact'],'3/2')
        for r in result:
            self.assertEqual(r['opening_alive_person_ticks']-r['closing_alive_person_ticks'],3-r['surviving_initial_people'])

    def test_terminal_tie_does_not_erase_path(self):
        pair={'arms':[{'exit_enabled':False,'cohort':{'initial_people':2},'trajectory':path([1,0],[2,3])},
                      {'exit_enabled':True,'cohort':{'initial_people':2},'trajectory':path([2,0],[3,5])}]}
        result=summarize_pair(pair,[1,2])['horizons'][-1]['enabled_minus_disabled']
        self.assertEqual(result,dict(surviving_initial_people=0,initial_cohort_meals=2,opening_alive_person_ticks=1,closing_alive_person_ticks=1))

    def test_strict_reversal_ignores_ties(self):
        pair={'arms':[{'exit_enabled':False,'cohort':{'initial_people':3},'trajectory':path([2,2,0],[3,6,7])},
                      {'exit_enabled':True,'cohort':{'initial_people':3},'trajectory':path([3,1,0],[3,7,7])}]}
        result=summarize_pair(pair,[1,2,3])['strict_sign_reversal_across_declared_horizons']
        self.assertTrue(result['surviving_initial_people'])
        self.assertFalse(result['initial_cohort_meals'])

    def test_bad_input(self):
        for n,rows,h in [(0,path([0],[0]),[1]),(True,path([0],[0]),[1]),
                          (1,path([1],[1]),[]),(1,path([1],[1]),[1,1]),
                          (1,path([1],[1]),[True]),(1,path([1],[1]),[2]),
                          (1,path([0,1],[1,1]),[1]),(1,path([1],[3]),[1]),
                          (1,path([1,0],[2,1]),[2])]:
            with self.subTest(n=n,rows=rows,h=h):
                with self.assertRaises(ValueError):summarize_path(rows,n,h)

    def test_independent_short_run_is_prefix(self):
        for protocol in ('continuous','tick_stream_keyed'):
            short=run_pair(seed=0,ticks=3,config_overrides=SETTINGS,randomization=protocol)
            long=run_pair(seed=0,ticks=5,config_overrides=SETTINGS,randomization=protocol)
            for a,b in zip(short['arms'],long['arms']):
                self.assertEqual(a['trajectory'],b['trajectory'][:3])
            self.assertEqual(summarize_pair(short,[1,3]),summarize_pair(long,[1,3]))

    def test_snapshot(self):
        retained=json.loads((Path(__file__).resolve().parents[1]/'validation/exit_horizon/report.json').read_text())
        self.assertEqual(evaluate(),retained)
        self.assertEqual(len(retained['cases']),16)
        for case in retained['cases']:
            for row in case['horizons']:
                for arm in row['arms']:
                    self.assertEqual(arm['opening_alive_person_ticks']-arm['closing_alive_person_ticks'],case['initial_people']-arm['surviving_initial_people'])
