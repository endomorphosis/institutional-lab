"""Bounded opt-in simultaneous security participation, not whole-world equilibrium."""
from copy import deepcopy
from fractions import Fraction


class CoalitionEnforcementBridgeMixin:
    def configure_strategic_defense(self, group, *, incumbents):
        """Opt into paid simultaneous defense for an existing coalition scenario.

        incumbents maps existing person IDs to force, mobilization_cost and
        office_value. Capabilities do not transfer with office. Unlisted future
        incumbents can only stand down. Actual personal food and political-shift
        availability gate mobilization; the society treasury never funds it.
        Reconfiguring the coalition resets this opt-in.
        """
        if type(group) is not int or group not in getattr(self, 'coalition_enforcement_scenarios', {}):
            raise ValueError('configure a security coalition for this group first')
        if not isinstance(incumbents, dict):
            raise TypeError('incumbents must map person IDs to capabilities')
        normalized = {}
        for pid, spec in incumbents.items():
            if type(pid) is not int or pid not in self.people:
                raise ValueError('unknown incumbent person')
            if not isinstance(spec, dict) or set(spec) != {'force', 'mobilization_cost', 'office_value'}:
                raise ValueError('incumbent requires force, mobilization_cost and office_value')
            for key in ('force', 'mobilization_cost'):
                if type(spec[key]) is not int or spec[key] < 0:
                    raise ValueError('nonnegative integer force/cost required')
            value = spec['office_value']
            if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)) or Fraction(value) < 0:
                raise ValueError('nonnegative exact office value required')
            normalized[pid] = dict(force=spec['force'], mobilization_cost=spec['mobilization_cost'],
                                   office_value=str(Fraction(value)))
        self.coalition_enforcement_scenarios[group]['strategic_defense'] = normalized

    def configure_security_coalition(self, group, *, actors, successor,
            capture_candidate, ruler_force=1, selection='least_participation', seized_amount=0):
        """Specify actor capabilities/preferences, never their participation.

        actors are mappings with actor_id, force, operation_cost and optional
        lawful/capture_value_after_comply/harm. Budgets come from actual food.
        Capture nominee must participate. Nominee selection, physical capability,
        outcome utility and equilibrium selection remain scenario assumptions.
        """
        if not self.config.endogenous_enforcement:
            raise ValueError('endogenous enforcement disabled')
        if type(group) is not int or not 0 <= group < len(self.societies):
            raise ValueError('invalid group')
        if type(seized_amount) is not int or seized_amount != 0:
            raise ValueError('coalition mode does not implement asset seizures')
        if selection not in ('least_participation', 'most_participation'):
            raise ValueError('unknown coalition equilibrium selection')
        if type(ruler_force) is not int or ruler_force < 0:
            raise ValueError('nonnegative integer ruler force required')
        if type(successor) is not int or successor not in self.people:
            raise ValueError('unknown lawful nominee')
        if not 2 <= len(actors) <= 3:
            raise ValueError('two to three security actors required')
        values=('lawful_value_after_comply','lawful_value_after_harm',
                'capture_value_after_comply','capture_value_after_harm')
        normalized=[]
        for spec in actors:
            if set(spec)-set(('actor_id','force','operation_cost')+values):
                raise ValueError('unknown security actor field')
            pid=spec['actor_id']
            if type(pid) is not int or pid not in self.people:
                raise ValueError('unknown security actor')
            row=dict(actor_id=pid)
            for key in ('force','operation_cost'):
                value=spec[key]
                if type(value) is not int or value < 0:
                    raise ValueError('nonnegative integer force/cost required')
                row[key]=value
            for key in values:
                value=spec.get(key,0)
                if isinstance(value,bool) or not isinstance(value,(int,str,Fraction)):
                    raise ValueError('exact rational outcome utility required')
                row[key]=str(Fraction(value))
            normalized.append(row)
        ids=[row['actor_id'] for row in normalized]
        if len(set(ids)) != len(ids):raise ValueError('duplicate security actor')
        if successor in ids:raise ValueError('lawful nominee must be distinct from security actors')
        if type(capture_candidate) is not int or capture_candidate not in ids:
            raise ValueError('capture nominee must be a security actor')
        if not hasattr(self,'coalition_enforcement_scenarios'):
            self.coalition_enforcement_scenarios={}
        self.coalition_enforcement_scenarios[group]=dict(actors=normalized,
            successor=successor,capture_candidate=capture_candidate,
            ruler_force=ruler_force,selection=selection)

    def _coalition_enforcement_round(self, group):
        from .coalition_enforcement_game import (SecurityActor, CoalitionEnforcementGame,
            continuation_nash, terminal_outcome, profitable_coalition_deviations)
        scenario=self.coalition_enforcement_scenarios[group]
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
        if due:
            state['legal_removal_target']=incumbent
            state['legal_successor']=scenario['successor'];state['dispute']='unresolved'
        if incumbent is None or not self.people[incumbent].alive:
            self._mevent('enforcement_unavailable',group=group,target=incumbent,
                observed_harm=due,reason='vacancy_requires_separate_succession_game')
            return
        successor=scenario['successor'];nominee=self.people[successor]
        valid_successor=(successor!=incumbent and nominee.alive and nominee.society==group
                         and nominee.age>=self.config.maturity)
        actors=tuple(SecurityActor(**row,budget=max(0,self.people[row['actor_id']].food-2),
            available=row['actor_id']!=incumbent and self._enforcement_actor_available(row['actor_id'],group))
            for row in scenario['actors'])
        ruler_available=self._enforcement_actor_available(incumbent,group)
        game=CoalitionEnforcementGame(actors=actors,
            ruler_force=scenario['ruler_force'] if ruler_available else 0,
            capture_candidate=scenario['capture_candidate'],lawful_available=valid_successor)
        strategic = 'strategic_defense' in scenario
        if strategic:
            from .strategic_defense_game import Incumbent
            from .strategic_defense_bridge_game import DefenseCoalitionGame, continuation_nash, terminal_outcome
            capability = scenario['strategic_defense'].get(incumbent)
            game = DefenseCoalitionGame(actors, Incumbent(
                force=capability['force'] if capability else 0,
                mobilization_cost=capability['mobilization_cost'] if capability else 0,
                budget=max(0, self.people[incumbent].food - 2),
                office_value=capability['office_value'] if capability else 0,
                available=ruler_available and capability is not None),
                scenario['capture_candidate'], valid_successor)
        equilibria={h:continuation_nash(game,h) for h in ('comply','harm')}
        history='harm' if due else 'comply';options=equilibria[history]
        # This choice is a disclosed coordination convention, not endogenous
        # bargaining or evidence that an equilibrium is unique/robust.
        rank={'stand_down':0,'support_order':1,'support_capture':2,'mobilize':1}
        def key(profile):
            count=sum(a!='stand_down' for a in profile)
            return ((count if scenario['selection']=='least_participation' else -count),
                    tuple(rank[a] for a in profile))
        selector=getattr(self,'_coalition_profile_selector',None)
        chosen=(selector(group,incumbent,successor,game,history,options) if selector is not None
                else min(options,key=key) if options else None)
        if selector is not None and (chosen is None or tuple(chosen) not in options):
            raise ValueError('explicit coalition profile is not a current pure equilibrium')
        if chosen is not None:chosen=tuple(chosen)
        outcome=terminal_outcome(game,history,chosen) if chosen is not None else None
        participants=[];spent=0
        if outcome is not None:
            guard_choices = chosen[1:] if strategic else chosen
            if strategic and chosen[0] == 'mobilize':
                self._enforcement_commitments.add((self.tick, incumbent))
                cost = int(outcome.incumbent_spent)
                spent += cost
                if cost:
                    self.people[incumbent].food -= cost
                    self.adapter_ledger.record(self.event_tick, f'person:{incumbent}',
                        'sink:executive_enforcement', cost, 'incumbent_defense_operation')
            for actor,action,cost in zip(actors,guard_choices,outcome.operation_spent):
                if action!='stand_down':
                    participants.append(actor.actor_id)
                    self._enforcement_commitments.add((self.tick,actor.actor_id))
                cost=int(cost);spent+=cost
                if cost:
                    self.people[actor.actor_id].food-=cost
                    self.adapter_ledger.record(self.event_tick,f'person:{actor.actor_id}',
                        'sink:executive_enforcement',cost,'coalition_enforcement_operation')
            self.outflows['executive_enforcement']+=spent
            if not strategic and participants and ruler_available:self._enforcement_commitments.add((self.tick,incumbent))
            if outcome.successful:
                installed=successor if outcome.controller=='lawful' else scenario['capture_candidate']
                self.societies[group]['controller']=installed
                self.societies[group]['controller_turnovers']+=1
                state['actual_controller']=installed;state['treasury_custodian']=installed
                state['dispute']=('captured' if outcome.controller=='capture' else
                                  'enforced' if due else 'coerced_installation')
                state['capture_count']+=int(outcome.controller=='capture')
                if due:del self.pending_removals[group]
            state['last_allegiance']=outcome.controller if outcome.successful else ('failed_challenge' if participants else 'stand_down')
        else:state['last_allegiance']='no_equilibrium_selected'
        self._mevent('executive_enforcement',mode='strategic_defense' if strategic else 'security_coalition',group=group,target=incumbent,
            executor=None,participants=participants,observed_harm=due,
            history_information='due detected audit, possibly lagged; absence is not innocence',
            legal_successor=state['legal_successor'],actual_controller=state['actual_controller'],
            actors=[dict(actor_id=a.actor_id,budget=int(a.budget),force=int(a.force),
                operation_cost=int(a.operation_cost),available=a.available) for a in actors],
            ruler_force=int(game.ruler_force),selection_policy='explicit_verified_profile' if selector is not None else scenario['selection'],
            selection_tie_rule=('incumbent first then roster; stand_down before mobilize/order/capture' if strategic and selector is None else 'none; explicit verified replay profile' if selector is not None else
                'configured actor roster order; lexicographic stand_down then support_order then support_capture'),
            all_history_equilibria={h:[list(p) for p in ps] for h,ps in equilibria.items()},
            equilibrium_count=len(options),selected=list(chosen) if chosen is not None else None,
            profitable_joint_deviations=[dict(members=list(d.members),actions=list(d.actions))
                for d in profitable_coalition_deviations(game,history,chosen)] if chosen is not None and not strategic else None,
            joint_deviation_scope=('not evaluated for strategic defense' if strategic else
                'strict improvement for every member, no side payments; not coalition-proofness or ESS'),
            coordination_status='selected_pure_equilibrium' if options else 'unresolved_no_pure_equilibrium',
            lawful_force=int(outcome.lawful_force) if outcome else None,
            capture_force=int(outcome.capture_force) if outcome else None,
            actor_payoffs=[str(x) for x in outcome.actor_payoffs] if outcome else None,
            attempted=bool(participants),successful=bool(outcome and outcome.successful),
            operation_spent=spent,collected=0,dispute=state['dispute'],
            **(dict(incumbent_action=chosen[0] if chosen else None,
                incumbent_budget=int(game.incumbent.budget), incumbent_available=game.incumbent.available,
                incumbent_mobilization_cost=int(game.incumbent.mobilization_cost),
                incumbent_spent=int(outcome.incumbent_spent) if outcome else None,
                incumbent_payoff=str(outcome.ruler_payoff) if outcome else None,
                incumbent_force=int(outcome.incumbent_force) if outcome else None,
                profile_order='incumbent then configured guard roster',
                utility_scope='role-dependent: incumbent office utility replaces decision-making guard utility; inactive guard-slot payoffs are diagnostic, not additive person-level utility') if strategic else {}),
            scope='conditional simultaneous participation Nash only; no pure equilibrium means unplayed round, not status-quo equilibrium')

    def _coalition_report(self):
        result = dict(scenarios=deepcopy(self.coalition_enforcement_scenarios),
            included='actual individual paid participation; rival lawful/capture coalitions; all pure continuation equilibria',
            assumptions=['scenario-selected actor roster and nominees; outcome utilities are noncash structural increments',
                'force sums voluntary available affordable supporters; winner strictly exceeds incumbent PLUS rival',
                'capture nominee must personally support capture; lawful nominee is distinct from security actors',
                'equilibrium selection is an explicit coordination convention, not derived bargaining; count ties use configured roster order and stand_down/order/capture lexicographic order',
                'no pure equilibrium leaves the round unplayed; no mixed-equilibrium solver',
                'each supporter pays even on loss; nonparticipants receive outcome utility without operation cost'],
            excluded=['coalition-mode asset seizures or transfers to supporters','endogenous actor recruitment and weapons',
                'whole-world equilibrium, calibrated politics, invasion robustness or ESS'])
        if any('strategic_defense' in s for s in self.coalition_enforcement_scenarios.values()):
            result['strategic_defense_scope'] = 'Optional per-person costly simultaneous mobilization, both incumbent and guards in each conditional pure Nash check; actual personal food and availability; unlisted incumbents cannot mobilize; no automatic sanctions, mixed solver or dynamic equilibrium. Fixed ruler_force applies only without strategic_defense. Utilities are role-dependent: incumbent office utility is not combined with inactive guard-slot outcome payoffs; no persistent person-level objective is solved.'
        return result
