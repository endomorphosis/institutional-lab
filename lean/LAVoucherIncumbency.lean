import RecipientOverlap

/-! Two reported endpoint margins, conditional on a common 72-client frame.
    No claimant-level observations or continuity between endpoints is assumed. -/
namespace LAVoucherIncumbency

def Feasible (both onlyEarlier onlyLater neither : Int) : Prop :=
  0 ≤ both ∧ 0 ≤ onlyEarlier ∧ 0 ≤ onlyLater ∧ 0 ≤ neither ∧
  both + onlyEarlier = 20 ∧ both + onlyLater = 15 ∧
  both + onlyEarlier + onlyLater + neither = 72

theorem overlap_sharp (both : Int) :
    (∃ a b c, Feasible both a b c) ↔ 0 ≤ both ∧ both ≤ 15 := by
  have hsharp := RecipientOverlap.two_category_cells 72 20 15 both
  have hl : RecipientOverlap.lower 72 20 15 = 0 := by decide
  have hu : min (20 : Int) 15 = 15 := by decide
  rw [hl, hu] at hsharp
  constructor
  · rintro ⟨a, b, c, h⟩
    simp only [Feasible] at h
    apply hsharp.mp
    omega
  · intro h
    obtain ⟨hx, ha, hb, hc⟩ := hsharp.mpr h
    exact ⟨20 - both, 15 - both, 72 - 20 - 15 + both,
      hx, ha, hb, hc, by omega, by omega, by omega⟩

theorem net_diff_not_gross (both early late neither : Int)
    (h : Feasible both early late neither) : early = late + 5 := by
  simp only [Feasible] at h
  omega

theorem no_later_only_identifies_endpoints (both early late neither : Int)
    (h : Feasible both early late neither) (zero : late = 0) :
    both = 15 ∧ early = 5 ∧ neither = 52 := by
  simp only [Feasible] at h
  omega

theorem two_different_feasible_tables :
    Feasible 0 20 15 37 ∧ Feasible 15 5 0 52 := by
  unfold Feasible
  decide

/-- A three-group payment witness: both linked groups share the later
amount; all five earlier-only amounts are the same. All amounts are cents.
These are constructed panels, not observations or legal constraints. -/
def PaymentPanel (fall rise beforeFall beforeRise after earlierOnly : Int) : Prop :=
  0 ≤ fall ∧ 0 ≤ rise ∧ fall + rise = 15 ∧
  0 < beforeFall ∧ 0 < beforeRise ∧ 0 < after ∧ 0 < earlierOnly ∧
  after < beforeFall ∧ beforeRise < after ∧
  fall * beforeFall + rise * beforeRise + 5 * earlierOnly = 20 * 90720 ∧
  15 * after = 15 * 89881

theorem payment_decline_count_sharp (fall : Int) :
    (∃ rise beforeFall beforeRise after earlierOnly,
      PaymentPanel fall rise beforeFall beforeRise after earlierOnly) ↔
    0 ≤ fall ∧ fall ≤ 15 := by
  constructor
  · rintro ⟨rise, bf, br, a, eo, hf, hr, hs, _⟩
    omega
  · rintro ⟨hf, hu⟩
    refine ⟨15 - fall, 90000, 89000, 89881, 95880 - 200 * fall, ?_⟩
    unfold PaymentPanel
    omega

end LAVoucherIncumbency
