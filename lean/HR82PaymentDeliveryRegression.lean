import HR82PaymentDelivery

open HR82PaymentDelivery

example : comparable .peopleReportedPaid .peopleReportedPaid true := ⟨rfl, rfl⟩
example : ¬ comparable .peopleReportedPaid .paymentsReportedSent true :=
  paid_people_not_sent_payments true
example : ¬ comparable .paymentsReportedSent .paymentsReportedSent false :=
  no_link_never_comparable _ _
example : sentMilestoneDay - houseDay = 237 := by decide
example : paidReportDay - launchDay = 7 := by decide
