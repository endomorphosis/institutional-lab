import Std

/-! Integer contrast identities for a balanced paired phase experiment. -/
namespace FiscalChannelExitDesign

abbrev Cube := Bool → Bool → Bool → Int

def exitEffect (x : Cube) (joint rail : Bool) : Int :=
  x joint rail true - x joint rail false

def railEffect (x : Cube) (joint : Bool) : Int :=
  exitEffect x joint true - exitEffect x joint false

def contrast (x : Cube) : Int := railEffect x false - railEffect x true

theorem closed_exit_reduction (x : Cube) (h : ∀ j s, x j s false = 0) :
    contrast x = (x false true true - x false false true) -
      (x true true true - x true false true) := by
  simp [contrast, railEffect, exitEffect, h]

theorem exit_invariant_offsets_cancel (x : Cube) (offset : Bool → Bool → Int) :
    contrast (fun j s e => x j s e + offset j s) = contrast x := by
  dsimp only [contrast, railEffect, exitEffect]
  omega

theorem joint_invariant_offsets_cancel (x : Cube) (offset : Bool → Bool → Int) :
    contrast (fun j s e => x j s e + offset s e) = contrast x := by
  dsimp only [contrast, railEffect, exitEffect]
  omega

theorem rail_invariant_offsets_cancel (x : Cube) (offset : Bool → Bool → Int) :
    contrast (fun j s e => x j s e + offset j e) = contrast x := by
  dsimp only [contrast, railEffect, exitEffect]
  omega

theorem comparator_common_offset_cancels (neo other : Cube) (common : Cube) :
    contrast (fun j s e => neo j s e + common j s e) -
      contrast (fun j s e => other j s e + common j s e) =
    contrast neo - contrast other := by
  dsimp only [contrast, railEffect, exitEffect]
  omega

end FiscalChannelExitDesign
