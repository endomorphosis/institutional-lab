import Std

namespace SuccessionDeposition

structure Reign where
  duration : Nat
  deposed : Bool

def observe (a b : Reign) : Nat × Nat × Nat :=
  (2, a.duration + b.duration, a.deposed.toNat + b.deposed.toNat)

def byHorizon (h : Nat) (a b : Reign) : Nat :=
  (if a.deposed && decide (a.duration ≤ h) then 1 else 0) +
  (if b.deposed && decide (b.duration ≤ h) then 1 else 0)

theorem swap_keeps_summary (a b : Nat) :
    observe ⟨a, true⟩ ⟨b, false⟩ = observe ⟨a, false⟩ ⟨b, true⟩ := by
  rfl

theorem swap_changes_horizon (a b h : Nat) (early : a ≤ h) (late : h < b) :
    byHorizon h ⟨a, true⟩ ⟨b, false⟩ = 1 ∧
    byHorizon h ⟨a, false⟩ ⟨b, true⟩ = 0 := by
  have hlate : ¬b ≤ h := by omega
  simp [byHorizon, early, hlate]

theorem no_summary_classifier (a b h : Nat) (early : a ≤ h) (late : h < b) :
    ¬ ∃ f : Nat × Nat × Nat → Nat, ∀ x y : Reign, f (observe x y) = byHorizon h x y := by
  rintro ⟨f, hf⟩
  have p := hf ⟨a, true⟩ ⟨b, false⟩
  have q := hf ⟨a, false⟩ ⟨b, true⟩
  obtain ⟨hp, hq⟩ := swap_changes_horizon a b h early late
  have impossible : (1 : Nat) = 0 :=
    hp.symm.trans (p.symm.trans (congrArg f (swap_keeps_summary a b) |>.trans (q.trans hq)))
  omega

-- Closed ±0.5 percentage point bands, cross-multiplied as integer constraints.
theorem authors_rounded_bounds (p e s : Nat)
    (hp : 31 * 451 ≤ 200 * p ∧ 200 * p ≤ 33 * 451)
    (he : 97 * 386 ≤ 200 * e ∧ 200 * e ≤ 99 * 386)
    (hs : 113 * 124 ≤ 200 * s ∧ 200 * s ≤ 115 * 124) :
    70 ≤ p ∧ p ≤ 74 ∧ 188 ≤ e ∧ e ≤ 191 ∧ s = 71 := by
  omega

theorem authors_rank_robust (p e s : Nat)
    (hp : 31 * 451 ≤ 200 * p ∧ 200 * p ≤ 33 * 451)
    (he : 97 * 386 ≤ 200 * e ∧ 200 * e ≤ 99 * 386)
    (hs : 113 * 124 ≤ 200 * s ∧ 200 * s ≤ 115 * 124) :
    p * 386 < e * 451 ∧ p * 124 < s * 451 := by
  obtain ⟨_, _, _, _, _⟩ := authors_rounded_bounds p e s hp he hs
  omega

end SuccessionDeposition
