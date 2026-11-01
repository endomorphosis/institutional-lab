import json
from dataclasses import replace
from fractions import Fraction
from itertools import product
import unittest
from institutional_lab.coalition_enforcement_game import (
    ACTIONS, SecurityActor, CoalitionEnforcementGame, CoalitionPlan, StrategyProfile,
    available_actor_actions, continuation_profiles, continuation_nash,
    terminal_outcome, profiles, profile_outcome, enumerate_pure_nash,
    solve_subgame_perfect, profitable_coalition_deviations,
)
from validation.coalition_enforcement.run_validation import load_cases, build_report, exact_json, ROOT


class CoalitionEnforcementTests(unittest.TestCase):
    def test_strict_coordination_produces_opposed_spe(self):
        game = load_cases()['strict_coordination_selection']
        refuse = ('stand_down',)*2
        enforce = ('support_order',)*2
        self.assertEqual(continuation_nash(game,'comply'),(refuse,))
        self.assertEqual(set(continuation_nash(game,'harm')),{refuse,enforce})
        self.assertEqual(set(solve_subgame_perfect(game)),{
            StrategyProfile('harm',CoalitionPlan(refuse,refuse)),
            StrategyProfile('comply',CoalitionPlan(refuse,enforce))})
        # Neither equilibrium rests on actor indifference.
        for p in (refuse,enforce):
            out=terminal_outcome(game,'harm',p)
            for i in range(2):
                for a in ACTIONS:
                    if a != p[i]:
                        self.assertGreater(out.actor_payoffs[i],terminal_outcome(game,'harm',p[:i]+(a,)+p[i+1:]).actor_payoffs[i])
        joint=profitable_coalition_deviations(game,'harm',refuse)
        self.assertTrue(any(d.members==(0,1) and d.actions==enforce for d in joint))
        self.assertFalse(profitable_coalition_deviations(game,'harm',enforce))

    def test_three_actors_free_ride_not_imposed_cooperation(self):
        game=load_cases()['three_actor_free_riding']
        ne=continuation_nash(game,'harm')
        self.assertEqual(len(ne),4)
        self.assertNotIn(('support_order',)*3,ne)
        winners=[p for p in ne if p.count('support_order')==2]
        self.assertEqual(len(winners),3)
        for p in winners:
            out=terminal_outcome(game,'harm',p)
            self.assertEqual(out.actor_payoffs[p.index('stand_down')],3)
            self.assertEqual(out.total_operation_spent,2)

    def test_costly_rival_stalemate(self):
        game=load_cases()['costly_rival_stalemate']
        p=('support_order','support_capture')
        self.assertEqual(continuation_nash(game,'harm'),(p,))
        out=terminal_outcome(game,'harm',p)
        self.assertEqual(out.controller,'incumbent')
        self.assertEqual(out.actor_payoffs,(-1,-1))
        self.assertEqual(out.total_operation_spent,2)
        self.assertTrue(profitable_coalition_deviations(game,'harm',p))

    def test_no_pure_is_empty_not_fabricated_refusal(self):
        game=load_cases()['no_pure_continuation']
        for h in ('comply','harm'):
            self.assertEqual(continuation_nash(game,h),())
        self.assertEqual(solve_subgame_perfect(game),())
        self.assertEqual(enumerate_pure_nash(game),())

    def test_budget_availability_force_and_nominee(self):
        cases=load_cases()
        for name in ('upfront_budget_failure','unavailable_zero_cost'):
            game=cases[name]
            self.assertEqual(continuation_profiles(game),(('stand_down','stand_down'),))
            with self.assertRaises(ValueError): terminal_outcome(game,'harm',('support_order','stand_down'))
        game=cases['strict_force_tie_failure']
        out=terminal_outcome(game,'harm',('support_order','support_order'))
        self.assertFalse(out.successful)
        self.assertEqual(out.total_operation_spent,2)
        game=replace(cases['strict_coordination_selection'],ruler_force=0)
        # Candidate is actor1; another actor cannot install it without participation.
        self.assertEqual(terminal_outcome(game,'harm',('support_capture','stand_down')).controller,'incumbent')
        self.assertEqual(terminal_outcome(game,'harm',('stand_down','support_capture')).controller,'capture')
        # Losing and opposing force is not counted twice or credited to a winner.
        self.assertEqual(terminal_outcome(game,'harm',('support_order','support_capture')).controller,'incumbent')
        additive=replace(game,ruler_force=2,actors=(replace(game.actors[0],force=3),replace(game.actors[1],force=2)))
        # Exceeding each rival separately is insufficient: 3 <= 2 + 2.
        self.assertEqual(terminal_outcome(additive,'harm',('support_order','support_capture')).controller,'incumbent')
        disabled=replace(game,lawful_available=False,capture_available=False)
        self.assertEqual(continuation_profiles(disabled),(('stand_down','stand_down'),))

    def test_exact_ledger_every_profile(self):
        for game in load_cases().values():
            for h,p in product(('comply','harm'),continuation_profiles(game)):
                out=terminal_outcome(game,h,p)
                self.assertEqual(sum(a.budget for a in game.actors),sum(out.actor_budgets_after)+out.total_operation_spent)
                self.assertTrue(all(x>=0 for x in out.actor_budgets_after))
                self.assertEqual(out.total_operation_spent,sum(out.operation_spent))
                self.assertLessEqual(out.lawful_force+out.capture_force,sum(a.force for a in game.actors))
                self.assertIsInstance(out.ruler_payoff,Fraction)

    def test_all_ties_preserved(self):
        game=load_cases()['all_indifferent']
        self.assertEqual(len(continuation_nash(game,'harm')),9)
        self.assertEqual(len(enumerate_pure_nash(game)),162)
        self.assertEqual(len(solve_subgame_perfect(game)),162)

    def test_invalid_inputs(self):
        game=load_cases()['strict_coordination_selection']
        for n in (0,1,4):
            with self.assertRaises(ValueError): replace(game,actors=tuple(replace(game.actors[0],actor_id=i) for i in range(n)))
        with self.assertRaises(ValueError): replace(game,actors=(game.actors[0],)*2)
        with self.assertRaises(ValueError): replace(game,capture_candidate=99)
        with self.assertRaises(ValueError): replace(game,capture_candidate=True)
        with self.assertRaises(TypeError): replace(game,lawful_available=1)
        for x in (True,0.1,None):
            with self.assertRaises(TypeError): replace(game.actors[0],budget=x)
        with self.assertRaises(ValueError): replace(game.actors[0],operation_cost=-1)
        with self.assertRaises(TypeError): replace(game.actors[0],available=1)
        with self.assertRaises(ValueError): terminal_outcome(game,'bad',('stand_down',)*2)
        with self.assertRaises(ValueError): terminal_outcome(game,'harm',('stand_down',))
        with self.assertRaises(ValueError): terminal_outcome(game,'harm',('obey',)*2)

    def test_frozen_reproduction(self):
        self.assertEqual(json.loads(json.dumps(build_report(),default=exact_json)),json.loads((ROOT/'results.json').read_text()))

    def test_independent_payoff_and_full_plan_oracle(self):
        # Hand-coded integer payoff matrix, no production outcome calls in oracle.
        # Covers asymmetric liquidity, opposition, absent nominees and signs.
        for force0,force1,budget0,cost,law0,cap1 in product((0,2),(1,3),(0,2),(0,1),(-2,3),(-2,3)):
            params=[dict(actor_id=0,budget=budget0,force=force0,operation_cost=cost,lawful_value_after_comply=-2,lawful_value_after_harm=law0,capture_value_after_comply=1,capture_value_after_harm=-2),
                    dict(actor_id=1,budget=2,force=force1,operation_cost=cost,lawful_value_after_comply=1,lawful_value_after_harm=3,capture_value_after_comply=-2,capture_value_after_harm=cap1)]
            game=CoalitionEnforcementGame(tuple(SecurityActor(**p) for p in params),1,1,1,2)
            feasible=[range(3) if p['budget']>=cost else range(1) for p in params]
            ps=list(product(*feasible));table={}
            for h,p in product(range(2),ps):
                law=sum(params[i]['force'] for i in range(2) if p[i]==1)
                cap=sum(params[i]['force'] for i in range(2) if p[i]==2)
                winner=1 if law>1+cap else 2 if p[1]==2 and cap>1+law else 0
                vals=([-2,law0],[1,3]) if winner==1 else ([1,-2],[-2,cap1]) if winner==2 else ([0,0],[0,0])
                table[h,p]=(h+(2 if winner==0 else 0),tuple(vals[i][h]-(cost if p[i] else 0) for i in range(2)))
                actual=terminal_outcome(game,('comply','harm')[h],tuple(ACTIONS[x] for x in p))
                self.assertEqual((actual.ruler_payoff,actual.actor_payoffs),table[h,p])
            ne={h:{p for p in ps if all(table[h,p][1][i]>=table[h,p[:i]+(a,)+p[i+1:]][1][i] for i in range(2) for a in feasible[i])} for h in range(2)}
            expected_nash=set();expected_spe=set()
            for c,d,h in product(ps,ps,range(2)):
                plan=(c,d)
                if plan[h] not in ne[h] or table[h,plan[h]][0]<table[1-h,plan[1-h]][0]:continue
                profile=StrategyProfile(('comply','harm')[h],CoalitionPlan(tuple(ACTIONS[x] for x in c),tuple(ACTIONS[x] for x in d)))
                expected_nash.add(profile)
                if c in ne[0] and d in ne[1]:expected_spe.add(profile)
            self.assertEqual(set(enumerate_pure_nash(game)),expected_nash)
            self.assertEqual(set(solve_subgame_perfect(game)),expected_spe)
            self.assertTrue(expected_spe<=expected_nash)


if __name__=='__main__':unittest.main()
