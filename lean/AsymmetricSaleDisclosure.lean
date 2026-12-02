import Std

namespace AsymmetricSaleDisclosure

-- All retained, revealed and silent ownership masses share an integer scale.
def seller (retained revealed silent gain dividend quote : Int) : Int :=
  gain + (retained + revealed) * dividend + silent * quote

def gap (retained revealR silentR revealE silentE gain high low quote : Int) : Int :=
  seller retained revealE silentE gain low quote -
    seller retained revealR silentR 0 high quote

theorem restraint_quote (retained r sr e se gain high low : Int)
    (equalSold : r + sr = e + se) :
    gap retained r sr e se gain high low high =
      gain - (retained + e) * (high - low) := by
  have hm := congrArg (fun x : Int => x * high) equalSold
  simp only [Int.add_mul] at hm
  simp only [gap, seller, Int.add_mul, Int.mul_sub]
  omega

theorem extraction_quote (retained r sr e se gain high low : Int)
    (equalSold : r + sr = e + se) :
    gap retained r sr e se gain high low low =
      gain - (retained + r) * (high - low) := by
  have hm := congrArg (fun x : Int => x * low) equalSold
  simp only [Int.add_mul] at hm
  simp only [gap, seller, Int.add_mul, Int.mul_sub]
  omega

theorem quote_delta (retained r sr e se gain high low old next : Int) :
    gap retained r sr e se gain high low next -
        gap retained r sr e se gain high low old = (se - sr) * (next - old) := by
  simp only [gap, seller, Int.sub_mul, Int.mul_sub]
  omega

-- Bayes' pricing equation at a positive-mass silent signal.
theorem silent_buyer_break_even (silentR silentE high low quote : Int)
    (price : (silentR + silentE) * quote = silentR * high + silentE * low) :
    silentR * (high - quote) + silentE * (low - quote) = 0 := by
  simp only [Int.add_mul] at price
  simp only [Int.mul_sub]
  omega

end AsymmetricSaleDisclosure
