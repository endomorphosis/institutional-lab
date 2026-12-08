import Lean

namespace NhsFeedbackDelay

theorem delayed_value_sandwich {P : Type} (static delayed immediate : P → Prop)
    (value : P → Int) (s d i : P) (hs : static s) (hd : delayed d)
    (sd : ∀ p, static p → delayed p) (di : ∀ p, delayed p → immediate p)
    (bestD : ∀ p, delayed p → value p ≤ value d)
    (bestI : ∀ p, immediate p → value p ≤ value i) :
    value s ≤ value d ∧ value d ≤ value i :=
  ⟨bestD s (sd s hs), bestI d (di d hd)⟩

theorem strict_immediate_gain_partitions (static delayed immediate : Int)
    (sd : static ≤ delayed) (di : delayed ≤ immediate) :
    static < immediate ↔ static < delayed ∨ delayed < immediate := by
  omega

theorem final_blind_choice_fixed {A : Type} (w₀ w₁ : Int)
    (v₀ v₁ : A → Int) (choose : Bool → A)
    (blind : choose false = choose true) :
    w₀ * v₀ (choose false) + w₁ * v₁ (choose true) =
      w₀ * v₀ (choose false) + w₁ * v₁ (choose false) := by
  rw [← blind]

theorem identical_information_ties {P : Type} (static delayed : P → Prop)
    (same : ∀ p, static p ↔ delayed p)
    (value : P → Int) (s d : P) (hs : static s) (hd : delayed d)
    (bestS : ∀ p, static p → value p ≤ value s)
    (bestD : ∀ p, delayed p → value p ≤ value d) :
    value s = value d :=
  Int.le_antisymm (bestD s ((same s).mp hs)) (bestS d ((same d).mpr hd))

end NhsFeedbackDelay
