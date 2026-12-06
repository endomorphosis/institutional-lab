import Std.Tactic

/-! Exact score attribution on the same realized outcome for all four
laws. Scores may be scaled to a common integer lattice. This algebra
neither identifies missing outcomes nor interprets swaps causally. -/
namespace ArchigosClockAttribution

def durationTwice (cc fc cf ff : Int) : Int :=
  (cc - fc) + (cf - ff)

def mixTwice (cc fc cf ff : Int) : Int :=
  (cc - cf) + (fc - ff)

theorem sum_is_total (cc fc cf ff : Int) :
    durationTwice cc fc cf ff + mixTwice cc fc cf ff = 2 * (cc - ff) := by
  unfold durationTwice mixTwice
  omega

theorem difference_is_matched (cc fc cf ff : Int) :
    durationTwice cc fc cf ff - mixTwice cc fc cf ff = 2 * (cf - fc) := by
  unfold durationTwice mixTwice
  omega

theorem duration_larger_iff (cc fc cf ff : Int) :
    mixTwice cc fc cf ff < durationTwice cc fc cf ff ↔ fc < cf := by
  unfold durationTwice mixTwice
  omega

end ArchigosClockAttribution
