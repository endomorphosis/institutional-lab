import Std

/-! Observational equality under assignment does not imply equality of a
controlled mediator contrast. The witness is synthetic and establishes
no treatment or policy effects in an actual population. -/
namespace MediatorAssignment

def level (b : Bool) : Int := if b then 1 else 0

def observed (mediator : Bool → Bool) (outcome : Bool → Bool → Int) (z : Bool) :
    Bool × Int :=
  (mediator z, outcome z (mediator z))

def controlled (outcome : Bool → Bool → Int) (z : Bool) : Int :=
  outcome z true - outcome z false

def mediated (_ : Bool) (d : Bool) : Int := 1 + level d
def offsetByAssignment (z d : Bool) : Int := 1 + 2 * level z - level d

/-- Agreement on every realized pair under either assignment, even when
the mediator is completely determined by assignment and is observed. -/
theorem same_natural_path (z : Bool) :
    observed id mediated z = observed id offsetByAssignment z := by
  cases z <;> decide

/-- The two witness functions disagree even on the sign when we change
only the mediator at a fixed assignment. -/
theorem opposite_controlled_paths (z : Bool) :
    controlled mediated z = 1 ∧ controlled offsetByAssignment z = -1 := by
  cases z <;> decide

/-- The two tables may model nonnegative outcomes on both observed and
unobserved paths. No negative outcome values are needed for the example. -/
theorem nonnegative_tables (z d : Bool) :
    0 ≤ mediated z d ∧ 0 ≤ offsetByAssignment z d := by
  cases z <;> cases d <;> decide

theorem natural_path_not_component :
    ∃ a b : Bool → Bool → Int,
      (∀ z, observed id a z = observed id b z) ∧
      (∀ z, 0 < controlled a z ∧ controlled b z < 0) := by
  refine ⟨mediated, offsetByAssignment, same_natural_path, ?_⟩
  intro z
  obtain ⟨ha, hb⟩ := opposite_controlled_paths z
  omega

end MediatorAssignment
