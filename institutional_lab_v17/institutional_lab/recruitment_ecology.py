"""v0.12 explicit bond reserve and passive demographic cohort observation.

Historical engines remain unchanged. These are synthetic model diagnostics,
not human calibration or an evolutionary-stability certificate.
"""
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from .multilevel import Person, STRATEGIES, REGIMES
from .reproductive_ecology import ReproductiveConfig, ReproductiveWorld, REPRODUCTIVE_LOCI


@dataclass(frozen=True)
class RecruitmentConfig(ReproductiveConfig):
    bond_reserve_food: int = 2

    def __post_init__(self):
        super().__post_init__()
        if type(self.bond_reserve_food) is not int or not 0 <= self.bond_reserve_food <= 10000:
            raise ValueError('bond_reserve_food must be nonnegative bounded integer')


class RecruitmentWorld(ReproductiveWorld):
    """Only the bond affordability reserve differs; no food is created/locked.

    The copied method is deliberately byte-for-byte legacy code except its one
    affordability expression. A source-parity test guards that contract.
    Reports retain legacy fields; the runner separately identifies this engine.
    """
    def __init__(self, seed=0, config=RecruitmentConfig(), regimes=REGIMES,
                 initial_override=None, trait_override=None, social_trait_override=None,
                 reproductive_trait_override=None):
        if not isinstance(config, RecruitmentConfig):
            raise ValueError('RecruitmentConfig required')
        super().__init__(seed, config, regimes, initial_override, trait_override,
                         social_trait_override, reproductive_trait_override)

    def _pair_and_reproduce(self):
        c=self.config;rng=self.reproductive_rng
        valid=set()
        for pair in sorted(self.pairs):
            a,b=pair
            if self.accepts_partner(a,b) and self.accepts_partner(b,a): valid.add(pair)
            else: self.reproductive_metrics['pair_dissolutions']+=1;self._re_event('pair_dissolution',parents=list(pair))
        self.pairs=valid
        degree={p.pid:sum(p.pid in pair for pair in self.pairs) for p in self.living(adult=True)}
        # Capacity reductions dissolve excess bonds deterministically, no forced matching.
        for pair in sorted(self.pairs,reverse=True):
            if any(degree[pid]>self.pair_limit(pid) for pid in pair):
                self.pairs.remove(pair)
                for pid in pair:degree[pid]-=1
                self.reproductive_metrics['pair_dissolutions']+=1;self._re_event('pair_dissolution',parents=list(pair))
        adults=self.living(adult=True);rng.shuffle(adults)
        for a in adults:
            while degree[a.pid]<self.pair_limit(a.pid):
                candidates=[]
                for b in self.living(society=a.society,adult=True):
                    pair=tuple(sorted((a.pid,b.pid)))
                    if b.pid==a.pid or pair in self.pairs or degree[b.pid]>=self.pair_limit(b.pid):continue
                    if self.close_kin(a.pid,b.pid): self.reproductive_metrics['kin_rejections']+=1;continue
                    if not self.accepts_partner(a.pid,b.pid) or not self.accepts_partner(b.pid,a.pid):
                        self.reproductive_metrics['status_rejections']+=1;continue
                    candidates.append(b)
                if not candidates:break
                rng.shuffle(candidates)
                if self.reproductive_genomes[a.pid]['status_choice']:candidates.sort(key=lambda b:self.mate_status(b.pid),reverse=True)
                b=candidates[0];pair=tuple(sorted((a.pid,b.pid)));self.pairs.add(pair)
                degree[a.pid]+=1;degree[b.pid]+=1;self.reproductive_metrics['pair_formations']+=1
                self._re_event('pair_formation',parents=list(pair),statuses=[self.mate_status(pid) for pid in pair],limits=[self.pair_limit(pid) for pid in pair])
        pairs=sorted(self.pairs);rng.shuffle(pairs)
        funded=[]
        for pair in pairs:
            if any(self.people[pid].food<c.bond_reserve_food+c.bond_maintenance_cost for pid in pair):
                self.pairs.remove(pair);self.reproductive_metrics['unaffordable_bonds']+=1
                self.reproductive_metrics['pair_dissolutions']+=1;self._re_event('pair_dissolution',parents=list(pair),reason='unaffordable')
                continue
            for pid in pair:self.people[pid].food-=c.bond_maintenance_cost
            cost=2*c.bond_maintenance_cost;self.outflows['reproductive_bonds']+=cost
            self.reproductive_metrics['bond_food_cost']+=cost
            self._re_event('bond_maintenance',parents=list(pair),cost=cost)
            funded.append(pair)
        self.reproductive_metrics['degree_two_person_ticks']+=sum(sum(pid in pair for pair in funded)==2 for pid in degree)
        seen=set()
        for pair in funded:
            second=any(pid in seen for pid in pair)
            seen.update(pair)
            a,b=[self.people[pid] for pid in pair]
            destinations=[gi for gi in sorted({a.group,b.group}) if len(self.living(group=gi))<c.group_capacity]
            if not destinations:continue
            intervals=[c.birth_interval_high if self.reproductive_genomes[p.pid]['fertility'] else c.birth_interval_low for p in (a,b)]
            if any(p.nutrition!=2 or ((c.reproductive_roles=='symmetric' or self.reproductive_roles[p.pid]==0) and self.tick-self.last_birth[p.pid]<interval) for p,interval in zip((a,b),intervals)):continue
            self.reproductive_metrics['birth_opportunities']+=1
            probabilities=[c.fertility_probability_high if self.reproductive_genomes[p.pid]['fertility'] else c.fertility_probability_low for p in (a,b)]
            if rng.random()>=sum(probabilities)/2:continue
            self.reproductive_metrics['birth_attempts']+=1
            each=c.reproduction_cost//2
            endowments=[c.investment_endowment*self.reproductive_genomes[p.pid]['investment'] for p in (a,b)]
            if any(p.food<each+e for p,e in zip((a,b),endowments)):
                self.reproductive_metrics['birth_unaffordable']+=1;continue
            for p,e in zip((a,b),endowments):p.food-=each+e;self.last_birth[p.pid]=self.tick
            self.outflows['reproduction']+=c.reproduction_cost
            gene=self.rng.choice((a.gene,b.gene));self.gene_events['birth_inherited_'+str(gene)]+=1
            if self.rng.random()<c.genetic_mutation:
                self.gene_events[f'mutation_{gene}_to_{1-gene}']+=1;gene=1-gene
            culture=self.rng.choice((a.culture,b.culture))
            if self.rng.random()<c.cultural_mutation:culture=self.rng.choice(tuple(x for x in STRATEGIES if x!=culture))
            group=rng.choice(destinations)
            pid=self.next_id;self.next_id+=1
            self.people[pid]=Person(pid,a.society,group,0,gene,culture,self.rng.choice((a.tag,b.tag)),sum(endowments),pair,nutrition=0)
            for p in (a,b):p.offspring+=1
            self.groups[group]['births']+=1;self.societies[a.society]['births']+=1
            self.reproductive_metrics['birth_endowment_food']+=sum(endowments)
            self.reproductive_metrics['second_bond_births']+=int(second)
            self._re_event('birth',pid=pid,parents=list(pair),group=group,cost=c.reproduction_cost,endowment=sum(endowments),intervals=intervals,probability=sum(probabilities)/2)


class CohortTracker:
    """External observer: never writes world state or draws random numbers.

    Attach at tick zero; observe every completed tick exactly once. The labor
    gate is read from the engine's existing `_worked_this_tick`, never re-run.
    Records distinguish observed labor eligibility, positive extraction, and
    post-tick physiological capacity. Founders have left-truncated life histories.
    """
    schema = 'institutional-lab/recruitment-cohorts/v1'

    def __init__(self, world):
        if world.tick != 0 or not world.config.reproductive_enabled:
            raise ValueError('attach at tick zero to an enabled reproductive world')
        self.tick = 0
        self.maturity = world.config.maturity
        self.maximum_age = world.config.maximum_age
        self.records = {}
        self._previous = {}
        self._re_cursor = len(world.reproductive_events)
        self._trait_cursor = len(world.reproductive_trait_events)
        self._conflict_cursor = len(world.conflict_events)
        self.transmissions = []
        for p in world.people.values():
            self._add(p, None, True)
        self._save_state(world)

    def _add(self, p, birth_tick, founder):
        self.records[p.pid] = dict(pid=p.pid, birth_tick=birth_tick,
            founder=founder, left_truncated=founder, parents=list(p.parents),
            birth_society=None if founder else p.society,
            birth_group=None if founder else p.group,
            mature_tick=None, first_work_capable_tick=None,
            first_positive_harvest_tick=None, first_net_food_producing_tick=None,
            first_physiologically_capable_tick=None, first_adequately_fed_adult_tick=None,
            first_survived_adult_tick=None, adult_ticks_survived=0,
            work_capable_ticks=0, positive_harvest_ticks=0, net_food_producing_ticks=0,
            adequately_fed_adult_ticks=0,
            first_reproduction_tick=None, children=[],
            inherited_copies={k:0 for k in REPRODUCTIVE_LOCI},
            care_received=0, birth_endowment=None,
            death_tick=None, death_age=None, death_age_at_tick_start=None, death_cause=None,
            death_conditions=[], alive=p.alive, age=p.age,
            nutrition=p.nutrition, hunger=p.hunger, society=p.society, group=p.group)

    def _save_state(self, world):
        self._previous = {p.pid:dict(alive=p.alive, age=p.age) for p in world.people.values()}
        for p in world.people.values():
            row=self.records[p.pid]
            row.update(alive=p.alive, age=p.age, nutrition=p.nutrition,
                       hunger=p.hunger, society=p.society, group=p.group,
                       genotype=dict(world.reproductive_genomes[p.pid]))

    def step(self, world):
        if world.tick != self.tick:
            raise ValueError('world and observer tick differ')
        world.step()
        self.observe(world)

    def observe(self, world):
        if world.tick != self.tick + 1:
            raise ValueError('observe exactly once after each consecutive tick')
        if (world.config.maturity, world.config.maximum_age) != (self.maturity, self.maximum_age):
            raise ValueError('demographic parameters changed during observation')
        tick=world.tick
        for p in world.people.values():
            if p.pid not in self.records:
                if p.age != 0:
                    raise ValueError('unobserved birth')
                self._add(p, tick, False)
        deaths={e['pid']:e['cause'] for e in world.conflict_events[self._conflict_cursor:]
                if e['event']=='death'}
        positive={e['pid'] for e in world.reproductive_events[self._re_cursor:]
                  if e['event']=='harvest' and e['amount']>0}
        net_positive={e['pid'] for e in world.reproductive_events[self._re_cursor:]
                      if e['event']=='harvest' and e['amount']>1}
        for p in world.people.values():
            row=self.records[p.pid]; before=self._previous.get(p.pid)
            if before and before['alive']:
                if p.alive and before['age']<self.maturity<=p.age:
                    row['mature_tick']=tick
                if p.alive and before['age']>=self.maturity:
                    row['adult_ticks_survived']+=1
                    if p.nutrition==2:
                        row['adequately_fed_adult_ticks']+=1
                        if row['first_adequately_fed_adult_tick'] is None:
                            row['first_adequately_fed_adult_tick']=tick
                    if row['first_survived_adult_tick'] is None:
                        row['first_survived_adult_tick']=tick
                if not p.alive:
                    conditions=[]
                    if p.pid not in deaths:
                        if p.hunger>=3: conditions.append('starvation')
                        if p.age>=self.maximum_age: conditions.append('maximum_age')
                    cause=deaths.get(p.pid) or ('+'.join(conditions) if conditions else 'unclassified')
                    row.update(death_tick=tick, death_age=p.age, death_age_at_tick_start=before['age'],
                               death_cause=cause, death_conditions=conditions)
            if p.pid in world._worked_this_tick:
                row['work_capable_ticks']+=1
                if row['first_work_capable_tick'] is None: row['first_work_capable_tick']=tick
            if p.pid in positive:
                row['positive_harvest_ticks']+=1
                if row['first_positive_harvest_tick'] is None: row['first_positive_harvest_tick']=tick
            if p.pid in net_positive:
                row['net_food_producing_ticks']+=1
                if row['first_net_food_producing_tick'] is None:
                    row['first_net_food_producing_tick']=tick
            if p.alive and p.age>=self.maturity and p.hunger<2:
                if row['first_physiologically_capable_tick'] is None:
                    row['first_physiologically_capable_tick']=tick
        for e in world.reproductive_events[self._re_cursor:]:
            if e['event']=='birth':
                self.records[e['pid']]['birth_endowment']=e['endowment']
                for parent in e['parents']:
                    row=self.records[parent]
                    row['children'].append(e['pid'])
                    if row['first_reproduction_tick'] is None: row['first_reproduction_tick']=tick
            elif e['event']=='parental_care':
                self.records[e['child']]['care_received']+=e['amount']
        for e in world.reproductive_trait_events[self._trait_cursor:]:
            if e['event']=='reproductive_birth':
                for locus,parent in e['sources'].items():
                    self.records[parent]['inherited_copies'][locus]+=1
                    self.transmissions.append(dict(tick=tick, parent=parent, child=e['pid'],
                        locus=locus, inherited_allele=e['inherited'][locus],
                        offspring_allele=e['genome'][locus]))
        self.tick=tick
        self._re_cursor=len(world.reproductive_events)
        self._trait_cursor=len(world.reproductive_trait_events)
        self._conflict_cursor=len(world.conflict_events)
        self._save_state(world)

    def report(self):
        """Snapshot with endpoint-specific censoring; no survival-estimator claims."""
        rows=deepcopy(list(self.records.values()))
        endpoints=('mature_tick','first_work_capable_tick','first_survived_adult_tick',
                   'first_reproduction_tick')
        for row in rows:
            row['followup_ticks']=None if row['founder'] else self.tick-row['birth_tick']
            row['first_labor_gate_pass_tick']=row['first_work_capable_tick']
            row['first_attempted_harvest_tick']=row['first_work_capable_tick']
            row['first_positive_gross_harvest_tick']=row['first_positive_harvest_tick']
            row['first_observed_reproduction_tick']=row['first_reproduction_tick']
            row['endpoint_status']={key:('observed' if row[key] is not None else
                'left_truncated' if row['founder'] else
                'competing_death' if not row['alive'] else 'right_censored') for key in endpoints}
            row['living_direct_copies']={k:dict(juvenile=0,adult=0) for k in REPRODUCTIVE_LOCI}
        indexed={r['pid']:r for r in rows}
        for t in self.transmissions:
            child=indexed[t['child']]
            if child['alive']:
                stage='adult' if child['age']>=self.maturity else 'juvenile'
                indexed[t['parent']]['living_direct_copies'][t['locus']][stage]+=1
        cohorts=[]
        keys=sorted({r['birth_tick'] for r in rows if not r['founder']})
        for birth in keys:
            members=[r for r in rows if r['birth_tick']==birth and not r['founder']]
            cohorts.append(dict(birth_tick=birth, followup_ticks=self.tick-birth,
                births=len(members), alive=sum(r['alive'] for r in members),
                deaths_by_cause=dict(Counter(r['death_cause'] for r in members if not r['alive'])),
                fully_nourished_alive=sum(r['alive'] and r['nutrition']==2 for r in members),
                hunger2_alive=sum(r['alive'] and r['hunger']>=2 for r in members),
                adult_ticks_survived=sum(r['adult_ticks_survived'] for r in members),
                endpoint_counts={key:dict(Counter(r['endpoint_status'][key] for r in members)) for key in endpoints}))
        return dict(schema=self.schema,tick=self.tick,maturity=self.maturity,
            records=rows,cohorts=cohorts,transmissions=deepcopy(self.transmissions),
            totals=dict(founders=sum(r['founder'] for r in rows),
                births=sum(not r['founder'] for r in rows),
                child_parent_credits=sum(len(r['children']) for r in rows),
                inherited_copies={k:sum(r['inherited_copies'][k] for r in rows) for k in REPRODUCTIVE_LOCI}))
