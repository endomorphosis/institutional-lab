"""Opt-in consumption-phase snapshots, without changing the underlying engine."""
from collections import Counter
from .integrated_society import IntegratedSocietyWorld
from .institutional_boundaries import BoundaryAudit
from .multilevel import REGIMES


class MealPhaseWorld(IntegratedSocietyWorld):
    def __init__(self,*args,**kwargs):
        self.meal_phase_rows=[]
        super().__init__(*args,**kwargs)

    def _dependent_care(self):
        super()._dependent_care()
        # Next inherited loop consumes meals and applies mortality. No regime
        # change occurs between this snapshot and those consumption operations.
        self._meal_phase_labels={p.pid:(p.group,self.societies[p.society]['regime']) for p in self.living()}

    def _pair_and_reproduce(self):
        # Called just after consumption/mortality, before births and late politics.
        for pid,(site,regime) in self._meal_phase_labels.items():
            self.meal_phase_rows.append(dict(tick=self.tick,pid=pid,site=site,regime=regime,
                                            consumption=self.people[pid].nutrition,
                                            alive_after_meal_mortality=self.people[pid].alive))
        return super()._pair_and_reproduce()


class MealAttributionAudit:
    def __init__(self):self.tick=0;self.counts=Counter();self.meals=Counter()

    def advance(self,tick,opening,closing,observations,phase_rows,founders):
        observations=tuple(observations);phase_rows=tuple(phase_rows);founders=set(founders)
        if tick!=self.tick+1 or type(tick) is not int:raise ValueError('Require consecutive ticks')
        # Reuse the validated boundary contract in a temporary checker; no
        # persistent state is changed if any later phase validation fails.
        check=BoundaryAudit();check.tick=tick-1;check.advance(tick,opening,closing,observations,founders)
        phases={r['pid']:r for r in phase_rows}
        if len(phases)!=len(phase_rows) or not set(phases)<=set(opening):raise ValueError('Meal phase must uniquely cover a subset of opening people')
        pending=[]
        for row in observations:
            pid=row['pid'];phase=phases.get(pid)
            if phase is not None:
                if (type(phase['tick']) is not int or phase['tick']!=tick or type(phase['site']) is not int
                    or not 0<=phase['site']<3 or phase['regime'] not in REGIMES
                    or type(phase['consumption']) is not int or phase['consumption']!=row['consumption']
                    or type(phase['alive_after_meal_mortality']) is not bool
                    or (not phase['alive_after_meal_mortality'] and closing[pid]['alive'])):raise ValueError('Invalid meal phase record')
            elif row['consumption']!=0 or closing[pid]['alive']:raise ValueError('Unobserved meal phase cannot supply positive consumption')
            key=(pid in founders,opening[pid]['regime'],phase['regime'] if phase else '',closing[pid]['regime'],
                 opening[pid]['site'],phase['site'] if phase else -1,closing[pid]['site'])
            pending.append((key,row['consumption']))
        for key,meal in pending:self.counts[key]+=1;self.meals[key]+=meal
        self.tick=tick

    def summary(self):
        cells=[dict(founder=k[0],opening_regime=k[1],meal_regime=k[2] or None,closing_regime=k[3],
                    opening_site=k[4],meal_site=None if k[5]<0 else k[5],closing_site=k[6],
                    person_ticks=count,meals=self.meals[k]) for k,count in sorted(self.counts.items())]
        return {'schema':'institutional-lab/meal-phase-attribution/v1','ticks':self.tick,'cells':cells,
                'totals':{'opening_person_ticks':sum(c['person_ticks'] for c in cells),
                          'not_reached_meal_phase_rows':sum(c['person_ticks'] for c in cells if c['meal_regime'] is None),
                          'realized_meals':sum(c['meals'] for c in cells),
                          'opening_label_differs_from_meal_rows':sum(c['person_ticks'] for c in cells if c['meal_regime'] is not None and c['opening_regime']!=c['meal_regime']),
                          'opening_label_differs_from_meal_meals':sum(c['meals'] for c in cells if c['meal_regime'] is not None and c['opening_regime']!=c['meal_regime']),
                          'closing_label_differs_from_meal_rows':sum(c['person_ticks'] for c in cells if c['meal_regime'] is not None and c['closing_regime']!=c['meal_regime']),
                          'closing_label_differs_from_meal_meals':sum(c['meals'] for c in cells if c['meal_regime'] is not None and c['closing_regime']!=c['meal_regime'])},
                'scope':'Institutional/site label at consumption-phase entry, with actual recorded meals including subsequent mortality. '
                        'Missing phase means opening person did not reach consumption; not assigned a fabricated institution. '
                        'This is event timing, not a causal attribution of food production, transfers, welfare or full institutional exposure.'}
