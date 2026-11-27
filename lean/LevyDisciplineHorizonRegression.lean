import LevyDisciplineHorizon

-- Exact gap numerators over a common positive monetary denominator.
def transientGap : Nat := 27238676900678 * 51551971875
def durableFirst : Nat := 4234773515840 * 51551971875
def durableTail : Nat := 3777555746459333 * 10000000
def gain : Nat := 3000000 * 10000000 * 51551971875

-- Multiply the discount series by m to the power of its number of terms.
def tailNumerator (p m : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => m * tailNumerator p m n + p ^ (n+1)

def durableAbove (amount p m tailPeriods : Nat) : Bool :=
  decide (amount * m^tailPeriods <
    durableFirst * m^tailPeriods + durableTail * tailNumerator p m tailPeriods)

example : (transientGap-durableFirst) * (100-95) > durableTail*95 := by decide
example : (transientGap-durableFirst) * (100-97) < durableTail*97 := by decide
example : durableAbove transientGap 99 100 37 = false := by decide
example : durableAbove transientGap 99 100 38 = true := by decide
example : durableAbove transientGap 1 1 31 = false := by decide
example : durableAbove transientGap 1 1 32 = true := by decide
example : transientGap < gain := by decide
example : durableAbove gain 99 100 29 = false := by decide
example : durableAbove gain 99 100 44 = true := by decide
