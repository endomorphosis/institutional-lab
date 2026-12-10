import Std
set_option autoImplicit false

namespace LcffAidVintage

def net (e l a : Int) : Int := max 0 (e-l-a)
def floorLift (e l a : Int) : Int := max 0 (l+a-e)

theorem reconciliation (e l a : Int) :
    net e l a = e-l-a+floorLift e l a := by
  simp only [net, floorLift, Int.max_def]
  split <;> split <;> omega

theorem interior_revision (e1 e2 l1 l2 a1 a2 : Int)
    (h1 : l1+a1 ≤ e1) (h2 : l2+a2 ≤ e2) :
    net e2 l2 a2 - net e1 l1 a1 = (e2-e1) - (l2-l1) - (a2-a1) := by
  simp [net, Int.max_eq_right (by omega : 0 ≤ e1-l1-a1),
    Int.max_eq_right (by omega : 0 ≤ e2-l2-a2)]
  omega

theorem interior_aid_direction_can_reverse (e1 e2 l1 l2 a1 a2 : Int)
    (h1 : l1+a1 ≤ e1) (h2 : l2+a2 ≤ e2)
    (hoffset : (e2-e1) - (l2-l1) < a2-a1) :
    net e2 l2 a2 < net e1 l1 a1 := by
  have h := interior_revision e1 e2 l1 l2 a1 a2 h1 h2
  omega

theorem interior_epa_replaces_net (e l a1 a2 : Int)
    (h1 : l+a1 ≤ e) (h2 : l+a2 ≤ e) :
    net e l a1+a1 = net e l a2+a2 := by
  have h := interior_revision e e l l a2 a1 h2 h1
  omega

theorem floor_hold (e l a : Int) (h : e ≤ l+a) :
    net e l a = 0 := by
  unfold net
  exact Int.max_eq_left (by omega)

theorem fresno_revision :
    net 1011798041 93648395 284899296 - net 1011688875 94596526 164445562 =
      -119396437 ∧ (6203463 : Int) - 6202787 = 676 := by decide

end LcffAidVintage
