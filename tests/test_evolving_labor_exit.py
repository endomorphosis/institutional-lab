from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv,json,subprocess,sys,tempfile,unittest
from unittest.mock import patch
from institutional_lab.evolving_labor_exit import evolving_distribution,STATES
from institutional_lab.coupled_exit_distribution import exact_distribution
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.evolving_labor_exit import assessment
from empirical.v22.evaluate import ROOT


def fixture():
    return [dict(id='a',owner=0,owner_pv=3,priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=5,priority=1,affordable=True,demand_H=False,demand_D=True)]

VALUES=(5,3,2)
MATRIX=((F(1,2),F(1,2),0),(F(1,2),0,F(1,2)),(0,0,1))

def run(**changes):
    args=dict(initial_labor_states={'a':'U','b':'E'},labor_matrix=MATRIX,state_owner_values=VALUES,destination_capacity=2,gains_per_resident=(4,4),ticks=2)
    args.update(changes);return evolving_distribution(fixture(),**args)

class EvolvingTests(unittest.TestCase):
    def test_independent_unmerged_two_tick_paths(self):
        paths=[((1,0),'HH',F(1))]
        for _ in range(2):
            following=[]
            for codes,profile,weight in paths:
                remaining=[dict(r,owner_pv=VALUES[codes[i]]) for i,r in enumerate(fixture()) if codes[i]!=3];free=2-codes.count(3)
                for owner in (0,1):
                    choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];payoffs=[]
                    for p in choices:
                        step=simulate_stock(remaining,destination_capacity=free,policies=[p])
                        payoffs.append(F(step['final_remaining_owner_pv'][owner])+(4*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                    ties=payoffs.count(max(payoffs))
                    for p,u in zip(choices,payoffs):
                        chance=F(1,2)*(F(1,20)+(F(9,10)/ties if u==max(payoffs) else 0))
                        moved=simulate_stock(remaining,destination_capacity=free,policies=[p])['final_destination_ids']
                        after=tuple(3 if r['id'] in moved else codes[i] for i,r in enumerate(fixture()))
                        for target in product(range(4),repeat=2):
                            probability=weight*chance
                            for old,new in zip(after,target):probability*=F(new==3) if old==3 else (MATRIX[old][new] if new<3 else 0)
                            if probability:following.append((target,p,probability))
            paths=following
        expected=defaultdict(F)
        for codes,p,w in paths:expected[(tuple(STATES[c] for c in codes),p)]+=w
        actual={(tuple(s['labor_states']),s['profile']):F(s['probability']) for s in run()['states']}
        self.assertEqual(dict(expected),actual);self.assertEqual(sum(actual.values()),1)

    def test_identity_parity_alignment_counts_and_timing(self):
        identity=((1,0,0),(0,1,0),(0,0,1))
        for capacity in (0,1,2):
            for ticks in range(4):
                result=run(labor_matrix=identity,destination_capacity=capacity,ticks=ticks)
                old=exact_distribution(fixture(),destination_capacity=capacity,gains_per_resident=(4,4),ticks=ticks)
                self.assertEqual(result['per_resident_moved_probability'],old['per_resident_moved_probability'])
                converted={(tuple(r['id'] for r,state in zip(fixture(),s['labor_states']) if state!='outside'),s['profile']):s['probability'] for s in result['states']}
                self.assertEqual(converted,{(tuple(s['remaining_ids']),s['profile']):s['probability'] for s in old['states']})
                self.assertEqual(sum(map(F,result['expected_origin_counts']))+F(result['expected_destination_occupancy']),2)
        source=fixture();before=deepcopy(source)
        evolving_distribution(source,initial_labor_states={'a':'U','b':'E'},labor_matrix=MATRIX,state_owner_values=VALUES,destination_capacity=2,gains_per_resident=(4,4),ticks=3)
        self.assertEqual(source,before)
        one=run(ticks=1)
        self.assertEqual(list(map(F,one['expected_current_remaining_owner_pv'])),[F(21,40)*sum(MATRIX[1][j]*VALUES[j] for j in range(3)),F(39,40)*sum(MATRIX[0][j]*VALUES[j] for j in range(3))])
        self.assertEqual(run(ticks=0)['expected_current_remaining_owner_pv'],['3','5'])
        result=evolving_distribution(list(reversed(fixture())),initial_labor_states={'b':'E','a':'U'},labor_matrix=MATRIX,state_owner_values=VALUES,destination_capacity=2,gains_per_resident=(4,4),ticks=2)
        self.assertEqual(result,run())

    def test_guards_and_controlled_result_cap(self):
        for change in (dict(ticks=True),dict(ticks=4),dict(epsilon=.1),dict(epsilon=0),dict(initial_labor_states={'a':'outside','b':'E'}),dict(state_owner_values=(6,3,2)),dict(labor_matrix=((1,1,1),)*3),dict(labor_matrix=((True,0,0),(0,1,0),(0,0,1))),dict(labor_matrix=((F(1,2**33),1-F(1,2**33),0),(0,1,0),(0,0,1)))):
            with self.assertRaises(ValueError):run(**change)
        with self.assertRaises(ValueError):
            evolving_distribution(fixture()+[dict(fixture()[0],id='c',priority=2)],initial_labor_states={'a':'U','b':'E','c':'U'},labor_matrix=MATRIX,state_owner_values=VALUES,destination_capacity=2,gains_per_resident=(4,4))
        with patch('institutional_lab.evolving_labor_exit.RESULT_BITS',3):
            with self.assertRaisesRegex(ValueError,'bit budget'):run()
        empty=evolving_distribution([],initial_labor_states={},labor_matrix=MATRIX,state_owner_values=VALUES,destination_capacity=0,gains_per_resident=(4,4),ticks=3)
        self.assertEqual(empty['expected_origin_counts'],['0','0'])

    def test_report_cli_future_invariance(self):
        path=ROOT/'sources/monthly.csv';result=assessment(path);retained=json.loads(Path('validation/evolving_labor_exit/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        with tempfile.TemporaryDirectory() as directory:
            with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
            for row in rows:
                if row['month'].startswith('2024'):row['EE']=str(F(row['EE'])+1000)
            changed=Path(directory)/'changed.csv'
            with changed.open('w') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            self.assertEqual(assessment(changed),result)
            output=Path(directory)/'result.json';cmd=[sys.executable,'-m','empirical.v24.evolving_labor_exit','--output',str(output)]
            process=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(process.returncode,0,process.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-evolving.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())

if __name__=='__main__':unittest.main()
