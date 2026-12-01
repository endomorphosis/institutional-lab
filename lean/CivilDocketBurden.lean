import Std

namespace CivilDocketBurden

/-- Integer inversion of the closed display band, with the physical floor. -/
theorem denominator_interval (aged total k : Nat) (hk : 1 ≤ k) :
    (aged ≤ total ∧ (2 * k - 1) * total ≤ 2000 * aged ∧
      2000 * aged ≤ (2 * k + 1) * total) ↔
    (max aged ((2000 * aged + (2 * k + 1) - 1) / (2 * k + 1)) ≤ total ∧
      total ≤ (2000 * aged) / (2 * k - 1)) := by
  have hm : 0 < 2 * k - 1 := by omega
  have hp : 0 < 2 * k + 1 := by omega
  rw [Nat.max_le, Nat.le_div_iff_mul_le hm, Nat.div_le_iff_le_mul hp]
  rw [Nat.mul_comm (2 * k - 1) total, Nat.mul_comm (2 * k + 1) total]
  omega

/-- Summing compatible sizes retains both endpoint bounds. -/
theorem add_sizes (alo a ahi blo b bhi : Nat)
    (halo : alo ≤ a) (hahi : a ≤ ahi) (hblo : blo ≤ b) (hbhi : b ≤ bhi) :
    alo + blo ≤ a + b ∧ a + b ≤ ahi + bhi := by
  omega

/-- Cross products expressing aged / hi ≤ aged / total ≤ aged / lo. -/
theorem pooled_share_bound (aged lo total hi : Nat) (hl : lo ≤ total) (hh : total ≤ hi) :
    aged * total ≤ aged * hi ∧ aged * lo ≤ aged * total :=
  ⟨Nat.mul_le_mul_left aged hh, Nat.mul_le_mul_left aged hl⟩

/-- Disjoint share bands certify a decline even if the later count rises.
    The conclusion compares shares using positive denominators. -/
theorem ordered_shares (before after beforeHi afterLo bTotal aTotal : Nat)
    (hb : bTotal ≤ beforeHi) (ha : afterLo ≤ aTotal)
    (hsep : after * beforeHi < before * afterLo) :
    after * bTotal < before * aTotal := by
  have ab := Nat.mul_le_mul_left after hb
  have ba := Nat.mul_le_mul_left before ha
  omega

end CivilDocketBurden
