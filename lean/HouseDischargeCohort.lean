import Std

/-! Local classification and threshold arithmetic. Gate flags mean the
corresponding positive event was recorded in the chosen observation
contract. A false flag is not an assertion of historical nonoccurrence.
There is no document parser, legal conclusion, or causal vote claim. -/
namespace HouseDischargeCohort

structure Record where
  entered : Bool
  dischargeAdopted : Bool
  ruleAdopted : Bool
  billPassed : Bool
  alternatePassed : Bool

def direct (r : Record) : Bool :=
  r.entered && r.dischargeAdopted && r.ruleAdopted && r.billPassed

/-- Only alternate passage already linked to this same measure is coded. -/
def pooled (r : Record) : Bool := direct r || r.alternatePassed

theorem direct_requires_gates (r : Record) :
    direct r = true ↔ r.entered = true ∧ r.dischargeAdopted = true ∧
      r.ruleAdopted = true ∧ r.billPassed = true := by
  simp only [direct, Bool.and_eq_true]
  exact ⟨fun ⟨⟨⟨a,b⟩,c⟩,d⟩ => ⟨a,b,c,d⟩,
    fun ⟨a,b,c,d⟩ => ⟨⟨⟨a,b⟩,c⟩,d⟩⟩

theorem pooled_either (r : Record) :
    pooled r = true ↔ direct r = true ∨ r.alternatePassed = true := by
  simp [pooled]

private def directOnly : Record := ⟨true,true,true,true,false⟩
private def altOnly : Record := ⟨true,false,false,false,true⟩

theorem pooled_not_direct :
    pooled directOnly = true ∧ direct directOnly = true ∧ directOnly.alternatePassed = false ∧
      pooled altOnly = true ∧ direct altOnly = false ∧ altOnly.alternatePassed = true := by
  decide

/-- Only a positive fixed set of recorded Yea/Nay votes enters this
threshold. Other quorum or procedural assumptions are held outside it. -/
abbrev Suspension (yea nay : Nat) : Prop :=
  0 < yea + nay ∧ 2 * (yea + nay) ≤ 3 * yea

theorem suspension_ratio (yea nay : Nat) :
    Suspension yea nay ↔ 0 < yea + nay ∧ 2 * nay ≤ yea := by
  unfold Suspension
  omega

def minYea (cast : Nat) : Nat := (2 * cast + 2) / 3

theorem fixed_denominator (yea nay cast : Nat) (held : yea + nay = cast) (positive : 0 < cast) :
    Suspension yea nay ↔ minYea cast ≤ yea := by
  unfold Suspension minYea
  omega

theorem fixed_minima :
    minYea 389 = 260 ∧ minYea 402 = 268 ∧ 218 < minYea 389 ∧ 218 < minYea 402 := by
  decide

/-- Under the fixed observed cast count and a hypothetical bound of
218 signer-only Yeas, neither margin can pass. This does not hold as
stated if removing voters also shrinks the denominator. -/
theorem signer_only_fails (yea nay : Nat) (only : yea ≤ 218)
    (held : yea + nay = 389 ∨ yea + nay = 402) : ¬ Suspension yea nay := by
  intro pass
  rcases held with h | h
  · have bound := (fixed_denominator yea nay 389 h (by decide)).mp pass
    rw [fixed_minima.1] at bound
    omega
  · have bound := (fixed_denominator yea nay 402 h (by decide)).mp pass
    rw [fixed_minima.2.1] at bound
    omega

theorem reduced_cast_can_pass :
    ¬ Suspension 218 171 ∧ ¬ Suspension 218 184 ∧ Suspension 218 0 := by
  decide

end HouseDischargeCohort
