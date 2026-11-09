from fractions import Fraction as F
from itertools import product,permutations
from collections import defaultdict
from unittest.mock import patch
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.coupled_exit_distribution import exact_distribution
from institutional_lab.coupled_exit_revision import simulate_coupled
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.coupled_exit_distribution import assessment
from empirical.v22.evaluate import ROOT


def people():
    return [dict(id='a',owner=0,owner_pv=3,priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=5,priority=1,affordable=True,demand_H=False,demand_D=True)]

class DistributionTests(unittest.TestCase):
    def test_exhaustive_unmerged_tiny_paths(self):
        for capacity in (0,1,2):
            for horizon in range(4):
                reference=defaultdict(F)
                for path in product(product((0,1),'HD'),repeat=horizon):
                    remaining=people();profile='HH';occupied=0;weight=F(1)
                    for owner,action in path:
                        choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[]
                        for p in choices:
                            counter=simulate_stock(remaining,destination_capacity=capacity-occupied,policies=[p])
                            utilities.append(F(counter['final_remaining_owner_pv'][owner])+(4*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                        ties=sum(v==max(utilities) for v in utilities);v=utilities['HD'.index(action)]
                        weight*=F(1,2)*(F(1,20)+(F(9,10)/ties if v==max(utilities) else 0))
                        profile=action+profile[1] if owner==0 else profile[0]+action
                        moved=simulate_stock(remaining,destination_capacity=capacity-occupied,policies=[profile])['final_destination_ids']
                        occupied+=len(moved);remaining=[r for r in remaining if r['id'] not in moved]
                    reference[(tuple(r['id'] for r in remaining),profile)]+=weight
                report=exact_distribution(people(),destination_capacity=capacity,gains_per_resident=(4,4),ticks=horizon)
                actual={(tuple(r['remaining_ids']),r['profile']):F(r['probability']) for r in report['states']}
                self.assertEqual(dict(reference),actual);self.assertEqual(sum(actual.values()),1)

    def test_analytic_hazards_conservation_monotonicity_and_simulator(self):
        previous={1:[F(0),F(0)],2:[F(0),F(0)]}
        for h in (0,1,10,20):
            for capacity in (1,2):
                report=exact_distribution(people(),destination_capacity=capacity,gains_per_resident=(4,4),ticks=h)
                moved=list(map(F,report['per_resident_moved_probability'].values()))
                expected=[F(19,20)*(1-F(1,2)**h),F(1,20)*(1-F(1,2)**h)] if capacity==1 else [1-F(21,40)**h,1-F(39,40)**h]
                self.assertEqual(moved,expected)
                self.assertTrue(all(a>=b for a,b in zip(moved,previous[capacity])));previous[capacity]=moved
                if capacity==2:self.assertEqual(F(report['destination_occupancy_distribution']['2']),1-F(21,40)**h-F(39,40)**h+F(1,2)**h)
                self.assertEqual(sum(map(F,report['expected_origin_counts']))+F(report['expected_destination_occupancy']),2)
                self.assertEqual(list(map(F,report['expected_cumulative_removed_owner_pv'])),[3*moved[0],5*moved[1]])
                feasible={(tuple(r['remaining_ids']),r['profile']) for r in report['states']}
                for seed in (0,17,29):
                    simulated=simulate_coupled(people(),destination_capacity=capacity,gains_per_resident=(4,4),ticks=h,seed=seed)
                    remaining=tuple(p['id'] for p in people() if p['id'] not in simulated['final_destination_ids'])
                    self.assertIn((remaining,simulated['final_profile']),feasible)

    def test_canonical_empty_guards_and_result_budget(self):
        base=exact_distribution(people(),destination_capacity=1,gains_per_resident=(4,4))
        self.assertEqual(base,exact_distribution(list(reversed(people())),destination_capacity=1,gains_per_resident=(4,4)))
        empty=exact_distribution([],destination_capacity=0,gains_per_resident=(4,4),ticks=2)
        self.assertEqual(empty['expected_origin_counts'],['0','0'])
        for args in (dict(ticks=True),dict(ticks=21),dict(epsilon=.1),dict(epsilon=0),dict(epsilon=F(1,2**33)),dict(initial_profile='X'),dict(destination_capacity=-1),dict(gains_per_resident=(True,4))):
            options=dict(destination_capacity=1,gains_per_resident=(4,4));options.update(args)
            with self.assertRaises(ValueError):exact_distribution(people(),**options)
        with self.assertRaises(ValueError):exact_distribution(people()*3,destination_capacity=1,gains_per_resident=(4,4))
        with patch('institutional_lab.coupled_exit_distribution.RESULT_BITS',3):
            with self.assertRaisesRegex(ValueError,'bit budget'):exact_distribution(people(),destination_capacity=1,gains_per_resident=(4,4),ticks=2)

    def test_report_cli_and_prior_preservation(self):
        old=Path('validation/coupled_exit_revision/stress_assessment.json');before=old.read_bytes()
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/coupled_exit_distribution/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.coupled_exit_distribution','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-distribution.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,old.read_bytes())

if __name__=='__main__':unittest.main()
