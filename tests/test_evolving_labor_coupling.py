from fractions import Fraction as F
from collections import defaultdict
from itertools import product
from pathlib import Path
from unittest.mock import patch
import csv,json,subprocess,sys,tempfile,unittest
from institutional_lab.labor_coupling import transport,COUPLINGS
from institutional_lab.evolving_labor_coupling import coupled_labor_distribution
from institutional_lab.evolving_labor_exit import evolving_distribution
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.evolving_labor_coupling import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,3),F(1,3),F(1,3)),(0,F(1,4),F(3,4)))
V=(5,3,2)
def people():return [dict(id='a',owner=0,owner_pv=3,priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=5,priority=1,affordable=True,demand_H=False,demand_D=True)]
def args():return dict(initial_labor_states={'a':'U','b':'E'},labor_matrix=P,state_owner_values=V,destination_capacity=2,gains_per_resident=(4,4),ticks=2)

def quantile_reference(p,q,kind):
    cp=[F(0),p[0],p[0]+p[1],F(1)];cq=[F(0),q[0],q[0]+q[1],F(1)]
    cuts=sorted(set(cp+([1-x for x in cq] if kind=='antithetic_uniform' else cq)))
    result=[[F(0)]*3 for _ in range(3)]
    for a,b in zip(cuts,cuts[1:]):
        u=(a+b)/2;v=1-u if kind=='antithetic_uniform' else u
        i=next(i for i in range(3) if cp[i]<=u<cp[i+1]);j=next(j for j in range(3) if cq[j]<=v<cq[j+1])
        result[i][j]+=b-a
    return tuple(map(tuple,result))

class CouplingTests(unittest.TestCase):
    def test_exact_margins_reference_and_guards(self):
        rows=((1,0,0),(F(1,2),F(1,2),0),(F(1,3),F(1,6),F(1,2)))
        for p,q,kind in product(rows,rows,COUPLINGS):
            joint=transport(p,q,coupling=kind)
            self.assertEqual(tuple(map(sum,joint)),p);self.assertEqual(tuple(sum(joint[i][j] for i in range(3)) for j in range(3)),q)
            expected=tuple(tuple(a*b for b in q) for a in p) if kind=='independent' else quantile_reference(p,q,kind)
            self.assertEqual(joint,expected)
        self.assertEqual(transport(rows[1],rows[1],coupling='antithetic_uniform'),((0,F(1,2),0),(F(1,2),0,0),(0,0,0)))
        for p in ((True,0,0),(.5,.5,0),(1,1,0),(F(1,2**33),1-F(1,2**33),0)):
            with self.assertRaises(ValueError):transport(p,rows[0],coupling='common_uniform')
        with self.assertRaises(ValueError):transport(rows[0],rows[0],coupling='unknown')
        with patch('institutional_lab.labor_coupling.RESULT_BITS',1):
            with self.assertRaisesRegex(ValueError,'bit budget'):transport(rows[1],rows[1],coupling='independent')

    def test_old_parity_single_survivor_and_timing(self):
        old=evolving_distribution(people(),**args());new=coupled_labor_distribution(people(),**args())
        for key in ('states','per_resident_moved_probability','destination_occupancy_distribution','expected_current_remaining_owner_pv'):self.assertEqual(old[key],new[key])
        for h in (1,2):
            reports=[coupled_labor_distribution(people(),**dict(args(),ticks=h),coupling=c) for c in COUPLINGS]
            self.assertTrue(all(r['destination_occupancy_distribution']==reports[0]['destination_occupancy_distribution'] for r in reports))
        single=[coupled_labor_distribution(people()[:1],**dict(args(),initial_labor_states={'a':'U'}),coupling=c) for c in COUPLINGS]
        self.assertTrue(all(r['states']==single[0]['states'] for r in single))
        reversed_result=coupled_labor_distribution(list(reversed(people())),**args(),coupling='common_uniform')
        self.assertEqual(reversed_result,coupled_labor_distribution(people(),**args(),coupling='common_uniform'))

    def test_independent_unmerged_quantile_paths(self):
        for kind in ('common_uniform','antithetic_uniform'):
            paths=[((1,0),'HH',F(1))]
            for _ in range(2):
                following=[]
                for codes,profile,weight in paths:
                    remaining=[dict(r,owner_pv=V[codes[i]]) for i,r in enumerate(people()) if codes[i]!=3];free=2-codes.count(3)
                    for owner in (0,1):
                        choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[]
                        for p in choices:
                            step=simulate_stock(remaining,destination_capacity=free,policies=[p])
                            utilities.append(F(step['final_remaining_owner_pv'][owner])+(4*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                        ties=utilities.count(max(utilities))
                        for p,u in zip(choices,utilities):
                            chance=(F(1,20)+(F(9,10)/ties if u==max(utilities) else 0))/2
                            moved=simulate_stock(remaining,destination_capacity=free,policies=[p])['final_destination_ids'];after=tuple(3 if r['id'] in moved else codes[i] for i,r in enumerate(people()))
                            joint=quantile_reference(P[after[0]],P[after[1]],kind) if 3 not in after else None
                            for target in product(range(4),repeat=2):
                                if joint is not None:probability=joint[target[0]][target[1]] if max(target)<3 else 0
                                else:
                                    probability=F(1)
                                    for a,b in zip(after,target):probability*=F(b==3) if a==3 else (P[a][b] if b<3 else 0)
                                if probability:following.append((target,p,weight*chance*probability))
                paths=following
            expected=defaultdict(F)
            for codes,p,w in paths:expected[(tuple(('E','U','N','outside')[c] for c in codes),p)]+=w
            result=coupled_labor_distribution(people(),**args(),coupling=kind)
            self.assertEqual(dict(expected),{(tuple(s['labor_states']),s['profile']):F(s['probability']) for s in result['states']})

    def test_report_cli_prior_bytes_and_future(self):
        prior=Path('validation/evolving_labor_exit/stress_assessment.json');before=prior.read_bytes();path=ROOT/'sources/monthly.csv'
        result=assessment(path);retained=json.loads(Path('validation/evolving_labor_coupling/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        with tempfile.TemporaryDirectory() as directory:
            with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
            for row in rows:
                if row['month'].startswith('2024'):row['EE']=str(F(row['EE'])+1000)
            changed=Path(directory)/'changed.csv'
            with changed.open('w') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            self.assertEqual(result,assessment(changed))
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.evolving_labor_coupling','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-coupling.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,prior.read_bytes())

if __name__=='__main__':unittest.main()
