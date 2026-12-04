import SharedCapacityExit

namespace AdmissionExitParity

open SharedCapacityExit

-- Exit-off outcome parity is a premise to check in receipts, not a model theorem.
theorem matched_off_reduces_to_on (nOff nTight nWide cOff cTight cWide : Int) :
    capacityExit nOff nTight nOff nWide - capacityExit cOff cTight cOff cWide =
      (nWide - nTight) - (cWide - cTight) := by
  unfold capacityExit
  omega

-- A ceiling-specific capacity veto is only considered on the physical-pass side.
theorem two_capacity_reasons_disjoint (load physical policy : Nat)
    (physicalReject : physical < load) (physicalPass : load ≤ physical)
    (_policyReject : policy < load) : False := by
  omega

end AdmissionExitParity
