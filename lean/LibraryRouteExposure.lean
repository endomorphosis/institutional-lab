import Std

namespace LibraryRouteExposure

/-- The first coordinate is marked flow from one supplier; the second
    is all flow from that supplier. Certificates must check the row margins. -/
theorem marked_sum_le_supply (rows : List (Nat × Nat))
    (h : ∀ row ∈ rows, row.1 ≤ row.2) :
    (rows.map Prod.fst).sum ≤ (rows.map Prod.snd).sum := by
  induction rows with
  | nil => simp
  | cons row rest ih =>
    have r : row.1 ≤ row.2 := h row (by simp)
    have tail : ∀ q ∈ rest, q.1 ≤ q.2 := by
      intro q hq
      exact h q (List.mem_cons_of_mem _ hq)
    simpa only [List.map_cons, List.sum_cons] using Nat.add_le_add r (ih tail)

/-- If all marked routes originate at Darien or Manchester, their
    two certified row totals bound marked flow in every completion. -/
theorem two_provider_cap (darien manchester : Nat)
    (hd : darien ≤ 108174) (hm : manchester ≤ 114009) :
    darien+manchester ≤ 222183 := by omega

end LibraryRouteExposure
