import unittest

from validation.regime_migration_endpoints import assay as a


def cell():
    def move(start,end,p):
        return dict(origin=start,destination=end,people=[p])
    return dict(placement=list(a.placement.REGIMES),founders=[[1,0],[2,1],[3,0],[4,2]],
                movement=dict(households=6,crossings=6),
                trace=[
                    dict(tick=1,moves=[move(0,1,1),move(1,2,2),move(0,2,3)],
                         living=[[1,1],[2,2],[4,2],[5,1]]),
                    dict(tick=2,moves=[move(1,2,1),move(2,1,2),move(1,0,5)],
                         living=[[1,2],[2,1],[4,2],[5,0],[6,2]])])


class RegimeMigrationEndpoints(unittest.TestCase):
    def test_synthetic_endpoints_and_all_crossing_categories(self):
        got=a.cell_counts(cell())
        self.assertEqual(got['endpoint_matrix'],[[0,0,1],[0,1,0],[0,0,1]])
        self.assertEqual(got['crossings'],dict(away_founder=2,returned_founder=2,
                                              nonclosing_founder=1,nonfounder=1))
        self.assertEqual(got['people'],dict(founders=4,changed_site=1,same_site_returned=1,
                                           same_site_no_crossing=1,founder_not_at_close=1,
                                           closing_nonfounder=2))
        self.assertEqual([(x['inbound'],x['outbound'],x['gross'],x['net']) for x in got['sites']],
                         [(0,1,1,-1),(0,0,0,0),(1,0,1,1)])
        self.assertEqual(a.segment([got])['crossing_minus_endpoint_people'],5)

    def test_prohibit_discontinuous_hidden_and_duplicate_moves(self):
        for case in ('origin','hidden','duplicate','return_dead','self','totals'):
            x=cell()
            if case=='origin': x['trace'][1]['moves'][0]['origin']=0
            if case=='hidden': x['trace'][1]['living'][0][1]=0
            if case=='duplicate': x['trace'][1]['moves'][0]['people'].append(1)
            if case=='return_dead': x['trace'][1]['living'].append([3,2])
            if case=='self': x['trace'][1]['moves'][0]['destination']=1
            if case=='totals': x['movement']['crossings']=1
            with self.subTest(case=case), self.assertRaises(ValueError):
                a.cell_counts(x)

    def test_native_snapshot_replay_and_cohort_denominator(self):
        obj=a.report()
        self.assertEqual(a.encode(obj),(a.HERE/'report.json').read_bytes())
        self.assertEqual(len(obj['cells']),96)
        for x in obj['cells']:
            p=x['people']
            self.assertEqual(p['founders'],sum(p[k] for k in ('changed_site','same_site_returned',
                                          'same_site_no_crossing','founder_not_at_close')))
            self.assertEqual(sum(s['gross'] for s in x['sites']),2*p['changed_site'])
            self.assertEqual(sum(s['net'] for s in x['sites']),0)
            self.assertEqual(sum(x['crossings'].values()),x['all_person_crossings'])
            if not x['exit_enabled']:
                self.assertEqual(x['all_person_crossings'],0)
                self.assertEqual(p['changed_site'],0)
