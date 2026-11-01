"""Resource-funded, multilevel toy ecology, distinct from the v0.2 kernel.

Abstract inherited behavior bits are NOT human genes or ethnic classifications.
Food/biomass accounting is exact; behavioral, demographic and institutional rules
are hypotheses. Governance names select procedures, never production bonuses.
"""
from dataclasses import dataclass, asdict
import hashlib
import json
import math
from random import Random

REGIMES = ('neo_monarchy', 'resident_vote', 'hereditary')
STRATEGIES = ('C', 'F', 'D', 'E')
ECOLOGIES = {'abundant': (300, 500, 120), 'constrained': (60, 100, 20), 'scarce': (20, 50, 5)}

@dataclass(frozen=True)
class StressConfig:
    environment: str = 'constrained'
    horizon: int = 30
    groups_per_society: int = 2
    founders_per_group: int = 6
    defection_temptation: int = 2
    genetic_strength: float = .4
    genetic_mutation: float = .01
    cultural_learning: float = .05
    cultural_mutation: float = .01
    accountability: float = .5
    exit_probability: float = .05
    exit_cost: int = 2
    institutional_learning: float = .1
    institutional_mutation: float = 0.
    adoption_cost: int = 4
    ownership_horizon: float = .8
    monitoring_cost: int = 1
    initial_food: int = 6
    reproduction_cost: int = 4
    maturity: int = 2
    maximum_age: int = 12
    group_capacity: int = 24
    trace: bool = False

    def __post_init__(self):
        if self.environment not in ECOLOGIES:
            raise ValueError('unknown environment')
        for name in ('horizon','groups_per_society','founders_per_group','defection_temptation',
                     'reproduction_cost','maturity','maximum_age','group_capacity'):
            if type(getattr(self,name)) is not int or getattr(self,name)<1:
                raise ValueError(name+' must be a positive integer')
        for name in ('exit_cost','adoption_cost','monitoring_cost','initial_food'):
            if type(getattr(self,name)) is not int or getattr(self,name)<0:
                raise ValueError(name+' must be a nonnegative integer')
        for name in ('genetic_strength','genetic_mutation','cultural_learning','cultural_mutation',
                     'accountability','exit_probability','institutional_learning','institutional_mutation','ownership_horizon'):
            x=getattr(self,name)
            if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=1:
                raise ValueError(name+' must lie in [0,1]')
        if self.founders_per_group>self.group_capacity or self.maximum_age<=self.maturity+2:
            raise ValueError('invalid demographic capacity or ages')
        if self.reproduction_cost % 2:
            raise ValueError('reproduction cost must split equally between two parents')
        if type(self.trace) is not bool:
            raise ValueError('trace must be bool')

@dataclass
class Person:
    pid: int
    society: int
    group: int
    age: int
    gene: int
    culture: str
    tag: int
    food: int
    parents: tuple = ()
    alive: bool = True
    hunger: int = 0
    offspring: int = 0
    matured_offspring: int = 0
    nutrition: int = 2
    last_cooperated: bool = True

class StressWorld:
    def __init__(self, seed=0, config=StressConfig(), regimes=REGIMES, initial_override=None):
        if type(seed) is not int or seed<0 or len(regimes)!=3 or any(r not in REGIMES for r in regimes):
            raise ValueError('nonnegative integer seed and three supported regimes required')
        self.seed,self.config,self.rng=seed,config,Random(seed)
        self.tick=0
        self.people={}
        self.societies=[]
        self.groups=[]
        initial,capacity,growth=ECOLOGIES[config.environment]
        self.next_id=0
        for si,regime in enumerate(regimes):
            ss=dict(initial_regime=regime,regime=regime,bank=0,holdings={},controller=None,
                    births=0,deaths=0,matured=0,food_consumed=0,maintenance_need=0,
                    food_supply_generated=0,requested_harvest=0,extraction_shortfall=0,biomass_limited_actions=0,cooperative_actions=0,eligible_actions=0,
                    controller_turnovers=0,diversion=0,detected_diversion=0,diversion_opportunities=0,diversion_attempts=0,
                    institutional_adoptions=0,institutional_descendants=0,
                    institution_lineage=si,policy_counts={},migration_in=0,migration_out=0,
                    initial_population=config.groups_per_society*config.founders_per_group,
                    initial_biomass=initial*config.groups_per_society,
                    renewable_capacity=capacity*config.groups_per_society,
                    potential_regrowth_per_tick=growth*config.groups_per_society)
            self.societies.append(ss)
            for gi in range(config.groups_per_society):
                group=len(self.groups)
                self.groups.append(dict(society=si,biomass=initial,capacity=capacity,growth=growth,
                                        births=0,deaths=0,harvest=0,extinction_tick=None,
                                        cooperation_history=1.0))
                owner_indices=set(self.rng.sample(range(config.founders_per_group),min(2,config.founders_per_group)))
                first_pid=self.next_id
                for j in range(config.founders_per_group):
                    pid=self.next_id;self.next_id+=1
                    # Separate random draws: no tag-to-gene behavioral mapping.
                    self.people[pid]=Person(pid,si,group,config.maturity+j%3,self.rng.randrange(2),
                                            STRATEGIES[j%4],self.rng.randrange(4),config.initial_food)
                    ss['holdings'][pid]=2 if j in owner_indices else 0
                if ss['controller'] is None:
                    # Delegate distinct from owners where the founder set permits.
                    delegate_index=next((j for j in range(config.founders_per_group) if j not in owner_indices),0)
                    ss['controller']=first_pid+delegate_index
        self.initial_override = initial_override or {}
        if not isinstance(self.initial_override, dict) or set(self.initial_override)-{'gene','culture','flip_gene_ids'}:
            raise ValueError('unsupported initial override')
        if 'gene' in self.initial_override:
            if type(self.initial_override['gene']) is not int or self.initial_override['gene'] not in (0,1):raise ValueError('gene must be zero or one')
            for person in self.people.values():person.gene=self.initial_override['gene']
        if 'culture' in self.initial_override:
            if self.initial_override['culture'] not in STRATEGIES:raise ValueError('unknown culture')
            for person in self.people.values():person.culture=self.initial_override['culture']
        flips=self.initial_override.get('flip_gene_ids',[])
        if not isinstance(flips,(list,tuple)) or len(set(flips))!=len(flips) or any(type(pid) is not int or pid not in self.people for pid in flips):
            raise ValueError('flip_gene_ids must be distinct founder IDs')
        for pid in flips:self.people[pid].gene=1-self.people[pid].gene
        self.initial_genes={p.pid:p.gene for p in self.people.values()}
        self.initial_share_totals=[sum(s['holdings'].values()) for s in self.societies]
        self.initial_inventory=self.inventory()
        self.gene_events={'birth_inherited_0':0,'birth_inherited_1':0,'mutation_0_to_1':0,'mutation_1_to_0':0,'deaths_0':0,'deaths_1':0}
        self.growth_total=0
        self.outflows={name:0 for name in ('maintenance','effort','monitoring','reproduction','migration','institutional_adoption')}
        self.initial_state_hash=hashlib.sha256(json.dumps(dict(
            people=[asdict(p) for p in self.people.values()],groups=self.groups,
            food=[s['bank'] for s in self.societies],holdings=[s['holdings'] for s in self.societies]),sort_keys=True).encode()).hexdigest()
        self.rows=[]
        self.check()

    def living(self, society=None, group=None, adult=False):
        return [p for p in self.people.values() if p.alive and
                (society is None or p.society==society) and (group is None or p.group==group) and
                (not adult or p.age>=self.config.maturity)]

    def inventory(self):
        return sum(g['biomass'] for g in self.groups)+sum(s['bank'] for s in self.societies)+sum(p.food for p in self.people.values())

    def check(self):
        if any(type(p.food) is not int or p.food<0 for p in self.people.values()):raise RuntimeError('negative personal food')
        if any(s['bank']<0 for s in self.societies):raise RuntimeError('negative treasury')
        if any(not 0<=g['biomass']<=g['capacity'] for g in self.groups):raise RuntimeError('biomass outside capacity')
        if self.inventory()+sum(self.outflows.values()) != self.initial_inventory+self.growth_total:
            raise RuntimeError('biomass/food ledger imbalance')
        if any(len(self.living(group=i))>self.config.group_capacity for i in range(len(self.groups))):
            raise RuntimeError('group population capacity exceeded')
        if any(p.group<0 or p.group>=len(self.groups) or self.groups[p.group]['society']!=p.society for p in self.people.values()):raise RuntimeError('membership mismatch')
        if [sum(s['holdings'].values()) for s in self.societies]!=self.initial_share_totals:raise RuntimeError('share conservation failure')
        e=self.gene_events
        expected=sum(self.initial_genes.values())+e['birth_inherited_1']+e['mutation_0_to_1']-e['mutation_1_to_0']-e['deaths_1']
        if sum(p.gene for p in self.living())!=expected:raise RuntimeError('allele event identity violated')
        if any(p.gene not in (0,1) or p.culture not in STRATEGIES for p in self.people.values()):raise RuntimeError('invalid trait')

    def _transfer_estates(self):
        for si,s in enumerate(self.societies):
            for pid,shares in list(s['holdings'].items()):
                if shares and not self.people[pid].alive:
                    children=[p for p in self.living() if pid in p.parents]
                    heirs=children or self.living(society=si)
                    if heirs:
                        heir=min(heirs,key=lambda p:p.pid)
                        s['holdings'][heir.pid]=s['holdings'].get(heir.pid,0)+shares
                        s['holdings'][pid]=0

    def _choose_controller(self,si,force=False):
        s=self.societies[si];adults=self.living(society=si,adult=True)
        old=s['controller']
        if not adults:return
        if old is not None and self.people[old].alive and self.people[old].society==si and not force:return
        if s['regime']=='hereditary' and old is not None:
            descendants=[p for p in adults if old in p.parents]
            candidates=descendants or adults
        else:
            candidates=adults
        # All procedures share an observable prior contribution/nutrition score.
        best=max(candidates,key=lambda p:(int(p.last_cooperated),p.nutrition,p.age,-p.pid))
        if force and best.pid==old and len(candidates)>1:
            best=max((p for p in candidates if p.pid!=old),key=lambda p:(int(p.last_cooperated),p.nutrition,p.age,-p.pid))
        s['controller']=best.pid
        if old is not None and old!=best.pid:s['controller_turnovers']+=1

    def _allocations(self,si,policy,detected):
        s=self.societies[si];people=self.living(society=si)
        budget=s['bank']
        # Same reserve options available to every institution.
        reserve=budget//3 if policy.startswith('reserve') else 0
        budget-=reserve
        kind=policy.split('_')[-1]
        if kind=='contributors':eligible=[p for p in people if p.pid not in detected]
        elif kind=='owners':eligible=[p for p in self.living() if s['holdings'].get(p.pid,0)>0]
        else:eligible=people
        allocation={p.pid:0 for p in self.living()}
        if eligible:
            # Rotating tie order prevents permanent low-ID ration priority.
            eligible=sorted(eligible,key=lambda p:p.pid)
            offset=self.tick%len(eligible);eligible=eligible[offset:]+eligible[:offset]
            weights=[s['holdings'].get(p.pid,0) if kind=='owners' else 1 for p in eligible]
            total=sum(weights)
            if total:
                for p,w in zip(eligible,weights):allocation[p.pid]=budget*w//total
                remainder=budget-sum(allocation.values())
                for p in eligible[:remainder]:allocation[p.pid]+=1
        return allocation,reserve

    def _executive_accountability(self,si):
        s=self.societies[si];controller=s['controller']
        # Same executive temptation opportunity; removal power differs explicitly.
        ruler=self.people[controller]
        removable=s['regime']!='hereditary'
        potential=min(2,s['bank'])
        # Risk-neutral private incentive with shared continuation horizon.
        loss=self.config.accountability*(2+self.config.ownership_horizon*(2 if removable else 0))
        if potential:s['diversion_opportunities']+=1
        if potential>loss:
            s['diversion_attempts']+=1
            s['bank']-=potential;ruler.food+=potential;s['diversion']+=potential
            if self.rng.random()<self.config.accountability:
                penalty=min(ruler.food,potential+1);ruler.food-=penalty;s['bank']+=penalty
                s['detected_diversion']+=1
                if removable:self._choose_controller(si,force=True)

    def _govern(self,si,detected):
        s=self.societies[si];self._choose_controller(si)
        controller=s['controller']
        if controller is None or not self.people[controller].alive:return
        self._executive_accountability(si)

        policies=('spend_universal','spend_contributors','spend_owners','reserve_universal','reserve_contributors','reserve_owners')
        plans={name:self._allocations(si,name,detected) for name in policies}
        voters=self.living(society=si,adult=True)
        if s['regime']=='neo_monarchy':
            voters=[p for p in self.living(adult=True) if s['holdings'].get(p.pid,0)>0]
        elif s['regime']=='hereditary':voters=[self.people[controller]]
        votes={name:0 for name in policies}
        living_shares=sum(shares for pid,shares in s['holdings'].items() if self.people[pid].alive)
        for voter in voters:
            scores={}
            for name,(alloc,reserve) in plans.items():
                # Explicit common utility: saturating current nutrition, plus
                # private surplus and discounted reserve claim. Not a solved ROI.
                own=voter.food+alloc.get(voter.pid,0)
                nutrition=4*min(2,own)+max(0,own-2)
                family=sum(min(2,self.people[p].food+v) for p,v in alloc.items() if voter.pid in self.people[p].parents)
                share=s['holdings'].get(voter.pid,0)/living_shares if living_shares else 0
                retention=sum(min(2,p.food+alloc.get(p.pid,0)) for p in self.living(society=si))
                scores[name]=nutrition+family+self.config.ownership_horizon*(reserve*share+retention*share)
            choice=max(policies,key=lambda name:(scores[name],-policies.index(name)))
            votes[choice]+=s['holdings'].get(voter.pid,0) if s['regime']=='neo_monarchy' else 1
        selected=max(policies,key=lambda name:(votes[name],-policies.index(name)))
        s['policy_counts'][selected]=s['policy_counts'].get(selected,0)+1
        alloc,_=plans[selected]
        for pid,value in alloc.items():
            self.people[pid].food+=value;s['bank']-=value

    def _copy_institutions(self):
        """Costly rule copying using PREVIOUS tick nutrition; not ESS selection."""
        c,rng=self.config,self.rng
        # Optional cultural institutional copying, not society genetic reproduction.
        if self.tick%5==0 and c.institutional_learning:
            score=[sum(p.nutrition for p in self.living(society=i) if p.age>0)/max(1,sum(p.age>0 for p in self.living(society=i))) for i in range(3)]
            source=[s['regime'] for s in self.societies]
            lineages=[s['institution_lineage'] for s in self.societies]
            for si,s in enumerate(self.societies):
                better=[j for j in range(3) if score[j]>score[si] and source[j]!=source[si]]
                if self.living(society=si,adult=True) and better and s['bank']>=c.adoption_cost and rng.random()<c.institutional_learning:
                    model=rng.choice(better);s['bank']-=c.adoption_cost
                    self.outflows['institutional_adoption']+=c.adoption_cost
                    s['regime']=source[model]
                    if rng.random()<c.institutional_mutation:s['regime']=rng.choice(REGIMES)
                    s['institutional_adoptions']+=1;self.societies[model]['institutional_descendants']+=1
                    s['institution_lineage']=lineages[model]
                    self._choose_controller(si,force=True)

    def _can_work(self, person):
        """Work-capacity hook; baseline incapacity is unchanged."""
        return person.hunger < 2

    def step(self):
        c,rng=self.config,self.rng;self.tick+=1
        self._transfer_estates()
        detected={i:set() for i in range(3)}
        for gi,g in enumerate(self.groups):
            growth=min(g['growth'],g['capacity']-g['biomass']);g['biomass']+=growth;self.growth_total+=growth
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
                request=4 if cooperate else c.defection_temptation
                amount=min(g['biomass'],request)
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
        # Parents can support dependents from private stores as well as public aid.
        for child in self.living():
            if child.age>=c.maturity:continue
            for parent_id in child.parents:
                parent=self.people[parent_id]
                if not parent.alive or parent.society!=child.society:continue
                transfer=min(max(0,2-child.food),max(0,parent.food-2))
                parent.food-=transfer;child.food+=transfer
        # Maintenance, aging and deaths occur before new births.
        for p in list(self.living()):
            s=self.societies[p.society];g=self.groups[p.group]
            s['maintenance_need']+=2
            meal=min(2,p.food);p.food-=meal;p.nutrition=meal
            self.outflows['maintenance']+=meal;s['food_consumed']+=meal
            p.hunger=p.hunger+1 if meal<2 else 0
            p.age+=1
            if p.age==c.maturity:
                s['matured']+=1
                for parent in p.parents:self.people[parent].matured_offspring+=1
            if p.hunger>=3 or p.age>=c.maximum_age:
                p.alive=False;s['deaths']+=1;g['deaths']+=1
                self.gene_events['deaths_'+str(p.gene)]+=1
                s['bank']+=p.food;p.food=0
        # Two-parent resource-funded reproduction. No exogenous fertility bonus.
        for gi,g in enumerate(self.groups):
            eligible=[p for p in self.living(group=gi,adult=True) if p.nutrition==2 and p.food>=c.reproduction_cost//2]
            rng.shuffle(eligible)
            capacity=c.group_capacity-len(self.living(group=gi))
            for i in range(0,len(eligible)-1,2):
                if capacity<=0:break
                a,b=eligible[i:i+2]
                if rng.random()>=.35:continue
                each=c.reproduction_cost//2;a.food-=each;b.food-=each
                self.outflows['reproduction']+=c.reproduction_cost
                gene=rng.choice((a.gene,b.gene))
                self.gene_events['birth_inherited_'+str(gene)]+=1
                if rng.random()<c.genetic_mutation:
                    self.gene_events['mutation_'+str(gene)+'_to_'+str(1-gene)]+=1
                    gene=1-gene
                culture=rng.choice((a.culture,b.culture))
                if rng.random()<c.cultural_mutation:culture=rng.choice(tuple(x for x in STRATEGIES if x!=culture))
                pid=self.next_id;self.next_id+=1
                self.people[pid]=Person(pid,a.society,gi,0,gene,culture,rng.choice((a.tag,b.tag)),0,(a.pid,b.pid),nutrition=0)
                a.offspring+=1;b.offspring+=1;capacity-=1
                g['births']+=1;self.societies[a.society]['births']+=1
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

    def report(self):
        societies=[]
        for si,s in enumerate(self.societies):
            alive=self.living(society=si)
            row={k:v for k,v in s.items() if k!='holdings'}
            row.update(society=si,population=len(alive),offspring_matured=s['matured'],
                       cooperation_rate=s['cooperative_actions']/max(1,s['eligible_actions']),
                       genetic_cooperator_frequency=sum(p.gene for p in alive)/len(alive) if alive else None,
                       cultural_strategy_counts={x:sum(p.culture==x for p in alive) for x in STRATEGIES},
                       group_extinctions=sum(g['extinction_tick'] is not None for g in self.groups if g['society']==si),
                       harvest_need_ratio=s['food_supply_generated']/max(1,s['maintenance_need']))
            societies.append(row)
        return dict(model='multilevel_resource_stress_v0.4',seed=self.seed,config=asdict(self.config),
            initial_state_hash=self.initial_state_hash,initial_override=self.initial_override,initial_genes=self.initial_genes,societies=societies,groups=self.groups,
            individuals=[asdict(p) for p in self.people.values()],trace=self.rows,
            gene_events=dict(self.gene_events),initial_allele_ones=sum(self.initial_genes.values()),
            final_allele_ones=sum(p.gene for p in self.living()),final_population=len(self.living()),
            ledger=dict(initial=self.initial_inventory,renewable_input=self.growth_total,
                        remaining=self.inventory(),outflows=dict(self.outflows),balance=0),
            limits=['Standalone biomass/food model, not the previous mineral-energy kernel',
                    'Abstract inherited behavioral allele, not empirical human genetics',
                    'No empirical calibration or formal evolutionary-stability certificate',
                    'Institutional copying is costly cultural imitation, not society reproduction',
                    'Neo-monarchy is owner-voting/removable-executive approximation, not a solved capital market'])

def run(seed=0, config=StressConfig(), regimes=REGIMES, initial_override=None):
    world=StressWorld(seed,config,regimes,initial_override)
    for _ in range(config.horizon):world.step()
    return world.report()
