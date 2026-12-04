import Std

namespace SharedCapacityExit

-- Each input is the aggregate outcome for one opening-origin arm.
def capacityExit (tightOff tightOn wideOff wideOn : Int) : Int :=
  (wideOn - wideOff) - (tightOn - tightOff)

theorem same_contrast_by_capacity (tightOff tightOn wideOff wideOn : Int) :
    capacityExit tightOff tightOn wideOff wideOn =
      (wideOn - tightOn) - (wideOff - tightOff) := by
  unfold capacityExit
  omega

-- A common additive arm change cancels from the origin comparison.
-- This does not assume common changes in the simulator.
theorem common_arm_effect_cancels
    (n0 n1 n2 n3 c0 c1 c2 c3 d0 d1 d2 d3 : Int) :
    capacityExit (n0+d0) (n1+d1) (n2+d2) (n3+d3) -
      capacityExit (c0+d0) (c1+d1) (c2+d2) (c3+d3) =
    capacityExit n0 n1 n2 n3 - capacityExit c0 c1 c2 c3 := by
  unfold capacityExit
  omega

theorem comparator_contrast_via_role_gaps
    (n0 n1 n2 n3 c0 c1 c2 c3 : Int) :
    capacityExit n0 n1 n2 n3 - capacityExit c0 c1 c2 c3 =
      capacityExit (n0-c0) (n1-c1) (n2-c2) (n3-c3) := by
  unfold capacityExit
  omega

end SharedCapacityExit
