"""Reconcile ACS interstate endpoints by current and prior state, not exit hazards."""
import argparse
import csv
import io
import json
from pathlib import Path
import re

from empirical.residential_mobility.geographic import STATES, extract_panel
from empirical.residential_mobility.ingest import AGES, GEO_ID, ROOT, load_verified
from validation.acs_mobility_2025.evaluate import FREEZE_PACKET_SHA256, HERE as TRANSFER, load_target
from validation.acs_mobility_2025.freeze import PRIOR_TABLE, digest, encoded

HERE = Path(__file__).resolve().parent
YEARS = (2024, 2025)
OREGON = '0400000US41'
AGES_TOTAL = ('1 year and over', *AGES)
STAY = ('same_house', 'within_county', 'different_county_same_state')
ORIGIN_CATEGORIES = ('total', *STAY, 'different_state')
CONCEPT = 'Geographical Mobility in the Past Year by Age for Residence 1 Year Ago in the United States'
LABELS = ('', 'Same house:', 'Moved within same county:',
          'Moved to different county within same state:', 'Moved to different state:')
HEADER = ['GEO_ID']+[f'B07401_{k}{i:03}' for i in range(1,81) for k in ('E','M')]
SCHEMA = 'institutional-lab/acs-origin-destination/v1'


def official_urls(year):
    return {
        'table': ('https://www2.census.gov/programs-surveys/acs/summary_file/'
                  f'{year}/table-based-SF/data/1YRData/acsdt1y{year}-b07401.dat'),
        'metadata': f'https://api.census.gov/data/{year}/acs/acs1/groups/B07401.json',
    }


def anchor(blob):
    return {'sha256': digest(blob), 'bytes': len(blob)}


def excerpt(blob):
    lines = blob.splitlines(keepends=True)
    if not lines:
        raise ValueError('Empty origin table')
    states = {g.encode() for g in STATES}
    selected = [line for line in lines[1:] if line.split(b'|',1)[0] in states]
    if len(selected) != len(states) or {line.split(b'|',1)[0] for line in selected} != states:
        raise ValueError('Require exactly one origin row for each state/DC')
    return lines[0]+b''.join(selected)


def projection(blob):
    source = json.loads(blob)['variables']
    projected = {}
    for i in range(1,81):
        group, offset = divmod(i-1,16)
        expected = 'Total living in area 1 year ago:'
        if group:
            expected += '!!'+LABELS[group]
        if offset:
            expected += '!!'+AGES_TOTAL[offset]
        for kind, name in (('E','Estimate'), ('M','Margin of Error')):
            k = f'B07401_{i:03}{kind}'
            item = source[k]
            if item['concept'] != CONCEPT or item['label'] != name+'!!'+expected:
                raise ValueError('Origin metadata label/concept mismatch: '+k)
            projected[k] = {'concept':item['concept'], 'label':item['label']}
    return encoded({'variables':projected})


def records(blob, meta):
    if excerpt(blob) != blob or projection(meta) != meta:
        raise ValueError('Require canonical source extracts')
    reader = csv.DictReader(io.StringIO(blob.decode('utf-8-sig'),newline=''), delimiter='|')
    if reader.fieldnames != HEADER:
        raise ValueError('Unexpected origin table columns/order')
    out = {}
    for row in reader:
        if None in row or any(not re.fullmatch('[0-9]+', row[k] or '') for k in HEADER[1:]):
            raise ValueError('Malformed origin estimate or MOE')
        groups = {}
        for g,c in enumerate(ORIGIN_CATEGORIES):
            groups[c] = [(int(row[f'B07401_E{g*16+i+1:03}']), int(row[f'B07401_M{g*16+i+1:03}']))
                         for i in range(16)]
            if sum(p[0] for p in groups[c][1:]) != groups[c][0][0]:
                raise ValueError('Origin category does not sum across age')
        for i in range(16):
            total = groups['total'][i][0]
            if total <= 0 or total != sum(groups[c][i][0] for c in ORIGIN_CATEGORIES[1:]):
                raise ValueError('Origin categories do not partition population')
        out[row['GEO_ID']] = [dict((c,groups[c][i]) for c in ORIGIN_CATEGORIES) for i in range(16)]
    return out


def paired(cells, current):
    if set(cells) != set(STATES) or set(current) != {GEO_ID,*STATES}:
        raise ValueError('Origin or destination frame incomplete')
    out = {}
    for state in STATES:
        dst = {(r['age'],r['category']):(r['estimate'],r['moe_90']) for r in current[state]}
        out[state] = {}
        for i,age in enumerate(AGES_TOTAL):
            a = cells[state][i]
            if any(a[c][0] != dst[age,c][0] for c in STAY):
                raise ValueError(f'Stayer estimate mismatch: {state} {age}')
            residence, prior = dst[age,'total'], a['total']
            abroad, inbound, outbound = dst[age,'from_abroad'], dst[age,'different_state'], a['different_state']
            if prior[0] != residence[0]-abroad[0]-inbound[0]+outbound[0]:
                raise ValueError(f'Origin/destination accounting mismatch: {state} {age}')
            net, gross = inbound[0]-outbound[0], inbound[0]+outbound[0]
            out[state][age] = dict(destination_total=residence[0], origin_total=prior[0],
                abroad=abroad[0], inbound=inbound[0], outbound=outbound[0],
                inbound_source_moe_90=inbound[1], outbound_source_moe_90=outbound[1],
                net=net, gross_endpoint_count=gross,
                departures_per_prior_endpoint=outbound[0]/prior[0])
    for age in AGES_TOTAL:
        national, = [r['estimate'] for r in current[GEO_ID]
                     if r['age']==age and r['category']=='different_state']
        if not (sum(out[g][age]['outbound'] for g in STATES)
                == sum(out[g][age]['inbound'] for g in STATES) == national):
            raise ValueError(f'Interstate flow does not reconcile nationally: {age}')
    return out


def load(full_dir=None):
    manifest = json.loads((HERE/'manifest.json').read_bytes())
    if manifest['schema'] != SCHEMA or set(manifest['years']) != set(map(str, YEARS)):
        raise ValueError('Unknown origin data manifest')
    b = load_verified(ROOT)
    packet = (TRANSFER/'packet.json').read_bytes()
    if digest(packet)!=FREEZE_PACKET_SHA256:
        raise ValueError('Destination freeze digest mismatch')
    dest_25, _ = load_target(json.loads(packet), b['B07001.json'])
    destinations = {2024:extract_panel(b[PRIOR_TABLE],b['B07001.json']), 2025:dest_25}
    meta = (HERE/'metadata_excerpt.json').read_bytes()
    out = {}
    for year in YEARS:
        source = manifest['years'][str(year)]
        table = (HERE/f'{year}_states.dat').read_bytes()
        if (source['urls']!=official_urls(year) or anchor(table)!=source['retained']['table']
                or anchor(meta)!=source['retained']['metadata']):
            raise ValueError('Origin source manifest or extract hash mismatch')
        if full_dir is not None:
            full = (full_dir/f'{year}-b07401.dat').read_bytes()
            meta_full = (full_dir/f'{year}-b07401.json').read_bytes()
            if ({'table':anchor(full),'metadata':anchor(meta_full)} != source['full']
                    or excerpt(full)!=table or projection(meta_full)!=meta):
                raise ValueError('Official origin inputs do not reproduce retained extracts')
        out[year] = paired(records(table,meta),destinations[year])
    return out


def summarize(panels, geography=None):
    if geography is not None:
        if geography not in STATES:
            raise ValueError('Unknown state/DC GEO_ID')
        return {'schema':SCHEMA, 'geography':geography,
                'age_order':list(AGES_TOTAL),
                'years':{year:panels[year][geography] for year in YEARS}}
    years = {}
    for year,p in panels.items():
        totals = {g:p[g][AGES_TOTAL[0]] for g in STATES}
        years[year] = {'national_interstate_movers_by_age':
            {a:sum(p[g][a]['inbound'] for g in STATES) for a in AGES_TOTAL},
            'state_totals':totals, 'oregon_age_rows':p[OREGON]}
    return {'schema':SCHEMA, 'coverage':{'state_dc':51, 'age_plus_total':16, 'years':2,
                                        'matched_rows':len(STATES)*len(AGES_TOTAL)*len(YEARS)},
            'age_order':list(AGES_TOTAL),
            'scope':'Survey endpoint estimates, not individual journeys, migration hazards or political exit',
            'years':years}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, help='replay retained inputs from full Census B07401 files')
    parser.add_argument('--geography', help='full state/DC GEO_ID for age-level output')
    args = parser.parse_args()
    print(encoded(summarize(load(args.source_dir), args.geography)).decode(), end='')
