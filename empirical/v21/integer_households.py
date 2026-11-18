"""Retained-source finite-size household template diagnostics, no new raw data."""
import hashlib
import json
from pathlib import Path
from institutional_lab.integer_households import allocate
from .pums.verify import verify_source_artifacts

ROOT=Path(__file__).resolve().parent/'pums'
NAME='acs2024_pums_household_size.json'


def evaluate():
    verify_source_artifacts(ROOT)
    manifest=json.loads((ROOT/'pums_manifest.json').read_text())
    blob=(ROOT/NAME).read_bytes()  # The same verified bytes supply values and hash.
    entry=manifest['retained_artifacts'][NAME]
    digest=hashlib.sha256(blob).hexdigest()
    if digest!=entry['sha256'] or len(blob)!=entry['bytes']:raise ValueError('Source snapshot changed or hash mismatch')
    source=json.loads(blob)
    templates={n:allocate(source,n) for n in (30,100,1000,10000)}
    return {'schema':'institutional-lab/integer-household-size-diagnostic/v1',
            'source_sha256':digest,'source_bytes':len(blob),
            'source_geography':source['geography'],
            'finite_size_diagnostics':{str(n):r['diagnostics'] for n,r in templates.items()},
            'thousand_household_template':templates[1000],
            'scope':'Retained 2024 ACS PUMS occupied-housing aggregate translated into integer joint cells. '
                    'Finite-size approximation diagnostics, not empirical forecast validation or a survey '
                    'uncertainty interval. Local manifest integrity is not Census authentication; national '
                    'ZIP re-extraction was not performed. No individual linkage or integrated-engine initialization.'}


if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
