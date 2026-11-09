import copy
from fractions import Fraction as F
import json
from pathlib import Path
import random
from random import Random
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.clustered_shock_cohort import simulate_clustered_shock_cohort,clustered_shock_ensemble
from institutional_lab.cohort_labor_exit import simulate_cohort
from institutional_lab.common_shock_cohort import simulate_common_shock_cohort
from institutional_lab.cohort_opportunity_audit import audit_opportunities
from empirical.v24.clustered_shock_cohort import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,3),F(1,6)),(F(1,3),F(1,6),F(1,2)),(F(1,6),F(1,2),F(1,3)))
R=[dict(id=f'r{i}',owner=i%2,labor_state='EUN'[i%3],priority=i,affordable=False,demand_H=False,demand_D=True) for i in range(12)]
C=dict(labor_matrix=P,net_rewards=(2,1,0),discount=F(1,2),initial_horizon=2,destination_capacity=3,gains_per_resident=(0,0),ticks=3,epsilon=1,initial_profile='HH')

class ClusteredShockTests(unittest.TestCase):
    def test_extreme_seedwise_parity_and_departures(self):
        for roster in ([],R,[dict(r,affordable=True) for r in R]):
            for seed in range(5):
                for size,runner in ((1,simulate_cohort),(100,simulate_common_shock_cohort)):
                    clusters={r['id']:f'c{i//size}' for i,r in enumerate(roster)}
                    actual=simulate_clustered_shock_cohort(roster,labor_clusters=clusters,seed=seed,**C)
                    expected=runner(roster,seed=seed,**C)
                    for key in ('history','discounted_total','remaining_residents','departed_residents'):
                        self.assertEqual(actual[key],expected[key])

    def test_independent_cluster_ticket_replay(self):
        clusters={r['id']:f'c{i//3}' for i,r in enumerate(R)}
        original=copy.deepcopy((R,C,clusters));global_rng=random.getstate()
        for seed in range(5):
            actual=simulate_clustered_shock_cohort(R,labor_clusters=clusters,seed=seed,**C)
            rng=random.Random(seed);current=copy.deepcopy(R);profile='HH'
            for row in actual['history']:
                probabilities={p:F(p==profile,2) for p in ('HH','HD','DH','DD')}
                probabilities[('D' if profile[0]=='H' else 'H')+profile[1]]+=F(1,4)
                probabilities[profile[0]+('D' if profile[1]=='H' else 'H')]+=F(1,4)
                ticket=rng.randrange(4)
                for p,q in probabilities.items():
                    ticket-=int(q*4)
                    if ticket<0:profile=p;break
                for start in range(0,12,3):
                    u=F(2*rng.randrange(6)+1,12)
                    for resident in current[start:start+3]:
                        cumulative=F(0)
                        for j,p in enumerate(P['EUN'.index(resident['labor_state'])]):
                            cumulative+=p
                            if u<cumulative:resident['labor_state']='EUN'[j];break
                self.assertEqual(row['post_residents'],current)
                self.assertEqual(row['profile'],profile)
        result=simulate_clustered_shock_cohort(R,labor_clusters=clusters,seed=7,**C)
        renamed={r:'renamed_'+v for r,v in clusters.items()}
        self.assertEqual(result['history'],simulate_clustered_shock_cohort(R[::-1],labor_clusters=renamed,seed=7,**C)['history'])
        self.assertEqual(result['history'][:2],simulate_clustered_shock_cohort(R,labor_clusters=clusters,seed=7,**dict(C,ticks=2))['history'])
        self.assertEqual((R,C,clusters),original);self.assertEqual(random.getstate(),global_rng)
        with self.assertRaises(ValueError):audit_opportunities(result)
        for bad in (None,{},dict(clusters,r0=True),dict(clusters,unknown='c'),dict(clusters,r0='bad label')):
            with self.assertRaises(ValueError):simulate_clustered_shock_cohort(R,labor_clusters=bad,seed=7,**C)
        with self.assertRaises(ValueError):simulate_clustered_shock_cohort(R,labor_clusters=clusters,seed=7,**dict(C,admission_rule='uniform_lottery'))
        with self.assertRaises(ValueError):clustered_shock_ensemble(R,labor_clusters=clusters,seeds=[1,1],configuration=C)

    def test_intermediate_clusters_with_departures_and_cash(self):
        R = [dict(id=f'r{i}', owner=i % 2, labor_state='EUN'[i % 3], priority=i, affordable=i % 4 != 3, demand_H=i % 5 == 0, demand_D=True) for i in range(12)]
        clusters = {f'r{i}': f'c{i % 4}' for i in range(12)}
        for seed in range(80):
            actual = simulate_clustered_shock_cohort(R, labor_clusters=clusters, labor_matrix=P, net_rewards=(2, 1, 0), discount=F(1, 2), initial_horizon=2, destination_capacity=7, gains_per_resident=(3, 4), ticks=6, epsilon=1, initial_profile='HH', seed=seed)
            rng = Random(seed)
            current = [dict(r) for r in R]
            departed = []
            profile = 'HH'
            cash = [F(0), F(0)]
            for t, row in enumerate(actual['history']):
                probabilities = {p: F(p == profile, 2) for p in ('HH', 'HD', 'DH', 'DD')}
                probabilities[('D' if profile[0] == 'H' else 'H') + profile[1]] += F(1, 4)
                probabilities[profile[0] + ('D' if profile[1] == 'H' else 'H')] += F(1, 4)
                ticket = rng.randrange(4)
                for p, q in probabilities.items():
                    ticket -= int(q * 4)
                    if ticket < 0:
                        profile = p
                        break
                before_counts = [sum((r['owner'] == i for r in current)) for i in range(2)]
                moving = [r for r in current if r['affordable'] and r['demand_' + profile[r['owner']]]][:7 - len(departed)]
                moving_ids = {r['id'] for r in moving}
                departed.extend(moving)
                current = [dict(r) for r in current if r['id'] not in moving_ids]
                ordered_clusters = []
                for r in current:
                    if clusters[r['id']] not in ordered_clusters:
                        ordered_clusters.append(clusters[r['id']])
                for cluster in ordered_clusters:
                    u = F(2 * rng.randrange(6) + 1, 12)
                    for r in current:
                        if clusters[r['id']] != cluster:
                            continue
                        cumulative = F(0)
                        for j, p in enumerate(P['EUN'.index(r['labor_state'])]):
                            cumulative += p
                            if u < cumulative:
                                r['labor_state'] = 'EUN'[j]
                                break
                self.assertTrue(row['profile'] == profile)
                self.assertTrue(row['new_departure_ids'] == [r['id'] for r in moving])
                self.assertTrue(row['post_residents'] == current)
                for owner in range(2):
                    extraction = F(1, 2) ** t * (3, 4)[owner] * before_counts[owner] if profile[owner] == 'D' else F(0)
                    receipts = F(1, 2) ** (t + 1) * sum(((2, 1, 0)['EUN'.index(r['labor_state'])] for r in current if r['owner'] == owner))
                    cash[owner] += extraction + receipts
                    self.assertTrue(F(row['discounted_extraction'][owner]) == extraction)
                    self.assertTrue(F(row['discounted_survivor_receipts'][owner]) == receipts)
            self.assertTrue(list(map(F, actual['discounted_total'])) == cash)

    def test_report_parity_and_cli(self):
        saved=json.loads(Path('validation/clustered_shock_cohort/assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        previous=json.loads(Path('validation/common_shock_cohort/stress_assessment.json').read_text())['cases']['balanced']
        for size,key in (('1','independent'),('100','common_uniform')):
            self.assertEqual(saved['cases'][size]['summary'],previous[key]['summary'])
            self.assertEqual([r['outcomes'] for r in saved['cases'][size]['runs']],[r['outcomes'] for r in previous[key]['runs']])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.clustered_shock_cohort','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
