import FounderJointTransition

open FounderJointTransition

private def worsened (p : Nat × Nat) : Bool :=
  p.1 != p.2 && p.1 &&& p.2 == p.1

example : hits worsened [(0, 3), (3, 3), (1, 2), (2, 1)] = 1 := by decide

example : hits worsened [(0, 3), (3, 3), (1, 2), (2, 1)] +
    hits (fun x => !(worsened x)) [(0, 3), (3, 3), (1, 2), (2, 1)] = 4 :=
  complement_count worsened [(0, 3), (3, 3), (1, 2), (2, 1)]
