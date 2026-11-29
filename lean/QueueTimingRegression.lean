import QueueTiming

example : (15 : Nat) = 3 + (2 + 1) + 2 + (3 + 4) :=
  QueueTiming.first_event_partition 15 3 2 10 5 5 2 1 3 4
    (by decide) (by decide) (by decide) (by decide)
