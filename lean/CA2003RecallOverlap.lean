import ProvisionalBallotOverlap

/-! Conditional ballot-table arithmetic. These results require a common
envelope and margins. They do not authenticate records, identify joint
choices, or imply any legal, causal, or empirical conclusion. -/
namespace CA2003RecallOverlap

structure County where
  turnout : Int
  recallYes : Int
  winner : Int

def County.lower (c : County) : Int :=
  ProvisionalBallotOverlap.lower c.turnout c.recallYes c.winner

def County.upper (c : County) : Int :=
  ProvisionalBallotOverlap.upper c.recallYes c.winner

/-- Every integer between the endpoints has a nonnegative integer table.
The remaining cells are Yes only, winner only, and neither. -/
theorem attainable_iff (c : County) (x : Int) :
    (∃ yesOnly winnerOnly neither : Int,
      0 ≤ x ∧ 0 ≤ yesOnly ∧ 0 ≤ winnerOnly ∧ 0 ≤ neither ∧
        x + yesOnly = c.recallYes ∧ x + winnerOnly = c.winner ∧
        x + yesOnly + winnerOnly + neither = c.turnout) ↔
      c.lower ≤ x ∧ x ≤ c.upper := by
  unfold County.lower County.upper
  rw [← ProvisionalBallotOverlap.feasible_iff]
  constructor
  · rintro ⟨y, w, z, hx, hy, hw, hz, ha, hb, hn⟩
    exact ⟨hx, by omega, by omega, by omega⟩
  · rintro ⟨hx, hy, hw, hz⟩
    exact ⟨c.recallYes-x, c.winner-x, c.turnout-c.recallYes-c.winner+x,
      hx, hy, hw, hz, by omega, by omega, by omega⟩

theorem county_bounds_nonempty (c : County)
    (hy : 0 ≤ c.recallYes) (hw : 0 ≤ c.winner)
    (hyn : c.recallYes ≤ c.turnout) (hwn : c.winner ≤ c.turnout) :
    c.lower ≤ c.upper :=
  ProvisionalBallotOverlap.endpoints_attainable _ _ _ hy hw hyn hwn

def County.add (a b : County) : County :=
  ⟨a.turnout+b.turnout, a.recallYes+b.recallYes, a.winner+b.winner⟩

def pooled : List County → County
  | [] => ⟨0, 0, 0⟩
  | c :: cs => c.add (pooled cs)

def sumLower : List County → Int
  | [] => 0
  | c :: cs => c.lower + sumLower cs

def sumUpper : List County → Int
  | [] => 0
  | c :: cs => c.upper + sumUpper cs

/-- Recording county margins cannot give wider outer bounds than pooling
the same rows and retaining only statewide marginals. -/
theorem pooled_contains_county_sum (cs : List County) :
    (pooled cs).lower ≤ sumLower cs ∧ sumUpper cs ≤ (pooled cs).upper := by
  induction cs with
  | nil => decide
  | cons c cs ih =>
    obtain ⟨lo, hi⟩ := ih
    have a := ProvisionalBallotOverlap.pooling_lowers_lower
      c.turnout c.recallYes c.winner (pooled cs).turnout (pooled cs).recallYes (pooled cs).winner
    have b := ProvisionalBallotOverlap.pooling_raises_upper
      c.recallYes c.winner (pooled cs).recallYes (pooled cs).winner
    change (c.add (pooled cs)).lower ≤ c.lower + sumLower cs ∧
      c.upper + sumUpper cs ≤ (c.add (pooled cs)).upper
    change (c.add (pooled cs)).lower ≤ c.lower + (pooled cs).lower at a
    change c.upper + (pooled cs).upper ≤ (c.add (pooled cs)).upper at b
    exact ⟨Int.le_trans a (by omega), Int.le_trans (by omega) b⟩

def countySumAttainable : List County → Int → Prop
  | [], total => total = 0
  | c :: cs, total => ∃ x, c.lower ≤ x ∧ x ≤ c.upper ∧ countySumAttainable cs (total-x)

/-- Because the county choices are independent and integer-contiguous,
all integers in the summed range are attained, not just its endpoints. -/
theorem county_sum_attainable_iff (cs : List County) (total : Int)
    (nonempty : ∀ c ∈ cs, c.lower ≤ c.upper) :
    countySumAttainable cs total ↔ sumLower cs ≤ total ∧ total ≤ sumUpper cs := by
  induction cs generalizing total with
  | nil =>
    change total = 0 ↔ 0 ≤ total ∧ total ≤ 0
    omega
  | cons c cs ih =>
    have head : c.lower ≤ c.upper := nonempty c (by simp)
    have tail : ∀ d ∈ cs, d.lower ≤ d.upper := by
      intro d hd
      exact nonempty d (List.mem_cons_of_mem _ hd)
    have width : sumLower cs ≤ sumUpper cs := by
      clear ih nonempty total head c
      induction cs with
      | nil => decide
      | cons d ds iw =>
        have hd : d.lower ≤ d.upper := tail d (by simp)
        have hds := iw (fun a ha => tail a (List.mem_cons_of_mem _ ha))
        change d.lower + sumLower ds ≤ d.upper + sumUpper ds
        omega
    change (∃ x, c.lower ≤ x ∧ x ≤ c.upper ∧ countySumAttainable cs (total-x)) ↔
      c.lower + sumLower cs ≤ total ∧ total ≤ c.upper + sumUpper cs
    constructor
    · rintro ⟨x, xl, xu, hx⟩
      obtain ⟨lo, hi⟩ := (ih (total-x) tail).mp hx
      omega
    · rintro ⟨lo, hi⟩
      refine ⟨max c.lower (total-sumUpper cs), by omega, by omega, ?_⟩
      apply (ih _ tail).mpr
      omega

/-- Winner votes outside the Yes group have the reverse endpoint order. -/
theorem winner_complement_bounds (winner lo hi x : Int) :
    (lo ≤ x ∧ x ≤ hi) ↔ (winner-hi ≤ winner-x ∧ winner-x ≤ winner-lo) := by
  omega

end CA2003RecallOverlap
