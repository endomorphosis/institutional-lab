import Std

namespace PairedOneHotBrier

def sq (x : Int) : Int := x*x

/-- Place the realized category first, and use a common integer scale d. The
other coordinates target zero. Relabeling the categories changes neither sum. -/
def loss4 (realized b c e d : Int) : Int :=
  sq (realized-d) + sq b + sq c + sq e

/-- Denominator-cleared one-hot contrast used to combine signed weighted rows.
The common outcome-only square of d disappears. -/
theorem contrast (p b c e q B C E d : Int) :
    loss4 p b c e d - loss4 q B C E d =
      (sq p + sq b + sq c + sq e) - (sq q + sq B + sq C + sq E)
        - 2*(p-q)*d := by
  unfold loss4 sq
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_assoc, Int.mul_comm d p, Int.mul_comm d q]
  omega

/-- Shared weights preserve the paired contrast before normalization. -/
theorem pair_before_pool (p q r s w v : Int) :
    (w*p + v*r) - (w*q + v*s) = w*(p-q) + v*(r-s) := by
  simp only [Int.mul_sub]
  omega

end PairedOneHotBrier
