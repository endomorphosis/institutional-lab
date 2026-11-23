from pathlib import Path
import unittest

from validation.native_service_frontier.assay import CAPS, collect, frontier, render


class NativeServiceFrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = collect()
        cls.curves = [frontier(cls.events, n) for n in CAPS]

    def test_replay_bytes_and_selected_results(self):
        report = dict(schema='institutional-lab/native-service-frontier/v1',
                      native_replay_limit=5, focal_only=True, event_count=len(self.events),
                      native_observed_away_units=sum(e['paid_away'] for e in self.events),
                      caps=self.curves)
        p = Path(__file__).parents[2]/'validation/native_service_frontier/report.json'
        self.assertEqual(p.read_text(), render(report)+'\n')
        self.assertEqual(len(self.events), 112)
        self.assertEqual(self.curves[1]['all_claims'], dict(services=30,away_paid=90,blocks=50))
        self.assertEqual(self.curves[1]['max_away_by_services'][10]['away_paid'], 34)
        self.assertEqual(self.curves[2]['all_service'], dict(services=80,away_paid=90,blocks=50))

    def test_independent_two_choice_dp_agrees_on_every_reported_frontier_point(self):
        for cap, curve in zip(CAPS,self.curves,strict=True):
            # Independent 0/1 dynamic program: consider all four combinations
            # of buying service and funding a complete block in every window.
            states = {0:0}
            for e in self.events:
                cash = (0 if not e['funded'] else
                        min(cap,max(0,e['before_bank']-e['reserve']))-e['stipend'])
                nxt = {}
                for old_served, old_paid in states.items():
                    for service, block in ((0,0),(1,0),(0,1),(1,1)):
                        if service + block*4 <= cash:
                            served = old_served + service
                            best = old_paid + block*e['award_away']
                            nxt[served] = max(nxt.get(served,-1), best)
                states = nxt
            for p in curve['max_away_by_services']:
                self.assertEqual(p['away_paid'], states[p['services']])
            all_service = max(states)
            self.assertEqual(curve['all_service']['services'], all_service)
            frontier_points = [k for k,v in states.items()
                               if all(v>states[m] for m in states if m>k)]
            self.assertEqual([p['services'] for p in curve['efficient']], sorted(frontier_points,reverse=True))
