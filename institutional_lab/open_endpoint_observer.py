"""Observe matched unit identities across a fixed panel and an explicit exterior.

This is an endpoint observer, not a migration engine or IRS-style matching
algorithm. Unknown identity coverage is not evidence of an external move.
"""
from collections import Counter
from collections.abc import Iterable

OUTSIDE = 'outside'
UNIT_KINDS = frozenset({'simulated_person', 'simulated_household', 'simulated_filing_unit'})


def _index(records, regions):
    result = {}
    for key, site in records:
        if type(key) is not str or not key:
            raise ValueError('Each endpoint requires a nonempty string identity')
        if key in result:
            raise ValueError('Duplicate identity in one endpoint snapshot')
        if type(site) is not str or site not in regions:
            raise ValueError('Unknown endpoint location; outside must be explicit')
        result[key] = site
    return result


def observe(panel: Iterable[str], start: Iterable[tuple[str,str]], finish: Iterable[tuple[str,str]],
            *, unit_kind: str) -> dict:
    """Two complete *input snapshots* of declared observed units; no event history.

    Missing IDs may indicate entry, death, or observation loss and are reported
    symmetrically, not included in any matched row. Matched exterior-to-exterior
    IDs are counted for reconciliation only, never allocated to a panel row.
    """
    sites = tuple(panel)
    if (not sites or any(type(site) is not str or not site or site==OUTSIDE for site in sites)
            or len(set(sites))!=len(sites)):
        raise ValueError('Expected distinct nonempty panel locations')
    if type(unit_kind) is not str or unit_kind not in UNIT_KINDS:
        raise ValueError('Unknown simulation unit type')
    regions = (*sites,OUTSIDE)
    a,b = _index(start,regions),_index(finish,regions)
    a_keys,b_keys=set(a),set(b)
    matched=a_keys & b_keys
    incoming_only=Counter(b[k] for k in b_keys-a_keys)
    outgoing_only=Counter(a[k] for k in a_keys-b_keys)
    flow=Counter((a[k],b[k]) for k in matched)
    counties={}
    for site in sites:
        outgoing={target:flow[site,target] for target in regions}
        incoming={origin:flow[origin,site] for origin in regions}
        stay=flow[site,site]
        origin_total,destination_total=sum(outgoing.values()),sum(incoming.values())
        counties[site]=dict(stay=stay,domestic_out=origin_total-stay,
                            domestic_in=destination_total-stay,domestic_net=destination_total-origin_total,
                            origin_total=origin_total,destination_total=destination_total,
                            outgoing=outgoing,incoming=incoming)
    return dict(unit_kind=unit_kind,counties=counties, matched_endpoint_units=len(matched),
                excluded_outside_to_outside=flow[OUTSIDE,OUTSIDE],
                start_only={s:outgoing_only[s] for s in regions},
                finish_only={s:incoming_only[s] for s in regions})
