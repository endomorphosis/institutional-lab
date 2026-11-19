import Std

/-! Finite rational lotteries represented by natural multiplicities and integer
payoff units. Divide all totals by positive total weight for expectations.
Zero total weight is algebraically permitted but is not a probability law. -/
namespace AdmissionInformation

structure Draw where
  weight : Nat
  loss : Int
  deriving DecidableEq, Repr

def surplus (gain : Int) (d : Draw) : Int := (d.weight : Int) * (gain - d.loss)
def positive (g : Int) : List Draw → Int
  | [] => 0
  | d :: ds => max (surplus g d) 0 + positive g ds
def negative (g : Int) : List Draw → Int
  | [] => 0
  | d :: ds => max (-surplus g d) 0 + negative g ds
def net (g : Int) : List Draw → Int
  | [] => 0
  | d :: ds => surplus g d + net g ds
def before (g : Int) (ds : List Draw) : Int := max (net g ds) 0
def after (g : Int) (ds : List Draw) : Int := positive g ds

theorem decomposition (g : Int) (ds : List Draw) :
    net g ds = positive g ds - negative g ds := by
  induction ds with
  | nil => simp [net, positive, negative]
  | cons d ds ih => simp only [net, positive, negative]; omega

theorem totals_nonnegative (g : Int) (ds : List Draw) :
    0 ≤ positive g ds ∧ 0 ≤ negative g ds := by
  induction ds with
  | nil => simp [positive, negative]
  | cons d ds ih => simp only [positive, negative]; omega

/-- Observation value equals the smaller of profitable and avoided-loss totals. -/
theorem value_identity (g : Int) (ds : List Draw) :
    after g ds - before g ds = min (positive g ds) (negative g ds) := by
  have := decomposition g ds
  unfold after before
  omega

theorem observation_nonnegative (g : Int) (ds : List Draw) :
    before g ds ≤ after g ds := by
  have := value_identity g ds
  have := totals_nonnegative g ds
  omega

theorem positive_support (g : Int) (ds : List Draw) :
    0 < positive g ds ↔ ∃ d ∈ ds, 0 < surplus g d := by
  induction ds with
  | nil => simp [positive]
  | cons d ds ih =>
    have hn := totals_nonnegative g ds
    simp only [positive, List.mem_cons, exists_eq_or_imp]
    rw [← ih]
    omega

theorem negative_support (g : Int) (ds : List Draw) :
    0 < negative g ds ↔ ∃ d ∈ ds, surplus g d < 0 := by
  induction ds with
  | nil => simp [negative]
  | cons d ds ih =>
    have hn := totals_nonnegative g ds
    simp only [negative, List.mem_cons, exists_eq_or_imp]
    rw [← ih]
    omega

/-- Strict gain requires positive-weight draws on both strict sides of the threshold. -/
theorem strict_observation_iff (g : Int) (ds : List Draw) :
    before g ds < after g ds ↔
    (∃ d ∈ ds, 0 < surplus g d) ∧ (∃ d ∈ ds, surplus g d < 0) := by
  rw [← positive_support, ← negative_support]
  have := value_identity g ds
  omega

/-- No value if one common weakly optimal action works throughout the support. -/
theorem zero_value_iff (g : Int) (ds : List Draw) :
    after g ds = before g ds ↔
    (∀ d ∈ ds, surplus g d ≤ 0) ∨ (∀ d ∈ ds, 0 ≤ surplus g d) := by
  have h := strict_observation_iff g ds
  have hn := observation_nonnegative g ds
  constructor
  · intro he
    by_cases hp : ∃ d ∈ ds, 0 < surplus g d
    · right
      intro d hd
      by_cases hneg : surplus g d < 0
      · have hh := h.mpr ⟨hp, d, hd, by omega⟩
        omega
      · omega
    · left
      intro d hd
      by_cases hpos : 0 < surplus g d
      · exact False.elim (hp ⟨d, hd, hpos⟩)
      · omega
  · intro hs
    by_cases he : after g ds = before g ds
    · exact he
    have hh := h.mp (by omega)
    rcases hs with hs | hs
    · rcases hh.1 with ⟨d, hd, hx⟩; have := hs d hd; omega
    · rcases hh.2 with ⟨d, hd, hx⟩; have := hs d hd; omega

def policyValue (g : Int) (extract : Draw → Bool) : List Draw → Int
  | [] => 0
  | d :: ds => (if extract d then surplus g d else 0) + policyValue g extract ds

theorem policy_upper (g : Int) (extract : Draw → Bool) (ds : List Draw) :
    policyValue g extract ds ≤ after g ds := by
  unfold after
  induction ds with
  | nil => simp [policyValue, positive]
  | cons d ds ih =>
    simp only [policyValue, positive]
    split <;> omega

theorem policy_attains (g : Int) (ds : List Draw) :
    policyValue g (fun d => decide (0 < surplus g d)) ds = after g ds := by
  unfold after
  induction ds with
  | nil => simp [policyValue, positive]
  | cons d ds ih =>
    simp only [policyValue, positive, ih]
    by_cases h : 0 < surplus g d
    · simp [h]; omega
    · simp [h]; omega

end AdmissionInformation
