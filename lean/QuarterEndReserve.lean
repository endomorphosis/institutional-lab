import Std

namespace QuarterEndReserve

def reserve : List Int → Int
  | [] => 0
  | d :: ds => max d (reserve ds)

theorem reserve_nonneg (ds : List Int) : 0 ≤ reserve ds := by
  induction ds with
  | nil => simp [reserve]
  | cons d ds ih => simp only [reserve]; omega

theorem covers_iff (opening : Int) (ds : List Int) :
    reserve ds ≤ opening ↔ 0 ≤ opening ∧ ∀ d ∈ ds, d ≤ opening := by
  induction ds with
  | nil => simp [reserve]
  | cons d ds ih =>
    constructor
    · intro h
      simp only [reserve] at h
      have htail : reserve ds ≤ opening := by omega
      obtain ⟨h0, hmem⟩ := ih.mp htail
      refine ⟨h0, ?_⟩
      intro x hx
      rcases List.mem_cons.mp hx with heq | hds
      · subst x
        omega
      · exact hmem x hds
    · intro ⟨h0, hmem⟩
      have hd := hmem d (List.mem_cons_self ..)
      have hs : reserve ds ≤ opening :=
        ih.mpr ⟨h0, fun x hx => hmem x (List.mem_cons_of_mem _ hx)⟩
      simp only [reserve]
      omega

theorem pooling_le_separate (as bs : List Int) :
    reserve (List.zipWith (· + ·) as bs) ≤ reserve as + reserve bs := by
  induction as generalizing bs with
  | nil =>
    simp [reserve]
    exact reserve_nonneg bs
  | cons a as ih =>
    cases bs with
    | nil =>
      simp [reserve]
      have h := reserve_nonneg as
      omega
    | cons b bs =>
      have h := ih bs
      simp only [List.zipWith_cons_cons, reserve]
      omega

end QuarterEndReserve
