from fractions import Fraction as F
import unittest

class RationalDecayTests(unittest.TestCase):
    def test_constructive_linear_cutoff_grid(self):
        count=0
        for a in (0,1,2,4):
            for b in (a+1,a+2):
                for A in (0,1,3):
                    for B in (0,1,2):
                        for K in (1,2,5):
                            D=b-a
                            C=D*A+a*B+2*D*B*(a+1)
                            m=(a+1)*(K*b*C+1)
                            H=2*m
                            self.assertLess(K*b*a**H*(D*(A+B*H)+a*B), b**H*D**2)
                            # Check several finite continuations at the maximal envelope.
                            for n in (0,1,3,10):
                                numerator=sum((A+B*(H+t))*a**t*b**(n-1-t) for t in range(n))
                                self.assertLess(K*b*a**H*numerator,b**(H+n))
                            count+=1
        self.assertEqual(count,216)

    def test_large_coefficients(self):
        for a,b,A,B,K in ((1,2,10000,1000,1),(0,1,10**12,10**9,100)):
            D=b-a
            C=D*A+a*B+2*D*B*(a+1)
            H=2*(a+1)*(K*b*C+1)
            self.assertGreater(H,0)
            self.assertLess(K*b*a**H*(D*(A+B*H)+a*B),b**H*D**2)

    def test_survival_modulus(self):
        for a in range(6):
            for b in (a+1,a+3):
                for K in (1,2,10,100):
                    n=(a+1)*(K+1)
                    self.assertLess(K*a**n,b**n)

    def test_coefficient_split_grid(self):
        for a in range(5):
            b=a+1
            for m in range(8):
                for A,B in ((0,0),(1,0),(0,1),(3,2)):
                    C=(b-a)*A+a*B+2*(b-a)*B*(a+1)
                    self.assertLessEqual(a**(2*m)*((b-a)*(A+B*2*m)+a*B),C*b**m*a**m)

if __name__=='__main__': unittest.main()
