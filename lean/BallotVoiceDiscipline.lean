import Std

namespace BallotVoiceDiscipline

def margin (ordinary provisional counted : Int) : Int :=
  2 * (ordinary + provisional) - counted

theorem margin_mono (ordinary a b counted : Int) (h : a ≤ b) :
    margin ordinary a counted ≤ margin ordinary b counted := by
  unfold margin
  omega

theorem removal_at_all_voices (ordinary lower x counted quorum : Int)
    (hx : lower ≤ x) (hq : quorum ≤ counted)
    (hm : 0 < margin ordinary lower counted) :
    quorum ≤ counted ∧ 0 < margin ordinary x counted := by
  have hm' := margin_mono ordinary lower x counted hx
  exact ⟨hq, by omega⟩

def advantage (gain loss compliant divert : Int) : Int :=
  gain - loss * (divert - compliant)

theorem advantage_bounds (gain loss c₀ c c₁ d₀ d d₁ : Int)
    (hl : 0 ≤ loss) (hc₀ : c₀ ≤ c) (hc₁ : c ≤ c₁)
    (hd₀ : d₀ ≤ d) (hd₁ : d ≤ d₁) :
    advantage gain loss c₀ d₁ ≤ advantage gain loss c d ∧
    advantage gain loss c d ≤ advantage gain loss c₁ d₀ := by
  have h₁ := Int.mul_le_mul_of_nonneg_left (show d - c ≤ d₁ - c₀ by omega) hl
  have h₂ := Int.mul_le_mul_of_nonneg_left (show d₀ - c₁ ≤ d - c by omega) hl
  unfold advantage
  omega

theorem equal_removal_cancels (gain loss removal : Int) :
    advantage gain loss removal removal = gain := by simp [advantage]

end BallotVoiceDiscipline
