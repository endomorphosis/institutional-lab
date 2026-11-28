"""Separate native person-crossings from linked founding-cohort endpoint moves."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from validation.regime_placement_exit import assay as placement

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/'regime_placement_exit'/'report.json'
SITES = range(3)
REASONS = ('away_founder', 'returned_founder', 'nonclosing_founder', 'nonfounder')
PERSON_FIELDS = ('founders', 'same_site_no_crossing', 'same_site_returned',
                 'changed_site', 'founder_not_at_close', 'closing_nonfounder')


def encode(obj):
    return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()


def roster(rows):
    out = dict(rows)
    if len(out)!=len(rows) or any(type(p) is not int or type(s) is not int or s not in SITES
                                  for p,s in out.items()):
        raise ValueError('Invalid or duplicate person/site in roster')
    return out


def cell_counts(cell):
    """Replay each crossing by person, then link opening founders to final roster."""
    founders = roster(cell['founders'])
    current = dict(founders)
    known = set(founders)
    counts = Counter()
    households = 0
    if not cell['trace']:
        raise ValueError('Require at least one completed tick')
    for tick,t in enumerate(cell['trace'],1):
        if t['tick'] != tick:
            raise ValueError('Unexpected tick order')
        staged = current.copy()
        for event in t['moves']:
            origin,dest,people = event['origin'],event['destination'],event['people']
            if (type(origin) is not int or type(dest) is not int
                    or origin not in SITES or dest not in SITES or origin==dest
                    or not people or any(type(p) is not int for p in people)
                    or len(people)!=len(set(people))):
                raise ValueError('Invalid committed crossing')
            households += 1
            for p in people:
                if (p in staged and staged[p]!=origin) or (p not in staged and p in known):
                    raise ValueError('Crossing inconsistent with prior recorded location')
                staged[p] = dest
                known.add(p)
                counts[p] += 1
        closing = roster(t['living'])
        if any((p in staged and staged[p]!=s) or (p not in staged and p in known)
               for p,s in closing.items()):
            raise ValueError('Closing roster changed without a matching crossing')
        current = closing
        known.update(closing)
    if households!=cell['movement']['households'] or sum(counts.values())!=cell['movement']['crossings']:
        raise ValueError('Native movement totals do not match replay')

    matched = set(founders)&set(current)
    endpoints = [[0]*3 for _ in SITES]
    breakdown = Counter()
    people_counts = Counter(founders=len(founders),founder_not_at_close=len(set(founders)-matched),
                           closing_nonfounder=len(set(current)-matched))
    for p in matched:
        i,j = founders[p],current[p]
        endpoints[i][j] += 1
        if i!=j:
            if counts[p]<1:
                raise ArithmeticError('Changed endpoint requires at least one crossing')
            people_counts['changed_site'] += 1
        elif counts[p]:
            if counts[p]<2:
                raise ArithmeticError('Return requires at least two crossings')
            people_counts['same_site_returned'] += 1
        else:
            people_counts['same_site_no_crossing'] += 1
    for p,n in counts.items():
        reason = ('nonfounder' if p not in founders else 'nonclosing_founder' if p not in current else
                  'returned_founder' if current[p]==founders[p] else 'away_founder')
        breakdown[reason] += n
    sites = []
    for i in SITES:
        stay = endpoints[i][i]
        out = sum(endpoints[i])-stay
        inbound = sum(row[i] for row in endpoints)-stay
        sites.append(dict(site=i,initial_regime=cell['placement'][i],
                          prior_linked=stay+out,closing_linked=stay+inbound,
                          same_site=stay,inbound=inbound,outbound=out,
                          gross=inbound+out,net=inbound-out))
    if (sum(s['net'] for s in sites) or sum(s['inbound'] for s in sites)!=people_counts['changed_site']
            or sum(endpoints[i][i] for i in SITES)+people_counts['changed_site']!=len(matched)):
        raise ArithmeticError('Matched cohort flow identities did not close')
    return dict(endpoint_matrix=endpoints,sites=sites,
                people={k:people_counts[k] for k in PERSON_FIELDS},
                crossings={k:breakdown[k] for k in REASONS},
                all_person_crossings=cell['movement']['crossings'])


def segment(cells):
    people = {k:sum(c['people'][k] for c in cells) for k in PERSON_FIELDS}
    crossings = {k:sum(c['crossings'][k] for c in cells) for k in REASONS}
    return dict(worlds=len(cells),people=people,crossings=crossings,
                all_person_crossings=sum(crossings.values()),
                crossing_minus_endpoint_people=sum(crossings.values())-people['changed_site'],
                extra_crossings_among_away_founders=crossings['away_founder']-people['changed_site'],
                by_regime={regime:{field:sum(s[field] for c in cells for s in c['sites']
                                           if s['initial_regime']==regime)
                                   for field in ('prior_linked','closing_linked','same_site',
                                                 'inbound','outbound','gross','net')}
                           for regime in placement.REGIMES})


def report():
    raw = SOURCE.read_bytes()
    frozen = json.loads(raw)
    fresh = placement.report(with_trace=True)
    cells = []
    for block in fresh['blocks']:
        for c in block['cells']:
            cells.append(dict(environment=block['environment'],seed=block['seed'],
                              placement=c['placement'],exit_enabled=c['exit_enabled'],
                              trace_sha256=c['trace_sha256'],**cell_counts(c)))
            del c['trace']
    if fresh!=frozen:
        raise ArithmeticError('Native replay diverges from frozen placement report')
    summary = {env:{mode:segment([c for c in cells if c['environment'] in (
                                    (env,) if env!='pooled' else tuple(fresh['design']['environments']))
                                  and c['exit_enabled']==enabled])
                    for mode,enabled in (('exit_off',False),('exit_on',True))}
               for env in [*fresh['design']['environments'],'pooled']}
    return dict(schema='institutional-lab/regime-migration-endpoints/v1',
                evidence='Synthetic event and linked surviving-founder endpoints; no empirical calibration',
                source_sha256=sha256(raw).hexdigest(),summary=summary,cells=cells)


if __name__ == '__main__':
    print(encode(report()).decode(),end='')
