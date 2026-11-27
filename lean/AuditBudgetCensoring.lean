import Std

namespace AuditBudgetCensoring

/-- With nonnegative costs, a case completes exactly when cumulative work
    through that case is affordable. This models an ordered no-skip audit. -/
def included (budget work : Nat) : Nat :=
  if work ≤ budget then 1 else 0

theorem included_antitone (budget : Nat) {lo hi : Nat} (h : lo ≤ hi) :
    included budget hi ≤ included budget lo := by
  unfold included
  split <;> split <;> omega

/-- Compare cheap and expensive completions summed over the two orders that
    swap just those two cases. Work before and between them is held fixed. -/
theorem paired_cheaper_inclusion (budget pre between cheap costly : Nat)
    (h : cheap ≤ costly) :
    included budget (pre + costly) +
        included budget (pre + cheap + between + costly) ≤
      included budget (pre + cheap) +
        included budget (pre + costly + between + cheap) := by
  have he : pre + cheap + between + costly = pre + costly + between + cheap := by
    omega
  have ha := included_antitone budget (show pre + cheap ≤ pre + costly by omega)
  rw [he]
  omega

/-- The paired inequality can be strict. -/
theorem strict_pair :
    included 4 5 + included 4 8 < included 4 3 + included 4 8 := by
  decide

end AuditBudgetCensoring
