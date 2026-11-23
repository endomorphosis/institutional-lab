"""Opt-in interacting society model, without changing historical engines.

Order: opening authority/claims; inherited conflict -> circular production/care
-> meals/mortality/mating -> culture/strategic learning -> resistance/social
politics -> trait closeout; then tax -> treasury CASH distributions -> household
migration -> final audit. Settlement never occurs inside reproduction.

Private harvest belongs to its harvester. Optional integer tax is a declared
post-politics levy on above-meal holdings, not a claim on gross private output.
Distributions spend actual treasury cash above reserve, subject to a cash cap;
these are NOT profits, earned income, v18 surplus allowances or future food.
Loot, loans, estates, initial wealth and production remain distinct native
mechanisms; fungible treasury cash is not retrospectively relabelled revenue.

One site per each of three jurisdictions. The production shift is conserved
across care/industry/governance/harvest and conflict displacement. The inherited
political round is a separate bounded (one per society per tick) abstract time
budget, not a second production shift or empirically calibrated human time.
Trait loci are hypothetical, not identified human genes. Conditional mechanism
coverage does not imply empirical high fidelity or evolutionary stability.
"""
from collections import defaultdict
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from fractions import Fraction

from .claims_finance import FinanceMixin, ClaimBook, nearest_living_descendant
from .household_migration import MigrationMixin
from .circular_recruitment import (CircularRecruitmentWorld, TickPlan, SitePlan,
    CareAssignment, GovernanceAssignment, exact_json)
from .circular_resources import ResourceOrder, ResourcePlan, quote_plan
from .recruitment_ecology import RecruitmentConfig
from .multilevel import REGIMES
from .conflict import CONFLICT_OUTFLOWS
from .integrated_ledger import AdapterLedger
from .enforcement_bridge import EnforcementBridgeMixin

KNOWN_OUTFLOWS = frozenset(CONFLICT_OUTFLOWS) | frozenset((
    'maintenance','effort','monitoring','reproduction','migration','institutional_adoption',
    'diplomacy','political_organization','political_repression','political_transition',
    'social_defense','social_administration','reproductive_capital','reproductive_bonds',
    'reproductive_reserve','circular_process','governance_activity','executive_enforcement'))

PHASE_ORDER = ('opening_authority_claims', 'inherited_conflict',
    'circular_production_care_demography', 'learning_and_late_politics',
    'post_politics_tax_and_cash_settlement', 'household_migration', 'final_audit')


@dataclass(frozen=True)
class IntegratedConfig(RecruitmentConfig):
    groups_per_society: int = 1
    founders_per_group: int = 8
    exit_probability: float = 0.0
    resource_planning_enabled: bool = False
    # Circular plans replace the legacy capital/reserve implementation.
    private_capital_enabled: bool = False
    state_capital_enabled: bool = False
    state_reserve_enabled: bool = False
    individual_stewardship_enabled: bool = True
    public_resource_reserve_enabled: bool = True
    treasury_reserve: int = 4
    distribution_cash_limit: int = 5
    private_tax_per_adult: int = 0
    exit_enabled: bool = True
    movement_fee_per_adult: int = 1
    owner_exit_restriction_enabled: bool = True
    audit_effective: bool = True
    admission_horizon: int = 1
    admission_meal_reserve: int = 2
    governance_food: int = 2
    private_opening_finance: bool = True
    endogenous_enforcement: bool = False

    def __post_init__(self):
        super().__post_init__()
        if self.groups_per_society != 1 or self.founders_per_group < 4:
            raise ValueError('integrated model requires three sites and at least four founders per site')
        if not self.reproductive_enabled:
            raise ValueError('integrated model requires reproductive_enabled')
        if self.exit_probability:
            raise ValueError('legacy exit must be zero: integrated household migration is the sole exit phase')
        if any((self.resource_planning_enabled, self.private_capital_enabled,
                self.state_capital_enabled, self.state_reserve_enabled)):
            raise ValueError('legacy capital/reserve planning is replaced by explicit circular plans')
        for name in ('treasury_reserve','distribution_cash_limit','private_tax_per_adult',
                     'movement_fee_per_adult','governance_food'):
            if type(getattr(self,name)) is not int or getattr(self,name)<0:
                raise ValueError(name+' must be a nonnegative integer')
        if self.governance_food < 2:
            raise ValueError('funded administration requires at least two food')
        if self.admission_horizon != 1 or type(self.admission_horizon) is not int:
            raise ValueError('only current-funded one-tick admission is supported')
        if type(self.admission_meal_reserve) is not int or self.admission_meal_reserve < 2:
            raise ValueError('admission requires at least a two-food per-person buffer')
        for name in ('endogenous_enforcement','exit_enabled','owner_exit_restriction_enabled','audit_effective','private_opening_finance','individual_stewardship_enabled','public_resource_reserve_enabled'):
            if type(getattr(self,name)) is not bool:
                raise ValueError(name+' must be bool')


class IntegratedSocietyWorld(EnforcementBridgeMixin, FinanceMixin, MigrationMixin, CircularRecruitmentWorld):
    def __init__(self, seed=0, config=None, regimes=REGIMES, initial_override=None,
                 trait_override=None, social_trait_override=None,
                 reproductive_trait_override=None, technology=None,
                 resource_states=None, resource_controller=None):
        config = IntegratedConfig() if config is None else config
        if not isinstance(config, IntegratedConfig):
            raise ValueError('IntegratedConfig required')
        self._integrated_ready = False
        self._integrated_in_step = False
        self._observation_step_complete = True
        self.adapter_ledger = AdapterLedger()
        self.mechanism_events = []
        self.phase_events = []
        self.observations = []
        self.pending_removals = {}
        self._office_bans = {}
        self.enforcement_scenarios = {}
        self.enforcement_states = [dict(last_tick=-1,actual_controller=None,treasury_custodian=None,
            legal_removal_target=None,legal_successor=None,dispute="none",capture_count=0,last_allegiance=None) for _ in range(3)]
        self._enforcement_commitments = set()
        self._authority_tick = 0
        self.harvest_attribution = []
        self._attributed_harvests = set()
        self.integrated_fiscal_signals = []
        self.mechanism_config = config
        self.mechanism_actions = [dict(rebate=0, divert=False, restrict_exit=False, protect_resource=False) for _ in range(3)]
        self._barrier_workers = {}
        self._reserve_workers = {}
        self._physical_controller = resource_controller
        super().__init__(seed=seed, config=config, regimes=regimes,
            initial_override=initial_override, trait_override=trait_override,
            social_trait_override=social_trait_override,
            reproductive_trait_override=reproductive_trait_override,
            technology=technology, resource_states=resource_states,
            resource_controller=resource_controller or integrated_controller,
            governance_enabled=True)
        if config.endogenous_enforcement:self.outflows['executive_enforcement']=0
        self.initialize_claims()
        self._claim_records=tuple(book.slots for book in self.claim_books)
        self.initial_share_totals = [book.denominator_block for book in self.claim_books]
        self._sync_claim_holdings()
        self._integrated_ready = True
        self.initial_integrated_state_hash=hashlib.sha256(json.dumps(exact_json(dict(
            config={k:v for k,v in asdict(config).items() if k!='endogenous_enforcement' or v},people=[asdict(p) for p in self.people.values()],
            groups=self.groups,societies=self.societies,claims=self.claim_report(),
            resources=[state.report() for state in self.resource_states],
            trait_hashes=[self.initial_trait_hash,self.initial_social_trait_hash,self.initial_reproductive_trait_hash]
        )),sort_keys=True).encode()).hexdigest()
        self.check()

    @property
    def event_tick(self):
        return max(self.tick,self._authority_tick) if self._integrated_in_step else self.tick

    @property
    def executives(self):
        """Read-only view: the inherited political controller is the sole office."""
        return [s['controller'] for s in self.societies]

    def inventory(self):
        return super().inventory() + sum(sum(x.values()) for x in getattr(self,'claim_escrow',()))

    def _accounts(self):
        result = {'person:'+str(pid):p.food for pid,p in self.people.items()}
        result.update({'bank:'+str(i):s['bank'] for i,s in enumerate(self.societies)})
        result.update({'sink:'+k:v for k,v in self.outflows.items()})
        result.update({'escrow:'+str(i)+':'+str(k):v for i,pool in enumerate(getattr(self,'claim_escrow',())) for k,v in pool.items()})
        return result

    def _mevent(self, event, **fields):
        row=dict(tick=self.event_tick,event=event,**fields);self.mechanism_events.append(row)
        return row

    def _pflow(self, pid, kind, credit=0, debit=0, **metadata):
        # MigrationMixin executes a real debit immediately before this hook.
        if kind != 'migration_cost' or credit or type(debit) is not int or debit<0:
            raise RuntimeError('unsupported adapter personal flow: '+kind)
        metadata=dict(metadata)
        if 'destination' in metadata:metadata['destination_group']=metadata.pop('destination')
        self.adapter_ledger.record(self.event_tick,'person:'+str(pid),'sink:migration',debit,kind,**metadata)

    def _transfer_food(self, group, pid, amount, kind, **metadata):
        if type(amount) is not int or amount<0 or pid not in self.people or not self.people[pid].alive:
            raise ValueError('valid living beneficiary and integer amount required')
        if self.societies[group]['bank']<amount:
            raise ValueError('unfunded transfer')
        self.societies[group]['bank']-=amount;self.people[pid].food+=amount
        self.adapter_ledger.record(self.event_tick,'bank:'+str(group),'person:'+str(pid),amount,kind,**metadata)
        self._mevent(kind,group=group,pid=pid,amount=amount,**metadata)
        if kind=='resident_rebate' and amount:
            self._queue_fiscal_signal(pid,group,relief=amount,cause=kind,available_tick=self.tick+1)

    def _sync_claim_holdings(self):
        for book in self.claim_books:
            holdings=defaultdict(int)
            for slot in book.slots:
                # Dormant rights remain conserved but no dead person votes.
                pid=slot.beneficiary if slot.beneficiary is not None else slot.succession_anchor
                holdings[pid]+=int(slot.fraction*book.denominator_block)
            self.societies[book.group]['holdings']=dict(holdings)

    def _update_claim_succession(self):
        if hasattr(self,'_claim_records') and tuple(book.slots for book in self.claim_books)!=self._claim_records:
            raise RuntimeError('unaudited claim ownership change')
        token=self.adapter_ledger.begin(self._accounts())
        for gi,book in enumerate(self.claim_books):
            slots=[]
            for slot in book.slots:
                beneficiary=slot.beneficiary
                anchor=slot.succession_anchor
                if beneficiary is None or not self.people[beneficiary].alive:
                    anchor=beneficiary if beneficiary is not None else anchor
                    successor=nearest_living_descendant(self.people,anchor)
                else:successor=beneficiary
                if successor != beneficiary:
                    self._mevent('claim_succession',group=gi,slot_id=slot.slot_id,
                        previous=beneficiary,beneficiary=successor,anchor=anchor)
                slots.append(replace(slot,beneficiary=successor,succession_anchor=anchor))
                amount=self.claim_escrow[gi][slot.slot_id]
                if successor is not None and amount:
                    self.claim_escrow[gi][slot.slot_id]=0;self.people[successor].food+=amount
                    self.adapter_ledger.record(self.event_tick,f'escrow:{gi}:{slot.slot_id}',f'person:{successor}',amount,'claim_escrow_release')
                    self._mevent('claim_escrow_release',group=gi,slot_id=slot.slot_id,pid=successor,amount=amount)
            self.claim_books[gi]=ClaimBook(gi,tuple(slots))
        self._sync_claim_holdings()
        self._claim_records=tuple(book.slots for book in self.claim_books)
        self.check_claims()
        self.adapter_ledger.reconcile(token,self._accounts(),tick=self.event_tick,phase='claim_succession')

    def _transfer_estates(self):
        if not getattr(self,'_integrated_ready',False):return super()._transfer_estates()
        # Physical death food already moves to treasury in inherited death code.
        # Claim succession replaces the unrelated-heir legacy shares rule.
        self._update_claim_succession()

    def _queue_fiscal_signal(self, pid, group, *, burden=0, relief=0, cause, available_tick):
        # Actual paid amounts only. This is information, not a second transfer,
        # political rent, or additional cost/outflow.
        row=dict(id=len(self.integrated_fiscal_signals),pid=pid,origin_group=group,
            burden=burden,relief=relief,cause=cause,paid_tick=self.event_tick,
            available_tick=available_tick,applied_tick=None)
        self.integrated_fiscal_signals.append(row)
        self._mevent('integrated_fiscal_signal_queued',**row)

    def _extract(self, society):
        self._update_claim_succession()
        super()._extract(society)
        # Ancestor extraction resets/sets gross burdens. Apply afterwards, so
        # contacts, grievance and coalition choices observe actual fiscal loss.
        # State-policy proposals earlier in _extract use the prior signal;
        # rebate relief affects social_observed_burden, not the inherited gross
        # grievance formula. Experiences travel with migrants; origin is logged.
        for row in self.integrated_fiscal_signals:
            if row['applied_tick'] is not None or row['available_tick']>self.tick:continue
            p=self.people[row['pid']]
            if not p.alive:
                row['applied_tick']=self.tick
                self._mevent('integrated_fiscal_signal_expired',signal_id=row['id'],reason='dead_actor')
            elif p.society==society:
                state=self.political_states[p.pid]
                state['last_burden']+=row['burden'];state['last_relief']+=row['relief']
                row['applied_tick']=self.tick
                self._mevent('integrated_fiscal_signal_observed',signal_id=row['id'],pid=p.pid,
                    society=society,origin_group=row['origin_group'],burden=row['burden'],relief=row['relief'])

    def _replacement(self, society, coalition):
        if self.config.endogenous_enforcement:return False
        if coalition:
            c=self.config
            future={pid:self.people[pid].food for pid in coalition}
            remaining=c.transition_cost-min(c.transition_cost,self.societies[society]['bank'])
            for pid in sorted(coalition,key=lambda pid:(-self.people[pid].food,pid)):
                take=min(remaining,max(0,future[pid]-2));future[pid]-=take;remaining-=take
            if remaining:return super()._replacement(society,coalition)
            winner=max(coalition,key=lambda pid:(1+c.capture_strength*max(0,future[pid]-2),
                self.political_states[pid]['resistance_norm'],-pid))
            banned=self._office_bans.get((society,winner),-1)>=max(self.tick,self._authority_tick)
            if banned:
                self.resistance_metrics['transition_blocked']+=1
                self._political_event('replacement',society=society,installed=False,
                    old_controller=self.societies[society]['controller'],old_regime=self.societies[society]['regime'],
                    transition_paid=0,reason='audit_disqualified_successor',coalition=list(coalition),candidate=winner)
                return False
        return super()._replacement(society,coalition)

    def _respond(self, society):
        if self.config.endogenous_enforcement:return []
        if self.societies[society]['controller'] is None:
            self._mevent('political_response_unseated',group=society)
            return []
        return super()._respond(society)

    def _choose_controller(self, si, force=False):
        if self.config.endogenous_enforcement and getattr(self,'_integrated_ready',False):
            old=self.societies[si]['controller']
            if old is not None and (not self.people[old].alive or self.people[old].society!=si):
                self.societies[si]['controller']=None
            self.enforcement_states[si]['actual_controller']=self.societies[si]['controller']
            self.enforcement_states[si]['treasury_custodian']=self.societies[si]['controller']
            return
        super()._choose_controller(si,force)
        if not getattr(self,'_integrated_ready',False):return
        s=self.societies[si]
        banned={pid for (site,pid),until in self._office_bans.items()
                if site==si and until>=max(self.tick,self._authority_tick)}
        if s['controller'] in banned:
            candidates=[p for p in self.living(society=si,adult=True) if p.pid not in banned]
            s['controller']=max(candidates,key=lambda p:(int(p.last_cooperated),p.nutrition,p.age,-p.pid)).pid if candidates else None

    def _apply_authority_transitions(self, upcoming_tick):
        self._authority_tick=upcoming_tick
        if self.config.endogenous_enforcement:
            for gi in range(len(self.societies)):self._choose_controller(gi)
            return
        for gi,s in enumerate(self.societies):
            pending=self.pending_removals.get(gi)
            if pending and pending['effective_tick']<=upcoming_tick:
                if s['controller']==pending['pid']:
                    old=s['controller'];self._office_bans[(gi,old)]=upcoming_tick
                    self._choose_controller(gi,force=True)
                    if s['controller']==old:s['controller']=None
                    self._mevent('audit_removal',group=gi,pid=old,new=s['controller'])
                else:self._mevent('stale_audit_ignored',group=gi,pid=pending['pid'],current=s['controller'])
                del self.pending_removals[gi]
            old=s['controller']
            if old is not None and self._office_bans.get((gi,old),-1)>=upcoming_tick:
                self._choose_controller(gi,force=True);old=s['controller']
            if old is None or not self.people[old].alive or self.people[old].society!=gi:
                s['controller']=None;self._choose_controller(gi)

    def set_actions(self, actions):
        if not isinstance(actions,(list,tuple)) or len(actions)!=3:
            raise ValueError('one action per site required')
        clean=[]
        for action in actions:
            if not isinstance(action,dict) or set(action)-{'rebate','divert','restrict_exit','divert_actor','protect_resource','protect_claim_block'}:
                raise ValueError('invalid action keys')
            row=dict(rebate=0,divert=False,restrict_exit=False,protect_resource=False);row.update(action)
            if type(row['rebate']) is not int or row['rebate'] not in (0,1,2):raise ValueError('rebate must be 0, 1 or 2')
            if type(row['divert']) is not bool or type(row['restrict_exit']) is not bool or type(row['protect_resource']) is not bool:raise ValueError('action switches must be bool')
            if type(row.get('protect_claim_block',False)) is not bool:raise ValueError('claim protection must be bool')
            if row['protect_resource'] and not self.config.public_resource_reserve_enabled:raise ValueError('public resource reserve disabled')
            if row['restrict_exit'] and not self.config.owner_exit_restriction_enabled:raise ValueError('exit restriction disabled')
            if row['divert'] and 'divert_actor' not in row:
                row['divert_actor']=self.executives[len(clean)]
            actor=row.get('divert_actor')
            if actor is not None and (type(actor) is not int or actor not in self.people):raise ValueError('unknown diversion actor')
            clean.append(row)
        self.mechanism_actions=clean

    def governance_funded(self, group):
        return any(e['tick']==self.tick and e['event']=='governance_committed' and e['group']==group
            and e['reserved_shifts']>=1 and e['food']>=self.config.governance_food for e in self.circular_events)

    def exit_barrier_active(self, group):
        return any(e['tick']==self.tick and e['event']=='exit_barrier_committed' and e['group']==group
                   for e in self.mechanism_events)

    def _resource_planning(self):
        self._barrier_workers={}
        self._reserve_workers={}
        start=len(self.circular_events)
        controller=self.resource_controller
        captured=[]
        def capture(world):
            plan=controller(world) if controller else TickPlan()
            captured.append(plan)
            return plan
        self.resource_controller=capture
        try:super()._resource_planning()
        finally:self.resource_controller=controller
        if captured:
            plan=captured[0]
            committed={e['group'] for e in self.circular_events[start:] if e['event']=='plan_committed'}
            governed={e['group'] for e in self.circular_events[start:] if e['event']=='governance_committed'}
            for entries,accepted,cause in ((plan.sites,committed,'opening_industry_finance'),
                    (plan.governance,governed,'opening_governance_finance')):
                for entry in entries:
                    if not isinstance(entry,(SitePlan,GovernanceAssignment)) or entry.group not in accepted:continue
                    for pid,amount in entry.food_sources:
                        if pid is not None and amount:
                            self._queue_fiscal_signal(pid,entry.group,burden=amount,cause=cause,available_tick=self.tick)
        for gi,worker in self._barrier_workers.items():
            if any(e['event']=='governance_committed' and e['group']==gi and worker in e['workers']
                   for e in self.circular_events[start:]):
                self._mevent('exit_barrier_committed',group=gi,worker=worker,food=1,labor=1)
        for gi,worker in self._reserve_workers.items():
            if any(e['event']=='governance_committed' and e['group']==gi and worker in e['workers']
                   for e in self.circular_events[start:]):
                self.state_reserves[gi]=int(self.groups[gi]['capacity']*Fraction(str(self.config.harvest_reserve_fraction)))
                self.reproductive_metrics['reserve_authorizations']+=1
                self._mevent('public_resource_reserve_committed',group=gi,worker=worker,
                    food=self.config.reserve_enforcement_cost,labor=1,mandate=self.state_reserves[gi],
                    cost_bucket='governance_activity; not charged again as reproductive_reserve')

    def _harvest_reserve(self, pid, group):
        own=(int(self.groups[group]['capacity']*Fraction(str(self.config.harvest_reserve_fraction)))
             if self.config.individual_stewardship_enabled and self.reproductive_genomes[pid]['stewardship'] else 0)
        self._observed_reserves[pid]=own
        public=self.state_reserves[group]
        if public:
            enforced=self.reproductive_rng.random()<self.config.reserve_enforcement_probability
            self.reproductive_metrics['reserve_enforced_actions' if enforced else 'reserve_unenforced_actions']+=1
            self._re_event('reserve_enforcement',pid=pid,group=group,enforced=enforced,mandate=public)
            if not enforced:public=0
        return max(own,public)


    def _allocations(self, si, policy, detected):
        allocation,reserve=super()._allocations(si,policy,detected)
        # Preserve inherited policy choice but retain actual opening liquidity.
        ceiling=max(0,self.societies[si]['bank']-self.config.treasury_reserve)
        total=sum(allocation.values())
        if total>ceiling:
            recipients=sorted(pid for pid,n in allocation.items() if n>0)
            if recipients:
                offset=self.tick%len(recipients);recipients=recipients[offset:]+recipients[:offset]
            allocation={pid:n*ceiling//total for pid,n in allocation.items()}
            left=ceiling-sum(allocation.values())
            for pid in recipients:
                if not left:break
                allocation[pid]+=1;left-=1
        return allocation,self.societies[si]['bank']-sum(allocation.values())

    def _govern(self, si, detected):
        for index,e in enumerate(self.reproductive_events):
            if e['event']=='harvest' and e['tick']==self.tick and e['group']==si and index not in self._attributed_harvests:
                cooperative=self.people[e['pid']].last_cooperated
                self.harvest_attribution.append(dict(tick=self.tick,pid=e['pid'],group=si,
                    gross=e['amount'],effort=min(1,e['amount']),net=e['amount']-min(1,e['amount']),
                    destination='public_treasury' if cooperative else 'private_harvester',
                    cooperative=cooperative,source_event_index=index,
                    classification='observed harvest action attribution, not additional transfer'))
                self._attributed_harvests.add(index)
        if self.governance_funded(si):return super()._govern(si,detected)
        self._mevent('ordinary_governance_unfunded',group=si)

    def _dependent_care(self):
        super()._dependent_care()
        self._meal_candidates=tuple(p.pid for p in self.living())

    def _pair_and_reproduce(self):
        # The inherited mortality loop has just written actual nutrition for
        # everyone who reached meals, including those who then died of age.
        self._tick_actual_consumption={pid:self.people[pid].nutrition
            for pid in self._meal_candidates}
        return super()._pair_and_reproduce()

    def _observation_snapshot(self, start, *, final):
        return [dict(tick=self.tick,pid=pid,group=old['group'],
                claimholder=old['claimholder'],executive=old['executive'],
                consumption=self._tick_actual_consumption.get(pid,0),
                stock_change=self.people[pid].food-old['food'],
                measurement='net state difference, NOT transaction receipt; observed meal consumption',
                scope='final_after_migration' if final else 'decision_before_migration')
            for pid,old in start.items() if old['alive']]

    def _settle_residuals(self):
        raise RuntimeError('v18 surplus settlement is not this model; use integrated step cash closeout')

    def _tax_and_settle(self):
        self._update_claim_succession()
        self._apply_authority_transitions(self.tick)
        if self.config.endogenous_enforcement:
            for gi in range(len(self.societies)):self._enforcement_round(gi)
        for gi,book in enumerate(self.claim_books):
            if self._last_settlement_tick.get(gi)==self.tick:raise RuntimeError('duplicate integrated settlement')
            self._last_settlement_tick[gi]=self.tick
            if not self.governance_funded(gi):
                self._mevent('cash_settlement_skipped',group=gi,reason='unfunded_governance');continue
            for p in self.living(group=gi,adult=True):
                amount=min(self.config.private_tax_per_adult,max(0,p.food-2))
                if self.config.endogenous_enforcement:
                    self._mevent('tax_collectability_assumption',group=gi,pid=p.pid,
                        assessed=self.config.private_tax_per_adult,collectible_surplus=amount,collected=amount,
                        endogenous_enforcement=False,scope='conditional automatic tax technology; not solved coercive collection')
                if amount:
                    p.food-=amount;self.societies[gi]['bank']+=amount
                    self.adapter_ledger.record(self.event_tick,f'person:{p.pid}',f'bank:{gi}',amount,'explicit_private_tax')
                    self._queue_fiscal_signal(p.pid,gi,burden=amount,cause='explicit_private_tax',available_tick=self.tick+1)
            bank=self.societies[gi]['bank']
            budget=min(self.config.distribution_cash_limit,max(0,bank-self.config.treasury_reserve))
            available=budget;action=self.mechanism_actions[gi];executive=self.executives[gi]
            valid=executive is not None and self.people[executive].alive and self.people[executive].group==gi
            if valid and available:
                self._transfer_food(gi,executive,1,'executive_stipend');available-=1
            # One representable block has priority after the stipend, before
            # discretionary uses. It remains cash in this issuer's bank until
            # the ordinary exact settlement path allocates it.
            reserved_block = (book.denominator_block if action.get('protect_claim_block',False)
                              and available >= book.denominator_block else 0)
            available -= reserved_block
            if valid and available and action['divert'] and action.get('divert_actor',executive)==executive:
                self._transfer_food(gi,executive,1,'executive_diversion');available-=1
                if self.config.audit_effective:self.pending_removals[gi]=dict(pid=executive,effective_tick=self.tick+1)
            residents=sorted(self.living(group=gi),key=lambda p:p.pid)
            for p in residents[:min(action['rebate'],available)]:
                self._transfer_food(gi,p.pid,1,'resident_rebate');available-=1
            available += reserved_block
            block,amounts,remainder=book.allocation(available)
            for slot in book.slots:
                amount=amounts[slot.slot_id]
                if not amount:continue
                if slot.beneficiary is None:
                    self.societies[gi]['bank']-=amount;self.claim_escrow[gi][slot.slot_id]+=amount
                    self.adapter_ledger.record(self.event_tick,f'bank:{gi}',f'escrow:{gi}:{slot.slot_id}',amount,'dividend_escrow')
                    self._mevent('dividend_escrow',group=gi,slot_id=slot.slot_id,amount=amount)
                else:self._transfer_food(gi,slot.beneficiary,amount,'cash_dividend',slot_id=slot.slot_id)
            self._mevent('cash_settlement',group=gi,bank_before=bank,cash_limit=self.config.distribution_cash_limit,
                authorized_cash=budget,spent=budget-available+block,bank_after=self.societies[gi]['bank'],
                classification='fungible treasury cash, NOT operating income or profit',remainder=remainder)

    def admission_quote(self, household, destination, payment_sources=None):
        """No projected harvest: current own food buffers and actual public liquidity.

        Conditional on no intervening loss; not a survival/production guarantee.
        No cooperation, public-equipment or zero-operating-recipe assumption.
        """
        reject=lambda reason:dict(accepted=False,reason=reason,horizon=1,
            condition='current-funded buffer only; no guarantee against future shocks')
        if type(destination) is not int or not 0<=destination<3:return reject('invalid_destination')
        if not isinstance(household,(tuple,list)) or not household:return reject('invalid_household')
        if any(type(pid) is not int or pid not in self.people or not self.people[pid].alive for pid in household):return reject('invalid_household')
        if len(set(household))!=len(household):return reject('invalid_household')
        if any(self.people[pid].group==destination for pid in household):return reject('already_resident')
        if payment_sources is None:
            payment_sources,reason=self._migration_payment(household)
            if reason:return reject(reason)
        paid=defaultdict(int)
        if not isinstance(payment_sources,(tuple,list)):return reject('invalid_payment_quote')
        for entry in payment_sources:
            if not isinstance(entry,(tuple,list)) or len(entry)!=2:return reject('invalid_payment_quote')
            pid,amount=entry
            if type(pid) is not int or pid not in household or type(amount) is not int or amount<0:return reject('invalid_payment_quote')
            paid[pid]+=amount
        cost=sum(self.people[pid].age>=self.config.maturity for pid in household)*self.config.movement_fee_per_adult
        if sum(paid.values())!=cost or any(n>max(0,self.people[pid].food-2) for pid,n in paid.items()):return reject('invalid_payment_quote')
        incoming=[self.people[pid] for pid in household];residents=self.living(group=destination)
        if len(incoming)+len(residents)>self.config.group_capacity:return reject('capacity')
        buffer=self.config.admission_meal_reserve
        if any(p.food-paid[p.pid]<buffer for p in incoming):return reject('arrival_individual_liquidity')
        existing_shortfall=sum(max(0,buffer-p.food) for p in residents)
        required=self.config.treasury_reserve+self.config.governance_food+existing_shortfall
        if self.societies[destination]['bank']<required:return reject('current_public_liquidity')
        return dict(accepted=True,reason='accepted',horizon=1,projected_harvest=0,
            current_bank=self.societies[destination]['bank'],required_bank=required,
            arrival_buffer=buffer*len(incoming),condition='current-funded buffer only; no guarantee against future shocks',
            future_births='not promised or subsidized by admission',equipment='not moved or presumed accessible')

    def apply_migration(self, household, destination, require_advantage=True):
        if type(require_advantage) is not bool:raise ValueError('require_advantage must be bool')
        if not isinstance(household,(tuple,list)) or not household or any(type(pid) is not int for pid in household):
            return self._mevent('migration_rejected',accepted=False,reason='invalid_household',destination=destination)
        token=self.adapter_ledger.begin(self._accounts())
        result=super().apply_migration(household,destination,require_advantage)
        self.adapter_ledger.reconcile(token,self._accounts(),tick=self.tick,phase='migration_action')
        if result['accepted']:
            # Contact events retain the political-phase network. The live cache
            # cannot retain cross-jurisdiction edges after household movement.
            removed=0
            for pid,contacts in self.political_contacts.items():
                retained=[other for other in contacts if self.people[other].society==self.people[pid].society]
                removed+=len(contacts)-len(retained)
                self.political_contacts[pid]=retained
            if removed:self._mevent('political_contacts_expired_after_migration',edges=removed)
            self._apply_authority_transitions(self.tick)
        return result

    def step(self):
        if self._integrated_in_step:raise RuntimeError('reentrant integrated step')
        self._observation_step_complete = False
        self.check();self._integrated_in_step=True
        try:
            next_tick=self.tick+1
            self._tick_actual_consumption={};self._meal_candidates=()
            start={pid:dict(food=p.food,group=p.group,alive=p.alive,
                claimholder=self._migration_claimholder(pid),executive=pid in self.executives) for pid,p in self.people.items()}
            token=self.adapter_ledger.begin(self._accounts())
            self._apply_authority_transitions(next_tick);self._update_claim_succession()
            self.adapter_ledger.reconcile(token,self._accounts(),tick=next_tick,phase='opening_authority_claims')
            self.phase_events.append(dict(tick=next_tick,phase='opening_authority_claims'))
            super().step()
            self.phase_events.append(dict(tick=self.tick,phase='inherited_all_layers_complete',
                resistance_events=len(self.resistance_events),social_events=len(self.social_events)))
            token=self.adapter_ledger.begin(self._accounts())
            self._tax_and_settle()
            self.adapter_ledger.reconcile(token,self._accounts(),tick=self.tick,phase='post_politics_tax_and_cash_settlement')
            self.phase_events.append(dict(tick=self.tick,phase='post_politics_tax_and_cash_settlement'))
            observation_start=len(self.observations)
            self.observations.extend(self._observation_snapshot(start,final=False))
            self._migration_phase()
            self.observations[observation_start:]=self._observation_snapshot(start,final=True)
            self.phase_events.append(dict(tick=self.tick,phase='household_migration'))
            self._update_claim_succession()
            self.check()
            self.phase_events.append(dict(tick=self.tick,phase='final_audit'))
            self._observation_step_complete = True
        finally:self._integrated_in_step=False

    def check(self):
        super().check()
        if not getattr(self,'_integrated_ready',False):return
        if set(self.outflows)-KNOWN_OUTFLOWS or any(type(x) is not int or x<0 for x in self.outflows.values()):
            raise RuntimeError('unclassified or invalid real food outflow')
        self.check_claims()
        if self.config.endogenous_enforcement:
            events=[e for e in self.mechanism_events if e['event']=='executive_enforcement']
            if sum(e['operation_spent'] for e in events)!=self.outflows['executive_enforcement']:
                raise RuntimeError('executive enforcement operation ledger mismatch')
            used=[]
            for event in events:
                if event.get('mode') == 'strategic_defense' and event.get('incumbent_action') == 'mobilize':
                    used.append((event['tick'], event['target']))
                if event['attempted']:
                    used.extend((event['tick'],pid) for pid in event.get('participants',[event['executor']]))
            if len(used)!=len(set(used)):
                raise RuntimeError('executive enforcement capacity committed twice')
        if tuple(book.slots for book in self.claim_books)!=self._claim_records:
            raise RuntimeError('unaudited claim ownership change')
        for book in self.claim_books:
            expected=defaultdict(int)
            for slot in book.slots:
                expected[slot.beneficiary if slot.beneficiary is not None else slot.succession_anchor]+=int(slot.fraction*book.denominator_block)
            if dict(expected)!=self.societies[book.group]['holdings']:
                raise RuntimeError('claim/franchise ownership mismatch')

    def report(self):
        result=super().report()
        result.update(model='integrated_society_v1',initial_integrated_state_hash=self.initial_integrated_state_hash,phase_order=list(PHASE_ORDER),
            integrated_events=deepcopy(self.mechanism_events),phase_events=deepcopy(self.phase_events),
            claims=self.claim_report(),adapter_journal=self.adapter_ledger.report(),
            observations=deepcopy(self.observations),harvest_attribution=deepcopy(self.harvest_attribution),
            integrated_fiscal_signals=deepcopy(self.integrated_fiscal_signals),
            integrated_contract=dict(distributions='actual treasury cash above reserve, capped; NOT profit',
                private_harvest='private property subject to explicit configured above-meal tax and opening financing levy',
                opening_private_finance='configured compulsory above-meal levy; not an individual consent model',
                fiscal_feedback='opening levy same political round after extraction; closing tax/rebate next round; origin-tagged experience travels with migrants; rebate offsets social burden signal, not inherited gross grievance',
                authority='society controller is sole executive; claims are franchise source, not office; audit disqualification prevents same-round appointments including coalition installation',
                capital='default planner public only; custom paid ResourceOrder(owner=pid) plus authorizers supports private build and owner-only service',
                renewable_regulation='individual hypothetical stewardship expressed independently; protect_resource action needs actual extra bank food and a production shift, enforcement probabilistic; no legacy prospective optimizer',
                admission='current-funded buffer, no future-production guarantee',
                labor='disjoint production shifts; one separate bounded abstract political round per society per tick',
                ledger='native inherited physical/trait ledgers plus exact adapter-only journal scopes; no synthesized legacy receipts',
                fidelity='conditional synthetic mechanism coverage, not empirical human validation'))
        if not self.config.endogenous_enforcement:
            result.get('config',{}).pop('endogenous_enforcement',None)
        if self.config.endogenous_enforcement:
            result['executive_enforcement']=self.enforcement_report()
            result['integrated_contract']['authority']='legal removal claim distinct from actual control; executive transfer only from chosen funded coercion; unresolved vacancies persist'
        return exact_json(result)


def integrated_controller(world):
    """Conservative, actually funded care/governance/one-process planner.

    Opening private financing is a configured compulsory above-meal levy, never
    a future harvest or an inferred individual consent decision. The default planner touches PUBLIC equipment only; a custom
    TickPlan must explicitly authorize private-owner equipment access. New machines cannot operate until a later tick.
    """
    care=[];governance=[];sites=[]
    for gi in range(3):
        eligible=sorted((p for p in world.living(group=gi,adult=True) if world._eligible(p)),key=lambda p:p.pid)
        available={p.pid:p for p in eligible}
        children=defaultdict(list)
        for child in world.living(group=gi):
            if child.age>=world.config.maturity:continue
            parents=[pid for pid in child.parents if pid in available]
            if parents:children[min(parents)].append(child.pid)
        for pid,kids in children.items():care.append(CareAssignment(pid,tuple(kids)));available.pop(pid)
        bank=world.societies[gi]['bank'];private={p.pid:max(0,p.food-2) for p in eligible}
        def fund(amount):
            nonlocal bank
            if bank+ (sum(private.values()) if world.config.private_opening_finance else 0)<amount:return None
            sources=[];n=min(bank,amount)
            if n:sources.append((None,n));bank-=n;amount-=n
            if world.config.private_opening_finance:
                for pid in private:
                    n=min(private[pid],amount)
                    if n:sources.append((pid,n));private[pid]-=n;amount-=n
                    if not amount:break
            return tuple(sources)
        if available:
            sources=fund(world.config.governance_food)
            if sources is not None:
                worker=min(available);available.pop(worker);workers=(worker,);food=world.config.governance_food
                if world.mechanism_actions[gi]['restrict_exit'] and available and bank>=1:
                    barrier=min(available);available.pop(barrier);bank-=1;workers+=(barrier,);food+=1;sources+=((None,1),)
                    world._barrier_workers[gi]=barrier
                if world.mechanism_actions[gi]['protect_resource'] and available and bank>=world.config.reserve_enforcement_cost:
                    regulator=min(available);available.pop(regulator);cost=world.config.reserve_enforcement_cost
                    bank-=cost;workers+=(regulator,);food+=cost;sources+=((None,cost),)
                    world._reserve_workers[gi]=regulator
                governance.append(GovernanceAssignment(gi,workers,food,sources))
        state=world.resource_states[gi];orders=[]
        expired=sorted((e for e in state.equipment if e.expires<=world.tick and e.owner is None),key=lambda e:e.id)
        if expired:orders=[ResourceOrder('retire',equipment_id=expired[0].id)]
        elif state.refined>=world.technology.equipment_mass:orders=[ResourceOrder('build')]
        elif state.extracted>=1:orders=[ResourceOrder('refine')]
        elif state.scrap>=1:orders=[ResourceOrder('recycle')]
        elif state.virgin>=1:orders=[ResourceOrder('mine')]
        for e in sorted(state.equipment,key=lambda e:e.id):
            if e.owner is None and e.built<world.tick<=e.expires:orders.append(ResourceOrder('operate',equipment_id=e.id))
        if orders:
            food=sum(o.quantity*world.technology.recipes[o.operation].food for o in orders)
            labor=sum(o.quantity*world.technology.recipes[o.operation].labor for o in orders)
            shifts=(labor.numerator+labor.denominator-1)//labor.denominator
            if food.denominator==1 and shifts<=len(available):
                quote=quote_plan(state,ResourcePlan(tuple(orders)),world.technology,available_labor=shifts,funded_food=int(food))
                if quote.accepted:
                    sources=fund(int(food))
                    if sources is not None:sites.append(SitePlan(gi,ResourcePlan(tuple(orders)),tuple(sorted(available)[:shifts]),sources))
    return TickPlan(tuple(sites),tuple(care),tuple(governance))


def build_integrated_world(seed=0, **config_overrides):
    """Small deterministic builder; override model assumptions explicitly."""
    return IntegratedSocietyWorld(seed=seed,config=IntegratedConfig(**config_overrides))
