import Lean

namespace DualAuditSignals

/-- Signed cell mass, ordered as neither, second only, first only, both. -/
structure Cells where
  c00 : Int
  c01 : Int
  c10 : Int
  c11 : Int

/-- Integer masses share an external positive denominator when used as probabilities. -/
def joint (n p₁ p₂ q : Int) : Cells :=
  ⟨n - p₁ - p₂ + q, p₂ - q, p₁ - q, q⟩

def nonnegative (d : Cells) : Prop := 0 ≤ d.c00 ∧ 0 ≤ d.c01 ∧ 0 ≤ d.c10 ∧ 0 ≤ d.c11

theorem overlapFeasible (n p₁ p₂ q : Int) :
    nonnegative (joint n p₁ p₂ q) ↔ max 0 (p₁ + p₂ - n) ≤ q ∧ q ≤ min p₁ p₂ := by
  simp only [nonnegative, joint]
  rw [Int.max_def, Int.min_def]
  split <;> split <;> omega

structure Rule where
  b00 : Bool
  b01 : Bool
  b10 : Bool
  b11 : Bool

def eitherRule : Rule := ⟨false, true, true, true⟩
def bothRule : Rule := ⟨false, false, false, true⟩
def firstRule : Rule := ⟨false, false, true, true⟩

def charge (b : Bool) (weight : Int) : Int := if b then weight else 0

def differential (r : Rule) (d : Cells) : Int :=
  charge r.b00 d.c00 + charge r.b01 d.c01 + charge r.b10 d.c10 + charge r.b11 d.c11

def best (d : Cells) : Int := max 0 d.c00 + max 0 d.c01 + max 0 d.c10 + max 0 d.c11

def positiveRule (d : Cells) : Rule :=
  ⟨decide (0 < d.c00), decide (0 < d.c01), decide (0 < d.c10), decide (0 < d.c11)⟩

theorem bestUpperBound (d : Cells) (r : Rule) : differential r d ≤ best d := by
  have h (b : Bool) (m : Int) : charge b m ≤ max 0 m := by
    cases b <;> simp [charge] <;> omega
  have a := h r.b00 d.c00
  have b := h r.b01 d.c01
  have c := h r.b10 d.c10
  have e := h r.b11 d.c11
  unfold differential best
  omega

theorem bestAttained (d : Cells) : differential (positiveRule d) d = best d := by
  have h (m : Int) : charge (decide (0 < m)) m = max 0 m := by
    by_cases hm : 0 < m <;> simp [charge, hm] <;> omega
  simp only [differential, positiveRule, best, h]

/-- Differences between valid equal-total laws sum to zero; total variation is
    one half the sum of absolute mass differences. -/
theorem bestTwiceAbs (d : Cells) (h : d.c00 + d.c01 + d.c10 + d.c11 = 0) :
    2 * best d = d.c00.natAbs + d.c01.natAbs + d.c10.natAbs + d.c11.natAbs := by
  unfold best
  omega

/-- Marginal contrasts for the pinned family are 6s and 4s; the joint contrast is delta. -/
def pinned (s delta : Int) : Cells := joint 0 (6*s) (4*s) delta

theorem pinnedFeasibleDelta {s qT qF : Int}
    (ht : nonnegative (joint (10*s) (7*s) (6*s) qT))
    (hf : nonnegative (joint (10*s) s (2*s) qF)) :
    2*s ≤ qT - qF ∧ qT - qF ≤ 6*s := by
  simp only [nonnegative, joint] at *
  omega

theorem pinnedDecisionGaps (s d : Int) :
    differential firstRule (pinned s d) = 6*s ∧
    differential eitherRule (pinned s d) = 10*s - d ∧
    differential bothRule (pinned s d) = d := by
  simp [pinned, joint, firstRule, eitherRule, bothRule, differential, charge] <;> omega

theorem pinnedOptimum {s d : Int} (lo : 2*s ≤ d) (hi : d ≤ 6*s) :
    best (pinned s d) = max (6*s) (10*s - d) := by
  simp only [best, pinned, joint]
  omega

/-- The first-only rule is the unique deterministic rule guaranteeing 6s
    over the full overlap uncertainty set; the two feasible endpoints suffice. -/
theorem pinnedUniqueRobust {s : Int} (hs : 0 < s) (r : Rule)
    (lo : 6*s ≤ differential r (pinned s (2*s)))
    (hi : 6*s ≤ differential r (pinned s (6*s))) : r = firstRule := by
  cases r with
  | mk a b c d =>
    cases a <;> cases b <;> cases c <;> cases d <;>
      simp [differential, pinned, joint, charge, firstRule] at * <;> omega

theorem pinnedEndpointAttainment {s : Int} (hs : 0 ≤ s) :
    nonnegative (joint (10*s) (7*s) (6*s) (3*s)) ∧
    nonnegative (joint (10*s) s (2*s) s) ∧
    nonnegative (joint (10*s) (7*s) (6*s) (6*s)) ∧
    nonnegative (joint (10*s) s (2*s) 0) := by
  simp only [nonnegative, joint]
  omega

end DualAuditSignals
