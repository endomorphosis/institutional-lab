import AuditCommonEffectProfile

open AuditCommonEffectProfile

example (x : Int) : 4*13 - 2*2 ≤ 4*(4*x*x - (2+2)*x + 13) :=
  profile_lower_bound 4 2 13 x

example : (4 : Int)*(4*1*1 - (4+4)*1 + 13) - (4*13 - 4*4) = 0 :=
  profile_identity 4 4 13 1
