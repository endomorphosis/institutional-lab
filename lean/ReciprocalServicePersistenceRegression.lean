import ReciprocalServicePersistence

open ReciprocalServicePersistence

-- Common probability scales for d=1/2 and a=1/2, 3/4, 9/10, respectively.
example : 0 < (3800 : Int) := by
  apply (donor_threshold 4 3 1 19000 3800 3800 26600 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)).mpr
  decide

example : ¬ 0 < (0 : Int) := by
  rw [donor_threshold 8 5 1 19000 3800 0 30400 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)]
  decide

example : ¬ 0 < (-3800 : Int) := by
  rw [donor_threshold 20 11 1 19000 3800 (-3800) 34200 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)]
  decide
