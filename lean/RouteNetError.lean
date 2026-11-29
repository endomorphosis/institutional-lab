import Lean

/-! Two endpoints of one route receive opposite signed errors. Iterating
the one-step bound from the zero vector bounds the total endpoint L1. -/
namespace RouteNetError

theorem fixed_route_keeps_total (src dst e : Int) :
    (src - e) + (dst + e) = src + dst := by
  omega

theorem one_route_l1_growth (src dst e : Int) :
    (src - e).natAbs + (dst + e).natAbs ≤
    src.natAbs + dst.natAbs + 2 * e.natAbs := by
  have h1 := Int.natAbs_sub_le src e
  have h2 := Int.natAbs_add_le dst e
  omega

theorem doubling_is_sharp (e : Int) :
    ((0 : Int) - e).natAbs + ((0 : Int) + e).natAbs = 2 * e.natAbs := by
  simp
  omega

end RouteNetError
