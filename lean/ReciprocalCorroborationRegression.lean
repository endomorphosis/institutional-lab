import ReciprocalCorroboration
import ReciprocalServiceMonitoring

open ReciprocalCorroboration

example (n f s : Int) : score n f s = ReciprocalServiceMonitoring.score 0 f s n := by
  simp [score, ReciprocalServiceMonitoring.score]
  omega

example : score 100 20 58 < 0 ∧ 0 < score 100 0 79 := by decide

example (R D : Int) : 0 < score (10000 * D) (400 * D + 1600 * R)
    (6241 * D + 1659 * R) ↔ 741 * R < 641 * D := by
  unfold score
  omega
