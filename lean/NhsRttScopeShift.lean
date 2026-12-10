import Std

/-! Accounting across two reporting frames; the add-backs are not observed. -/
namespace NhsRttScopeShift

def commonFrameChange (opening closing omittedOpen omittedClose : Int) : Int :=
  (closing + omittedClose) - (opening + omittedOpen)

theorem frame_change_decomposition (a b oa ob : Int) :
    commonFrameChange a b oa ob = (b - a) + (ob - oa) := by
  unfold commonFrameChange
  omega

theorem omitted_delta_break_even (a b oa ob : Int) :
    commonFrameChange a b oa ob = 0 ↔ ob - oa = a - b := by
  unfold commonFrameChange
  omega

theorem omitted_delta_reversal (a b oa ob : Int) :
    0 < commonFrameChange a b oa ob ↔ a - b + 1 ≤ ob - oa := by
  unfold commonFrameChange
  omega

theorem same_omitted_stock_leaves_change (a b o : Int) :
    commonFrameChange a b o o = b - a := by
  unfold commonFrameChange
  omega

theorem additive_stock_differences (a b c oa ob oc : Int) :
    commonFrameChange a b oa ob + commonFrameChange b c ob oc =
      commonFrameChange a c oa oc := by
  unfold commonFrameChange
  omega

theorem additive_interval (a b oa lo high ob : Int)
    (hl : lo ≤ ob - oa) (hh : ob - oa ≤ high) :
    (b - a) + lo ≤ commonFrameChange a b oa ob ∧
      commonFrameChange a b oa ob ≤ (b - a) + high := by
  unfold commonFrameChange
  omega

theorem fixed_reports_allow_opposite_signs (a b oa : Int) :
    commonFrameChange a b oa (oa + (a - b) - 1) = -1 ∧
      commonFrameChange a b oa (oa + (a - b) + 1) = 1 := by
  unfold commonFrameChange
  omega

end NhsRttScopeShift
