from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.shared_exit_stock import assessment
from empirical.v22.evaluate import ROOT


def residents():
    return [dict(id='a',owner=0,owner_pv=3,priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=5,priority=1,affordable=True,demand_H=False,demand_D=True),dict(id='c',owner=1,owner_pv=7,priority=2,affordable=False,demand_H=True,demand_D=True)]

class StockTests(unittest.TestCase):
    def test_independent_replay_conservation_prefix_and_order(self):
        people=residents();before=deepcopy(people);schedule=['HH','HD','DD','DD']
        for capacity in range(4):
            report=simulate_stock(people,destination_capacity=capacity,policies=schedule)
            moved=[];remaining={r['id']:r for r in people};loss=[0,0]
            for tick,row in enumerate(report['history']):
                policy=schedule[tick]
                applicants=sorted((r for r in remaining.values() if r['affordable'] and r['demand_'+policy[r['owner']]]),key=lambda r:r['priority'])
                selected=applicants[:capacity-len(moved)]
                for resident in selected:
                    moved.append(resident['id']);remaining.pop(resident['id']);loss[resident['owner']]+=resident['owner_pv']
                self.assertEqual(row['new_departure_ids'],[r['id'] for r in selected]);self.assertEqual(row['destination_ids'],moved)
                self.assertEqual(list(map(F,row['cumulative_lost_owner_pv'])),loss)
                self.assertEqual(len(remaining)+len(moved),len(people));self.assertLessEqual(len(moved),capacity)
                for owner in (0,1):self.assertEqual(F(row['remaining_owner_pv'][owner])+loss[owner],F(report['initial_owner_pv'][owner]))
                prefix=simulate_stock(people,destination_capacity=capacity,policies=schedule[:tick+1])
                self.assertEqual(prefix['history'],report['history'][:tick+1])
            self.assertEqual(len(moved),len(set(moved)))
            for order in permutations(people):self.assertEqual(report,simulate_stock(list(order),destination_capacity=capacity,policies=schedule))
        self.assertEqual(people,before)

    def test_empty_full_zero_and_path_dependence(self):
        people=residents()[:2]
        first=simulate_stock(people,destination_capacity=1,policies=['HH','DD','DD','DD'])
        second=simulate_stock(people,destination_capacity=1,policies=['HH','HD','DD','DD'])
        self.assertEqual(first['final_destination_ids'],['a']);self.assertEqual(second['final_destination_ids'],['b'])
        self.assertEqual(second['history'][-1]['new_lost_owner_pv'],['0','0'])
        ample=simulate_stock(people,destination_capacity=2,policies=['DD']*4)
        self.assertEqual(ample['final_origin_ids'],[[],[]]);self.assertEqual(ample['total_lost_owner_pv'],['3','5'])
        empty=simulate_stock([],destination_capacity=1,policies=['DD']);self.assertEqual(empty['final_destination_ids'],[])
        self.assertEqual(simulate_stock(people,destination_capacity=0,policies=[])['final_origin_ids'],[['a'],['b']])
        self.assertEqual(simulate_stock(people[:1],destination_capacity=1,policies=['DD'])['final_destination_ids'],['a'])
        ample['history'][0]['destination_ids'].append('tamper');self.assertNotIn('tamper',ample['history'][1]['destination_ids'])

    def test_guards(self):
        for capacity in (True,-1,13,1.0):
            with self.assertRaises(ValueError):simulate_stock(residents(),destination_capacity=capacity,policies=[])
        for schedule in ('DD',['XX'],[True],['DD']*101):
            with self.assertRaises(ValueError):simulate_stock(residents(),destination_capacity=1,policies=schedule)
        for key,value in (('id','a'),('owner',True),('priority',0),('owner_pv',True),('owner_pv',float('nan')),('owner_pv',F(1,2**2049)),('affordable',1),('demand_D',False)):
            people=residents();people[2][key]=value
            with self.assertRaises(ValueError):simulate_stock(people,destination_capacity=1,policies=['DD'])
        with self.assertRaises(ValueError):simulate_stock(residents()*5,destination_capacity=1,policies=[])

    def test_aggregate_budget(self):
        people=[]
        for i,exponent in enumerate((2011,1999,1997,1993,1987,1979,1973)):
            row=dict(residents()[0],id='r'+str(i),priority=i,owner_pv=F(1,2**exponent-1))
            people.append(row)
        with self.assertRaisesRegex(ValueError,'bit budget'):
            simulate_stock(people,destination_capacity=1,policies=[])

    def test_runner_cli_preservation(self):
        old=Path('validation/shared_exit_game/stress_assessment.json');before=old.read_bytes()
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/shared_exit_stock/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json';cmd=[sys.executable,'-m','empirical.v24.shared_exit_stock','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-stock.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(old.read_bytes(),before)

if __name__=='__main__':unittest.main()
