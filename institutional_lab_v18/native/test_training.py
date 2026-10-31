import unittest
import train_tabular as training

class TrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.library = training.build()

    def test_native_callbacks_and_reset(self):
        with training.NativeEnv(self.library) as env:
            reward, state = env.step(training.ACTIONS.index((10, 10)))
            self.assertAlmostEqual(reward, 20/12, places=6)
            self.assertEqual(state, (1, 90, 90, 0, 0))
            reward, state = env.step(training.ACTIONS.index((12, 12)))
            self.assertEqual(reward, 0)
            self.assertEqual(state, (1, 90, 90, 0, 1))
            env.reset()
            for _ in range(8):
                reward, state = env.step(training.ACTIONS.index((9, 12)))
            self.assertEqual(state, (0, 100, 100, 1, 0))

    def test_training_is_reproducible(self):
        first = training.train(self.library, episodes=100, seed=7)
        second = training.train(self.library, episodes=100, seed=7)
        self.assertEqual(first, second)
        self.assertGreater(first['training_decisions'], 0)

    def test_evaluation_does_not_update_policy(self):
        import copy
        policy = training.train(self.library, episodes=100, seed=7)
        before = copy.deepcopy(policy)
        one = training.evaluate(self.library, policy, range(20, 23))
        two = training.evaluate(self.library, policy, range(20, 23))
        self.assertEqual(one, two)
        self.assertEqual(policy, before)
        self.assertAlmostEqual(one['summary']['feasible_output_control']['mean_return'], 14)

    def test_invalid_training_inputs(self):
        for episodes, limit in ((0,16),(1,0),(1,7)):
            with self.assertRaises(ValueError):
                training.train(self.library, episodes=episodes, decision_limit=limit)

    def test_invalid_action(self):
        with training.NativeEnv(self.library) as env:
            for action in (-1,169,True,1.5):
                with self.assertRaises(ValueError):
                    env.step(action)

if __name__ == '__main__':
    unittest.main()
