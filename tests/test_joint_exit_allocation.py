from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import random
import unittest
from institutional_lab.joint_exit_allocation import analyze,verify
from institutional_lab.joint_exit_examples import evaluate


def enumerate_losses(rows,caps):
    outcomes={}
    for choices in product(*[[None]+r['destinations'] for r in rows]):
        if any(choices.count(d)>c for d,c in caps.items()):continue
        count=sum(d is not None for d in choices)
        loss=sum(r['loss'] for r,d in zip(rows,choices) if d is not None)
        outcomes.setdefault(count,[]).append(loss)
    return {k:(min(v),max(v)) for k,v in outcomes.items()}


class JointAllocationTests(unittest.TestCase):
    def test_exhaustive_small_graphs_and_signed_losses(self):
        for masks in product(range(4),repeat=3):
            for losses in ((-3,0,5),(5,-10,2),(1,1,1)):
                rows=[dict(id=str(i),loss=losses[i],destinations=[d for j,d in enumerate(('A','B')) if masks[i] & (1<<j)]) for i in range(3)]
                for capacities in ((0,0),(1,0),(1,1),(2,1)):
                    caps=dict(zip(('A','B'),capacities));result=analyze(rows,caps)
                    self.assertTrue(verify(rows,caps,result))
                    exact=enumerate_losses(rows,caps)
                    self.assertEqual(result['maximum_exit_count'],max(exact))
                    self.assertEqual({r['count']:(r['minimum']['loss'],r['maximum']['loss']) for r in result['frontier']},exact)

    def test_random_larger_and_order_invariance(self):
        rng=random.Random(718)
        for _ in range(40):
            caps={d:rng.randrange(3) for d in ('A','B','C')}
            rows=[dict(id=str(i),loss=rng.randrange(-20,21),destinations=[d for d in caps if rng.randrange(2)]) for i in range(6)]
            saved=deepcopy(rows);result=analyze(rows,caps)
            self.assertEqual({r['count']:(r['minimum']['loss'],r['maximum']['loss']) for r in result['frontier']},enumerate_losses(rows,caps))
            self.assertEqual(rows,saved)
            self.assertEqual(result,analyze(list(reversed(rows)),dict(reversed(list(caps.items())))))
            self.assertTrue(verify(rows,caps,result))

    def test_certificate_tampering(self):
        rows=[dict(id='x',loss=5,destinations=['A']),dict(id='y',loss=-10,destinations=['A'])]
        caps={'A':1};result=analyze(rows,caps)
        bad=deepcopy(result);bad['frontier'][1]['minimum']['loss']=5
        self.assertFalse(verify(rows,caps,bad))
        bad=deepcopy(result);bad['maximum_count_cut']['capacity']=2
        self.assertFalse(verify(rows,caps,bad))
        bad=deepcopy(result);bad['frontier'][1]['minimum']['assignment'][0]['destination']='B'
        self.assertFalse(verify(rows,caps,bad))
        bad=deepcopy(result);bad['frontier'][0]['minimum']['potentials']=[0]*len(result['nodes'])
        self.assertFalse(verify(rows,caps,bad))
        for malformed in (None,{},dict(result,frontier=[None]),dict(result,maximum_count_cut={})):
            self.assertFalse(verify(rows,caps,malformed))

    def test_maximum_supported_size(self):
        caps={str(i):8 for i in range(8)}
        rows=[dict(id=str(i),loss=(i-32)*1000000,destinations=list(caps)) for i in range(64)]
        result=analyze(rows,caps);self.assertTrue(verify(rows,caps,result))
        losses=sorted(r['loss'] for r in rows)
        self.assertEqual(result['maximum_exit_count'],64)
        for entry in result['frontier']:
            k=entry['count']
            self.assertEqual(entry['minimum']['loss'],sum(losses[:k]))
            self.assertEqual(entry['maximum']['loss'],sum(losses[len(losses)-k:]))

    def test_empty_and_invalid(self):
        result=analyze([],{'A':2});self.assertEqual(result['maximum_exit_count'],0);self.assertTrue(verify([],{'A':2},result))
        valid=dict(id='x',loss=1,destinations=['A'])
        for rows,caps in (([valid,valid],{'A':1}),([dict(valid,loss=True)],{'A':1}),
                          ([dict(valid,destinations=['B'])],{'A':1}),([valid],{'A':True}),
                          ([dict(valid,destinations=['A','A'])],{'A':1}),([],{})):
            with self.assertRaises(ValueError):analyze(rows,caps)

    def test_retained_and_capacity_counterexamples(self):
        r=json.loads((Path(__file__).resolve().parents[1]/'validation/joint_exit_allocation/report.json').read_text())
        self.assertEqual(evaluate(),r)
        cases={c['name']:c for c in r['cases']}
        self.assertEqual(cases['one_shared_slot']['maximum_count_conclusion'],'allocation_dependent_or_tied')
        self.assertEqual(cases['two_shared_slots']['maximum_count_conclusion'],'extraction_for_every_allocation')
        self.assertEqual(cases['bottleneck_not_total_capacity']['certificate']['maximum_exit_count'],1)
        self.assertEqual(cases['rerouting_needed']['certificate']['maximum_exit_count'],2)
        self.assertEqual(cases['guaranteed_at_max_count']['maximum_count_conclusion'],'restraint_for_every_allocation')
