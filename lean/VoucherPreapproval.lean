import Std

/-! One modeled preapproval funding ground from § 982.355(c)(5);
    not a determination of legal eligibility, actual denial or payment. -/
namespace VoucherPreapproval

def fundingGround (billed rises shortfall : Bool) : Bool :=
  billed && rises && shortfall

def evidenceAllows (observed : Option Bool) (value : Bool) : Prop :=
  observed = none ∨ observed = some value

theorem payer_switch_iff (rises shortfall : Bool) :
    (fundingGround true rises shortfall = true ∧
      fundingGround false rises shortfall = false) ↔
      rises = true ∧ shortfall = true := by
  cases rises <;> cases shortfall <;> decide

theorem same_cost_control (billed shortfall : Bool) :
    fundingGround billed false shortfall = false := by
  simp [fundingGround]

theorem sufficient_funds_control (billed rises : Bool) :
    fundingGround billed rises false = false := by
  simp [fundingGround]

theorem present_possible_iff (eb er es : Option Bool) :
    (∃ b r s, evidenceAllows eb b ∧ evidenceAllows er r ∧ evidenceAllows es s ∧
      fundingGround b r s = true) ↔
    (evidenceAllows eb true ∧ evidenceAllows er true ∧ evidenceAllows es true) := by
  constructor
  · rintro ⟨b, r, s, hb, hr, hs, hg⟩
    cases b <;> cases r <;> cases s <;> simp [fundingGround] at hg
    exact ⟨hb, hr, hs⟩
  · rintro ⟨hb, hr, hs⟩
    exact ⟨true, true, true, hb, hr, hs, rfl⟩

theorem absorbed_rules_out_ground_with_missing_inputs (er es : Option Bool) :
    ¬ ∃ b r s, evidenceAllows (some false) b ∧ evidenceAllows er r ∧ evidenceAllows es s ∧
      fundingGround b r s = true := by
  rw [present_possible_iff]
  simp [evidenceAllows]

end VoucherPreapproval
