"""Outcome-blind prediction and score contract for 2025 ACS one-year PUMS."""
import argparse
from fractions import Fraction as F
import json
from math import fsum, sqrt
from pathlib import Path

from empirical.pums_mobility.pilot import WEIGHTS
from empirical.residential_mobility.geographic import STATES, extract_panel
from empirical.residential_mobility.ingest import AGES, ROOT, load_verified
from validation.acs_mobility_2025.freeze import ALPHA, PRIOR_TABLE, digest, encoded, predictions
from validation.acs_pums_paired.assay import CATEGORIES, collapse

HERE = Path(__file__).resolve().parent
FRAME = tuple((geo, age) for geo in STATES for age in AGES)
METHODS = ('state_age', 'fixed_blend')
FREEZE_SCHEMA = 'institutional-lab/acs-pums-2025-freeze/v1'
TARGET_SCHEMA = 'institutional-lab/acs-pums-2025-weighted-category-aggregates/v1'
CONFIDENCE_MULTIPLIER = 1.645
NUMERIC_TOLERANCE = 1e-14
SCHEDULE = 'https://www.census.gov/programs-surveys/acs/news/data-releases/2025/release-schedule.html'
PROTOCOL = {
    'population': 'Current residents aged 1+ of the 50 states and DC from 2025 ACS 1-year '
                  'person PUMS, including group quarters and excluding current Puerto Rico residents',
    'crosswalk': [
        'Same residence one year ago',
        'Different residence; prior state/DC equals current state/DC',
        'Different residence; another prior state/DC',
        'Prior residence outside the 50 states/DC, including Puerto Rico and US Island Areas',
    ],
    'target_validation': [
        'Before reading outcome records, confirm release identity, official person-file schema, '
        'MIG/MIGSP, AGE, state, group quarters and PWGTP definitions against the 2025 codebook',
        'Fail closed on incompatible coding, missing state/DC or age cells, unusable shared '
        'replicate index, duplicate persons, missing values or failed source/verification checks',
        'No changing the geographic frame, crosswalk, methods, coefficient or ranking after inspection',
        'Validate the full exact file bytes and reproduce retained aggregates from the official '
        'archives; record checksums and release-specific validation in the results commit',
    ],
    'score': 'Absolute state_age minus fixed_blend expected four-category one-hot Brier loss, '
             'positive favors blend; weight current observations across all state-age cells, '
             'not a nationally pooled prediction before scoring',
    'replication': 'Recompute national numerator and national denominator under each of the '
                   '80 shared person replicates; no frozen state weights or per-state variance addition',
    'interval': 'Full estimate +/- 1.645 * sqrt((4/80) * sum((replicate - full)^2)); '
                'suppress interval when no replicate differs from full beyond the 1e-14 replay tolerance',
    'uncertainty_scope': 'Target PUMS sampling uncertainty conditional on fixed priors; excludes '
                         'training and coefficient uncertainty, nonsampling error and cross-year covariance',
    'numeric_review': 'Compute binary64 using accurately summed terms; independently replay all '
                      '81 differences with at least 50-digit Decimal arithmetic and absolute 1e-14 tolerance',
}


def origin_rows():
    blobs = load_verified(ROOT)
    panel = extract_panel(blobs[PRIOR_TABLE], blobs['B07001.json'])
    rows = [[g,a,[[str(x) for x in collapse(by_method[i])] for i in (0,2)]]
            for g,a,by_method in predictions(panel)]
    if tuple((g,a) for g,a,_ in rows) != FRAME:
        raise ValueError('Origin predictions missing or reordered')
    return rows, {name:digest(data) for name,data in blobs.items()}


def packet(rows, source_hashes):
    return {'schema':FREEZE_SCHEMA, 'prediction_input_year':2024, 'outcome_year':2025,
            'state_weight':str(ALPHA), 'weight_fit_transition':[2022,2023],
            'methods':list(METHODS), 'categories':list(CATEGORIES),
            'geographies':list(STATES), 'age_bins':list(AGES), 'cells':len(FRAME),
            'prediction_rows_sha256':digest(encoded(rows)),
            'prediction_layout':['state_geoid','age_label','method_ordered_category_vectors'],
            'prior_sources_sha256':source_hashes,
            'target_input_schema':TARGET_SCHEMA, 'target_weight_columns':list(WEIGHTS),
            'target_row_layout':['state_geoid','age_label','category_ordered_weight_vectors'],
            'protocol':PROTOCOL, 'target_outcomes_included':False,
            'schedule_observation':{'url':SCHEDULE, 'checked_utc_date':'2026-11-28',
                                    'one_year_pums_status':'TBD'}}


def verified_predictions():
    rows, hashes = origin_rows()
    retained = (HERE/'packet.json').read_bytes()
    if encoded(packet(rows, hashes)) != retained:
        raise ValueError('Current code or prior source does not reproduce frozen packet')
    return rows


def target_mass(obj):
    """Check exact aggregate shape; source authenticity belongs to future intake."""
    if (type(obj) is not dict or set(obj) != {'schema','year','weight_columns','categories','rows'}
            or obj['schema'] != TARGET_SCHEMA or type(obj['year']) is not int or obj['year'] != 2025
            or obj['weight_columns'] != list(WEIGHTS) or obj['categories'] != list(CATEGORIES)
            or type(obj['rows']) is not list or len(obj['rows']) != len(FRAME)):
        raise ValueError('Wrong target aggregate schema, year or coverage')
    result = []
    for row, (g,a) in zip(obj['rows'], FRAME):
        if (type(row) is not list or len(row)!=3 or row[:2] != [g,a] or type(row[2]) is not list
                or len(row[2]) != len(CATEGORIES)):
            raise ValueError('Wrong target state-age or category frame')
        mass = row[2]
        if any(type(v) is not list or len(v)!=len(WEIGHTS)
               or any(type(x) is not int for x in v) or v[0]<0 for v in mass):
            raise ValueError('Require one nonnegative full mass and 80 signed integer replicate masses')
        if any(v[0] == 0 and any(v[1:]) for v in mass):
            raise ValueError('Replicates cannot carry mass for a category with no full-weight records')
        if sum(v[0] for v in mass) <= 0:
            raise ValueError('Missing full-weight population in a required cell')
        result.append(mass)
    return result


def loss_coefficients(state, blend):
    """Paired one-hot Brier differences by observed category, exact fractions."""
    p,q = tuple(map(F,state)), tuple(map(F,blend))
    if any(len(v)!=len(CATEGORIES) or min(v)<0 or sum(v)!=1 for v in (p,q)):
        raise ValueError('Invalid probability vector')
    squares = sum(x*x-y*y for x,y in zip(p,q))
    return [squares-2*(x-y) for x,y in zip(p,q)]


def score_aggregates(obj):
    """Score normalized aggregates, not raw data; never invoked by the freeze CLI."""
    rows = verified_predictions()
    masses = target_mass(obj)
    weights = [v for cell in masses for v in cell]
    coefficients = [float(c) for _,_,pair in rows for c in loss_coefficients(*pair)]
    totals, delta = [], []
    for mass in zip(*weights):
        total = sum(mass)
        if total <= 0:
            raise ValueError('Nonpositive national full or replicate denominator')
        totals.append(total)
        delta.append(fsum(w*c for w,c in zip(mass,coefficients))/total)
    full = delta[0]
    deviations = [x-full for x in delta[1:]]
    variance = (4/80)*fsum(x*x for x in deviations)
    se = sqrt(variance)
    resolved = any(abs(x) > NUMERIC_TOLERANCE for x in deviations)
    interval = ([full-CONFIDENCE_MULTIPLIER*se,full+CONFIDENCE_MULTIPLIER*se]
                if resolved else None)
    return {'state_minus_blend':full, 'target_sampling_variance':variance,
            'target_sampling_standard_error':se, 'normal_90_interval':interval,
            'replicate_dispersion_resolved':resolved, 'full_and_replicate_differences':delta,
            'full_and_replicate_population':totals}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', action='store_true', help='emit exact origin-only predictions')
    args = parser.parse_args()
    rows, sources = origin_rows()
    print(encoded(rows if args.predictions else packet(rows,sources)).decode(), end='')
