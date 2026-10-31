"""Opt-in, whole-adult-shift circular resource adapter for RecruitmentWorld.

An explicit controller supplies funded physical orders, not exogenous labor.
Historical engines and the disabled path are untouched. See docs/CIRCULAR_RESOURCE_MODEL.md.
"""
from collections import Counter, deque
from dataclasses import dataclass
from fractions import Fraction
from copy import deepcopy

from .recruitment_ecology import RecruitmentConfig, RecruitmentWorld
from .reproductive_ecology import ReproductiveWorld, REPRODUCTIVE_LOCI
from .circular_resources import (ResourceState, ResourceTechnology, ResourcePlan,
    begin_tick, end_tick, quote_plan, commit_plan, check_ledgers)


def exact_json(value):
    """Lossless JSON-safe reporting; integer rationals remain integers."""
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else f'{value.numerator}/{value.denominator}'
    if isinstance(value, dict):
        return {k: exact_json(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [exact_json(v) for v in value]
    return value


@dataclass(frozen=True)
class SitePlan:
    group: int
    resources: ResourcePlan
    workers: tuple = ()
    # None denotes this site's society bank, integer denotes a living resident.
    food_sources: tuple = ()  # ((pid_or_None, integer_food), ...)
    authorizers: tuple = ()  # explicit living private equipment owners consenting


@dataclass(frozen=True)
class CareAssignment:
    caregiver: int
    children: tuple


@dataclass(frozen=True)
class GovernanceAssignment:
    """Explicit whole shifts plus *incremental* consumed food, not wages.

    Ordinary two-unit adult meals remain inherited. This minimal activity has
    zero direct electricity/material inputs and no modeled effectiveness bonus;
    machinery still pays its separate exact resource recipes. Sources use the
    same consent/treasury contract as SitePlan, not autonomous taxing authority.
    """
    group: int
    workers: tuple
    food: int = 0
    food_sources: tuple = ()


@dataclass(frozen=True)
class TickPlan:
    sites: tuple = ()
    care: tuple = ()
    governance: tuple = ()


def recruitment_world(*args, circular_enabled=False, **kwargs):
    """Disabled means an actual legacy instance, with no extra state or RNG draws."""
    if type(circular_enabled) is not bool:
        raise ValueError('circular_enabled must be bool')
    if not circular_enabled:
        for name in ('technology', 'resource_states', 'resource_controller', 'governance_enabled'):
            if name in kwargs:
                raise ValueError(name + ' requires circular_enabled=True')
        return RecruitmentWorld(*args, **kwargs)
    return CircularRecruitmentWorld(*args, **kwargs)


class CircularRecruitmentWorld(RecruitmentWorld):
    """Explicit physical policy execution; no regime-specific recipe advantage.

    Each capable adult owns one indivisible shift. An industrial or care worker
    cannot harvest that tick. Meal maintenance remains inherited and incremental
    process food is separately charged. Decision-making is zero-time unless the
    opt-in controller explicitly pays GovernanceAssignment shifts/expenses.
    """
    def __init__(self, *args, technology=None, resource_states=None,
                 resource_controller=None, governance_enabled=False, **kwargs):
        if type(governance_enabled) is not bool:
            raise ValueError('governance_enabled must be bool')
        # No extra instance state at all on the historical disabled path.
        if governance_enabled:
            self.governance_enabled = True
        self._circular_ready = False
        super().__init__(*args, **kwargs)
        if not self.config.reproductive_enabled:
            raise ValueError('circular resources require reproductive_enabled')
        self.technology = technology or ResourceTechnology()
        if resource_states is None:
            resource_states = [ResourceState(virgin=Fraction(x)) for x in self.minerals]
        if len(resource_states) != len(self.groups):
            raise ValueError('one resource state per site required')
        self.resource_states = deepcopy(list(resource_states))
        self.resource_controller = resource_controller
        self.circular_events = []
        self.circular_reserved = set()
        self.circular_care = ()
        self.circular_bonus = {}
        self.outflows['circular_process'] = 0
        if governance_enabled:
            self.outflows['governance_activity'] = 0
            self.governance_assignments = ()
        self._circular_ready = True
        self._sync_material_view()
        self.check()

    def _eligible(self, p):
        return (p.alive and p.age >= self.config.maturity and p.hunger < 2
                and p.pid not in self._displaced and p.pid not in self._harvest_excluded)

    def _can_work(self, person):
        if getattr(self, '_circular_ready', False) and person.pid in self.circular_reserved:
            return False
        return super()._can_work(person)

    def _capital_units(self, pid, group):
        if not getattr(self, '_circular_ready', False):
            return super()._capital_units(pid, group)
        return self.circular_bonus.get(pid, 0)

    def _build_capital(self, group, owner):
        raise RuntimeError('circular capital requires a funded ResourcePlan')

    def _resource_planning(self):
        self.circular_reserved = set()
        self.circular_care = ()
        self.circular_bonus = {}
        if getattr(self, 'governance_enabled', False):
            self.governance_assignments = ()
        # Legacy reserve politics is not silently combined with explicit orders.
        self.state_reserves = [0 for _ in self.groups]
        for state in self.resource_states:
            begin_tick(state, self.technology, self.tick)
        plan = self.resource_controller(self) if self.resource_controller else TickPlan()
        if not isinstance(plan, TickPlan):
            raise ValueError('resource controller must return TickPlan')
        reason, quotes = self._quote_tick(plan)
        if getattr(self, 'governance_enabled', False):
            self.circular_events.append(dict(tick=self.tick, event='governance_request',
                accepted=reason is None, reason=reason,
                assignments=[dict(group=x.group, workers=list(x.workers), food=x.food)
                    for x in plan.governance if isinstance(x, GovernanceAssignment)]))
        if reason is not None:
            self.circular_events.append(dict(tick=self.tick, event='plan_rejected', reason=reason))
        else:
            self.circular_care = plan.care
            self.circular_reserved = {x.caregiver for x in plan.care}
            if getattr(self, 'governance_enabled', False):
                self.governance_assignments = plan.governance
                for assignment in plan.governance:
                    self.circular_reserved.update(assignment.workers)
                    for pid, amount in assignment.food_sources:
                        if pid is None:
                            si = self.groups[assignment.group]['society']
                            self.societies[si]['bank'] -= amount
                        else:
                            self.people[pid].food -= amount
                    self.outflows['governance_activity'] += assignment.food
                    self.circular_events.append(dict(tick=self.tick,
                        event='governance_committed', group=assignment.group,
                        workers=list(assignment.workers), reserved_shifts=len(assignment.workers),
                        food=assignment.food, food_sources=list(assignment.food_sources),
                        direct_energy=0, direct_material=0,
                        ordinary_meals='paid separately by inherited maintenance'))
            service_owners = {site.group: {e.id:e.owner for e in self.resource_states[site.group].equipment} for site, _ in quotes}
            for site, quote in quotes:
                state = self.resource_states[site.group]
                transition = commit_plan(state, site.resources, self.technology,
                    available_labor=len(site.workers), funded_food=quote.food)
                if not transition.accepted:
                    raise RuntimeError('preflighted resource transaction became infeasible')
                for pid, amount in site.food_sources:
                    if pid is None:
                        self.societies[self.groups[site.group]['society']]['bank'] -= amount
                    else:
                        self.people[pid].food -= amount
                self.outflows['circular_process'] += int(quote.food)
                self.circular_reserved.update(site.workers)
                self.circular_events.append(dict(tick=self.tick, event='plan_committed',
                    group=site.group, workers=list(site.workers),
                    energy=exact_json(quote.energy), labor=exact_json(quote.labor),
                    reserved_shifts=len(site.workers), unused_reserved_labor=exact_json(len(site.workers)-quote.labor),
                    food=int(quote.food)))
            for site, quote in quotes:
                self._allocate_service(site.group, quote.service, service_owners[site.group])
        for state in self.resource_states:
            end_tick(state, self.technology)
        self._sync_material_view()

    def _quote_tick(self, plan):
        """All-site preflight: conflicting food/worker claims reject the whole plan."""
        used=set(); private=Counter(); banks=Counter(); groups=set(); quotes=[]
        if plan.governance and not getattr(self, 'governance_enabled', False):
            return 'governance_disabled', []
        for assignment in plan.care:
            if not isinstance(assignment, CareAssignment): return 'invalid_care', []
            if not assignment.children: return 'empty_care', []
            p=self.people.get(assignment.caregiver)
            if p is None or not self._eligible(p) or p.pid in used: return 'care_labor', []
            if len(set(assignment.children)) != len(assignment.children): return 'duplicate_child', []
            for child in assignment.children:
                q=self.people.get(child)
                if q is None or not q.alive or q.age>=self.config.maturity or p.pid not in q.parents or q.society!=p.society:
                    return 'care_access', []
            used.add(p.pid)
        governance_groups=set()
        for assignment in plan.governance:
            if not isinstance(assignment, GovernanceAssignment): return 'invalid_governance', []
            gi=assignment.group
            if type(gi) is not int or not 0<=gi<len(self.groups) or gi in governance_groups:
                return 'invalid_governance_site', []
            governance_groups.add(gi); si=self.groups[gi]['society']
            if not assignment.workers: return 'empty_governance', []
            for pid in assignment.workers:
                p=self.people.get(pid)
                if type(pid) is not int or p is None or p.group!=gi or not self._eligible(p) or pid in used:
                    return 'governance_labor', []
                used.add(pid)
            if type(assignment.food) is not int or assignment.food<0:
                return 'invalid_governance_food', []
            food=0
            for pid,amount in assignment.food_sources:
                if type(amount) is not int or amount<0: return 'invalid_food', []
                food+=amount
                if pid is None: banks[si]+=amount
                else:
                    p=self.people.get(pid)
                    if type(pid) is not int or p is None or not p.alive or p.society!=si:
                        return 'food_access', []
                    private[pid]+=amount
            if food!=assignment.food: return 'exact_governance_food_funding_required', []
        for site in sorted(plan.sites, key=lambda x:x.group):
            gi=site.group
            if type(gi) is not int or not 0<=gi<len(self.groups) or gi in groups: return 'invalid_site', []
            groups.add(gi); si=self.groups[gi]['society']
            equipment={e.id:e for e in self.resource_states[gi].equipment}
            for owner in site.authorizers:
                p=self.people.get(owner)
                if p is None or not p.alive or p.group!=gi: return 'invalid_authorizer', []
            for order in site.resources.orders:
                if order.operation=='build' and order.owner is not None:
                    p=self.people.get(order.owner)
                    if p is None or not p.alive or p.group!=gi or order.owner not in site.authorizers:
                        return 'build_owner_access', []
                if order.equipment_id in equipment:
                    owner=equipment[order.equipment_id].owner
                    if owner is not None and owner not in site.authorizers:
                        return 'equipment_access', []
            for pid in site.workers:
                p=self.people.get(pid)
                if p is None or p.group!=gi or not self._eligible(p) or pid in used: return 'industrial_labor', []
                used.add(pid)
            food=0
            for pid,amount in site.food_sources:
                if type(amount) is not int or amount<0: return 'invalid_food', []
                food+=amount
                if pid is None: banks[si]+=amount
                else:
                    p=self.people.get(pid)
                    if p is None or not p.alive or p.society!=si: return 'food_access', []
                    private[pid]+=amount
            quote=quote_plan(self.resource_states[gi],site.resources,self.technology,
                available_labor=len(site.workers),funded_food=food)
            if not quote.accepted: return quote.reason, []
            if quote.food != food or quote.food.denominator!=1: return 'exact_integer_food_funding_required', []
            quotes.append((site,quote))
        if any(self.people[pid].food<amount+2 for pid,amount in private.items()): return 'private_food', []
        if any(self.societies[si]['bank']<amount for si,amount in banks.items()): return 'bank_food', []
        return None,quotes

    def _allocate_service(self, group, service, owners):
        """Finite paid tokens, private-owner access; public rotating PID allocation."""
        state=self.resource_states[group]
        eligible=[p.pid for p in sorted(self.living(group=group,adult=True),key=lambda p:p.pid)
                  if self._eligible(p) and p.pid not in self.circular_reserved]
        if eligible:
            offset=self.tick%len(eligible); eligible=eligible[offset:]+eligible[:offset]
        allocated=0
        for eid,tokens in sorted(service.items()):
            owner=owners[eid]
            candidates=eligible if owner is None else [pid for pid in eligible if pid==owner]
            for _ in range(int(tokens)):
                candidates=[pid for pid in candidates if self.circular_bonus.get(pid,0)<self.config.capital_limit]
                if not candidates: break
                pid=min(candidates,key=lambda pid:(self.circular_bonus.get(pid,0),candidates.index(pid)))
                self.circular_bonus[pid]=self.circular_bonus.get(pid,0)+1;allocated+=1
        self.circular_events.append(dict(tick=self.tick,event='service_allocation',group=group,
            paid=sum(service.values()),allocated=allocated,unused=sum(service.values())-allocated))

    def _dependent_care(self):
        for assignment in self.circular_care:
            p=self.people[assignment.caregiver]
            if not p.alive: continue
            budget=self.config.care_budget_high if self.reproductive_genomes[p.pid]['investment'] else self.config.care_budget_low
            paid=0
            while paid<budget and p.food>2:
                children=[self.people[pid] for pid in assignment.children
                          if self.people[pid].alive and self.people[pid].food<2]
                if not children: break
                child=min(children,key=lambda q:(q.food,q.pid));p.food-=1;child.food+=1;paid+=1
                self._re_event('parental_care',pid=p.pid,child=child.pid,amount=1)
            self.reproductive_metrics['care_food']+=paid

    def resource_forecast(self, group, horizon, state_reserve=0, extra_owner=False):
        if not getattr(self, '_circular_ready', False):
            return super().resource_forecast(group,horizon,state_reserve,extra_owner)
        if type(horizon) is not int or horizon<0: raise ValueError('invalid horizon')
        # No fabricated future industry plans: only already-paid current service.
        # Future base harvest assumes the current capable adult set persists.
        g=self.groups[group];stock=g['biomass'];total=public=0;individual={}
        adults=[p for p in sorted(self.living(group=group,adult=True),key=lambda p:p.pid)
                if self._eligible(p) and p.pid not in self.circular_reserved]
        for offset in range(horizon):
            stock+=min(g['growth'],g['capacity']-stock,int(stock*Fraction(str(self.config.renewable_regrowth_fraction))))
            for p in adults:
                bonus=self.circular_bonus.get(p.pid,0) if offset==0 else 0
                request=(4 if p.last_cooperated else self.config.defection_temptation)+bonus
                amount=min(max(0,stock-max(self._observed_reserves.get(p.pid,0),state_reserve)),request)
                stock-=amount;net=amount-min(1,amount);total+=net
                if p.last_cooperated: public+=net
                else: individual[p.pid]=individual.get(p.pid,0)+net
        return dict(harvest=total,stock=stock,individual=individual,public=public)

    def _sync_material_view(self):
        # Exact diagnostic views only; never fed back into physical accounting.
        self.minerals=[s.virgin for s in self.resource_states]
        self.capital=[dict(group=gi,owner=e.owner,built=e.built,expires=e.expires,
                          active=e.built<self.tick<=e.expires,mass=e.mass,equipment_id=e.id)
                      for gi,s in enumerate(self.resource_states) for e in s.equipment]

    def check(self):
        if not getattr(self,'_circular_ready',False): return super().check()
        # Same inherited social/food validators, with the obsolete reproductive
        # integer-mineral equation replaced, not temporarily spoofed or rounded.
        super(ReproductiveWorld,self).check()
        for state in self.resource_states: check_ledgers(state)
        if getattr(self, 'governance_enabled', False):
            if self.outflows['governance_activity'] != sum(
                    e['food'] for e in self.circular_events if e['event']=='governance_committed'):
                raise RuntimeError('governance food ledger imbalance')
        if not self._re_ready or self._re_in_step: return
        if set(self.reproductive_genomes)!=set(self.people) or set(self._re_records)!=set(self.people): raise RuntimeError('missing reproductive genome')
        if self.reproductive_roles!=self._re_role_records or set(self.reproductive_roles)!=set(self.people): raise RuntimeError('unaudited reproductive role change')
        for pid,genome in self.reproductive_genomes.items():
            if genome!=self._re_records[pid]: raise RuntimeError('unaudited reproductive genome change')
            if set(genome)!=set(REPRODUCTIVE_LOCI): raise RuntimeError('invalid reproductive genome')
            for k,a in genome.items(): self._validate_re_allele(k,a)
        for k,counts in self._re_counts().items():
            e=self.reproductive_trait_ledger[k]
            for a in (0,1):
                expected=self.initial_reproductive_trait_counts[k][str(a)]+e[f'birth_inherited_{a}']+e[f'mutation_{1-a}_to_{a}']-e[f'mutation_{a}_to_{1-a}']-e[f'deaths_{a}']+e[f'intervention_{1-a}_to_{a}']-e[f'intervention_{a}_to_{1-a}']
                if counts[str(a)]!=expected: raise RuntimeError('reproductive allele ledger imbalance')
        for metric,bucket in (('reserve_food_cost','reproductive_reserve'),('bond_food_cost','reproductive_bonds'),('capital_food_cost','reproductive_capital')):
            if self.reproductive_metrics[metric]!=self.outflows[bucket]: raise RuntimeError('reproductive food ledger imbalance')
        if self.reproductive_metrics['births']!=sum(s['births'] for s in self.societies) or self.reproductive_metrics['deaths']!=sum(s['deaths'] for s in self.societies): raise RuntimeError('reproductive demographic imbalance')
        if any(len(pair)!=2 or pair[0]>=pair[1] or self.close_kin(*pair) for pair in self.pairs): raise RuntimeError('invalid pair')

    def _lineage_success(self):
        """Read-only initial-population pedigree shares, not genetic relatedness.

        Every initially present person is an ancestry boundary root, even when
        their historical parents are also initial people. Validate those links
        for kinship consistency but do not propagate them across the boundary.
        Only post-initial births inherit ancestry shares. No PID-order assumption.
        """
        roots=set(self.initial_genomes)
        if not roots.issubset(self.people):
            raise ValueError('initial ancestry root missing from people')
        children={pid:[] for pid in self.people}
        indegree={}
        for pid,person in self.people.items():
            parents=person.parents
            if parents and (len(parents)!=2 or len(set(parents))!=2):
                raise ValueError('pedigree requires two distinct parents')
            if not parents and pid not in roots:
                raise ValueError('post-initial person missing parents')
            if any(parent not in self.people for parent in parents):
                raise ValueError('pedigree parent missing from people')
            indegree[pid]=len(parents)
            for parent in parents: children[parent].append(pid)
        ready=deque(pid for pid in self.people if indegree[pid]==0)
        ancestry={}
        while ready:
            pid=ready.popleft()
            if pid in roots:
                ancestry[pid]={pid:1.}
            else:
                shares={}
                for parent in self.people[pid].parents:
                    for founder,share in ancestry[parent].items():
                        shares[founder]=shares.get(founder,0.)+.5*share
                ancestry[pid]=shares
            for child in children[pid]:
                indegree[child]-=1
                if indegree[child]==0: ready.append(child)
        if len(ancestry)!=len(self.people):
            raise ValueError('pedigree contains a cycle')
        return [dict(pid=pid, initial_group=self.initial_membership[pid]['group'],
                     initial_society=self.initial_membership[pid]['society'],
                     initial_ideology=self.initial_membership[pid]['ideology'],
                     alive=self.people[pid].alive, food=self.people[pid].food,
                     offspring=self.people[pid].offspring, matured_offspring=self.people[pid].matured_offspring,
                     descendant_share=sum(ancestry[p.pid].get(pid,0.) for p in self.living() if p.pid!=pid))
                for pid in self.initial_genomes]

    def report(self):
        result=super().report()
        if not getattr(self,'_circular_ready',False): return result
        result['model']='circular_recruitment_v0.14'
        result['lineage_ancestry_boundary']=dict(
            schema='initial-population-pedigree-shares/v1',
            roots='all initial_genomes IDs',
            historical_initial_parent_links='retained for kin behavior and validated, not propagated across the ancestry boundary',
            post_initial_births='one half of each parent ancestry share',
            interpretation='pedigree-origin contribution relative to initialization, not genetic relatedness or linked-locus ancestry')
        result['mineral_ledger']=dict(schema='replaced_by_circular_material_ledger',
            note='Legacy virgin+active-count+retired-count equation does not apply.')
        result['circular_resources']=[s.report() for s in self.resource_states]
        result['circular_events']=deepcopy(self.circular_events)
        tech=self.technology
        result['circular_technology']={name:exact_json(getattr(tech,name)) for name in (
            'delivered_energy','storage_capacity','refine_yield','recycle_yield',
            'collection_yield','loss_to_inaccessible','equipment_mass','lifetime','service_per_equipment')}
        result['circular_technology']['recipes']={op:{name:exact_json(getattr(recipe,name))
            for name in ('energy','labor','food','capacity')} for op,recipe in tech.recipes.items()}
        result['limits']=[x for x in result['limits'] if not x.startswith(('Renewable regrowth','Capital forecasts','Political franchise governs public reserve','Finite-horizon mutant origin survival'))]
        result['limits'].extend([
            'Constant DELIVERED renewable electricity; external generating equipment and stellar evolution excluded. Industrial chemical energy differences are unmodeled.',
            'Exact material conservation is separate from the inherited open biomass/food ledger and integer-floor ecological growth.',
            'Explicit controller plans authorize resource actions; no regime-specific autonomous industry optimizer or governance ranking is implemented.',
            'Whole-tick industrial and caregiver labor displaces harvest. Governance decision time is idealized as zero; no hidden industrial labor endowment.',
            'No prospective free-capital forecast: only currently paid finite service, and current capable adults; no net-return or perfect-foresight claim.',
            'Care requires explicit caregiver assignments. Unassigned care is not performed; food distribution through ordinary governance remains inherited.',
        ])
        if getattr(self, 'governance_enabled', False):
            receipts=[e for e in self.circular_events if e['event']=='governance_committed']
            result['model']='funded_governance_recruitment_v0.16'
            result['governance_ledger']=dict(schema='institutional-lab/funded-governance/v1',
                activity_food_consumed=self.outflows['governance_activity'],
                funded_worker_shifts=sum(e['reserved_shifts'] for e in receipts),
                direct_energy_consumed=0, direct_material_consumed=0,
                ordinary_meals='already in inherited maintenance, not charged again',
                effectiveness='none modeled; an overhead feasibility reservation only',
                atomicity='all care, governance and industrial plans commit together or all reject',
                balance=0)
            result['limits']=[x for x in result['limits'] if not x.startswith('Whole-tick industrial and caregiver labor')]
            result['limits'].append('Whole-tick governance, industry and care shifts are disjoint and displace harvest. Governance activity food is additional consumption, not a wage or distribution; direct governance energy/material costs are explicitly zero. No administrative effectiveness, political incentive or owner-return claim is implemented.')
        return exact_json(result)
