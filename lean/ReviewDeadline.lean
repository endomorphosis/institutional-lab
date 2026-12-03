import Std

/-! Conditional cash and timing identities for a flagged resident.
A correct ledger at review does not restore an expired service window. -/
namespace ReviewDeadline

def fullHold (cash target : Nat) : Nat := min cash target
def protectedHold (cash target due : Nat) : Nat := min (cash - due) target

def timely (cash hold due : Nat) : Prop := due ≤ cash - hold

def terminal (cash inflow due penalty hold early : Int) : Int :=
  (cash - hold - early) + inflow + (hold - penalty) - (due - early)

theorem protected_keeps_preexisting_access (cash target due : Nat) :
    timely cash (protectedHold cash target due) due ↔ due ≤ cash := by
  have h := Nat.min_le_left (cash - due) target
  unfold protectedHold timely
  omega

theorem full_requires_invoice_and_target (cash target due : Nat) (positive : 0 < due) :
    timely cash (fullHold cash target) due ↔ due + target ≤ cash := by
  unfold fullHold timely
  simp only [Nat.min_def]
  split <;> omega

theorem protected_concedes_at_most_full (cash target due : Nat) :
    protectedHold cash target due ≤ fullHold cash target := by
  unfold protectedHold fullHold
  exact Nat.le_min.mpr ⟨Nat.le_trans (Nat.min_le_left _ _) (Nat.sub_le _ _),
    Nat.min_le_right _ _⟩

/-- Held principal either offsets final collection or comes back; any
invoice not paid early is paid at settlement. No discount or fees. -/
theorem terminal_net (cash inflow due penalty hold early : Int) :
    terminal cash inflow due penalty hold early = cash + inflow - due - penalty := by
  unfold terminal
  omega

/-- A sufficient collectible-inflow condition: if the early movements
fit initial cash, an inflow at least as large as invoice plus penalty
covers any residual invoice and any penalty not secured by the hold. -/
theorem late_inflow_covers_residual (cash hold early inflow due penalty : Nat)
    (earlyFits : hold + early ≤ cash) (inflowFits : due + penalty ≤ inflow) :
    (due - early) + (penalty - hold) ≤ cash - hold - early + inflow := by
  omega

theorem same_net_different_access :
    terminal 5 9 5 0 4 0 = terminal 5 9 5 0 0 5 ∧
    ¬ timely 5 (fullHold 5 4) 5 ∧ timely 5 (protectedHold 5 4 5) 5 := by
  unfold timely
  decide

end ReviewDeadline
