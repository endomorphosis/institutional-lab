import SmartcardPaymentDeadline
open SmartcardPaymentDeadline
example : (timelyMass [18,18,18,34,34,50,50,50],
           deviationMass [18,18,18,34,34,50,50,50],
           signedMass [18,18,18,34,34,50,50,50]) = (0,96,0) := by decide
example : (timelyMass [14,14,14,34,34,34,34,54,54,54],
           deviationMass [14,14,14,34,34,34,34,54,54,54],
           signedMass [14,14,14,34,34,34,34,54,54,54]) = (3,120,0) := by decide
