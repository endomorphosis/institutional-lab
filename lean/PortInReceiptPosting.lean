import Std

namespace PortInReceiptPosting

/-- Divisible receipt lots: take some cents from each for the focal bucket. -/
def canSplit : List Nat → Nat → Prop
  | [], x => x = 0
  | c :: cs, x => ∃ a rest, a ≤ c ∧ a + rest = x ∧ canSplit cs rest

/-- Compression of flexible lots preserves every attainable integer allocation. -/
theorem split_iff_le_sum (cs : List Nat) (x : Nat) :
    canSplit cs x ↔ x ≤ cs.sum := by
  induction cs generalizing x with
  | nil => simp [canSplit]
  | cons c cs ih =>
    simp only [canSplit, List.sum_cons]
    constructor
    · rintro ⟨a, rest, ha, heq, hr⟩
      have := (ih rest).mp hr
      omega
    · intro hx
      refine ⟨min x c, x - min x c, Nat.min_le_right .., ?_, (ih _).mpr ?_⟩
      · have := Nat.min_le_left x c
        omega
      · simp only [Nat.min_def]
        split <;> omega

/-- f/o are the focal-only and other-only receipts; cs are the flexible lots. -/
def feasible (f o : Nat) (cs : List Nat) (focalCap otherCap x : Nat) : Prop :=
  ∃ focalFlex otherFlex,
    canSplit cs focalFlex ∧ focalFlex + otherFlex = cs.sum ∧
    f + focalFlex = x ∧ x ≤ focalCap ∧ o + otherFlex ≤ otherCap

def bounds (f o e focalCap otherCap : Nat) : Nat × Nat :=
  (f + (e - (otherCap - o)), min focalCap (f + e))

def consistent (f o e focalCap otherCap : Nat) : Prop :=
  f ≤ focalCap ∧ o ≤ otherCap ∧ f + o + e ≤ focalCap + otherCap

/-- No arbitrary splitting or excess receipts can rescue inconsistent caps. -/
theorem feasible_implies_consistent (f o : Nat) (cs : List Nat) (a b x : Nat)
    (h : feasible f o cs a b x) : consistent f o cs.sum a b := by
  obtain ⟨y, z, _, hsum, hx, ha, hb⟩ := h
  simp only [consistent]
  omega

/-- Conditional sharp interval, with every interior integer amount feasible. -/
theorem exact_attribution (f o : Nat) (cs : List Nat) (a b x : Nat)
    (h : consistent f o cs.sum a b) :
    feasible f o cs a b x ↔
      (bounds f o cs.sum a b).1 ≤ x ∧ x ≤ (bounds f o cs.sum a b).2 := by
  obtain ⟨hf, ho, hc⟩ := h
  simp only [feasible, bounds, Nat.le_min]
  constructor
  · rintro ⟨y, z, _, hs, hx, ha, hb⟩
    omega
  · rintro ⟨hl, ha, hu⟩
    have hfx : f ≤ x := by omega
    have hy : x - f ≤ cs.sum := by omega
    refine ⟨x - f, cs.sum - (x - f), (split_iff_le_sum cs _).mpr hy, ?_, ?_, ha, ?_⟩ <;> omega

theorem consistent_has_allocation (f o : Nat) (cs : List Nat) (a b : Nat)
    (h : consistent f o cs.sum a b) :
    feasible f o cs a b (bounds f o cs.sum a b).1 := by
  apply (exact_attribution f o cs a b _ h).mpr
  obtain ⟨hf, ho, hc⟩ := h
  simp only [bounds, Nat.le_min]
  omega

/-- Same bulk cash and zero posting do not determine the focal amount. -/
theorem remittance_changes_lower_bound :
    (6000 + ([9000] : List Nat).sum = ([6000, 9000] : List Nat).sum) ∧
    bounds 6000 0 9000 10000 15000 = (6000, 10000) ∧
    bounds 0 0 15000 10000 15000 = (0, 10000) := by decide

end PortInReceiptPosting
