import Std

namespace RestatementFilingFrame

/-- Evidence about a checkbox, not whether compensation was recovered. -/
inductive Tag
  | absent
  | conflicting
  | marked (checked : Bool)

def screen : Tag → Option Bool → Option Bool
  | .absent, cover => cover
  | .conflicting, _ => none
  | .marked t, none => some t
  | .marked t, some c => if t = c then some t else none

theorem no_evidence_not_a_negative :
    screen .absent none ≠ some false := by decide

theorem conflict_not_resolved_by_cover (cover : Option Bool) :
    screen .conflicting cover = none := rfl

theorem disagreeing_sources_remain_unknown (t c : Bool) (h : t ≠ c) :
    screen (.marked t) (some c) = none := by simp [screen, h]

theorem checked_screen_has_support {tag cover}
    (h : screen tag cover = some true) :
    tag = .marked true ∨ cover = some true := by
  cases tag <;> cases cover <;> simp_all [screen] <;>
    rename_i t c <;> cases t <;> cases c <;> simp_all [screen]

end RestatementFilingFrame
