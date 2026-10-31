import unittest
from fractions import Fraction as F
from institutional_lab.owner_incentives import discipline, permanent_loss, exit_feasible

class OwnerIncentivesTests(unittest.TestCase):
    def test_strict_success_boundary_failure(self):
        # Sanction=1; continuation=3; exactly 4 deters weakly only.
        args=(F(1,2),2,F(3,4),1,F(1,2),8)
        for gain,weak,strict in [(3,True,True),(4,True,False),(5,False,False)]:
            result=discipline(gain,*args)
            self.assertEqual(result['honest_weakly_optimal'],weak)
            self.assertEqual(result['honest_strictly_optimal'],strict)
        self.assertEqual(discipline(4,*args)['margin'],0)
    def test_no_capture_and_short_horizon(self):
        self.assertFalse(discipline(1,0,0,F(9,10),1,0,100)['honest_weakly_optimal'])
        self.assertFalse(discipline(1,0,0,F(1,100),1,1,10)['honest_weakly_optimal'])
    def test_geometric(self):
        self.assertEqual(permanent_loss(F(3,4),1,F(1,2),1,2),3)
        self.assertEqual(permanent_loss(F(3,4),1,1,0,2),0)
    def test_exit_constraints(self):
        self.assertTrue(exit_feasible(2,5,1,1,True,True,True))
        for args in [(2,5,1,0,True,True,True),(2,5,1,1,False,True,True),(2,5,1,1,True,False,True),(2,5,1,1,True,True,False),(2,3,1,1,True,True,True)]:
            self.assertFalse(exit_feasible(*args))
    def test_reject_inexact_or_invalid(self):
        with self.assertRaises(TypeError):discipline(1,0,0,.5,1,1,2)
        with self.assertRaises(ValueError):discipline(1,0,0,1,1,1,2)
        with self.assertRaises(ValueError):permanent_loss(1,1,1,1,1)
