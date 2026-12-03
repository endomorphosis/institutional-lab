import Std

/-!
An abstract two-route accounting model. Both a changed-default route and an
unchanged-default route are allowed. Marginal totals fix neither route loads
nor the distribution of active and automatic selections across those routes.
There are no assumptions about capacity, county populations, or actual choice.
-/
namespace DefaultRouteExposure

structure Loads where
  automaticChanged : Nat
  automaticUnchanged : Nat
  activeChanged : Nat
  activeUnchanged : Nat

def automaticTotal (r : Loads) : Nat :=
  r.automaticChanged + r.automaticUnchanged

def activeTotal (r : Loads) : Nat :=
  r.activeChanged + r.activeUnchanged

/-- Without route-level counts or constraints, the sharp joint set is the
    entire integer rectangle under these selection-mode margins. -/
theorem exposure_rectangle (automatic active a b : Nat) :
    (∃ r : Loads, automaticTotal r = automatic ∧ activeTotal r = active ∧
       r.automaticChanged = a ∧ r.activeChanged = b) ↔
    a ≤ automatic ∧ b ≤ active := by
  constructor
  · rintro ⟨r, ht, hu, ha, hb⟩
    unfold automaticTotal at ht
    unfold activeTotal at hu
    omega
  · rintro ⟨ha, hb⟩
    refine ⟨⟨a, automatic - a, b, active - b⟩, ?_, ?_, rfl, rfl⟩
    · simp only [automaticTotal]
      omega
    · simp only [activeTotal]
      omega

end DefaultRouteExposure
