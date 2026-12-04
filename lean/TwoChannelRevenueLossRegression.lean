import TwoChannelRevenueLoss

open TwoChannelRevenueLoss

example : loss 3263717 736459 0 1 < loss 2768613 941303 0 1 := by decide
example : loss 2768613 941303 1 1 < loss 3263717 736459 1 1 := by decide
example : loss 3263717 736459 51211 123776 =
    loss 2768613 941303 51211 123776 := by decide
