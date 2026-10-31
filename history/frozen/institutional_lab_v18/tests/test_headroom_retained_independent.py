import copy, unittest
from validation.v16_headroom import runner as r
from validation.v16_independent_audit import audit_retained as a

class IndependentRetainedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples=[]
        for variant in r.VARIANTS:
            cell=dict(id='development_seed0',variant=variant,probability=1,seed=0,horizon=480)
            world,initial=r.make_world(cell);tracker=r.CohortTracker(world);rows=[]
            for _ in range(24):
                before=r.capture_before(world);tracker.step(world);rows.append(r.exact_json(r.row(world,before,tracker)))
            cls.samples.append((cell,initial,rows,r.exact_json(tracker.report())))
    def test_independent_all_variants(self):
        for args in self.samples:
            with self.subTest(variant=args[0]['variant']):self.assertEqual(a.audit_rows(*args)['ticks'],24)
    def test_balanced_compartment_corruption(self):
        cell,initial,rows,cohorts=copy.deepcopy(self.samples[0])
        stocks=rows[0]['resources'][0]['stocks'];stocks['refined']=str(a.F(stocks['refined'])-a.F(1,10));stocks['inaccessible']=str(a.F(stocks['inaccessible'])+a.F(1,10))
        with self.assertRaisesRegex(RuntimeError,'compartment transition'):a.audit_rows(cell,initial,rows,cohorts)
    def test_governance_source_corruption(self):
        cell,initial,rows,cohorts=copy.deepcopy(self.samples[0]);receipt=next(e for e in rows[0]['circular_events'] if e['event']=='governance_committed');receipt['food_sources']=[]
        with self.assertRaisesRegex(RuntimeError,'funding receipt'):a.audit_rows(cell,initial,rows,cohorts)
    def test_worker_eligibility_corruption(self):
        cell,initial,rows,cohorts=copy.deepcopy(self.samples[0]);m=rows[0]['headroom'][0];pid=m['governance_workers'][0];m['preharvest_person_state'][pid]['hunger']=2
        with self.assertRaisesRegex(RuntimeError,'eligible count|ineligible'):a.audit_rows(cell,initial,rows,cohorts)
    def test_service_slack_corruption(self):
        for field in ('service_used','liquid_funding_slack'):
            cell,initial,rows,cohorts=copy.deepcopy(self.samples[0]);rows[0]['headroom'][0][field]=str(a.F(rows[0]['headroom'][0][field])+1)
            with self.assertRaises(RuntimeError):a.audit_rows(cell,initial,rows,cohorts)

if __name__=='__main__':unittest.main()
