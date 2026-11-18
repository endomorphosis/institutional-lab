from copy import deepcopy
import hashlib
import json
from random import Random
import unittest
from institutional_lab.integrated_society import IntegratedSocietyWorld
from institutional_lab.tick_randomization import prepare_tick,tick_stream_seeds
from institutional_lab.paired_exit_assay import run_pair


def states(w):return {k:v.getstate() for k,v in vars(w).items() if isinstance(v,Random)}


class TickRandomizationTests(unittest.TestCase):
    def test_exact_derivation_order_and_domain_separation(self):
        expected=hashlib.sha256(b'["institutional-lab/tick-stream/v1","test",3,2,"rng"]').hexdigest()
        self.assertEqual(tick_stream_seeds(3,2,['rng'],'test'),{'rng':expected})
        self.assertEqual(tick_stream_seeds(3,2,['b','a'],'test'),tick_stream_seeds(3,2,['a','b'],'test'))
        hashes={tick_stream_seeds(seed,tick,[name],namespace)[name]
                for seed in (0,1) for tick in (1,2) for name in ('a','b') for namespace in ('x','y')}
        self.assertEqual(len(hashes),16)

    def test_rejoins_all_streams_without_sharing_mutable_rng(self):
        base=IntegratedSocietyWorld(seed=2)
        left,right=[deepcopy(base,{id(base.technology):base.technology}) for _ in range(2)]
        self.assertEqual(len(states(left)),10)
        for tick in (1,2):
            for name in states(right):
                getattr(right,name).random();getattr(right,name).random()
            self.assertNotEqual(states(left),states(right))
            self.assertEqual(prepare_tick(left,namespace='test'),prepare_tick(right,namespace='test'))
            self.assertEqual(states(left),states(right))
            for name in states(left):self.assertIsNot(getattr(left,name),getattr(right,name))
            left.step();right.step()
            self.assertEqual(left.observations,right.observations)

    def test_invalid_calls_do_not_mutate_streams(self):
        world=IntegratedSocietyWorld()
        initial=states(world)
        for namespace in ('',None):
            with self.assertRaises(ValueError):prepare_tick(world,namespace=namespace)
            self.assertEqual(states(world),initial)
        world._integrated_in_step=True
        with self.assertRaises(ValueError):prepare_tick(world,namespace='x')
        world._integrated_in_step=False;world._observation_step_complete=False
        with self.assertRaises(ValueError):prepare_tick(world,namespace='x')
        self.assertEqual(states(world),initial)
        world._observation_step_complete=True
        prepare_tick(world,namespace='x');prepared=states(world)
        with self.assertRaises(ValueError):prepare_tick(world,namespace='x')
        self.assertEqual(states(world),prepared)

    def test_stream_alias_and_changed_inventory_rejected(self):
        world=IntegratedSocietyWorld();world.alias_rng=world.rng
        before=states(world)
        with self.assertRaises(ValueError):prepare_tick(world,namespace='x')
        self.assertEqual(states(world),before)
        del world.alias_rng
        prepare_tick(world,namespace='x');world.step();world.extra_rng=Random(9)
        before=states(world)
        with self.assertRaises(ValueError):prepare_tick(world,namespace='x')
        self.assertEqual(states(world),before)

    def test_seed_validation(self):
        for args in ((True,1,['a'],'x'),(0,False,['a'],'x'),(0,0,['a'],'x'),(0,1,[],'x'),(0,1,['a','a'],'x')):
            with self.assertRaises(ValueError):tick_stream_seeds(*args)

    def test_identical_arms_and_default_preservation(self):
        legacy=run_pair(seed=0,ticks=2)
        self.assertEqual(legacy,run_pair(seed=0,ticks=2,randomization='continuous'))
        self.assertNotIn('randomization_trace',legacy)
        for enabled in (False,True):
            pair=run_pair(seed=1,ticks=3,enabled_arms=(enabled,enabled),randomization='tick_stream_keyed')
            self.assertEqual(pair['arms'][0],pair['arms'][1])
            self.assertEqual(len(pair['randomization_trace']),3)
            self.assertIsNone(pair['first_closing_rng_divergence_tick'])
        with self.assertRaises(ValueError):run_pair(randomization='other')
