import Std

namespace PairedReaderOverlap

/-- Fixed pooled marginal, allowing unequal individual flag rates.
    Arithmetic over count numerators; no probability model is formalized. -/
theorem pooled_product_ceiling (p q : Int) :
    4 * (p*q) ≤ (p+q)*(p+q) := by
  have sq : 0 ≤ (p-q)*(p-q) := by
    by_cases h : 0 ≤ p-q
    · exact Int.mul_nonneg h h
    · have h' : p-q ≤ 0 := by omega
      exact Int.mul_nonneg_of_nonpos_of_nonpos h' h'
  rw [Int.sub_mul, Int.mul_sub, Int.mul_sub, Int.mul_comm q p] at sq
  rw [Int.add_mul, Int.mul_add, Int.mul_add, Int.mul_comm q p]
  omega

def margin (n one both : Int) : Int :=
  4 * (n*both) - (one+2*both)*(one+2*both)

/-- If exact independence fit, the observed proportion both/n would equal
    (p/n)*(q/n), hence n*both = p*q; the pooled count fixes p+q. -/
theorem positive_margin_rules_out_exact_fit (n one both : Int)
    (h : 0 < margin n one both) :
    ¬ ∃ p q : Int, p+q = one+2*both ∧ n*both = p*q := by
  rintro ⟨p, q, hsum, hprod⟩
  have hc := pooled_product_ceiling p q
  rw [hsum, ← hprod] at hc
  unfold margin at h
  omega

theorem index_cohort_certificates :
    margin 487118 35818 14204 = 23551117212 ∧
    margin 3024 697 2327 = -485809 ∧
    margin 911 127 49 = 127931 ∧
    margin 3935 824 2376 = 6306464 ∧
    margin 483183 34994 11828 = 19420531596 := by decide

end PairedReaderOverlap
