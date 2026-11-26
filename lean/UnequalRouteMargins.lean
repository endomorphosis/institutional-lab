import IntegerRouteCirculation

namespace UnequalRouteMargins

open IntegerRouteCirculation

def netA (r : Routes) : Int := r.ab + r.ac - (r.ba + r.ca)
def netB (r : Routes) : Int := r.ba + r.bc - (r.ab + r.cb)
def magnitude (k : Int) : Int := max k (-k)

theorem pair_decomposition (u v : Int) (hu : 0 ≤ u) (hv : 0 ≤ v) :
    ∃ q : Int, 0 ≤ q ∧ u + v = magnitude (u - v) + 2 * q := by
  by_cases h : u ≤ v
  · refine ⟨u, hu, ?_⟩
    unfold magnitude
    rw [Int.max_def]
    split <;> omega
  · refine ⟨v, hv, ?_⟩
    unfold magnitude
    rw [Int.max_def]
    split <;> omega

theorem route_summary (r : Routes) (hn : nonnegative r) :
    ∃ k q : Int, 0 ≤ q ∧ score r = 3*k + netB r - netA r ∧
      gross r = magnitude k + magnitude (k + netB r) + magnitude (k - netA r) + 2*q := by
  rcases hn with ⟨hab, hba, hbc, hcb, hca, hac⟩
  obtain ⟨q1, hq1, h1⟩ := pair_decomposition r.ab r.ba hab hba
  obtain ⟨q2, hq2, h2⟩ := pair_decomposition r.bc r.cb hbc hcb
  obtain ⟨q3, hq3, h3⟩ := pair_decomposition r.ca r.ac hca hac
  let k := r.ab - r.ba
  have e2 : k + netB r = r.bc - r.cb := by unfold netB k; omega
  have e3 : k - netA r = r.ca - r.ac := by unfold netA k; omega
  refine ⟨k, q1 + q2 + q3, by omega, ?_, ?_⟩
  · unfold score netA netB k
    omega
  · rw [e2, e3]
    unfold gross k
    omega

theorem pair_witness (k : Int) :
    ∃ (u v : Int), 0 ≤ u ∧ 0 ≤ v ∧ u - v = k ∧ u + v = magnitude k := by
  by_cases h : 0 ≤ k
  · exact ⟨k, 0, h, by omega, by omega, by
      unfold magnitude
      rw [Int.max_def]
      split <;> omega⟩
  · exact ⟨0, -k, by omega, by omega, by omega, by
      unfold magnitude
      rw [Int.max_def]
      split <;> omega⟩

theorem construct (da db g k q a b c : Int)
    (hq : 0 ≤ q)
    (hg : g = magnitude k + magnitude (k+db) + magnitude (k-da) + 2*q)
    (ha : g ≤ a) (hb : g ≤ b) (hc : g ≤ c) :
    ∃ r : Routes, nonnegative r ∧ fits r a b c ∧ netA r = da ∧ netB r = db ∧
      gross r = g ∧ score r = 3*k + db - da := by
  obtain ⟨ab, ba, ha1, ha2, h1, s1⟩ := pair_witness k
  obtain ⟨bc, cb, hb1, hb2, h2, s2⟩ := pair_witness (k+db)
  obtain ⟨ca, ac, hc1, hc2, h3, s3⟩ := pair_witness (k-da)
  refine ⟨⟨ab+q, ba+q, bc, cb, ca, ac⟩, ?_⟩
  simp only [nonnegative, fits, netA, netB, gross, score]
  omega

theorem exact_support (da db g value a b c : Int)
    (ha : g ≤ a) (hb : g ≤ b) (hc : g ≤ c) :
    (∃ r : Routes, nonnegative r ∧ fits r a b c ∧ netA r = da ∧ netB r = db ∧
      gross r = g ∧ score r = value) ↔
    (∃ k q : Int, 0 ≤ q ∧ value = 3*k + db - da ∧
      g = magnitude k + magnitude (k+db) + magnitude (k-da) + 2*q) := by
  constructor
  · rintro ⟨r, hn, _, hna, hnb, hg, hv⟩
    rw [← hv, ← hg, ← hna, ← hnb]
    exact route_summary r hn
  · rintro ⟨k, q, hq, rfl, hg⟩
    exact construct da db g k q a b c hq hg ha hb hc

end UnequalRouteMargins
