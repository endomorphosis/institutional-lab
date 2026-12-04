import Std.Tactic

/-! Counting certificates for two-stage administrative gates.
No assertion is made about the identity of participants across stages. -/
namespace RecallGateMargins

def statewideThreshold (prior : Int) : Int := (12 * prior + 99) / 100

def countyThreshold (prior : Int) : Int := (prior + 99) / 100

theorem statewide_threshold_iff (prior valid : Int) :
    statewideThreshold prior ≤ valid ↔ 12 * prior ≤ 100 * valid := by
  unfold statewideThreshold
  omega

theorem county_threshold_iff (prior valid : Int) :
    countyThreshold prior ≤ valid ↔ prior ≤ 100 * valid := by
  unfold countyThreshold
  omega

/-- The minimum count of additional deletions making an inclusive
valid-count threshold fail is one beyond the observed surplus. -/
theorem deletion_break_iff (valid threshold loss : Int) :
    valid - loss < threshold ↔ valid - threshold + 1 ≤ loss := by
  omega

/-- Exchange certificate for selecting the cheapest fixed number of
counties to drop below a local threshold. After canceling common counties,
the replaced prefix elements are at or below the cutoff and all
replacements at or above it. This is a sum bound, not a voting rule. -/
theorem ordered_exchange (cut : Int) (chosen alternative : List Int)
    (hlen : chosen.length = alternative.length)
    (hlo : ∀ x ∈ chosen, x ≤ cut) (hhi : ∀ x ∈ alternative, cut ≤ x) :
    chosen.sum ≤ alternative.sum := by
  induction chosen generalizing alternative with
  | nil =>
    cases alternative with
    | nil => simp
    | cons b bs => simp at hlen
  | cons a as ih =>
    cases alternative with
    | nil => simp at hlen
    | cons b bs =>
      have ha : a ≤ cut := hlo a (by simp)
      have hb : cut ≤ b := hhi b (by simp)
      have ht := ih bs (by simpa using hlen)
        (fun x hx => hlo x (by simp [hx]))
        (fun x hx => hhi x (by simp [hx]))
      simp only [List.sum_cons]
      omega

end RecallGateMargins
