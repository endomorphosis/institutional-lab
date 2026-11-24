import Std

namespace EligibilitySelection

/-- Split an observed outcome total across two strata with known capacities. -/
def Feasible (total highCap lowCap x : Int) : Prop :=
  0 ≤ x ∧ x ≤ highCap ∧ 0 ≤ total - x ∧ total - x ≤ lowCap

def lower (total lowCap : Int) : Int := max 0 (total - lowCap)
def upper (total highCap : Int) : Int := min highCap total

/-- The pooled observation and capacities are exactly equivalent to an interval. -/
theorem feasible_interval (total highCap lowCap x : Int) :
    Feasible total highCap lowCap x ↔
      lower total lowCap ≤ x ∧ x ≤ upper total highCap := by
  unfold Feasible lower upper
  rw [Int.max_def, Int.min_def]
  split <;> split <;> omega

/-- A nonempty interval admits both endpoint splits, not just outer bounds. -/
theorem endpoints_feasible (total highCap lowCap : Int)
    (h : lower total lowCap ≤ upper total highCap) :
    Feasible total highCap lowCap (lower total lowCap) ∧
      Feasible total highCap lowCap (upper total highCap) := by
  rw [feasible_interval, feasible_interval]
  omega

/-- Denominator-cleared mean at the baseline roster minus the baseline mean.
    Both populations have mass n; b and p are the baseline and observed eligible
    masses of the high stratum. The supplied pooled outcome totals are y0 and t. -/
def contrast (n b p y0 t x : Int) : Int :=
  b * (n - p) * x + (n - b) * p * (t - x) - p * (n - p) * y0

theorem contrast_affine (n b p y0 t x : Int) :
    contrast n b p y0 t x =
      ((n - b) * p * t - p * (n - p) * y0) + n * (b - p) * x := by
  unfold contrast
  simp only [Int.sub_mul, Int.mul_sub, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

/-- With more high-stratum mass in the baseline, its upper feasible contribution
    gives the upper contrast. No sign is assumed for the contrast itself. -/
theorem contrast_monotone (n b p y0 t x z : Int)
    (hn : 0 ≤ n) (hb : p ≤ b) (hx : x ≤ z) :
    contrast n b p y0 t x ≤ contrast n b p y0 t z := by
  rw [contrast_affine, contrast_affine]
  have hs := Int.mul_nonneg hn (show 0 ≤ b - p by omega)
  have hm := Int.mul_le_mul_of_nonneg_left hx hs
  omega

/-- With less high-stratum mass in the baseline, the bounds reverse. -/
theorem contrast_antitone (n b p y0 t x z : Int)
    (hn : 0 ≤ n) (hb : b ≤ p) (hx : x ≤ z) :
    contrast n b p y0 t z ≤ contrast n b p y0 t x := by
  rw [contrast_affine, contrast_affine]
  have hs := Int.mul_nonneg hn (show 0 ≤ p - b by omega)
  have hm := Int.mul_le_mul_of_nonneg_left hx hs
  simp only [Int.mul_sub, Int.sub_mul] at hm ⊢
  omega

/-- When the eligible roster is at least as high-stratum-heavy, both
    bounds for the contrast are attained by feasible splits. -/
theorem antitone_bounds_attained (n b p y0 t highCap lowCap x : Int)
    (hn : 0 ≤ n) (hb : b ≤ p) (hx : Feasible t highCap lowCap x) :
    let lo := lower t lowCap
    let hi := upper t highCap
    Feasible t highCap lowCap lo ∧ Feasible t highCap lowCap hi ∧
      contrast n b p y0 t hi ≤ contrast n b p y0 t x ∧
      contrast n b p y0 t x ≤ contrast n b p y0 t lo := by
  obtain ⟨hl, hh⟩ := (feasible_interval t highCap lowCap x).mp hx
  obtain ⟨hlo, hhi⟩ := endpoints_feasible t highCap lowCap (by omega)
  exact ⟨hlo, hhi, contrast_antitone n b p y0 t x _ hn hb hh,
    contrast_antitone n b p y0 t _ x hn hb hl⟩

/-- Equal roster composition leaves no ambiguity about the contrast numerator. -/
theorem identical_mix (n b y0 t x : Int) :
    contrast n b b y0 t x = b * (n - b) * (t - y0) := by
  rw [contrast_affine]
  simp only [Int.sub_self, Int.mul_zero, Int.add_zero, Int.mul_sub,
    Int.sub_mul, Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

end EligibilitySelection
