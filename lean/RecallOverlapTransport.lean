import CA2003RecallOverlap

/-! Cross-county conditional-rate arithmetic. The turnout, vote margins and
observed cells are inputs. These lemmas establish neither data provenance
nor a causal explanation, forecast rule, or regime prediction. -/
namespace RecallOverlapTransport

/-- With distinct replacement denominators, compare all feasible count pairs
by cross-multiplication. No assumption of the same count is made. -/
theorem feasible_share_order (a b : CA2003RecallOverlap.County)
    (x y : Int) (ha : 0 ≤ a.winner) (hb : 0 ≤ b.winner)
    (hx : x ≤ a.upper) (hy : b.lower ≤ y)
    (hgap : a.upper * b.winner < b.lower * a.winner) :
    x * b.winner < y * a.winner := by
  exact Int.lt_of_le_of_lt (Int.mul_le_mul_of_nonneg_right hx hb)
    (Int.lt_of_lt_of_le hgap (Int.mul_le_mul_of_nonneg_right hy ha))

def elDorado : CA2003RecallOverlap.County := ⟨98558, 39907, 70749⟩
def sanFrancisco : CA2003RecallOverlap.County := ⟨341055, 292744, 125438⟩

/-- Under the two margins-only envelopes, a feasible El Dorado share of
replacement ballots also voting No is always below any feasible SF share. -/
theorem county_margins_separate (x y : Int)
    (hx : x ≤ elDorado.upper) (hy : sanFrancisco.lower ≤ y) :
    x * sanFrancisco.winner < y * elDorado.winner := by
  exact feasible_share_order elDorado sanFrancisco x y (by decide) (by decide)
    hx hy (by decide)

/-- Transporting SF's other conditional rate fails in the reverse direction:
it would imply less overlap than the El Dorado margins permit. -/
theorem opposite_transport_fails_below_floor :
    (80755 : Int) * elDorado.recallYes < elDorado.lower * sanFrancisco.recallYes := by
  decide

theorem el_dorado_bounds_and_observation :
    elDorado.lower = 12098 ∧ elDorado.upper = 39907 ∧
    elDorado.lower ≤ 12795 ∧ 12795 ≤ elDorado.upper ∧
    12795 - elDorado.lower = 697 ∧
    12795 + 27112 = elDorado.recallYes ∧ 12795 + 57954 = elDorado.winner ∧
    12795 + 27112 + 57954 + 697 = elDorado.turnout := by
  decide

theorem overall_majority_reverses_but_examples_agree :
    (2 * 12795 : Int) < 70749 ∧ (125438 : Int) < 2 * 80755 ∧
    (3368 : Int) < 2 * 2905 ∧ (26434 : Int) < 2 * 24702 ∧
    (2 * 135 : Int) < 37507 ∧ (2 * 567 : Int) < 26285 := by
  decide

end RecallOverlapTransport
