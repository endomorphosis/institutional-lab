import Std

namespace LevyCeilingExit

def ceiling (retained distribution cap prior : Int) : Int :=
  retained * cap + distribution * prior

def fundingGap (target limit : Int) : Int := max 0 (target - limit)

def reserveDraw (target limit reserve : Int) : Int :=
  min reserve (fundingGap target limit)

def unfunded (target limit reserve : Int) : Int :=
  fundingGap target limit - reserveDraw target limit reserve

theorem loss_reduces_ceiling (retained distribution cap prior lostLocal lostShared : Int) :
    ceiling retained distribution cap prior -
      ceiling (retained - lostLocal) (distribution - lostShared) cap prior =
      lostLocal * cap + lostShared * prior := by
  simp only [ceiling, Int.sub_mul]
  omega

theorem funding_gap_iff_above_ceiling (target limit : Int) :
    0 < fundingGap target limit ↔ limit < target := by
  unfold fundingGap
  omega

theorem funding_gap_equals_weighted_loss_less_slack (target oldLimit weightedLoss : Int) :
    fundingGap target (oldLimit - weightedLoss) =
      max 0 (weightedLoss - (oldLimit - target)) := by
  unfold fundingGap
  congr 1
  omega

theorem reserves_and_unfunded_split_gap (target limit reserve : Int) :
    reserveDraw target limit reserve + unfunded target limit reserve = fundingGap target limit := by
  unfold unfunded
  omega

theorem unfunded_iff_beyond_reserves (target limit reserve : Int) (hr : 0 ≤ reserve) :
    0 < unfunded target limit reserve ↔ limit + reserve < target := by
  unfold unfunded reserveDraw fundingGap
  omega

end LevyCeilingExit
