"""DC PUMS age ratios and joint SDR covariance, not B07001 uncertainty."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import zipfile
from . import pilot
from ..residential_mobility.ingest import AGES

UPPER = (4,17,19,24,29,34,39,44,49,54,59,64,69,74,99)

def age_bin(age):
    if type(age) is not int or not 1 <= age <= 99:
        raise ValueError('Require integer age 1..99')
    return next(label for label, upper in zip(AGES,UPPER) if age <= upper)

def extract_archive(raw):
    pooled = pilot.extract_archive(raw)  # Validate the exact same archive bytes.
    groups = {a:{'sample_records':0, 'changed_sample_records':0,
                 'denominator':[0]*81, 'numerator':[0]*81} for a in AGES}
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        data = archive.read('psam_p11.csv')
    for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig'),newline='')):
        age = int(row['AGEP'])
        if age == 0: continue
        g = groups[age_bin(age)]
        weights = [int(row[k]) for k in pilot.WEIGHTS]
        g['sample_records'] += 1
        g['denominator'] = [a+b for a,b in zip(g['denominator'],weights)]
        if row['MIG'] in ('2','3'):
            g['changed_sample_records'] += 1
            g['numerator'] = [a+b for a,b in zip(g['numerator'],weights)]
    result = {'schema':'institutional-lab/pums-dc-age-aggregates/v1', 'year':2024,
              'state':'11','weight_columns':list(pilot.WEIGHTS), 'groups':groups}
    validate_aggregates(result, pooled, require_nonempty=False)
    return result

def validate_aggregates(data, pooled, *, require_nonempty=True):
    pg = pilot.validate_aggregates(pooled)
    if (data['schema'] != 'institutional-lab/pums-dc-age-aggregates/v1'
            or type(data['year']) is not int or data['year'] != 2024 or data['state'] != '11'
            or data['weight_columns'] != list(pilot.WEIGHTS) or set(data['groups']) != set(AGES)):
        raise ValueError('Age aggregate identity mismatch')
    groups = data['groups']
    for g in groups.values():
        if (any(type(g[k]) is not int for k in ('sample_records','changed_sample_records'))
                or not 0 <= g['changed_sample_records'] <= g['sample_records']
                or any(len(g[k])!=81 or any(type(x) is not int for x in g[k])
                       for k in ('denominator','numerator'))
                or not 0 <= g['numerator'][0] <= g['denominator'][0]):
            raise ValueError('Invalid age aggregate shape or values')
        if require_nonempty and (g['sample_records']==0 or any(x<=0 for x in g['denominator'])):
            raise ValueError('Require all age bins and positive replicate denominators')
    for name,field,count in (('age_1plus','denominator','sample_records'),
                              ('changed_residence','numerator','changed_sample_records')):
        if (sum(g[count] for g in groups.values()) != pg[name]['sample_records']
                or [sum(g[field][i] for g in groups.values()) for i in range(81)]
                    != pg[name]['weighted_sums']):
            raise ValueError('Age-to-pooled partition mismatch')
    return groups

def covariance(vectors):
    """Exact joint SDR covariance, centered at full estimates (not replicate means)."""
    if (not vectors or any(len(v)!=81 or any(type(x) not in (int,F) for x in v)
                           for v in vectors)):
        raise ValueError('Require full plus 80 exact estimates for every series')
    deviations = [[F(x)-v[0] for x in v[1:]] for v in vectors]
    return [[F(4,80)*sum(x*y for x,y in zip(a,b)) for b in deviations] for a in deviations]

def load_inputs(root=pilot.ROOT, source_zip=None):
    """Reuse one validated pooled snapshot; read each age input once."""
    root=Path(root)
    pooled_inputs = pilot.load_inputs(root)  # Includes official verification checks.
    pooled, source_manifest, _ = pooled_inputs
    pooled_report = pilot.report_from_inputs(pooled_inputs)
    manifest=json.loads((root/'age_manifest.json').read_text())
    if (manifest['schema']!='institutional-lab/pums-dc-age-source/v1'
            or manifest['source_archive'] != source_manifest['sources']['csv_pdc.zip']):
        raise ValueError('Age source identity mismatch')
    raw=pilot.verified((root/'age_aggregates.json').read_bytes(),manifest['normalized']['age_aggregates.json'])
    data=json.loads(raw)
    groups=validate_aggregates(data,pooled)
    if source_zip is not None:
        source=pilot.verified(Path(source_zip).read_bytes(),manifest['source_archive'])
        if extract_archive(source)!=data:
            raise ValueError('Age source aggregation mismatch')
    return groups, manifest, pooled_report

def report_from_inputs(inputs):
    groups, manifest, pooled_report = inputs
    vectors=[[F(n,d) for n,d in zip(groups[a]['numerator'],groups[a]['denominator'])] for a in AGES]
    cov=covariance(vectors)
    by_age={}
    for i,a in enumerate(AGES):
        stats=pilot.sdr(vectors[i])
        if F(stats['variance_exact'])!=cov[i][i]:
            raise ArithmeticError('SDR diagonal mismatch')
        by_age[a]={'sample_records':groups[a]['sample_records'],
                   'changed_sample_records':groups[a]['changed_sample_records'],
                   'weighted_population':groups[a]['denominator'][0],
                   'changed_weighted_population':groups[a]['numerator'][0],
                   'statistics':stats,'full_and_replicate_ratios':[str(x) for x in vectors[i]]}
    return {'schema':'institutional-lab/pums-dc-age-pilot/v1','year':2024,'state':'11',
            'age_order':list(AGES),'by_age':by_age,'covariance':[[float(x) for x in row] for row in cov],
            'pooled_reconstruction':pooled_report['changed_residence_share'],
            'source_archive_sha256':manifest['source_archive']['sha256'],
            'age_aggregate_sha256':manifest['normalized']['age_aggregates.json']['sha256'],
            'scope':'DC 2024 PUMS current residents age 1+, MIG 2 or 3. Joint SDR covariance of '
                    '15 age-specific ratios with denominators recomputed per replicate. Same source '
                    'replicate index across bins; bins are not assumed independent. Exact ratios retained, '
                    'displayed covariance rounded. Pooled ratio reconstructed from totals, not fixed '
                    'full-sample weights on age ratios. Sampling error only, not all nonsampling error. '
                    'MOEs are marginal normal approximations, not simultaneous intervals, B07001 '
                    'covariance, causal effects, forecast validation or a new Lean result.'}

def evaluate(root=pilot.ROOT, source_zip=None):
    return report_from_inputs(load_inputs(root, source_zip))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-zip',type=Path)
    args=parser.parse_args()
    print(json.dumps(evaluate(source_zip=args.source_zip),indent=2))
