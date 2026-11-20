"""Opt-in neutral finite institutional substrate, not an institutional contest.

Historical engines are not edited. New basic allocation, birth grants, claims,
settlement and exit are explicit enabled-path changes requiring their own audit.
"""
from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass, replace
from fractions import Fraction as F

from .circular_recruitment import CircularRecruitmentWorld, TickPlan, exact_json
from .multilevel import Person, STRATEGIES
from .claims_finance import FinanceMixin
from .household_migration import MigrationMixin


@dataclass(frozen=True)
class MechanismConfig:
    global_birth_ceiling: int | None = 72
    liquidity_reserve: int = 4
    birth_allowance_per_opportunity: int = 4
    exit_enabled: bool = False
    audit_effective: bool = True
    rebates: tuple = (0, 0, 0)
    admission_horizon: int = 1
    movement_fee_per_adult: int = 1
    owner_exit_restriction_enabled: bool = False

    def __post_init__(self):
        if self.global_birth_ceiling is not None and (type(self.global_birth_ceiling) is not int or self.global_birth_ceiling < 1):
            raise ValueError('global_birth_ceiling must be positive integer or None')
        if type(self.liquidity_reserve) is not int or self.liquidity_reserve < 4:
            raise ValueError('at least four real food of next-opening reserve required')
        if self.birth_allowance_per_opportunity != 4 or type(self.birth_allowance_per_opportunity) is not int:
            raise ValueError('this substrate implements the declared four-unit ordinary birth allowance')
        if any(type(x) is not bool for x in (self.exit_enabled, self.audit_effective, self.owner_exit_restriction_enabled)):
            raise ValueError('mechanism switches must be bool')
        if len(self.rebates) != 3 or any(type(x) is not int or x not in (0, 1, 2) for x in self.rebates):
            raise ValueError('three common menu rebates required')
        if type(self.movement_fee_per_adult) is not int or self.movement_fee_per_adult < 0:
            raise ValueError('movement_fee_per_adult must be a nonnegative integer')
        if self.admission_horizon != 1:
            raise ValueError('only declared one-tick nonrecursive admission is implemented')


def institutional_world(*args, mechanisms_enabled=False, mechanism_config=None, **kwargs):
    """Disabled returns the actual old class, with no new state or random draws."""
    if type(mechanisms_enabled) is not bool:
        raise ValueError('mechanisms_enabled must be bool')
    if not mechanisms_enabled:
        if mechanism_config is not None:
            raise ValueError('mechanism_config requires mechanisms_enabled')
        return CircularRecruitmentWorld(*args, **kwargs)
    return InstitutionalMechanismWorld(*args, mechanism_config=mechanism_config, **kwargs)


class InstitutionalMechanismWorld(FinanceMixin, MigrationMixin, CircularRecruitmentWorld):
    def __init__(self, *args, mechanism_config=None, **kwargs):
        self._mechanisms_ready = False
        super().__init__(*args, **kwargs)
        self._initialize_mechanisms(mechanism_config or MechanismConfig())

    @classmethod
    def from_initialized_circular(cls, world, mechanism_config=None):
        """Copy a tick-zero fixture, never alter an already running world/technology."""
        if type(world) is not CircularRecruitmentWorld or world.tick != 0:
            raise ValueError('requires a tick-zero actual CircularRecruitmentWorld')
        result = cls.__new__(cls)
        # ResourceTechnology is immutable and contains an unpicklable mappingproxy.
        result.__dict__ = deepcopy({k: v for k, v in world.__dict__.items() if k != 'technology'})
        result.technology = world.technology
        result._mechanisms_ready = False
        result._initialize_mechanisms(mechanism_config or MechanismConfig())
        return result

    def _initialize_mechanisms(self, config):
        if not isinstance(config, MechanismConfig):
            raise ValueError('MechanismConfig required')
        c = self.config
        if len(self.groups) != 3 or any(g['society'] != i for i, g in enumerate(self.groups)):
            raise ValueError('one site per jurisdiction required')
        if not getattr(self, 'governance_enabled', False):
            raise ValueError('funded governance extension required')
        if c.exit_probability or c.institutional_learning or c.institutional_mutation or c.monitoring_cost:
            raise ValueError('legacy exit/copying/monitoring must be disabled explicitly')
        if c.conflict_enabled or c.resistance_enabled or c.social_genetics_enabled:
            raise ValueError('this bounded mechanism excludes conflict/resistance/social-genetic layers')
        if c.genetic_strength or c.cultural_learning or c.cultural_mutation or any(p.culture!='C' for p in self.living()):
            raise ValueError('current neutral surplus allowance assumes fixed cooperation; private defection needs separate revenue attribution')
        if c.reproduction_cost != 4 or c.investment_endowment or c.bond_maintenance_cost or c.bond_reserve_food:
            raise ValueError('requires declared cost4, zero endowment/bond-cost/bond-reserve birth mechanism')
        if any(self.pair_limit(p.pid) != 1 for p in self.living(adult=True)):
            raise ValueError('birth allowance audit requires one pair per parent')
        if config.global_birth_ceiling is not None and len(self.living()) > config.global_birth_ceiling:
            raise ValueError('initial population exceeds declared ceiling')
        self.mechanism_config = config
        self.mechanism_events = []
        self.operating_budgets = [0,0,0]
        self._last_surplus_accrual_tick = -1
        self.observations = []
        self._personal_flows = []
        self._tick_person_context = {}
        self._tick_start_food = {}
        self._postcare = {}
        self._tick_consumption = {}
        self._opening_plan = None
        self._harvest_logged_tick = -1
        self._birth_allowances = []
        self.executives = [None] * 3
        self.pending_removals = {}
        self.mechanism_actions = [dict(rebate=r, divert=False) for r in config.rebates]
        self._physical_controller = self.resource_controller
        self.resource_controller = bank_first_controller
        self.initialize_claims()
        self._mechanisms_ready = True
        self._apply_executive_transitions(0)
        self.check()

    def _mevent(self, event, **fields):
        entry = dict(tick=self.tick, event=event, **fields)
        self.mechanism_events.append(entry)
        return entry

    def _pflow(self, pid, kind, credit=0, debit=0, **metadata):
        if any(type(x) is not int or x < 0 for x in (credit, debit)):
            raise ValueError('personal food flow must be nonnegative integer')
        row = dict(tick=self.tick, pid=pid, kind=kind, credit=credit, debit=debit, **metadata)
        self._personal_flows.append(row)
        self._mevent('personal_food_flow', **{k:v for k,v in row.items() if k!='tick'})
        if debit and kind in ('opening_industry', 'opening_governance'):
            issuer=metadata['group']
            claims = [dict(group=book.group, slot_id=slot.slot_id, fraction=slot.fraction)
                      for book in self.claim_books if book.group==issuer
                      for slot in book.slots if slot.beneficiary == pid]
            self._mevent('financing_contribution',pid=pid,amount=debit,funding_kind=kind,
                         group=issuer,claimant_in_issuer=bool(claims))
            if claims:
                self._mevent('claimant_cost', pid=pid, amount=debit, funding_kind=kind,
                             group=issuer, claims=claims)
        if debit and kind=='migration_cost':
            origin=metadata['origin']
            before=self.operating_budgets[origin]
            self.operating_budgets[origin]-=debit
            self._mevent('resource_surplus_cost',group=origin,amount=debit,
                         source='actual_post_settlement_movement',budget_before=before,
                         budget_after=self.operating_budgets[origin])
        return row

    def _transfer_food(self, group, pid, amount, kind, **metadata):
        if type(amount) is not int or amount < 0:
            raise ValueError('integer transfer required')
        if pid not in self.people or not self.people[pid].alive:
            raise ValueError('living transfer beneficiary required')
        if self.societies[group]['bank'] < amount:
            raise ValueError('unfunded transfer')
        details=dict(metadata)
        destination=self.people[pid].group
        if details.get('destination_group',destination)!=destination or details.get('transfer_cost',0)!=0:
            raise ValueError('this common cross-site transfer has actual destination and zero declared carrying cost')
        details.update(destination_group=destination,transfer_cost=0)
        self.societies[group]['bank'] -= amount
        self.people[pid].food += amount
        self._pflow(pid, kind, credit=amount, group=group, **details)
        self._mevent(kind, group=group, pid=pid, amount=amount, **details)

    def inventory(self):
        total = super().inventory()
        return total + sum(sum(pool.values()) for pool in getattr(self, 'claim_escrow', ()))

    def check(self):
        super().check()
        if not getattr(self, '_mechanisms_ready', False):
            return
        self.check_claims()
        for gi,budget in enumerate(self.operating_budgets):
            if type(budget) is not int:raise RuntimeError('signed physical-surplus allowance must be integer')
            expected=sum(e['delta'] for e in self.mechanism_events if e['event']=='resource_surplus_accrual' and e['group']==gi)
            expected-=sum(e.get('budget_allocated',0) for e in self.mechanism_events if e['event']=='residual_settlement' and e['group']==gi)
            expected-=sum(e['amount'] for e in self.mechanism_events if e['event']=='resource_surplus_cost' and e['group']==gi)
            if budget!=expected:raise RuntimeError('signed physical-surplus allowance ledger imbalance')
        ceiling = self.mechanism_config.global_birth_ceiling
        if ceiling is not None and len(self.living()) > ceiling:
            raise RuntimeError('ordinary birth ceiling violated')

    def _transfer_estates(self):
        if not getattr(self, '_mechanisms_ready', False):
            return super()._transfer_estates()
        # Inherited physical death-food→bank transfer remains inside normal step.
        # Legacy holdings/automatic private-estate fiction is not the claim system.

    def _copy_institutions(self):
        if not getattr(self, '_mechanisms_ready', False):
            return super()._copy_institutions()
        # Transmission is OFF, not an unfunded automatic political replacement.

    def set_actions(self, actions):
        if len(actions) != 3:
            raise ValueError('one common-menu action per site required')
        values=[]
        for action in actions:
            if not {'rebate','divert'} <= set(action) or set(action)-{'rebate','divert','divert_actor','restrict_exit'} or type(action['rebate']) is not int or action['rebate'] not in (0,1,2) or type(action['divert']) is not bool:
                raise ValueError('action must be rebate0/1/2 and bool divert')
            if 'divert_actor' in action and action['divert_actor'] is not None and (type(action['divert_actor']) is not int or action['divert_actor'] not in self.people):
                raise ValueError('divert_actor must be a known original person or None')
            if 'restrict_exit' in action and type(action['restrict_exit']) is not bool:
                raise ValueError('restrict_exit must be bool')
            if action.get('restrict_exit', False) and not self.mechanism_config.owner_exit_restriction_enabled:
                raise ValueError('owner exit restriction extension is disabled')
            values.append(dict(action))
        self.mechanism_actions=values

    def exit_barrier_active(self, group):
        """Only this tick's paid, atomic committed incremental assignment blocks."""
        return any(e['tick']==self.tick and e['event']=='exit_barrier_committed'
                   and e['group']==group for e in self.mechanism_events)

    def governance_funded(self, group):
        return any(e['tick']==self.tick and e['event']=='governance_committed' and
                   e['group']==group and e['reserved_shifts']>=1 and e['food']>=2
                   for e in self.circular_events)

    def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
        return candidates[(upcoming_tick+group)%len(candidates)] if candidates else None

    def _apply_executive_transitions(self, upcoming_tick):
        for gi in range(3):
            old = self.executives[gi]
            pending = self.pending_removals.get(gi)
            due = pending is not None and pending['effective_tick'] <= upcoming_tick
            invalid = old is None or not self.people[old].alive or self.people[old].group != gi
            if not (due or invalid):
                continue
            candidates=sorted((p.pid for p in self.living(group=gi,adult=True) if self._eligible(p)))
            if due:
                candidates=[pid for pid in candidates if pid!=pending['pid']]
            replacement=self._select_executive_replacement(gi, old, tuple(candidates), upcoming_tick)
            if replacement is not None and replacement not in candidates:
                raise ValueError("replacement must belong to the eligible candidate list")
            self.executives[gi]=replacement
            if due:
                del self.pending_removals[gi]
            self._mevent('executive_transition',group=gi,old=old,new=replacement,
                         effective_tick=upcoming_tick,reason='funded_detection_removal' if due else 'vacancy')

    def _resource_planning(self):
        if hasattr(self, '_exit_barrier_quotes'):
            self._exit_barrier_quotes = {}
        start=len(self.circular_events)
        super()._resource_planning()
        committed={e['group'] for e in self.circular_events[start:] if e['event']=='plan_committed'}
        governance={e['group'] for e in self.circular_events[start:] if e['event']=='governance_committed'}
        plan=self._opening_plan
        if plan is None:
            return
        for gi, worker in getattr(self, '_exit_barrier_quotes', {}).items():
            receipt = next((e for e in self.circular_events[start:]
                            if e['event']=='governance_committed' and e['group']==gi), None)
            if receipt is not None and worker in receipt['workers']:
                self._mevent('exit_barrier_committed', group=gi, worker=worker,
                             incremental_food=1, incremental_labor=1,
                             funding='actual_bank_food', direct_energy=0, direct_material=0)
        for entries, accepted, kind in ((plan.sites,committed,'opening_industry'),
                                       (plan.governance,governance,'opening_governance')):
            for entry in entries:
                if entry.group not in accepted:
                    continue
                for pid,amount in entry.food_sources:
                    if pid is not None:
                        self._pflow(pid,kind,debit=amount,group=entry.group)
                    self._mevent('opening_payment',group=entry.group,pid=pid,amount=amount,kind=kind)

    def _log_harvest_flows(self):
        if self._harvest_logged_tick==self.tick:
            return
        for e in self.reproductive_events[self._tick_re_start:]:
            if e['event']=='harvest' and not self.people[e['pid']].last_cooperated:
                self._pflow(e['pid'],'private_harvest',credit=e['amount']-min(1,e['amount']),group=e['group'])
        self._harvest_logged_tick=self.tick

    def _govern(self, si, detected):
        if not getattr(self, '_mechanisms_ready', False):
            return super()._govern(si,detected)
        self._log_harvest_flows()
        members=sorted(self.living(society=si),key=lambda p:p.pid)
        if members:
            offset=(self.tick+si)%len(members);members=members[offset:]+members[:offset]
        # Each actual transfer fills only a meal shortfall. No fictitious second bill.
        while self.societies[si]['bank'] and any(p.food<2 for p in members):
            for p in members:
                if p.food<2 and self.societies[si]['bank']:
                    self._transfer_food(si,p.pid,1,'basic_meal_allocation')
        self._mevent('basic_allocation',group=si,unfunded_meal_shortfall=sum(max(0,2-p.food) for p in members),
                     bank_after=self.societies[si]['bank'])

    def _dependent_care(self):
        start=len(self.reproductive_events)
        super()._dependent_care()
        for e in self.reproductive_events[start:]:
            if e['event']=='parental_care':
                self._pflow(e['pid'],'care',debit=e['amount'],group=self.people[e['pid']].group)
                self._pflow(e['child'],'care',credit=e['amount'],group=self.people[e['child']].group)
        self._postcare={p.pid:dict(food=p.food,group=p.group) for p in self.living()}

    def _after_mortality(self):
        for pid,row in self._postcare.items():
            meal=min(2,row['food']);self._tick_consumption[pid]=meal
            self._pflow(pid,'maintenance',debit=meal,group=row['group'])
            self._mevent('consumption',pid=pid,group=row['group'],amount=meal)
            if not self.people[pid].alive:
                estate=row['food']-meal
                self._pflow(pid,'physical_estate_to_bank',debit=estate,group=row['group'])
                self._mevent('physical_estate_to_bank',pid=pid,group=row['group'],amount=estate)
        self._update_claim_succession()

    def _ordered_birth_pairs(self, pairs):
        groups=defaultdict(list)
        for pair in sorted(pairs):groups[self.people[pair[0]].group].append(pair)
        order=list(range(3));offset=(self.tick-1)%3;order=order[offset:]+order[:offset]
        for gi,values in groups.items():
            offset=(self.tick+gi)%len(values);groups[gi]=values[offset:]+values[:offset]
        result=[]
        while any(groups.values()):
            for gi in order:
                if groups[gi]:result.append(groups[gi].pop(0))
        return result

    def _birth_eligible(self, pair):
        c=self.config;a,b=(self.people[pid] for pid in pair)
        if not self.accepts_partner(a.pid,b.pid) or not self.accepts_partner(b.pid,a.pid):return False
        if a.group!=b.group:return False  # Declared one site per society.
        intervals=[c.birth_interval_high if self.reproductive_genomes[p.pid]['fertility'] else c.birth_interval_low for p in (a,b)]
        return all(p.nutrition==2 and not ((c.reproductive_roles=='symmetric' or self.reproductive_roles[p.pid]==0) and self.tick-self.last_birth[p.pid]<interval)
                   for p,interval in zip((a,b),intervals))

    def _allocate_birth_allowances(self, pairs):
        ceiling=self.mechanism_config.global_birth_ceiling
        quota=sum(max(0,self.config.group_capacity-len(self.living(group=i))) for i in range(3)) if ceiling is None else max(0,ceiling-len(self.living()))
        local={i:max(0,self.config.group_capacity-len(self.living(group=i))) for i in range(3)}
        self._birth_allowances=[]
        for pair in pairs:
            gi=self.people[pair[0]].group
            if not quota or not local[gi] or not self._birth_eligible(pair):continue
            deficits=[max(0,2-self.people[pid].food) for pid in pair]
            amount=sum(deficits)
            if self.societies[gi]['bank']<amount:
                self._mevent('birth_allowance_rejected',group=gi,parents=list(pair),required=amount,reason='actual_bank_food')
                continue
            for pid,value in zip(pair,deficits):
                if value:self._transfer_food(gi,pid,value,'birth_allowance_transfer',parents=list(pair))
            allowance=dict(group=gi,parents=list(pair),amount=amount,grants=dict(zip(pair,deficits)))
            self._birth_allowances.append(allowance)
            self._mevent('birth_allowance',**allowance)
            quota-=1;local[gi]-=1

    def _pair_and_reproduce(self):
        self._after_mortality()
        event_start=len(self.reproductive_events)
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
        funded=self._ordered_birth_pairs(funded)
        self._allocate_birth_allowances(funded)
        seen=set()
        for pair in funded:
            second=any(pid in seen for pid in pair)
            seen.update(pair)
            a,b=[self.people[pid] for pid in pair]
            ceiling=self.mechanism_config.global_birth_ceiling
            if ceiling is not None and len(self.living())>=ceiling:
                self._mevent('birth_quota_block',parents=list(pair),reason='global_ceiling')
                continue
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

        self._after_births(event_start)

    def _after_births(self, event_start):
        births=[e for e in self.reproductive_events[event_start:] if e['event']=='birth']
        parents={tuple(e['parents']) for e in births}
        for e in births:
            for pid in e['parents']:self._pflow(pid,'ordinary_birth',debit=2,group=e['group'])
        for allowance in self._birth_allowances:
            used=tuple(allowance['parents']) in parents
            self._mevent('birth_allowance_reconciled',**allowance,birth_occurred=used,
                         grant_used=allowance['amount'] if used else 0,
                         retained_personal_grant=0 if used else allowance['amount'])
        self._accrue_resource_surplus()
        self._settle_residuals()
        observation_start=len(self.observations)
        self.observations.extend(self._observation_rows())
        self._migration_phase()
        self.observations[observation_start:]=self._observation_rows()
        self._reconcile_personal_food()

    def _accrue_resource_surplus(self):
        """Signed net physical resource-surplus allowance, NOT accounting profit.

        No opening food, estate or internal transfer is income. Actual resident
        meals are charged regardless of who held/purchased the consumed food.
        All cooperation is fixed in this assay; future defection requires an
        explicitly different private-property/tax contract.
        """
        if self._last_surplus_accrual_tick==self.tick:
            raise RuntimeError('resource surplus already accrued this tick')
        events=self.reproductive_events[self._tick_re_start:]
        circular=[e for e in self.circular_events if e['tick']==self.tick]
        costs_total=0;effort_total=0
        for gi in range(3):
            harvest=[e for e in events if e['event']=='harvest' and e['group']==gi]
            if any(not self.people[e['pid']].last_cooperated for e in harvest):
                raise RuntimeError('private harvest is outside current issuer surplus attribution')
            effort=sum(min(1,e['amount']) for e in harvest);effort_total+=effort
            net=sum(e['amount'] for e in harvest)-effort
            meals=sum(self._tick_consumption.get(pid,0) for pid,old in self._postcare.items() if old['group']==gi)
            births=sum(e['cost'] for e in events if e['event']=='birth' and e['group']==gi)
            industry=sum(e['food'] for e in circular if e['event']=='plan_committed' and e['group']==gi)
            governance=sum(e['food'] for e in circular if e['event']=='governance_committed' and e['group']==gi)
            costs=meals+births+industry+governance;costs_total+=costs
            delta=net-costs;before=self.operating_budgets[gi]
            self.operating_budgets[gi]+=delta
            self._mevent('resource_surplus_accrual',group=gi,net_harvest=net,
                maintenance=meals,ordinary_birth_cost=births,industry_food=industry,
                governance_food=governance,other_pre_settlement_food_cost=0,
                delta=delta,budget_before=before,budget_after=self.operating_budgets[gi],
                excludes='opening capital, estates, transfers; effort already subtracted in net harvest')
        actual=sum(v-self._tick_outflow_start.get(k,0) for k,v in self.outflows.items())
        if actual!=costs_total+effort_total:
            raise RuntimeError('unattributed real food outflow before surplus settlement')
        self._last_surplus_accrual_tick=self.tick

    def _observation_rows(self):
        totals=defaultdict(lambda:dict(credits=0,debits=0))
        for flow in self._personal_flows:
            if flow['tick']==self.tick:
                totals[flow['pid']]['credits']+=flow['credit'];totals[flow['pid']]['debits']+=flow['debit']
        rows=[]
        for pid,context in self._tick_person_context.items():
            values=totals[pid]
            rows.append(dict(tick=self.tick,pid=pid,**context,consumption=self._tick_consumption.get(pid,0),
                             stock_change=values['credits']-values['debits'],**values))
        return rows

    def _reconcile_personal_food(self):
        totals=defaultdict(int)
        for flow in self._personal_flows:
            if flow['tick']==self.tick:totals[flow['pid']]+=flow['credit']-flow['debit']
        for pid,p in self.people.items():
            if self._tick_start_food.get(pid,0)+totals[pid]!=p.food:
                raise RuntimeError('individual food-flow receipt imbalance: '+str(pid))
        self._mevent('individual_food_reconciliation',people=len(self.people),balance=0)

    def step(self):
        self._apply_executive_transitions(self.tick+1)
        self._tick_start_food={pid:p.food for pid,p in self.people.items()}
        self._tick_person_context={p.pid:dict(group=p.group,
            claimholder=any(slot.beneficiary==p.pid for book in self.claim_books for slot in book.slots),
            executive=p.pid in self.executives) for p in self.living()}
        self._tick_outflow_start=dict(self.outflows)
        self._tick_consumption={};self._tick_re_start=len(self.reproductive_events)
        super().step()
        self.check()

    def report(self):
        result=super().report()
        if not getattr(self,'_mechanisms_ready',False):return result
        result['model']='neutral_institutional_mechanisms_v0.17'
        if any('divert_actor' in action for action in self.mechanism_actions):
            result['model']='institutional_mechanisms_v0.18_actor_identity'
            result['executive_action_scope']='original-person identity checked at settlement; successor does not inherit diversion authorization'
        if self.mechanism_config.owner_exit_restriction_enabled:
            result['model']='institutional_mechanisms_v0.18_paid_exit_restriction'
            result['owner_exit_restriction']=dict(enabled=True, incremental_food=1, incremental_labor=1,
                priority='after all baseline opening funding', funding='bank only',
                activation='current tick atomic governance receipt',
                scope='conditional enforcement technology; not empirical feasibility or welfare approval')
        result['claims']=self.claim_report()
        result['mechanism_events']=deepcopy(self.mechanism_events)
        result['personal_observations']=deepcopy(self.observations)
        result['executives']=list(self.executives)
        result['physical_surplus_allowance']=dict(balances=list(self.operating_budgets),
            initial=[0,0,0],scope='signed cumulative net physical resource surplus minus discretionary allocations; not profit, food inventory or debt',
            capital_liquidation='excluded from this common feasible menu',balance=0)
        result['mechanism_scope']=dict(legacy_governance='replaced, not layered; old holdings/controllers are inert historical fields',
            transmission='off',owner_roi='no optimized controller, price or forecast exists here',
            direct_governance_energy=0,direct_governance_material=0,
            household='unique guardian plus assigned dependent children, not automatic joint-parent family exit',
            global_birth_ceiling=self.mechanism_config.global_birth_ceiling,
            liquidity_reserve=self.mechanism_config.liquidity_reserve,
            movement_fee_per_adult=self.mechanism_config.movement_fee_per_adult,
            inherited_parity='only disabled factory path; enabled allocator deliberately changes trajectories')
        result['limits'].append('Opt-in neutral allocation/claims/migration substrate only. No institutional optimization or comparison, mandatory childcare, empirical fertility validation, or infinite-horizon claim. Food escrow is distinct conserved physical stock, not paid owner return.')
        return exact_json(result)


def bank_first_controller(world):
    """Same physical menu, explicit changed opening finance priority.

    Requote the selected common plan jointly: governance then industry, bank first,
    then actual local above-meal surplus. No release or reuse of food escrow.
    """
    plan=world._physical_controller(world)
    if not isinstance(plan,TickPlan):raise ValueError('physical controller must return TickPlan')
    private={p.pid:max(0,p.food-2) for p in world.living()}
    banks={i:s['bank'] for i,s in enumerate(world.societies)}
    def sources(group,amount):
        si=world.groups[group]['society'];result=[]
        use=min(amount,banks[si])
        if use:result.append((None,use));banks[si]-=use;amount-=use
        for p in sorted(world.living(group=group),key=lambda p:(-private[p.pid],p.pid)):
            use=min(amount,private[p.pid])
            if use:result.append((p.pid,use));private[p.pid]-=use;amount-=use
            if not amount:break
        if amount:raise RuntimeError('common quoted funding unexpectedly infeasible')
        return tuple(result)
    governance=tuple(replace(x,food_sources=sources(x.group,x.food)) for x in plan.governance)
    sites=tuple(replace(x,food_sources=sources(x.group,sum(n for _,n in x.food_sources))) for x in plan.sites)
    # Optional coercive border enforcement is NOT free legal permission. It
    # consumes a whole otherwise available shift and one additional bank food.
    # Baseline care/industry/governance finance has strict priority. No private
    # contribution is silently assumed for the added coercive activity.
    if world.mechanism_config.owner_exit_restriction_enabled:
        world._exit_barrier_quotes = {}
        reserved = {x.caregiver for x in plan.care}
        reserved.update(pid for x in sites for pid in x.workers)
        reserved.update(pid for x in governance for pid in x.workers)
        extended=[]
        for assignment in governance:
            gi=assignment.group
            if world.mechanism_actions[gi].get('restrict_exit', False):
                available=sorted((p for p in world.living(group=gi,adult=True)
                                  if world._eligible(p) and p.pid not in reserved),
                                 key=lambda p:(-p.age,p.pid))
                if available and banks[gi]>=1:
                    worker=available[0].pid; reserved.add(worker); banks[gi]-=1
                    assignment=replace(assignment,workers=assignment.workers+(worker,),
                        food=assignment.food+1,food_sources=assignment.food_sources+((None,1),))
                    world._exit_barrier_quotes[gi]=worker
                else:
                    world._mevent('exit_barrier_unfunded',group=gi,
                        reason='labor' if not available else 'bank_food')
            extended.append(assignment)
        governance=tuple(extended)
    result=TickPlan(sites,plan.care,governance)
    world._opening_plan=result
    world._mevent('opening_finance_plan',funding_rule='bank_first_then_actual_above_meal_private',
        governance=[dict(group=x.group,sources=list(x.food_sources)) for x in governance],
        industry=[dict(group=x.group,sources=list(x.food_sources)) for x in sites])
    return result
