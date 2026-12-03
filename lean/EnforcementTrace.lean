import Std

/-! Observation logic for a fixed finite record. Natural numbers are actor IDs,
not scores. No claim is made about unobserved time between observations. -/
namespace EnforcementTrace

structure Control where
  controller : Nat
  custodian : Nat
  deriving DecidableEq

/-- The recorded new controller *and* custodian must be the named successor,
    who must not be the outgoing actor. Event identity is an external premise. -/
def JointInstall (incumbent successor : Nat) (installed : Control) : Prop :=
  incumbent ≠ successor ∧ installed.controller = successor ∧ installed.custodian = successor

/-- The installation snapshot and every available follow-up row agree. -/
def Retains (successor : Nat) (installed : Control) (followup : List Control) : Prop :=
  installed = ⟨successor, successor⟩ ∧ ∀ row ∈ followup, row = ⟨successor, successor⟩

theorem either_role_mismatch_breaks_retention (successor : Nat)
    (installed row : Control) (followup : List Control)
    (hmem : row ∈ followup) (hwrong : row.controller ≠ successor ∨ row.custodian ≠ successor) :
    ¬ Retains successor installed followup := by
  intro h
  have hrow := h.2 row hmem
  rcases hwrong with hc | ht
  · exact hc (congrArg Control.controller hrow)
  · exact ht (congrArg Control.custodian hrow)

/-- Even equal-length histories with the same recorded installation and the
    same closing pair can disagree about retention. Only custody needs to vary. -/
theorem same_endpoints_different_retention (incumbent successor : Nat)
    (h : incumbent ≠ successor) :
    ∃ installed closing : Control, ∃ a b : List Control,
      JointInstall incumbent successor installed ∧
      a.length = b.length ∧ a.getLast? = some closing ∧ b.getLast? = some closing ∧
      Retains successor installed a ∧ ¬ Retains successor installed b := by
  let both : Control := ⟨successor, successor⟩
  let divided : Control := ⟨successor, incumbent⟩
  refine ⟨both, both, [both, both], [divided, both], ?_, rfl, rfl, rfl, ?_, ?_⟩
  · exact ⟨h, rfl, rfl⟩
  · refine ⟨rfl, ?_⟩
    intro row hrow
    simpa [both] using hrow
  · apply either_role_mismatch_breaks_retention successor both divided [divided, both]
    · simp
    · exact Or.inr h

end EnforcementTrace
