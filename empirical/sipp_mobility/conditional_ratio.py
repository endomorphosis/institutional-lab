"""Exact selected-domain ratio and conditional BRR arithmetic, not a population CI."""
from decimal import Decimal
from fractions import Fraction as F
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

from .ingest import read_records
from .replicate_join import collapse

ROOT = Path(__file__).resolve().parents[2]
QA_PATH = ROOT / 'validation/sipp_replicate_join/report.json'
QA_HASH = '0d0006747be3a7a4a117b98888bc63323d000cb26bab196e726ffe54802406e2'


def encoded(x):
    x = F(x)
    # Decimal's integer conversion preserves arbitrarily large rational sums,
    # without changing Python's process-wide integer-string safety limit.
    return dict(numerator=str(Decimal(x.numerator)), denominator=str(Decimal(x.denominator)), value=float(x))


def calculate(numerators, denominators, primary_num, primary_den, people, repeat_people, epsilon):
    """Inputs are exact aggregate masses, not person-month sample sizes."""
    if len(numerators) != 241 or len(denominators) != 241:
        raise ValueError('exactly base plus 240 replicates required')
    if any(type(x) not in (int, F) for x in [*numerators, *denominators, primary_num, primary_den, epsilon]):
        raise ValueError('exact rational inputs required')
    if type(people) is not int or type(repeat_people) is not int or not 0 <= repeat_people <= people:
        raise ValueError('invalid domain counts')
    if epsilon < 0 or primary_den <= 0 or not 0 <= primary_num <= primary_den:
        raise ValueError('invalid primary mass or perturbation')
    if any(d <= 0 or not 0 <= n <= d for n, d in zip(numerators, denominators)):
        raise ValueError('invalid replicate mass or empty denominator')
    ratios = [F(n, d) for n, d in zip(numerators, denominators)]
    p, r = F(primary_num, primary_den), ratios[0]
    vp = sum(((x-p)**2 for x in ratios[1:]), F()) / 60
    vr = sum(((x-r)**2 for x in ratios[1:]), F()) / 60
    mean = sum(ratios[1:], F()) / 240
    identity = 4 * ((p-r)**2 - 2*(p-r)*(mean-r))
    assert vp-vr == identity
    # Independent success/failure mass perturbations give a conservative envelope.
    success, failure = F(numerators[0]), F(denominators[0]-numerators[0])
    a, b = repeat_people*epsilon, (people-repeat_people)*epsilon
    sl, sh, fl, fh = max(F(),success-a), success+a, max(F(),failure-b), failure+b
    if sl+fl <= 0:
        raise ValueError('perturbation envelope permits zero total mass')
    lo, hi = sl/(sl+fh), sh/(sh+fl)
    if not lo <= p <= hi:
        raise ValueError('primary ratio outside declared perturbation envelope')
    return dict(primary_ratio=encoded(p), replicate_base_ratio=encoded(r),
                primary_minus_replicate_base=encoded(p-r),
                primary_centered_fay_quadratic=encoded(vp),
                replicate_base_centered_fay_quadratic=encoded(vr),
                centering_difference=encoded(identity), replicate_ratio_mean=encoded(mean),
                primary_weight_perturbation_envelope=[encoded(lo), encoded(hi)],
                replicate_ratios=[encoded(x) for x in ratios[1:]],
                population_standard_error=None, population_confidence_interval=None,
                scope='conditional selected-domain arithmetic; no validated population uncertainty')


def evaluate(primary_dir, replicate_dir):
    raw = QA_PATH.read_bytes()
    if hashlib.sha256(raw).hexdigest() != QA_HASH:
        raise ValueError('frozen aggregate QA receipt changed')
    qa = json.loads(raw); q = qa['result']
    primary, exclusions = collapse(read_records(primary_dir, extra_fields=('WPFINWGT',)))
    # Read only joining fields, still verify the entire pinned archive and schema.
    manifest = qa['replicate_source']['files']
    replicate_dir = Path(replicate_dir)
    for name, info in manifest.items():
        h = hashlib.sha256()
        with (replicate_dir/name).open('rb') as f:
            for block in iter(lambda:f.read(1048576), b''): h.update(block)
        if h.hexdigest() != info['sha256']: raise ValueError('replicate source hash mismatch')
    fields = [x['name'] for x in json.loads((replicate_dir/'rw2023_schema.json').read_text())]
    ix = {x:fields.index(x) for x in ('SSUID','PNUM','MONTHCODE','SPANEL','SWAVE')}
    matched = set()
    with zipfile.ZipFile(replicate_dir/'rw2023_csv.zip') as z:
        if z.namelist() != ['rw2023.csv']: raise ValueError('unexpected archive member')
        with z.open('rw2023.csv') as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as f:
            rows = csv.reader(f, delimiter='|')
            if next(rows) != [x.lower() for x in fields]: raise ValueError('replicate header mismatch')
            for row in rows:
                if len(row) != len(fields): raise ValueError('replicate row width mismatch')
                if row[ix['MONTHCODE']].strip() != '12': continue
                key = tuple(row[ix[x]].strip() for x in ('SSUID','PNUM'))
                if key in matched or key not in primary: raise ValueError('replicate key mismatch')
                p = primary[key]
                if tuple(int(row[ix[x]]) for x in ('SPANEL','SWAVE')) != (p['panel'],p['wave']):
                    raise ValueError('replicate panel mismatch')
                matched.add(key)
    missing = set(primary)-matched
    complete = [p for k,p in primary.items() if k in matched and p['complete']]
    pn = sum((p['weight'] for p in complete if p['repeat']), F())
    pd = sum((p['weight'] for p in complete), F())
    alln = sum((p['weight'] for p in primary.values() if p['complete'] and p['repeat']), F())
    alld = sum((p['weight'] for p in primary.values() if p['complete']), F())
    if (len(matched) != q['joined_december_people'] or len(primary) != q['primary_december_people']
        or len(complete) != q['matched_stage_people']['complete_history']
        or sum(p['repeat'] for p in complete) != q['matched_stage_people']['repeat_people']
        or len(missing) != q['unmatched_primary']['people']
        or any(primary[k]['weight'] for k in missing)):
        raise ValueError('frozen join audit mismatch or nonzero missing primary weights')
    scale = q['weight_scale']
    result = calculate([F(n,scale) for n in q['matched_complete_numerator_units']],
                       [F(d,scale) for d in q['matched_complete_denominator_units']],
                       pn,pd,len(complete),sum(p['repeat'] for p in complete),
                       F(q['maximum_absolute_weight_difference_units'],scale))
    return dict(aggregate_source_sha256=QA_HASH, primary_source=qa['primary_source'],
                replicate_source=qa['replicate_source'], primary_no_december=exclusions,
                domain_people=len(complete), repeat_people=sum(p['repeat'] for p in complete),
                matched_december_people=len(matched), excluded_unmatched_people=len(missing),
                primary_matched_numerator=encoded(pn), primary_matched_denominator=encoded(pd),
                primary_all_complete_numerator=encoded(alln), primary_all_complete_denominator=encoded(alld),
                primary_point_invariant_to_zero_weight_exclusions=(pn==alln and pd==alld),
                per_person_primary_base_maximum_difference=encoded(F(q['maximum_absolute_weight_difference_units'],scale)),
                result=result)


if __name__ == '__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1], sys.argv[2]), sort_keys=True, indent=2))
