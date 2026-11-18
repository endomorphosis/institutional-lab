"""Identity-aware realized population accounting; entry cohorts are not matched people."""
from collections import Counter
from fractions import Fraction as F


class EntryCohortLedger:
    """Track a closed simulation roster with persistent IDs and end-tick entry.

    Completed nutrition rows must cover exactly the opening-alive roster. New
    people can appear at closing but cannot receive an opening meal observation.
    No resurrection or disappearance of registered IDs is allowed.
    """
    def __init__(self, initial_ids):
        initial_ids=tuple(initial_ids)
        if not initial_ids or len(initial_ids)!=len(set(initial_ids)):
            raise ValueError('Require a unique nonempty initial alive roster')
        self.entry={pid:0 for pid in initial_ids}
        self.alive=set(initial_ids);self.tick=0
        self.meals=Counter();self.exposure=Counter();self.closing_time=Counter()

    def advance(self, tick, all_ids, alive_ids, observations):
        all_ids=tuple(all_ids);alive_ids=tuple(alive_ids);rows=tuple(observations)
        all_set=set(all_ids);alive=set(alive_ids)
        if (type(tick) is not int or tick!=self.tick+1 or len(all_set)!=len(all_ids)
                or len(alive)!=len(alive_ids) or not set(self.entry)<=all_set or not alive<=all_set
                or (alive & set(self.entry))-self.alive or (all_set-set(self.entry))-alive):
            raise ValueError('Require consecutive ticks, persistent identities and no resurrection')
        if (len(rows)!=len(self.alive) or {r['pid'] for r in rows}!=self.alive
                or any(type(r['tick']) is not int or r['tick']!=tick
                       or type(r['consumption']) is not int or not 0<=r['consumption']<=2 for r in rows)):
            raise ValueError('Completed meal rows must cover exactly opening alive people')
        # Validate everything before changing any ledger state.
        for pid in all_set-set(self.entry):self.entry[pid]=tick
        for row in rows:
            cohort=self.entry[row['pid']]
            self.meals[cohort]+=row['consumption'];self.exposure[cohort]+=1
        for pid in alive:self.closing_time[self.entry[pid]]+=1
        self.alive=alive;self.tick=tick

    def summary(self):
        if not self.tick:raise ValueError('Require at least one completed tick')
        counts=Counter(self.entry.values());living=Counter(self.entry[p] for p in self.alive)
        cohorts=[]
        for entry,count in sorted(counts.items()):
            # An end-tick entrant has no opening exposure on its entry tick.
            potential=count*(self.tick-entry)
            cohorts.append({'entry_tick':entry,'registered_people':count,'living_people':living[entry],
                            'dead_people':count-living[entry],'realized_meals':self.meals[entry],
                            'opening_alive_person_ticks':self.exposure[entry],
                            'closing_alive_person_ticks':self.closing_time[entry],
                            'potential_post_entry_person_ticks':potential,
                            'meals_per_potential_post_entry_person_tick_exact':str(F(self.meals[entry],potential)) if potential else None,
                            'meals_per_opening_alive_person_tick_exact':str(F(self.meals[entry],self.exposure[entry])) if self.exposure[entry] else None})
        fields=('registered_people','living_people','dead_people','realized_meals',
                'opening_alive_person_ticks','closing_alive_person_ticks','potential_post_entry_person_ticks')
        return {'completed_ticks':self.tick,'cohorts':cohorts,
                'total':{k:sum(c[k] for c in cohorts) for k in fields},
                'scope':'Cohort zero is initial people; positive entry tick is first appearance at a completed tick. '
                        'End-tick entrants have no opening exposure in their entry tick. '
                        'Entry cohorts are arm-specific realized populations, not matched individuals across policies. '
                        'Post-death potential slots have zero meals; this is not a utility-of-death judgment.'}
