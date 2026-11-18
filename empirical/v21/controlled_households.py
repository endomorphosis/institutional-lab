"""Joint household/slot-control diagnostics using one verified PUMS snapshot."""
from fractions import Fraction as F
import hashlib
import json
from .integer_households import ROOT,NAME
from .pums.verify import verify_source_artifacts
from institutional_lab.controlled_households import allocate
from institutional_lab.integer_households import allocate as unconstrained


def evaluate():
    verify_source_artifacts(ROOT)
    manifest=json.loads((ROOT/'pums_manifest.json').read_text())
    blob=(ROOT/NAME).read_bytes();digest=hashlib.sha256(blob).hexdigest()
    entry=manifest['retained_artifacts'][NAME]
    if digest!=entry['sha256'] or len(blob)!=entry['bytes']:raise ValueError('Source hash/size mismatch')
    source=json.loads(blob)
    cases={};template=None
    for n in (30,100,1000,10000):
        baseline=unconstrained(source,n)
        expected=F(baseline['diagnostics']['expected_resident_slots_exact'])
        target=(expected+F(1,2))//1  # Predeclared nearest integer, half upward.
        result=allocate(source,n,target)
        cases[str(n)]={'target_resident_slots':target,'source_implied_slots_exact':str(expected),
                       'household_only_diagnostics':baseline['diagnostics'],
                       'controlled_size_plan':result['size_plan'],'controlled_diagnostics':result['diagnostics']}
        if n==1000:template=result
    return {'schema':'institutional-lab/controlled-household-diagnostic/v1',
            'source_sha256':digest,'source_bytes':len(blob),'cases':cases,
            'thousand_household_template':template,
            'scope':'Resident targets are nearest-integer slots implied by the SAME PUMS housing joint, '
                    'not independent ACS person controls. All four declared sizes retained, including '
                    'any infeasible quota-box result. Exact finite allocation sensitivity, not sampling '
                    'uncertainty, a new empirical finding about behavior, or integrated person initialization.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
