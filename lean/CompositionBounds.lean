import Std

namespace CompositionBounds

/-- A denominator-cleared nonnegative mass and nonnegative loss offset. -/
abbrev Cell := Nat × Nat

def mass : List Cell → Nat
  | [] => 0
  | (w, _) :: cells => w + mass cells

def score : List Cell → Nat
  | [] => 0
  | (w, loss) :: cells => w * loss + score cells

/-- Every loss offset lies between zero and the common range R. -/
def Bounded (R : Nat) : List Cell → Prop
  | [] => True
  | (_, loss) :: cells => loss ≤ R ∧ Bounded R cells

/-- Finite weighted bounded losses cannot exceed total mass times range. -/
theorem score_le_mass_mul (cells : List Cell) (R : Nat)
    (h : Bounded R cells) : score cells ≤ mass cells * R := by
  induction cells with
  | nil => simp [score, mass]
  | cons cell cells ih =>
    rcases cell with ⟨w, loss⟩
    have hc : loss ≤ R ∧ Bounded R cells := h
    have hs := Nat.add_le_add (Nat.mul_le_mul_left w hc.1) (ih hc.2)
    simpa only [score, mass, Nat.add_mul] using hs

/-- Positive and negative mass changes with equal total mass have an absolute
score difference bounded by mass times range, encoded as two inequalities.
This is finite arithmetic, not a parser or survey-estimation refinement. -/
theorem balanced_score_difference (positive negative : List Cell) (R : Nat)
    (hp : Bounded R positive) (hn : Bounded R negative)
    (balance : mass positive = mass negative) :
    score positive ≤ score negative + mass positive * R ∧
    score negative ≤ score positive + mass positive * R := by
  have hpbound := score_le_mass_mul positive R hp
  have hnbound := score_le_mass_mul negative R hn
  rw [← balance] at hnbound
  omega

end CompositionBounds
