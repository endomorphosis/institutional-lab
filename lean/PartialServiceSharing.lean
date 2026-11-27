import Std

namespace PartialServiceSharing

def positive (x : Int) : Int := max 0 x

def moved (load smaller larger cap : Int) : Int :=
  min cap (min (positive (load-smaller)) (positive (larger-load)))

def remaining (load smaller larger cap : Int) : Int :=
  positive (load-smaller) + positive (load-larger) - moved load smaller larger cap

theorem residual_tight (m c : Int) (hm : 0 ≤ m) (hM : m ≤ 150) (hc : 0 ≤ c) :
    remaining 50 m (300-m) c = positive (50-m-c) := by
  unfold remaining moved positive
  omega

theorem residual_roomy (m c : Int) (hm : 0 ≤ m) (hM : m ≤ 150) (hc : 0 ≤ c) :
    remaining 200 m (300-m) c = max 100 (200-m-c) := by
  unfold remaining moved positive
  omega

def residualGap (m cap : Int) : Int := max 100 (min 150 (200-m-cap))

theorem residual_gap_eq (m c : Int) (hm : 0 ≤ m) (hM : m ≤ 150) (hc : 0 ≤ c) :
    remaining 200 m (300-m) c - remaining 50 m (300-m) c = residualGap m c := by
  rw [residual_roomy m c hm hM hc, residual_tight m c hm hM hc]
  unfold positive residualGap
  omega

theorem free_helps_iff (m c : Int) : residualGap m c < 120 ↔ 80 < m+c := by
  unfold residualGap
  omega

/-- Compare twice the expected loss difference. The initial overload gap
is charged at the transfer price; residual overload gets the remainder
of the 500-unit price. This is the same as pricing both ledgers separately. -/
def pricedGap (m c price : Int) : Int :=
  price * residualGap m 0 + (500-price) * residualGap m c

theorem priced_worst_at_zero (m c price : Int)
    (hm : 0 ≤ m) (hp : 0 ≤ price) (hq : price ≤ 500) :
    pricedGap m c price ≤ pricedGap 0 c price := by
  have hn : residualGap m 0 ≤ residualGap 0 0 := by unfold residualGap; omega
  have hr : residualGap m c ≤ residualGap 0 c := by unfold residualGap; omega
  have hn' := Int.mul_le_mul_of_nonneg_left hn hp
  have hr' := Int.mul_le_mul_of_nonneg_left hr (show 0 ≤ 500-price by omega)
  exact Int.add_le_add hn' hr'

theorem priced_gap_decomposes (m c price : Int) :
    pricedGap m c price =
      500 * residualGap m c + price * (residualGap m 0 - residualGap m c) := by
  simp only [pricedGap, Int.sub_mul, Int.mul_sub]
  omega

theorem full_sharing_cost_floor (c price : Int)
    (hp : 200 ≤ price) (hq : price ≤ 500) :
    60000 ≤ pricedGap 0 c price := by
  have hz : residualGap 0 0 = 150 := by decide
  have hmin : 100 ≤ residualGap 0 c := by unfold residualGap; omega
  have h := Int.mul_le_mul_of_nonneg_left hmin (show 0 ≤ 500-price by omega)
  unfold pricedGap
  rw [hz]
  have hl : (500-price)*100 = 50000-100*price := by rw [Int.sub_mul]; omega
  rw [hl] at h
  omega

theorem extreme_price_identity (c price : Int) :
    pricedGap 0 c price = 75000 - (500-price) * min 50 (positive (c-50)) := by
  have hz : residualGap 0 0 = 150 := by decide
  have hr : residualGap 0 c = 150 - min 50 (positive (c-50)) := by
    unfold residualGap positive
    omega
  unfold pricedGap
  rw [hz, hr, Int.mul_sub]
  have h : (500-price)*150 = 75000-150*price := by rw [Int.sub_mul]; omega
  rw [h]
  omega

end PartialServiceSharing
