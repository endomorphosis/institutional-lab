import Std

/-! Conditional algebra in common scaled integer units. Principal and fees
must correspond to the same action arms, with identical final collection
across policy schedules. No institutional or probability assumption is proved. -/
namespace InterimEscrow

def shortfall (liquidity obligation penalty gain : Int) : Int :=
  max 0 (obligation + penalty - liquidity - gain)

def stay (gain collectRestrain collectExtract : Int) : Int :=
  gain - collectExtract + collectRestrain

def escrow (gain collectRestrain collectExtract feeRestrain feeExtract : Int) : Int :=
  stay gain collectRestrain collectExtract - feeExtract + feeRestrain

theorem no_shortfall_of_buffer (liquidity obligation penalty gain : Int)
    (h : obligation + penalty ≤ liquidity) (hg : 0 ≤ gain) :
    shortfall liquidity obligation penalty gain = 0 := by
  unfold shortfall
  omega

theorem gain_weakly_reduces_shortfall (liquidity obligation penalty gain : Int)
    (hg : 0 ≤ gain) :
    shortfall liquidity obligation penalty gain ≤ shortfall liquidity obligation penalty 0 := by
  unfold shortfall
  omega

theorem extract_iff (gain collectRestrain collectExtract feeRestrain feeExtract : Int) :
    0 < escrow gain collectRestrain collectExtract feeRestrain feeExtract ↔
      feeExtract - feeRestrain < stay gain collectRestrain collectExtract := by
  unfold escrow
  omega

theorem restrain_iff (gain collectRestrain collectExtract feeRestrain feeExtract : Int) :
    escrow gain collectRestrain collectExtract feeRestrain feeExtract < 0 ↔
      stay gain collectRestrain collectExtract < feeExtract - feeRestrain := by
  unfold escrow
  omega

end InterimEscrow
