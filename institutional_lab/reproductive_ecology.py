"""Abstract fertility, pair formation, parental care and exhaustible-resource ecology.

The binary loci are hypothetical strategies, not identified human genes. This
symmetric two-parent model has no sex-specific gestation or human marriage law.
"""
from dataclasses import dataclass
from random import Random
from fractions import Fraction
import hashlib
import json
import math
from .multilevel import StressWorld, Person, STRATEGIES, REGIMES
from .social_genetics import SocialGeneticsConfig, SocialGeneticsWorld

REPRODUCTIVE_LOCI = ('fertility', 'investment', 'status_choice', 'pair_capacity', 'stewardship')
_LEDGER_KEYS = ('birth_inherited_0', 'birth_inherited_1', 'mutation_0_to_1', 'mutation_1_to_0',
    'deaths_0', 'deaths_1', 'intervention_0_to_1', 'intervention_1_to_0')

def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()

@dataclass(frozen=True)
class ReproductiveConfig(SocialGeneticsConfig):
    reproductive_enabled: bool = True
    reproductive_mutation: float = .01
    fertility_probability_low: float = .25
    fertility_probability_high: float = .65
    birth_interval_low: int = 3
    birth_interval_high: int = 1
    care_budget_low: int = 1
    care_budget_high: int = 3
    investment_endowment: int = 2
    status_threshold: int = 2
    bond_maintenance_cost: int = 1
    partnership_limit: int = 2
    cross_group_mating: bool = True
    reproductive_roles: str = "symmetric"
    renewable_regrowth_fraction: float = .2
    harvest_reserve_fraction: float = .25
    initial_minerals: int = 12
    capital_cost_food: int = 2
    capital_lifetime: int = 4
    capital_limit: int = 2
    planning_horizon: int = 3
    resource_planning_enabled: bool = True
    private_capital_enabled: bool = True
    state_capital_enabled: bool = True
    state_reserve_enabled: bool = True
    reserve_enforcement_cost: int = 1
    reserve_enforcement_probability: float = .8

    def __post_init__(self):
        super().__post_init__()
        for name in ('reproductive_enabled','resource_planning_enabled','private_capital_enabled',
                     'state_capital_enabled','state_reserve_enabled','cross_group_mating'):
            if type(getattr(self,name)) is not bool: raise ValueError(name+' must be bool')
        for name in ('reproductive_mutation','fertility_probability_low','fertility_probability_high',
                     'renewable_regrowth_fraction','harvest_reserve_fraction','reserve_enforcement_probability'):
            x=getattr(self,name)
            if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=1:
                raise ValueError(name+' must be finite in [0,1]')
        for name in ('birth_interval_low','birth_interval_high','capital_lifetime','capital_limit','planning_horizon'):
            if type(getattr(self,name)) is not int or not 1<=getattr(self,name)<=10000: raise ValueError(name+' must be positive bounded integer')
        for name in ('care_budget_low','care_budget_high','investment_endowment','initial_minerals','capital_cost_food','bond_maintenance_cost','reserve_enforcement_cost'):
            if type(getattr(self,name)) is not int or not 0<=getattr(self,name)<=10000: raise ValueError(name+' must be nonnegative bounded integer')
        if self.reproductive_roles not in ('symmetric','complementary'):raise ValueError('unknown reproductive_roles')
        if type(self.status_threshold) is not int or not -10000<=self.status_threshold<=10000: raise ValueError('status_threshold must be bounded signed integer')
        if type(self.partnership_limit) is not int or self.partnership_limit not in (1,2): raise ValueError('partnership_limit must be 1 or 2')

class _ReproductiveKernel(StressWorld):
    def _age_mortality(self, person):
        """Evaluate age-related death after aging, for a non-starving person."""
        return person.age >= self.config.maximum_age

    def step(self):
        if not self.config.reproductive_enabled:
            return super().step()
        c,rng=self.config,self.rng;self.tick+=1
        self._resource_planning()
        self._transfer_estates()
        detected={i:set() for i in range(3)}
        for gi,g in enumerate(self.groups):
            growth=self.renewable_growth(gi);g['biomass']+=growth;self.growth_total+=growth
            self._re_event('regrowth', group=gi, amount=growth, stock=g['biomass'])
            members=self.living(group=gi);adults=self.living(group=gi,adult=True);si=g['society'];s=self.societies[si]
            defectors=[]
            rng.shuffle(adults);cooperative=0;capable=0
            for p in adults:
                if not self._can_work(p):continue  # incapacity/displaced labor is not voluntary defection
                s['eligible_actions']+=1;capable+=1
                if rng.random()<c.genetic_strength:cooperate=bool(p.gene)
                elif p.culture=='C':cooperate=True
                elif p.culture=='D':cooperate=False
                elif p.culture=='E':cooperate=sum(q.tag==p.tag for q in members)*2>=len(members)
                else:cooperate=g['cooperation_history']>=.5
                p.last_cooperated=cooperate
                request=(4 if cooperate else c.defection_temptation)+self._capital_units(p.pid,gi)
                reserve=self._harvest_reserve(p.pid,gi)
                amount=min(max(0,g['biomass']-reserve),request)
                self._re_event('harvest', pid=p.pid, group=gi, stock_before=g['biomass'], request=request, reserve=reserve, amount=amount)
                s['requested_harvest']+=request;s['extraction_shortfall']+=request-amount
                s['biomass_limited_actions']+=int(amount<request)
                g['biomass']-=amount;g['harvest']+=amount;s['food_supply_generated']+=amount
                # Harvest converts biomass to food; one unit funds actual effort.
                effort=min(amount,1);amount-=effort;self.outflows['effort']+=effort
                if cooperate:s['bank']+=amount;cooperative+=1;s['cooperative_actions']+=1
                else:
                    p.food+=amount;defectors.append(p.pid)
            monitored=s['bank']>=c.monitoring_cost
            if monitored:
                s['bank']-=c.monitoring_cost;self.outflows['monitoring']+=c.monitoring_cost
                for pid in defectors:
                    if rng.random()<c.accountability:detected[si].add(pid)
            g['cooperation_history']=cooperative/capable if capable else g['cooperation_history']
        self._copy_institutions()
        for si in range(3):self._govern(si,detected[si])
        self._dependent_care()
        # Maintenance, aging and deaths occur before new births.
        for p in list(self.living()):
            s=self.societies[p.society];g=self.groups[p.group]
            s['maintenance_need']+=2
            meal=min(2,p.food);p.food-=meal;p.nutrition=meal
            self.outflows['maintenance']+=meal;s['food_consumed']+=meal
            p.hunger=p.hunger+1 if meal<2 else 0
            p.age+=1
            if p.hunger>=3 or self._age_mortality(p):
                p.alive=False;s['deaths']+=1;g['deaths']+=1
                self.gene_events['deaths_'+str(p.gene)]+=1
                s['bank']+=p.food;p.food=0
            elif p.age==c.maturity:
                s['matured']+=1
                for parent in p.parents:self.people[parent].matured_offspring+=1
        self._pair_and_reproduce()
        # Cultural copying uses observed food/nutrition, does not rewrite genes.
        for p in self.living(adult=True):
            if rng.random()<c.cultural_learning:
                peers=self.living(society=p.society,adult=True)
                if peers:
                    model=rng.choice(peers)
                    if (model.nutrition,model.food)>(p.nutrition,p.food):p.culture=model.culture
        # Paid exit toward a better-fed existing group, with capacity constraints.
        if c.exit_probability:
            means={i:sum(p.nutrition for p in self.living(group=i) if p.age>0)/max(1,sum(p.age>0 for p in self.living(group=i))) for i in range(len(self.groups))}
            for p in list(self.living(adult=True)):
                if p.food<c.exit_cost or rng.random()>=c.exit_probability:continue
                alternatives=[i for i,g in enumerate(self.groups) if g['society']!=p.society and means[i]>means[p.group] and len(self.living(group=i))<c.group_capacity]
                if alternatives:
                    dest=rng.choice(alternatives);old=p.society
                    p.food-=c.exit_cost;self.outflows['migration']+=c.exit_cost
                    p.group=dest;p.society=self.groups[dest]['society']
                    self.societies[old]['migration_out']+=1;self.societies[p.society]['migration_in']+=1
        for gi,g in enumerate(self.groups):
            if not self.living(group=gi) and g['extinction_tick'] is None:g['extinction_tick']=self.tick
        self.check()
        if c.trace:self.rows.append(dict(tick=self.tick,populations=[len(self.living(society=i)) for i in range(3)],
                                       inventory=self.inventory(),growth=self.growth_total,outflows=dict(self.outflows),
                                       allele_ones=sum(p.gene for p in self.living()),population=len(self.living()),
                                       regimes=[s['regime'] for s in self.societies],lineages=[s['institution_lineage'] for s in self.societies],gene_events=dict(self.gene_events)))


class ReproductiveWorld(SocialGeneticsWorld, _ReproductiveKernel):
    def __init__(self, seed=0, config=ReproductiveConfig(), regimes=REGIMES,
                 initial_override=None, trait_override=None, social_trait_override=None,
                 reproductive_trait_override=None):
        if not isinstance(config, ReproductiveConfig): raise ValueError('ReproductiveConfig required')
        self._re_ready=False
        self._re_in_step=False
        super().__init__(seed,config,regimes,initial_override,trait_override,social_trait_override)
        self.reproductive_rng=Random((seed<<32)+0xA10B10)
        self.reproductive_trait_rng=Random((seed<<32)+0xA10B11)
        self.reproductive_role_rng=Random((seed<<32)+0xA10B12)
        self.reproductive_roles={pid:self.reproductive_role_rng.randrange(2) for pid in self.people}
        self._re_role_records=dict(self.reproductive_roles)
        self._observed_reserves={pid:0 for pid in self.people}
        self.reproductive_genomes={pid:{k:self.reproductive_trait_rng.randrange(2) for k in REPRODUCTIVE_LOCI} for pid in self.people}
        override={} if reproductive_trait_override is None else reproductive_trait_override
        if not isinstance(override,dict): raise ValueError('invalid reproductive override')
        if set(override)<=set(REPRODUCTIVE_LOCI): override={'loci':override}
        if set(override)-{'loci','individuals'}: raise ValueError('unknown reproductive override')
        for pid,genome in self.reproductive_genomes.items():
            for k,v in override.get('loci',{}).items(): self._validate_re_allele(k,v); genome[k]=v
        for pid,values in override.get('individuals',{}).items():
            if type(pid) is not int or pid not in self.people: raise ValueError('unknown reproductive founder')
            for k,v in values.items(): self._validate_re_allele(k,v); self.reproductive_genomes[pid][k]=v
        self.initial_reproductive_genomes={pid:dict(g) for pid,g in self.reproductive_genomes.items()}
        self._re_records={pid:dict(g) for pid,g in self.reproductive_genomes.items()}
        self.initial_reproductive_trait_hash=_hash(self.initial_reproductive_genomes)
        self.initial_reproductive_trait_counts=self._re_counts()
        self.reproductive_trait_ledger={k:dict.fromkeys(_LEDGER_KEYS,0) for k in REPRODUCTIVE_LOCI}
        self.reproductive_events=[]; self.reproductive_trait_events=[]; self.reproductive_trajectories=[]
        self.reproductive_introductions=[]; self.reproductive_introduction_trajectories=[]
        self._re_origin_markers={}; self._re_deaths=set()
        self.reproductive_metrics=dict.fromkeys(('births','deaths','mutations','pair_formations','pair_dissolutions',
            'birth_opportunities','birth_attempts','birth_unaffordable','care_food','birth_endowment_food',
            'private_capital_built','state_capital_built','capital_food_cost','capital_retired',
            'status_rejections','kin_rejections','reserve_authorizations','bond_food_cost','unaffordable_bonds','degree_two_person_ticks','second_bond_births','reserve_food_cost','reserve_enforced_actions','reserve_unenforced_actions'),0)
        self.pairs=set(); self.last_birth={pid:-10000 for pid in self.people}
        self.minerals=[config.initial_minerals for _ in self.groups]
        self.initial_minerals=sum(self.minerals); self.capital=[]; self.retired_capital=0
        self.state_reserves=[0 for _ in self.groups]
        if config.reproductive_enabled:
            self.outflows['reproductive_capital']=0
            self.outflows['reproductive_bonds']=0
            self.outflows['reproductive_reserve']=0
        self._re_ready=True
        self.check()

    @staticmethod
    def _validate_re_allele(locus,value):
        if locus not in REPRODUCTIVE_LOCI or type(value) is not int or value not in (0,1): raise ValueError('invalid reproductive locus/allele')

    def _re_event(self,event,**values):
        self.reproductive_events.append(dict(tick=self.tick,event=event,**values))

    def _re_counts(self):
        return {k:{str(a):sum(self.reproductive_genomes[p.pid][k]==a for p in self.living()) for a in (0,1)} for k in REPRODUCTIVE_LOCI}

    def renewable_growth(self,group):
        g=self.groups[group]
        # Density dependent stock replenishment, with no spontaneous recovery at zero.
        return min(g['growth'],g['capacity']-g['biomass'],int(g['biomass']*Fraction(str(self.config.renewable_regrowth_fraction))))

    def _capital_units(self,pid,group):
        return sum(x['active'] and x['group']==group and (x['owner'] is None or x['owner']==pid) for x in self.capital)

    def _personal_capital(self,pid):
        return sum(x['active'] and x['owner']==pid for x in self.capital)

    def resource_forecast(self,group,horizon,state_reserve=0,extra_owner=False):
        """Read-only repeated harvest forecast, same public actors/order in both arms.

        False means no new capital, None public capital, integer private owner.
        Existing private reserves and capacity are retained; no births/deaths,
        political reallocations or depletion spillovers are anticipated.
        """
        g=self.groups[group];stock=g['biomass'];total=0;public=0;individual={}
        adults=sorted(self.living(group=group,adult=True),key=lambda p:p.pid)
        for offset in range(horizon):
            stock+=min(g['growth'],g['capacity']-stock,int(stock*Fraction(str(self.config.renewable_regrowth_fraction))))
            for p in adults:
                units=sum(x['active'] and x['expires']>self.tick+offset and x['group']==group and
                          (x['owner'] is None or x['owner']==p.pid) for x in self.capital)
                extra=int(extra_owner is not False and offset<self.config.capital_lifetime and
                          (extra_owner is None or extra_owner==p.pid))
                request=(4 if p.last_cooperated else self.config.defection_temptation)+units+extra
                own=self._observed_reserves.get(p.pid,0)
                amount=min(max(0,stock-max(own,state_reserve)),request)
                stock-=amount;net=amount-min(1,amount);total+=net
                if p.last_cooperated:public+=net
                else:individual[p.pid]=individual.get(p.pid,0)+net
        return dict(harvest=total,stock=stock,individual=individual,public=public)

    def _planning_return(self,group,horizon,owner=None):
        baseline=self.resource_forecast(group,horizon,self.state_reserves[group])
        alternative=self.resource_forecast(group,horizon,self.state_reserves[group],owner)
        if owner is None:return alternative['harvest']-baseline['harvest']
        return (alternative['individual'].get(owner,0)-baseline['individual'].get(owner,0)
            +(alternative['public']-baseline['public'])/max(1,len(self.living(society=self.groups[group]['society']))))

    def _build_capital(self,group,owner):
        if self.minerals[group]<=0: raise RuntimeError('mineral overdraft')
        self.minerals[group]-=1
        self.capital.append(dict(group=group,owner=owner,built=self.tick,expires=self.tick+self.config.capital_lifetime,active=True))
        self.reproductive_metrics['private_capital_built' if owner is not None else 'state_capital_built']+=1
        self.reproductive_metrics['capital_food_cost']+=self.config.capital_cost_food
        self._re_event('capital_build',group=group,owner=owner,mineral=1,food_cost=self.config.capital_cost_food)

    def _resource_planning(self):
        c=self.config
        for unit in self.capital:
            if unit['active'] and unit['expires']<=self.tick:
                unit['active']=False;self.retired_capital+=1;self.reproductive_metrics['capital_retired']+=1
                self._re_event('capital_retire',group=unit['group'],owner=unit['owner'])
        self.state_reserves=[0 for _ in self.groups]
        if not c.resource_planning_enabled: return
        for gi,g in enumerate(self.groups):
            si=g['society'];adults=self.living(group=gi,adult=True)
            if c.state_reserve_enabled:
                reserve=int(g['capacity']*Fraction(str(c.harvest_reserve_fraction)))
                plan=self._funding_plan(si,c.reserve_enforcement_cost)
                if plan is not None:
                    scores={}
                    for p,_ in self.electorate(si):
                        horizon=1+(c.planning_horizon-1)*self.reproductive_genomes[p.pid]['stewardship']
                        baseline=self.resource_forecast(gi,horizon,0)
                        alternative=self.resource_forecast(gi,horizon,reserve)
                        benefit=(alternative['harvest']-baseline['harvest'])*c.reserve_enforcement_probability/max(1,len(self.living(society=si))) if p.society==si else 0.
                        scores[p.pid]=benefit-self._burden(p,plan)
                    if self.decision(si,'renewable_reserve',scores,group=gi,reserve=reserve,plan=plan):
                        self._execute_funding(plan,'reproductive_reserve')
                        self.reproductive_metrics['reserve_food_cost']+=c.reserve_enforcement_cost
                        self.state_reserves[gi]=reserve;self.reproductive_metrics['reserve_authorizations']+=1
            if c.state_capital_enabled and self.minerals[gi]>0 and sum(x['active'] and x['group']==gi and x['owner'] is None for x in self.capital)<c.capital_limit:
                plan=self._funding_plan(si,c.capital_cost_food)
                if plan is not None:
                    scores={p.pid:(self._planning_return(gi,1+(c.planning_horizon-1)*self.reproductive_genomes[p.pid]['stewardship'])
                            /max(1,len(self.living(society=si))) if p.society==si else 0.)-self._burden(p,plan) for p,_ in self.electorate(si)}
                    if self.decision(si,'reproductive_capital',scores,group=gi,plan=plan):
                        self._execute_funding(plan,'reproductive_capital');self._build_capital(gi,None)
            if c.private_capital_enabled:
                self.reproductive_rng.shuffle(adults)
                for p in adults:
                    horizon=1+(c.planning_horizon-1)*self.reproductive_genomes[p.pid]['stewardship']
                    if (self.minerals[gi]>0 and self._personal_capital(p.pid)<c.capital_limit and p.food>=2+c.capital_cost_food
                        and self._planning_return(gi,horizon,p.pid)>c.capital_cost_food):
                        p.food-=c.capital_cost_food;self.outflows['reproductive_capital']+=c.capital_cost_food
                        self._build_capital(gi,p.pid)

    def _harvest_reserve(self,pid,group):
        own=int(self.groups[group]['capacity']*Fraction(str(self.config.harvest_reserve_fraction))) if self.reproductive_genomes[pid]['stewardship'] else 0
        self._observed_reserves[pid]=own if self.config.resource_planning_enabled else 0
        if not self.config.resource_planning_enabled:return 0
        public=self.state_reserves[group]
        if public:
            enforced=self.reproductive_rng.random()<self.config.reserve_enforcement_probability
            self.reproductive_metrics['reserve_enforced_actions' if enforced else 'reserve_unenforced_actions']+=1
            self._re_event('reserve_enforcement',pid=pid,group=group,enforced=enforced,mandate=public)
            if not enforced:public=0
        return max(own,public)

    def _dependent_care(self):
        c=self.config
        parents=self.living(adult=True);self.reproductive_rng.shuffle(parents)
        for p in parents:
            children=sorted((q for q in self.living() if q.age<c.maturity and p.pid in q.parents and q.society==p.society),key=lambda q:(q.food,q.pid))
            budget=(c.care_budget_high if self.reproductive_genomes[p.pid]['investment'] else c.care_budget_low)
            paid=0
            while children and paid<budget and p.food>2:
                needy=[q for q in children if q.food<2]
                if not needy: break
                child=min(needy,key=lambda q:(q.food,q.pid));p.food-=1;child.food+=1;paid+=1
                self._re_event('parental_care',pid=p.pid,child=child.pid,amount=1)
            self.reproductive_metrics['care_food']+=paid

    def close_kin(self,a,b):
        pa,pb=self.people[a],self.people[b]
        return a==b or a in pb.parents or b in pa.parents or bool(set(pa.parents)&set(pb.parents))

    def mate_status(self,pid):
        # Observable material stores, not genotype, ethnicity or sex.
        return self.people[pid].food

    def accepts_partner(self,actor,target):
        a,b=self.people[actor],self.people[target]
        if (not a.alive or not b.alive or a.age<self.config.maturity or b.age<self.config.maturity
            or a.society!=b.society or (not self.config.cross_group_mating and a.group!=b.group) or self.close_kin(actor,target)): return False
        if self.config.reproductive_roles=='complementary' and self.reproductive_roles[actor]==self.reproductive_roles[target]:return False
        return (not self.reproductive_genomes[actor]['status_choice'] or
                self.mate_status(target)+self.config.status_threshold>=self.mate_status(actor))

    def pair_limit(self,pid):
        return min(self.config.partnership_limit,1+self.reproductive_genomes[pid]['pair_capacity'])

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
            if any(self.people[pid].food<2+c.bond_maintenance_cost for pid in pair):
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
    def _sync_reproductive(self):
        if not self._re_ready or not self.config.reproductive_enabled:return
        for p in self.people.values():
            if p.pid not in self.reproductive_genomes:
                sources={k:self.reproductive_trait_rng.choice(p.parents) for k in REPRODUCTIVE_LOCI}
                inherited={k:self.reproductive_genomes[sources[k]][k] for k in REPRODUCTIVE_LOCI}
                genome=dict(inherited);mutations=[]
                for k,a in inherited.items():
                    self.reproductive_trait_ledger[k][f'birth_inherited_{a}']+=1
                    if self.reproductive_trait_rng.random()<self.config.reproductive_mutation:
                        genome[k]=1-a;mutations.append(k);self.reproductive_trait_ledger[k][f'mutation_{a}_to_{1-a}']+=1
                self.reproductive_genomes[p.pid]=genome;self._re_records[p.pid]=dict(genome);self.last_birth[p.pid]=-10000
                self.reproductive_roles[p.pid]=self.reproductive_role_rng.randrange(2);self._re_role_records[p.pid]=self.reproductive_roles[p.pid]
                self._observed_reserves[p.pid]=0
                for marker in self._re_origin_markers.values():marker['values'][p.pid]=marker['values'].get(sources[marker['locus']],0)
                self.reproductive_metrics['births']+=1;self.reproductive_metrics['mutations']+=len(mutations)
                self.reproductive_trait_events.append(dict(tick=self.tick,event='reproductive_birth',pid=p.pid,parents=list(p.parents),sources=sources,inherited=inherited,genome=dict(genome),mutations=mutations))
            if not p.alive and p.pid not in self._re_deaths:
                self._re_deaths.add(p.pid);self.reproductive_metrics['deaths']+=1
                for k,a in self.reproductive_genomes[p.pid].items():self.reproductive_trait_ledger[k][f'deaths_{a}']+=1
                self.reproductive_trait_events.append(dict(tick=max(self.tick,self._phase_tick),event='reproductive_death',pid=p.pid,genome=dict(self.reproductive_genomes[p.pid])))

    def _sync_identities(self):
        super()._sync_identities();self._sync_reproductive()

    def _kill(self,person,cause):
        super()._kill(person,cause);self._sync_reproductive()

    def introduce_reproductive_trait(self,pid,locus,value,label='focal'):
        self._validate_re_allele(locus,value)
        if not self.config.reproductive_enabled or self._re_in_step:raise ValueError('introduction requires enabled world between ticks')
        if type(pid) is not int or pid not in self.people or not self.people[pid].alive or self.people[pid].age<self.config.maturity:raise ValueError('introduction requires living adult')
        if not isinstance(label,str) or not label or label in self._re_origin_markers:raise ValueError('unique nonempty label required')
        old=self.reproductive_genomes[pid][locus]
        if old!=value:self.reproductive_trait_ledger[locus][f'intervention_{old}_to_{value}']+=1
        self.reproductive_genomes[pid][locus]=value;self._re_records[pid][locus]=value
        self._re_origin_markers[label]=dict(locus=locus,values={pid:1})
        p=self.people[pid]
        event=dict(tick=self.tick,pid=pid,label=label,locus=locus,old=old,new=value,neutral=old==value,
            group=p.group,society=p.society,offspring=p.offspring,matured_offspring=p.matured_offspring)
        self.reproductive_introductions.append(event)
        self.reproductive_trait_events.append(dict(event='reproductive_intervention',**event))
        self.reproductive_introduction_trajectories.extend(x for x in self._re_introduction_outcomes() if x['label']==label)
        self.check();return dict(event)

    def _re_introduction_outcomes(self):
        result=[]
        for intro in self.reproductive_introductions:
            marker=self._re_origin_markers[intro['label']];people=self.living();p=self.people[intro['pid']]
            carriers=[q for q in people if marker['values'].get(q.pid,0)]
            group=[q for q in people if q.group==intro['group']];society=[q for q in people if q.society==intro['society']]
            result.append(dict(label=intro['label'],locus=intro['locus'],tick=self.tick,initial_group=intro['group'],initial_society=intro['society'],
                population=len(people),origin_mass=len(carriers),origin_frequency=len(carriers)/len(people) if people else None,
                allele_frequency=sum(self.reproductive_genomes[q.pid][intro['locus']]==intro['new'] for q in people)/len(people) if people else None,
                mature_origin_mass=sum(q.age>=self.config.maturity for q in carriers),
                group_population=len(group),group_origin_mass=sum(marker['values'].get(q.pid,0) for q in group),
                society_population=len(society),society_origin_mass=sum(marker['values'].get(q.pid,0) for q in society),
                carrier_offspring=sum(q.offspring for q in carriers),carrier_matured_offspring=sum(q.matured_offspring for q in carriers),
                founder_survives=p.alive,founder_offspring=p.offspring-intro['offspring'],founder_matured_offspring=p.matured_offspring-intro['matured_offspring']))
        return result

    def _record_re_introductions(self):
        self.reproductive_introduction_trajectories=[r for r in self.reproductive_introduction_trajectories if r['tick']!=self.tick]
        self.reproductive_introduction_trajectories.extend(self._re_introduction_outcomes())

    def step(self):
        if not self.config.reproductive_enabled:return super().step()
        self._re_in_step=True
        try:
            super().step();self._sync_reproductive();self._record_re_introductions()
            self.reproductive_trajectories.append(dict(tick=self.tick,population=len(self.living()),
                mature_population=len(self.living(adult=True)),adult_role_counts={str(role):sum(self.reproductive_roles[p.pid]==role for p in self.living(adult=True)) for role in (0,1)},
                unpaired_adults=sum(not any(p.pid in pair for pair in self.pairs) for p in self.living(adult=True)),counts=self._re_counts(),biomass=[g['biomass'] for g in self.groups],
                minerals=list(self.minerals),active_capital=sum(x['active'] for x in self.capital),
                pairs=len(self.pairs),metrics=dict(self.reproductive_metrics)))
        finally:self._re_in_step=False
        self.check()

    def check(self):
        super().check()
        if not self._re_ready or not self.config.reproductive_enabled or self._re_in_step:return
        if set(self.reproductive_genomes)!=set(self.people) or set(self._re_records)!=set(self.people):raise RuntimeError('missing reproductive genome')
        if self.reproductive_roles!=self._re_role_records or set(self.reproductive_roles)!=set(self.people):raise RuntimeError('unaudited reproductive role change')
        for pid,genome in self.reproductive_genomes.items():
            if genome!=self._re_records[pid]:raise RuntimeError('unaudited reproductive genome change')
            if set(genome)!=set(REPRODUCTIVE_LOCI):raise RuntimeError('invalid reproductive genome')
            for k,a in genome.items():self._validate_re_allele(k,a)
        for k,counts in self._re_counts().items():
            e=self.reproductive_trait_ledger[k]
            for a in (0,1):
                expected=self.initial_reproductive_trait_counts[k][str(a)]+e[f'birth_inherited_{a}']+e[f'mutation_{1-a}_to_{a}']-e[f'mutation_{a}_to_{1-a}']-e[f'deaths_{a}']+e[f'intervention_{1-a}_to_{a}']-e[f'intervention_{a}_to_{1-a}']
                if counts[str(a)]!=expected:raise RuntimeError('reproductive allele ledger imbalance')
        if any(type(x) is not int or x<0 for x in self.minerals):raise RuntimeError('invalid mineral stock')
        active=sum(x['active'] for x in self.capital)
        if sum(self.minerals)+active+self.retired_capital!=self.initial_minerals:raise RuntimeError('mineral ledger imbalance')
        if self.reproductive_metrics['reserve_food_cost']!=self.outflows['reproductive_reserve']:raise RuntimeError('reserve food ledger imbalance')
        if self.reproductive_metrics['bond_food_cost']!=self.outflows['reproductive_bonds']:raise RuntimeError('bond food ledger imbalance')
        if self.reproductive_metrics['capital_food_cost']!=self.outflows['reproductive_capital']:raise RuntimeError('capital food ledger imbalance')
        if self.reproductive_metrics['births']!=sum(s['births'] for s in self.societies) or self.reproductive_metrics['deaths']!=sum(s['deaths'] for s in self.societies):raise RuntimeError('reproductive demographic imbalance')
        # Pairs may include a person who exited after reproduction; next matching phase dissolves it.
        if any(len(pair)!=2 or pair[0]>=pair[1] or self.close_kin(*pair) for pair in self.pairs):raise RuntimeError('invalid pair')

    def report(self):
        report=super().report()
        report.update(model='reproductive_resource_ecology_v0.10',reproductive_enabled=self.config.reproductive_enabled,
            reproductive_roles=dict(self.reproductive_roles),
            reproductive_adult_role_counts={str(role):sum(self.reproductive_roles[p.pid]==role for p in self.living(adult=True) if p.pid in self.reproductive_roles) for role in (0,1)},observed_reserves=dict(self._observed_reserves),
            reproductive_loci=list(REPRODUCTIVE_LOCI),initial_reproductive_trait_hash=self.initial_reproductive_trait_hash,
            initial_reproductive_genomes={pid:dict(g) for pid,g in self.initial_reproductive_genomes.items()},
            reproductive_genomes={pid:dict(g) for pid,g in self.reproductive_genomes.items()},
            initial_reproductive_trait_counts=self.initial_reproductive_trait_counts,
            reproductive_trait_counts=self._re_counts() if self.config.reproductive_enabled else self.initial_reproductive_trait_counts,
            reproductive_trait_ledger={k:dict(v) for k,v in self.reproductive_trait_ledger.items()},
            reproductive_metrics=dict(self.reproductive_metrics),reproductive_events=list(self.reproductive_events),
            reproductive_trait_events=list(self.reproductive_trait_events),reproductive_trajectories=list(self.reproductive_trajectories),
            reproductive_introductions=list(self.reproductive_introductions),reproductive_introduction_outcomes=self._re_introduction_outcomes(),
            reproductive_introduction_trajectories=list(self.reproductive_introduction_trajectories),
            pairs=[list(p) for p in sorted(self.pairs)],capital=[dict(x) for x in self.capital],
            mineral_ledger=dict(initial=self.initial_minerals,remaining=sum(self.minerals),stocks=list(self.minerals),
                active_capital=sum(x['active'] for x in self.capital),retired=self.retired_capital,balance=0))
        report['limits'].extend([
            'v0.10 default is symmetric abstract two-parent reproduction; optional complementary independent roles constrain role0 by cooldown and allow role1 multiple funded births, not calibrated human sex differences or gestation',
            'Pair capacity two is concurrent mutually accepted reproductive bonds, not legal bigamy; symmetric mode caps each parent at one birth per tick, complementary mode caps role0 only',
            'Status preference sees current food only; kin avoidance covers parent-child and siblings, not complete pedigree relatedness or ethnic labels',
            'Fertility, care, status choice, bond capacity and stewardship are independently inherited hypothetical binary strategies, not identified genes',
            'Renewable regrowth is stock dependent with integer flooring; zero and sub-unit-growth stocks are absorbing without inflow; finite minerals become depreciating harvest capital, never food',
            'Capital forecasts use a bounded heuristic; investment consumes food and minerals, boosts extraction capacity rather than biomass creation, and can accelerate depletion',
            'Political franchise governs public reserve and capital decisions; reserve enforcement costs food and succeeds with an exogenous probability per harvest, without a separate endogenous concealment/detection game',
            'Status threshold is signed: positive values tolerate downward material-status gaps, zero rejects downward matches, negative values require upward matches; homogeneous strict upward preference makes mutual matching impossible',
            'New-kernel matured offspring counts surviving the maturity-crossing tick; living mature origin mass is reported separately, and the disabled historical kernel retains its original crossing counter',
            'Forecasts extrapolate observed restraint and last cooperation, fixed adult pools and equal-resident public shadow claims; they are bounded heuristics, not realized allocations or perfect foresight',
            'Finite-horizon mutant origin survival is not an ESS certificate; exhaustible minerals preclude an eternal stationary positive-extraction strategy',
        ])
        return report


def run(seed=0,config=ReproductiveConfig(),regimes=REGIMES,initial_override=None,
        trait_override=None,social_trait_override=None,reproductive_trait_override=None):
    world=ReproductiveWorld(seed,config,regimes,initial_override,trait_override,social_trait_override,reproductive_trait_override)
    for _ in range(config.horizon):world.step()
    return world.report()
