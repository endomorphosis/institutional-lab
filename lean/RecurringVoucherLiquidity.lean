import Lean

namespace RecurringVoucherLiquidity

-- Positive delta is received cash; negative delta is a payment.
def required : List Int → Int
  | [] => 0
  | delta :: rest => max 0 (required rest - delta)

-- Check the empty prefix as well as every balance after an event.
def feasible (opening : Int) : List Int → Prop
  | [] => 0 ≤ opening
  | delta :: rest => 0 ≤ opening ∧ feasible (opening + delta) rest

def prefixes : List Int → List Int
  | [] => [0]
  | delta :: rest => 0 :: (prefixes rest).map (delta + ·)

theorem feasible_iff_prefix_balances (cash : List Int) (opening : Int) :
    feasible opening cash ↔ ∀ change ∈ prefixes cash, 0 ≤ opening + change := by
  induction cash generalizing opening with
  | nil => simp [prefixes, feasible]
  | cons delta rest ih =>
    simp [feasible, prefixes, ih, List.forall_mem_cons, Int.add_assoc]

theorem required_nonnegative (cash : List Int) : 0 ≤ required cash := by
  cases cash with
  | nil => simp [required]
  | cons delta rest => exact Int.le_max_left _ _

theorem feasible_iff_minimum (cash : List Int) (opening : Int) :
    feasible opening cash ↔ required cash ≤ opening := by
  induction cash generalizing opening with
  | nil => simp [feasible, required]
  | cons delta rest ih =>
    simp only [feasible, required, ih, Int.max_le]
    omega

theorem sharp_threshold (cash : List Int) :
    feasible (required cash) cash ∧
    (∀ opening < required cash, ¬ feasible opening cash) := by
  constructor
  · exact (feasible_iff_minimum cash (required cash)).2 (Int.le_refl _)
  · intro opening lower hf
    have bound := (feasible_iff_minimum cash opening).1 hf
    omega

end RecurringVoucherLiquidity
