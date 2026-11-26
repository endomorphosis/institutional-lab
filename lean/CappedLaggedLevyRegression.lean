import CappedLaggedLevy

open CappedLaggedLevy

-- Cross-multiply the city's 1% local / 8% distribution capacity losses
-- and a cap 100 basis points above its exact, unshocked implied local rate.
def cityLimit (localCap distributionCap targetCents priorTicks : Nat) (second : Bool) : Prop :=
  let t := 1000 * targetCents
  let capNumerator := t - distributionCap * priorTicks + 1000 * localCap
  let lagNumerator := if second then capNumerator else priorTicks * localCap
  100 * localCap * t ≤ 99 * localCap * capNumerator + 92 * distributionCap * lagNumerator

instance (b d t q : Nat) (s : Bool) : Decidable (cityLimit b d t q s) := by
  unfold cityLimit
  infer_instance

example : ¬ cityLimit 676965569 87318359 53791273300 66206 false := by decide
example : cityLimit 676965569 87318359 53791273300 66206 true := by decide
example : ¬ cityLimit 32993262 11128316 2763337200 60820 false := by decide
example : ¬ cityLimit 32993262 11128316 2763337200 60820 true := by decide

-- Losing the local-dominance condition allows later shortfalls to return.
example : Step 1 2 9 4 2 4 ∧ Step 1 2 9 4 4 1 ∧ Step 1 2 9 4 1 4 := by
  unfold Step
  decide

example : gap 1 2 9 2 4 = 1 ∧ gap 1 2 9 4 1 = 0 ∧ gap 1 2 9 1 4 = 3 := by decide
