import Std

namespace SuccessionRetention

def stay (den chance stayValue exitValue office : Int) (selected : Bool) : Bool :=
  decide (den * exitValue ≤ den * stayValue + (if selected then chance * office else 0))

theorem strict_exit_flip_iff (den chance home away office : Int) :
    (stay den chance home away office false = false ∧
      stay den chance home away office true = true) ↔
      den * home < den * away ∧ den * away ≤ den * home + chance * office := by
  simp [stay] <;> omega

theorem no_flip_without_award (den chance home away office : Int)
    (h : chance * office = 0) :
    stay den chance home away office false = stay den chance home away office true := by
  simp [stay, h]

theorem nonnegative_award_preserves_staying (den chance home away office : Int)
    (h : 0 ≤ chance * office) (hs : stay den chance home away office false = true) :
    stay den chance home away office true = true := by
  simp [stay] at hs ⊢
  omega

end SuccessionRetention
