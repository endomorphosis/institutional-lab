import RegimeMealExposure
example : (60-50)+(50-41)+41 = (60 : Int) :=
  RegimeMealExposure.nested_count_partition 60 50 41
example : (6-8)*(3+2)+(6+8)*(3-2) = 2*(6*3-8*2 : Int) :=
  RegimeMealExposure.twice_change_is_sum_of_symmetric_terms 8 6 2 3
