"""Opt-in executive coercion bridge; not an equilibrium of the whole society.

One declared political round (separate from the production shift) per tick.
Actor-specific force capabilities and preferences are synthetic inputs, not
calibration. The executor pays from its own existing surplus, never a promised
fine or an opponent-controlled treasury. No automatic legal obedience.
"""
from copy import deepcopy
from fractions import Fraction
from .enforcement_game import EnforcementGame, executor_best_responses, terminal_outcome
from .coalition_enforcement_bridge import CoalitionEnforcementBridgeMixin


class EnforcementBridgeMixin(CoalitionEnforcementBridgeMixin):
    def configure_enforcement(self, group, *, executor=None, successor=None,
            executor_force=1, ruler_force=1, operation_cost=1, seized_amount=1,
            enforce_value_after_comply=0, enforce_value_after_harm=0,
            office_value=0, sponsor=None, prepaid_wage=0, executor_office_value=0,
            capture_value_after_comply=0, capture_value_after_harm=0):
        """Declare a bounded scenario. Offers are prepaid, NOT binding contracts.

        Force inputs are person-specific usable capabilities, not hired headcounts.
        They are gated by living capable resident actors and a once/tick political
        commitment. No treasury belongs to the executor merely because of a title.
        """
        if not self.config.endogenous_enforcement:raise ValueError('endogenous enforcement disabled')
        if type(group) is not int or not 0<=group<len(self.societies):raise ValueError('invalid group')
        for pid in (executor,successor,sponsor):
            if pid is not None and (type(pid) is not int or pid not in self.people):raise ValueError('unknown actor')
        if executor is not None and executor==successor:raise ValueError('executor and designated successor must be distinct; use capture action')
        for value in (executor_force,ruler_force,operation_cost,seized_amount,prepaid_wage):
            if type(value) is not int or value<0:raise ValueError('nonnegative integer physical inputs required')
        for value in (enforce_value_after_comply,enforce_value_after_harm,office_value,executor_office_value,capture_value_after_comply,capture_value_after_harm):
            if isinstance(value,bool) or not isinstance(value,(int,str,Fraction)):raise ValueError('exact int, rational string or Fraction utility required')
            Fraction(value)
        if Fraction(office_value)<0 or Fraction(executor_office_value)<0:raise ValueError('office values must be nonnegative')
        self.enforcement_scenarios[group]=dict(executor=executor,successor=successor,
            executor_force=executor_force,ruler_force=ruler_force,operation_cost=operation_cost,
            seized_amount=seized_amount,enforce_value_after_comply=enforce_value_after_comply,
            enforce_value_after_harm=enforce_value_after_harm,office_value=office_value,
            sponsor=sponsor,prepaid_wage=prepaid_wage,executor_office_value=executor_office_value,
            capture_value_after_comply=capture_value_after_comply,capture_value_after_harm=capture_value_after_harm)
        # Preserve exact arithmetic while making both direct and world reports
        # JSON-safe; physical quantities remain integers.
        for name in ('enforce_value_after_comply','enforce_value_after_harm','office_value',
                'executor_office_value','capture_value_after_comply','capture_value_after_harm'):
            self.enforcement_scenarios[group][name]=str(Fraction(self.enforcement_scenarios[group][name]))

    def _enforcement_actor_available(self, pid, group):
        p=self.people.get(pid)
        return bool(p is not None and p.alive and p.society==group and
            p.age>=self.config.maturity and p.hunger<2 and
            pid not in getattr(self,'_displaced',set()) and
            (self.tick,pid) not in self._enforcement_commitments)

    def _executive_accountability(self, si):
        if self.config.endogenous_enforcement:
            # Explicit integrated diversion actions are the sole actor action.
            # Do not retain a second unsolved legacy temptation/sanction system.
            return
        return super()._executive_accountability(si)

    def _copy_institutions(self):
        if self.config.endogenous_enforcement:return
        return super()._copy_institutions()

    def _mobilize(self, society, guards):
        if self.config.endogenous_enforcement:return
        return super()._mobilize(society,guards)

    def _enforcement_round(self, group):
        if group in getattr(self,'coalition_enforcement_scenarios',{}):
            return self._coalition_enforcement_round(group)
        state=self.enforcement_states[group]
        if state['last_tick']==self.tick:return
        state['last_tick']=self.tick
        incumbent=self.societies[group]['controller']
        state['actual_controller']=incumbent;state['treasury_custodian']=incumbent
        pending=self.pending_removals.get(group)
        due=bool(pending and pending['effective_tick']<=self.tick)
        if due and pending['pid']!=incumbent:
            self._mevent('stale_audit_ignored',group=group,pid=pending['pid'],current=incumbent)
            del self.pending_removals[group];due=False
        scenario=self.enforcement_scenarios.get(group)
        if due:
            state['legal_removal_target']=incumbent
            state['legal_successor']=scenario.get('successor') if scenario else None
            state['dispute']='unresolved'
        harm=due
        if not scenario or not self._enforcement_actor_available(scenario['executor'],group) or scenario['executor']==incumbent:
            self._mevent('enforcement_unavailable',group=group,target=incumbent,
                observed_harm=harm,reason='no_available_independent_executor')
            return
        executor=scenario['executor']
        if incumbent is None or not self.people[incumbent].alive:
            # Vacancies are not filled by the old nutrition-score appointment.
            self._mevent('enforcement_unavailable',group=group,target=incumbent,
                observed_harm=harm,reason='vacancy_requires_separate_succession_game')
            return
        actor=self.people[executor];ruler=self.people[incumbent]
        sponsor=scenario['sponsor'];wage=scenario['prepaid_wage']
        paid=0
        if wage and sponsor not in (None,executor) and self._enforcement_actor_available(sponsor,group):
            paid=min(wage,max(0,self.people[sponsor].food-2))
            if paid:
                self.people[sponsor].food-=paid;actor.food+=paid
                self.adapter_ledger.record(self.event_tick,f'person:{sponsor}',f'person:{executor}',paid,'enforcement_prepaid_offer')
        ruler_available=self._enforcement_actor_available(incumbent,group)
        game=EnforcementGame(ruler_assets=max(0,ruler.food-2),executor_budget=max(0,actor.food-2),
            harm_gain=0,office_value=scenario['office_value'],seized_amount=scenario['seized_amount'],
            operation_cost=scenario['operation_cost'],executor_force=scenario['executor_force'],
            ruler_force=scenario['ruler_force'] if ruler_available else 0,
            enforce_value_after_comply=scenario['enforce_value_after_comply'],
            enforce_value_after_harm=scenario['enforce_value_after_harm'],
            executor_office_value=scenario['executor_office_value'],capture_value_after_comply=scenario['capture_value_after_comply'],
            capture_value_after_harm=scenario['capture_value_after_harm'])
        action='harm' if harm else 'comply'
        # Installation requires a living resident successor; capture remains an
        # option even without a lawful nominee. Evaluate BOTH action histories.
        successor=scenario['successor']
        valid_successor=(successor is not None and successor!=incumbent and
            self.people[successor].alive and self.people[successor].society==group and
            self.people[successor].age>=self.config.maturity)
        def best_at(history):
            if valid_successor:return executor_best_responses(game,history)
            feasible=[x for x in ('stand_down','capture_office') if x=='stand_down' or game.executor_budget>=game.operation_cost]
            values={x:terminal_outcome(game,history,x).executor_payoff for x in feasible}
            return tuple(x for x in feasible if values[x]==max(values.values()))
        all_history={history:list(best_at(history)) for history in ('comply','harm')}
        best=best_at(action);chosen=best[0]
        outcome=terminal_outcome(game,action,chosen)
        spent=int(outcome.operation_spent);collected=int(outcome.actual_collected_sanction)
        if outcome.attempted:
            self._enforcement_commitments.add((self.tick,executor))
            if ruler_available:self._enforcement_commitments.add((self.tick,incumbent))
        if spent:
            actor.food-=spent;self.outflows['executive_enforcement']+=spent
            self.adapter_ledger.record(self.event_tick,f'person:{executor}','sink:executive_enforcement',spent,'enforcement_operation')
        if collected:
            ruler.food-=collected;actor.food+=collected
            self.adapter_ledger.record(self.event_tick,f'person:{incumbent}',f'person:{executor}',collected,'enforcement_seizure')
        if outcome.successful:
            installed=executor if outcome.office_controller=='executor' else successor
            self.societies[group]['controller']=installed
            self.societies[group]['controller_turnovers']+=1
            state['actual_controller']=installed;state['treasury_custodian']=installed
            state['dispute']='captured' if outcome.office_controller=='executor' else ('enforced' if harm else 'coerced_installation')
            state['capture_count']+=int(state['dispute']=='captured')
            state['last_allegiance']=chosen
            if due:del self.pending_removals[group]
        else:
            state['last_allegiance']='stand_down' if not outcome.attempted else 'failed_challenge'
        self._mevent('executive_enforcement',group=group,target=incumbent,executor=executor,
            observed_harm=harm,history_information='due detected audit, possibly lagged; not contemporaneous omniscient harm',legal_successor=state['legal_successor'],actual_controller=state['actual_controller'],
            custody_account=f'person:{executor}',available_budget=int(game.executor_budget),
            executor_force=int(game.executor_force),ruler_force=int(game.ruler_force),
            best_responses=list(best),all_history_best_responses=all_history,tie_rule='stand_down_then_execute_order_then_capture',selected=chosen,prepaid_wage=paid,
            attempted=outcome.attempted,successful=outcome.successful,operation_spent=spent,
            collected=collected,dispute=state['dispute'],
            scope='conditional executor best response; ruler action externally supplied; not whole-world SPE')

    def enforcement_report(self):
        states=deepcopy(self.enforcement_states)
        for gi,state in enumerate(states):
            state['actual_controller']=self.societies[gi]['controller']
            state['treasury_custodian']=self.societies[gi]['controller']
        result=dict(states=states,scenarios=deepcopy(self.enforcement_scenarios),
            commitments=sorted(self._enforcement_commitments),
            included='both old executive-sanction paths replaced; personal-funded executor best response and actual office/custody transfer',
            excluded=['counteroffer bargaining','voluntary incumbent resignation','coalition coordination',
                'succession after death or exit','endogenous taxation, opening finance and extraction',
                'endogenous border, admission and resource-regulation enforcement',
                'calibrated force technology','whole-world Nash/SPE or ESS'],
            assumptions=['pivotal executor selected by explicit scenario, not solved coalition formation; exact declared preferences and capabilities',
                'strict force comparison is a stipulated resolver, not calibrated combat probability',
                'one separate abstract political round, not another production shift',
                'executor chooses lawful installation or capture; ties disclosed and select stand_down then execute_order then capture',
                'ordinary treasury distribution and property custody remain conditional technologies',
                'harm history means due detected audit; comply means no due signal, not guaranteed actual innocence',
                'execute_order after no due signal is coercive installation, not legal authorization'])

        if getattr(self,'coalition_enforcement_scenarios',{}):
            result['security_coalition']=self._coalition_report()
            result['included']='single-executor path only: '+result['included']
            result['excluded']=[('single-executor path only: '+item if item=='coalition coordination' else item) for item in result['excluded']]
            result['assumptions']=[('single-executor path only: '+item if item.startswith('pivotal executor') or item.startswith('executor chooses') else item) for item in result['assumptions']]
            result['mode_scope']='top-level pivotal-executor scope applies only to groups without security_coalition scenarios; nested scope applies to configured coalition groups'
        return result
