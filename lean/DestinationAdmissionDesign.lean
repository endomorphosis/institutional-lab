import Lean

namespace DestinationAdmissionDesign

-- Subtraction of the uniform effect from the mean of three rotations.
-- Result is multiplied by three so that the identity stays exact on integers.
def moderationTimesThree (uniform a b c : Int) : Int :=
  a + b + c - 3 * uniform

theorem unchanged_off_arms_cancel (u a b c off : Int) :
    moderationTimesThree (u - off) (a - off) (b - off) (c - off) =
      moderationTimesThree u a b c := by
  unfold moderationTimesThree
  omega

theorem rotation_totals_match_uniform :
    let uniform : Int := 32
    let rows : List (Int × Int × Int) := [(36, 30, 30), (30, 36, 30), (30, 30, 36)]
    rows.all (fun t => t.1 + t.2.1 + t.2.2 == 3 * uniform) = true ∧
    (rows.map (fun t => t.1)).sum = 3 * uniform ∧
    (rows.map (fun t => t.2.1)).sum = 3 * uniform ∧
    (rows.map (fun t => t.2.2)).sum = 3 * uniform := by
  decide

end DestinationAdmissionDesign
