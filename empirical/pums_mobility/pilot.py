"""Separate DC PUMS replicate-weight pilot, not uncertainty for published B07001."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
import json
import math
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parent
GROUPS = ('all_persons', 'age_0_4', 'age_20_24', 'age_1plus', 'same_house', 'changed_residence')
WEIGHTS = ('PWGTP', *(f'PWGTP{i}' for i in range(1, 81)))
ZIP_URL = 'https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pdc.zip'
VERIFICATION_URL = 'https://www2.census.gov/programs-surveys/acs/tech_docs/pums/estimates/pums_estimates_24.csv'
VERIFY = {'all_persons':'Total population', 'age_0_4':'Age 0-4', 'age_20_24':'Age 20-24'}

def encode(value):
    return (json.dumps(value, indent=2) + '\n').encode()

def integer(value):
    if not isinstance(value, str) or not re.fullmatch(r'-?[0-9]+', value):
        raise ValueError('Require integer source value')
    return int(value)

def extract_archive(raw):
    """Consume exact archive bytes; retain aggregate sums, never person identifiers."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist().count('psam_p11.csv') != 1:
            raise ValueError('Require exactly one DC person member')
        data = archive.read('psam_p11.csv')
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline=''))
    required = {'RT', 'SERIALNO', 'SPORDER', 'STATE', 'AGEP', 'MIG', *WEIGHTS}
    if (not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames))
            or not required <= set(reader.fieldnames)):
        raise ValueError('Missing or duplicate source columns')
    groups = {g:{'sample_records':0, 'weighted_sums':[0]*81} for g in GROUPS}
    seen = set()
    for row in reader:
        if None in row or any(value is None for value in row.values()):
            raise ValueError('Malformed CSV row')
        if row['RT'] != 'P' or row['STATE'] != '11':
            raise ValueError('Require DC person records')
        key = (row['SERIALNO'], integer(row['SPORDER']))
        if not key[0] or key[1] <= 0 or key in seen:
            raise ValueError('Invalid or duplicate person identity')
        seen.add(key)
        age = integer(row['AGEP'])
        if not 0 <= age <= 99:
            raise ValueError('Invalid age')
        if ((age == 0 and row['MIG'] != '')
                or (age >= 1 and row['MIG'] not in ('1', '2', '3'))):
            raise ValueError('Invalid age/mobility universe')
        weights = [integer(row[k]) for k in WEIGHTS]
        if weights[0] <= 0:
            raise ValueError('Full person weight must be positive')
        membership = ['all_persons']
        if age <= 4: membership.append('age_0_4')
        if 20 <= age <= 24: membership.append('age_20_24')
        if age >= 1:
            membership += ['age_1plus', 'same_house' if row['MIG']=='1' else 'changed_residence']
        for group in membership:
            groups[group]['sample_records'] += 1
            groups[group]['weighted_sums'] = [x+y for x,y in zip(groups[group]['weighted_sums'],weights)]
    if not seen:
        raise ValueError('Empty person source')
    return {'schema':'institutional-lab/pums-dc-aggregates/v1', 'year':2024, 'state':'11',
            'weight_columns':list(WEIGHTS), 'groups':groups}

def validate_aggregates(data):
    if (data['schema'] != 'institutional-lab/pums-dc-aggregates/v1' or data['year'] != 2024
            or data['state'] != '11' or data['weight_columns'] != list(WEIGHTS)
            or set(data['groups']) != set(GROUPS)):
        raise ValueError('Aggregate identity mismatch')
    groups=data['groups']
    for row in groups.values():
        if (type(row['sample_records']) is not int or row['sample_records'] < 0
                or len(row['weighted_sums']) != 81
                or any(type(v) is not int for v in row['weighted_sums'])
                or row['weighted_sums'][0] < 0):
            raise ValueError('Invalid aggregate types or shape')
    for k in range(81):
        if groups['age_1plus']['weighted_sums'][k] != (groups['same_house']['weighted_sums'][k]
                                                       + groups['changed_residence']['weighted_sums'][k]):
            raise ValueError('Mobility partition mismatch')
    if groups['age_1plus']['sample_records'] != (groups['same_house']['sample_records']
                                               +groups['changed_residence']['sample_records']):
        raise ValueError('Sample partition mismatch')
    return groups

def sdr(values, *, allow_zero=False):
    if len(values) != 81 or any(type(v) not in (int,F) for v in values):
        raise ValueError('Require one full estimate and 80 exact replicate estimates')
    variance = F(4,80)*sum((F(v)-values[0])**2 for v in values[1:])
    if variance == 0 and not allow_zero:
        raise ValueError('Degenerate variance requires separate methodological handling')
    se = math.sqrt(float(variance))
    return {'estimate':float(values[0]), 'variance_exact':str(variance), 'standard_error':se,
            'moe_90':1.645*se}

def ratio_sdr(numerators, denominators):
    if (len(numerators)!=81 or len(denominators)!=81
            or any(type(v) is not int for v in (*numerators,*denominators))
            or any(v <= 0 for v in denominators)):
        raise ValueError('Require 81 integer sums and positive replicate denominators')
    return sdr([F(n,d) for n,d in zip(numerators,denominators)])

def verified(raw, anchor):
    if len(raw)!=anchor['bytes'] or hashlib.sha256(raw).hexdigest()!=anchor['sha256']:
        raise ValueError('Source integrity mismatch')
    return raw

def load_inputs(root=ROOT, source_zip=None):
    """Read each file once; validate the objects later used for the report."""
    root=Path(root)
    manifest=json.loads((root/'manifest.json').read_text())
    if (manifest['schema']!='institutional-lab/pums-dc-source/v1' or manifest['year']!=2024
            or manifest['state']!='11' or manifest['sources']['csv_pdc.zip']['url']!=ZIP_URL
            or manifest['sources']['verification_dc.csv']['url']!=VERIFICATION_URL):
        raise ValueError('Source manifest identity mismatch')
    raw=verified((root/'aggregates.json').read_bytes(),manifest['normalized']['aggregates.json'])
    data=json.loads(raw)
    groups=validate_aggregates(data)
    if source_zip is not None:
        source=verified(Path(source_zip).read_bytes(),manifest['sources']['csv_pdc.zip'])
        if extract_archive(source)!=data:
            raise ValueError('Source aggregation mismatch')
    verification=verified((root/'verification_dc.csv').read_bytes(),manifest['sources']['verification_dc.csv'])
    rows=list(csv.DictReader(io.StringIO(verification.decode('utf-8-sig'))))
    checks={}
    for group,label in VERIFY.items():
        matches=[r for r in rows if r['STATE']=='11' and r['CHARACTERISTIC']==label]
        if len(matches)!=1: raise ValueError('Require unique official verification row')
        published=matches[0]
        stats=sdr(groups[group]['weighted_sums'],allow_zero=(group=='all_persons'))
        if (stats['estimate']!=int(published['PUMS_EST_24'])
                or abs(stats['standard_error']-int(published['PUMS_SE_24']))>.5
                or abs(stats['moe_90']-int(published['PUMS_MOE_24']))>.5):
            raise ValueError('Official PUMS verification mismatch')
        checks[group]={'characteristic':label,'computed':stats,
                       'published_estimate':int(published['PUMS_EST_24']),
                       'published_se':int(published['PUMS_SE_24']),
                       'published_moe_90':int(published['PUMS_MOE_24'])}
    return data, manifest, checks

def report_from_inputs(inputs):
    data, manifest, checks = inputs
    groups = data['groups']
    rate=ratio_sdr(groups['changed_residence']['weighted_sums'],groups['age_1plus']['weighted_sums'])
    return {'schema':'institutional-lab/pums-dc-mobility-pilot/v1','year':2024,'state':'11',
            'sample_records':groups['all_persons']['sample_records'],
            'age_1plus_sample_records':groups['age_1plus']['sample_records'],
            'age_1plus_weighted_population':groups['age_1plus']['weighted_sums'][0],
            'changed_residence_weighted_population':groups['changed_residence']['weighted_sums'][0],
            'verification':checks,'changed_residence_share':rate,
            'source_sha256':{k:v['sha256'] for k,v in manifest['sources'].items()},
            'aggregate_sha256':manifest['normalized']['aggregates.json']['sha256'],
            'scope':'DC 2024 PUMS persons age 1+. MIG 2 or 3 means changed residence, not departure hazard. '
                    'Ratio recomputed with each of 80 replicate weights; SDR sampling variance only. '
                    'No B07001 covariance, fitted forecast, temporal validation, policy effect or institutional '
                    'ranking. PUMS additional sampling/disclosure processing and nonsampling error remain. '
                    'MOE uses the conventional 90% normal approximation; no confidence claim for all error.'}

def evaluate(root=ROOT, source_zip=None):
    return report_from_inputs(load_inputs(root, source_zip))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-zip',type=Path)
    args=parser.parse_args()
    print(json.dumps(evaluate(source_zip=args.source_zip),indent=2))
