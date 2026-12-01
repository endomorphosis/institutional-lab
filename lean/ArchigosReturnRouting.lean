import Std

namespace ArchigosReturnRouting

/-- Doubling each symmetric contribution avoids rounding and division. -/
theorem symmetric_decomposition (dd dc cd cc : Int) :
    (cd - dd + (cc - dc)) + (dc - dd + (cc - cd)) = 2 * (cc - dd) := by
  omega

/-- If both routing definitions select the same score at both fits,
    the routing component and the interaction both vanish. -/
theorem agreement_has_zero_routing (dd dc cd cc : Int)
    (first : dc = dd) (second : cc = cd) :
    dc - dd + (cc - cd) = 0 ∧ cc - cd - dc + dd = 0 := by
  omega

/-- The interaction is the difference between the two routing changes, or
    the difference between the two fit changes. -/
theorem interaction_either_order (dd dc cd cc : Int) :
    (cc - cd) - (dc - dd) = (cc - dc) - (cd - dd) := by
  omega

end ArchigosReturnRouting
