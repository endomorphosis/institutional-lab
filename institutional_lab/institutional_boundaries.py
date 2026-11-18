"""Opening/closing label audit, not within-tick treatment-dose measurement."""
from collections import Counter
from .multilevel import REGIMES


class BoundaryAudit:
    def __init__(self):
        self.cells=Counter();self.meals=Counter();self.tick=0

    def advance(self,tick,opening,closing,observations,founders):
        rows=tuple(observations);founders=set(founders)
        if type(tick) is not int or tick!=self.tick+1:raise ValueError('Require consecutive ticks')
        if not isinstance(opening,dict) or not isinstance(closing,dict) or not set(opening)<=set(closing):
            raise ValueError('Opening people must remain registered at close')
        for snapshots in (opening,closing):
            for row in snapshots.values():
                if (set(row)!={'site','regime','alive'} or type(row['site']) is not int or not 0<=row['site']<3
                    or row['regime'] not in REGIMES or type(row['alive']) is not bool):raise ValueError('Invalid boundary snapshot')
        if any(not r['alive'] for r in opening.values()):raise ValueError('Opening snapshot must contain only alive people')
        if len(rows)!=len(opening) or {r['pid'] for r in rows}!=set(opening):raise ValueError('One nutrition row per opening person required')
        pending=[]
        for row in rows:
            pid=row['pid'];a=opening[pid];b=closing[pid]
            if (type(row['tick']) is not int or row['tick']!=tick or row['scope']!='final_after_migration'
                or type(row['group']) is not int or row['group']!=a['site'] or type(row['consumption']) is not int or not 0<=row['consumption']<=2):
                raise ValueError('Observation must retain opening group and valid completed meal count')
            key=(pid in founders,a['site'],b['site'],a['regime'],b['regime'],b['alive'])
            pending.append((key,row['consumption']))
        for key,meals in pending:self.cells[key]+=1;self.meals[key]+=meals
        self.tick=tick

    def summary(self):
        cells=[dict(founder=key[0],opening_site=key[1],closing_site=key[2],opening_regime=key[3],closing_regime=key[4],
                    alive_at_close=key[5],person_ticks=count,meals=self.meals[key]) for key,count in sorted(self.cells.items())]
        totals={}
        for label in ('all','founders','entrants'):
            chosen=[c for c in cells if label=='all' or c['founder']==(label=='founders')]
            totals[label]={name:sum(c[field] for c in chosen if predicate(c))
                for name,field,predicate in (
                    ('person_ticks','person_ticks',lambda c:True),('meals','meals',lambda c:True),
                    ('death_tick_rows','person_ticks',lambda c:not c['alive_at_close']),
                    ('different_site_rows','person_ticks',lambda c:c['opening_site']!=c['closing_site']),
                    ('different_site_meals','meals',lambda c:c['opening_site']!=c['closing_site']),
                    ('different_regime_rows','person_ticks',lambda c:c['opening_regime']!=c['closing_regime']),
                    ('different_regime_meals','meals',lambda c:c['opening_regime']!=c['closing_regime']),
                    ('same_site_changed_regime_rows','person_ticks',lambda c:c['opening_site']==c['closing_site'] and c['opening_regime']!=c['closing_regime']))}
        return {'schema':'institutional-lab/institutional-boundaries/v1','ticks':self.tick,'cells':cells,'totals':totals,
                'scope':'Completed meal observations cover opening-alive people and retain opening group. Closing labels are boundary states, not inferred causes or within-tick exposure durations. '
                        'Final-tick entrants have no opening observation; death-tick rows remain. Different labels flag attribution ambiguity, not a causal correction.'}
