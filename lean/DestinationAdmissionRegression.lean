import DestinationAdmission

open DestinationAdmission

example : fitsAt 1 (fun _ => 11) 10 1 16 := by
  simp [fitsAt, AdmissionOnlyCeiling.fits] <;> decide

example : ¬ fitsAt 1 (fun _ => 11) 10 1 10 := by
  simp [fitsAt, AdmissionOnlyCeiling.fits] <;> decide
