import Std

/-! Capacity bookkeeping for recorded first choices. Not an admission algorithm. -/
namespace FirstChoiceLoad

structure Row where
  demand : Nat
  vacancies : Nat
  firstAccepted : Nat

def total (f : Row → Nat) (rows : List Row) : Nat := (rows.map f).sum
def shortage (r : Row) : Nat := r.demand - r.vacancies
def missed (r : Row) : Nat := r.demand - r.firstAccepted
def overCapacity (r : Row) : Nat := r.firstAccepted - r.vacancies

theorem pooled_le_disaggregated (rows : List Row) :
    total Row.demand rows - total Row.vacancies rows ≤ total shortage rows := by
  induction rows with
  | nil => simp [total]
  | cons r rs ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    simp only [shortage] at ih ⊢
    omega

theorem local_shortage_le_missed_plus_excess (rows : List Row) :
    total shortage rows ≤ total missed rows + total overCapacity rows := by
  induction rows with
  | nil => simp [total]
  | cons r rs ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    simp only [shortage, missed, overCapacity] at ih ⊢
    omega

end FirstChoiceLoad
