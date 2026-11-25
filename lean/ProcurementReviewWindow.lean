import Std.Tactic

namespace ProcurementReviewWindow

/-- Confirmation and timely disclosure are counted on a common event scale. -/
def loss (fine shift charged timely : Int) : Int :=
  fine * charged + shift * timely

theorem contrast (gain fine shift cL cF tL tF : Int) :
    (gain - loss fine shift cF tF) - (0 - loss fine shift cL tL) =
      gain - (fine * (cF - cL) + shift * (tF - tL)) := by
  simp only [loss, Int.mul_sub]
  omega

/-- Four mutually exclusive paths, before applying the penalty and moving ledgers. -/
theorem pathMass (total flagged confirmed timely : Int)
    (h₁ : 0 ≤ timely) (h₂ : timely ≤ confirmed) (h₃ : confirmed ≤ flagged)
    (h₄ : flagged ≤ total) :
    0 ≤ total - flagged ∧ 0 ≤ flagged - confirmed ∧ 0 ≤ confirmed - timely ∧
      0 ≤ timely ∧ (total - flagged) + (flagged - confirmed) +
        (confirmed - timely) + timely = total := by
  omega

/-- This is the exact base scaling for selective confirmation that preserves
    the initial rate difference of 35/100, with the same on-time fraction. -/
def selectiveAdvantage (den timely : Int) : Int :=
  250 * den - (4 * (36 - 1) * den + 4 * (36 - 1) * timely)

theorem selectiveThreshold (den timely : Int) :
    (selectiveAdvantage den timely < 0 ↔ 11 * den < 14 * timely) ∧
    (selectiveAdvantage den timely = 0 ↔ 11 * den = 14 * timely) := by
  unfold selectiveAdvantage
  omega

theorem preservedContrast (flagL flagF confL confF fine shift : Int)
    (h : flagF - flagL = confF - confL) :
    fine * (flagF - flagL) + shift * (confF - confL) =
      fine * (confF - confL) + shift * (confF - confL) := by
  rw [h]

end ProcurementReviewWindow
