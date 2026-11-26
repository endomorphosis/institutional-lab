import Std.Tactic

namespace CmtoPhaseTwo

/-- The high-destination column has mass 533. At most 125 can be retained
    high leases, and no-lease to high is contained in all newly leased. -/
theorem full_joint_lower_bound (retained switched newHigh gained : Nat)
    (hcol : retained + switched + newHigh = 533)
    (hret : retained ≤ 125) (hnew : newHigh ≤ gained) :
    408 ≤ switched + gained := by omega

theorem full_any_lease_gain_bounds (gained lost : Nat)
    (hnet : gained = 239 + lost) (hrow : gained ≤ 342) :
    239 ≤ gained ∧ gained ≤ 342 := by omega

/-- Rows are control and columns are treatment, each in high, other, none
    order. For gain g the rows are [125,0,0], [408-g,364,g-239],
    [g,0,342-g]. Certify their margins and the attained joint floor. -/
theorem full_frontier_witness (g : Nat) (hmin : 239 ≤ g) (hmax : g ≤ 342) :
    408-g + 364 + (g-239) = 533 ∧
    g + (342-g) = 342 ∧
    125 + (408-g) + g = 533 ∧
    (g-239) + (342-g) = 103 ∧
    (408-g) + g = 408 := by omega

theorem point_effect_accounting :
    (89 : Int) + 146 = 235 ∧
    (138 : Int) + 27 = 165 ∧
    (408 : Int) - 169 = 239 := by decide

end CmtoPhaseTwo
