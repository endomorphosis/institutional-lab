import Std

/-! A missing meal-phase observation is not a reached phase with zero intake.
The arithmetic here models only the stated streak classifier. -/
namespace FounderPhaseReceipt

def streak (flags : Option Nat → Bool) : List (Option Nat) → Bool
  | a :: b :: tail => (flags a && flags b) || streak flags (b :: tail)
  | _ => false

def observedZero : Option Nat → Bool
  | some 0 => true
  | _ => false

def treatingMissingAsZero (x : Option Nat) : Bool :=
  observedZero x || x.isNone

theorem streak_monotone (f g : Option Nat → Bool)
    (h : ∀ x, f x = true → g x = true) (xs : List (Option Nat))
    (hp : streak f xs = true) : streak g xs = true := by
  match xs with
  | [] => simp [streak] at hp
  | [_] => simp [streak] at hp
  | a :: b :: tail =>
    simp only [streak, Bool.or_eq_true, Bool.and_eq_true] at hp ⊢
    rcases hp with ⟨ha, hb⟩ | ht
    · exact Or.inl ⟨h a ha, h b hb⟩
    · exact Or.inr (streak_monotone f g h (b :: tail) ht)

theorem imputation_can_only_add (xs : List (Option Nat))
    (hp : streak observedZero xs = true) : streak treatingMissingAsZero xs = true := by
  apply streak_monotone observedZero treatingMissingAsZero _ xs hp
  intro x hx
  simp [treatingMissingAsZero, hx]

/-- Neither zero imputation nor dropping the missing period is equivalent
to preserving the original scheduled tick sequence. -/
theorem missing_breaks_streak :
    streak observedZero [some 0, none, some 0] = false ∧
    streak treatingMissingAsZero [some 0, none, some 0] = true ∧
    streak observedZero [some 0, some 0] = true := by decide

end FounderPhaseReceipt
