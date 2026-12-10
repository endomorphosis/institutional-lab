import Std

/-! Arithmetic and clock semantics for the recorded Oregon lottery
estimates. Not regression verification, a transport proof, or a model of
enrollment behavior. The printed coefficients are integer-scaled. -/
namespace OregonLotteryCoverage

def indicator (b : Bool) : Int := if b then 1 else 0

def priorOnly (ever ending : Bool) : Bool := ever && !ending

theorem nested_endpoint_split (ever ending : Bool)
    (nested : ending = true → ever = true) :
    indicator ever = indicator ending + indicator (priorOnly ever ending) := by
  cases ever <;> cases ending <;> simp_all [indicator, priorOnly]

theorem same_linear_contrast (ever ending prior : Int)
    (linear : ever = ending + prior) : ever - ending = prior := by omega

theorem published_adult_contrasts :
    (256 : Int) - 148 = 108 ∧ (141 : Int) - 106 = 35 := by decide

theorem published_lottery_partition :
    29834 + 45088 = (74922 : Nat) ∧
    35169 - 29834 = (5335 : Nat) ∧
    (89824 - 35169) - 45088 = (9567 : Nat) ∧
    5335 + 9567 = (14902 : Nat) := by decide

/-- Inputs are positive integer thousandths. Each displayed number gets a
    half-unit envelope. Strict inequalities ensure nonempty interior
    overlap, not that any particular hidden rounded number was used. -/
def ratioOverlap (child adult ratio : Nat) : Prop :=
  0 < child ∧ 0 < adult ∧ 0 < ratio ∧
    (2 * child - 1) * 2000 < (2 * ratio + 1) * (2 * adult + 1) ∧
    (2 * ratio - 1) * (2 * adult - 1) < (2 * child + 1) * 2000

theorem published_ratio_overlaps :
    ratioOverlap 23 224 103 ∧ ratioOverlap 24 223 110 ∧ ratioOverlap 20 211 93 ∧
    ratioOverlap 10 152 68 ∧ ratioOverlap 8 141 59 := by
  simp only [ratioOverlap]
  decide

theorem published_household_frame_counts :
    (66385 : Nat) - 66210 = 175 ∧ (53147 : Nat) - 274 = 52873 := by decide

theorem published_household_point_differences :
    (24 : Int) - 8 = 16 ∧ (223 : Int) - 141 = 82 := by decide

end OregonLotteryCoverage
