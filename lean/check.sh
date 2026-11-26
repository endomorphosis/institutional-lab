#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Use the pinned toolchain selected by elan, or put its lean/lake bin on PATH.
lean --version | grep -F 'version 4.19.0,'
sources=(InstitutionalFalsification.lean Governance.lean Fairness.lean ResourceSelection.lean Conflict.lean Strategic.lean Coevolution.lean Resistance.lean SocialGenetics.lean ReproductiveEcology.lean ViableInvasion.lean RecruitmentAccounting.lean AbsorptionBounds.lean CircularResources.lean GovernanceHeadroom.lean InstitutionalAllowance.lean IntegratedLedger.lean ExitDiscipline.lean BiasedRuler.lean CredibleEnforcement.lean CoalitionEnforcement.lean CompositionBounds.lean BrierContrast.lean DecompositionOrder.lean RosterEnvelope.lean SignedExitLoss.lean AdmissionInformation.lean ExitIdentification.lean SuccessionDeposition.lean SuccessionAssignment.lean SuccessionRetention.lean OpenEndpoints.lean TreasuryAdmission.lean TypedRentalCapacity.lean WorkplaceReceiptOverlap.lean AuditSignalDiscipline.lean EligibilitySelection.lean EligibilityRetention.lean ScoreExitCapacity.lean ReceivingCapacityGame.lean PriorityBookingCapacity.lean NoisyExitCapacity.lean DualAuditSignals.lean AuditActionSubstitution.lean ProcurementProjectLink.lean ProcurementExit.lean SharedReceiptStake.lean RetainedOwnership.lean ProcurementReviewWindow.lean ProcurementWindowHold.lean InformativeAuditSilence.lean AuditBeliefEquilibrium.lean AuditSilenceAttention.lean AuditExitJointDemand.lean WaitMomentNonidentification.lean WaitDeadlineBounds.lean RegisterFlowReconciliation.lean VoucherFunnel.lean WaitPlacementSensitivity.lean ActionDependentWait.lean CmtoDestination.lean CmtoPhaseTwo.lean RecurringVoucherPayer.lean RecurringVoucherLiquidity.lean IntegerRouteCirculation.lean UnequalRouteMargins.lean OneDirectedRoute.lean)
audits=(Audit.lean GovernanceAudit.lean FairnessAudit.lean ResourceSelectionAudit.lean ConflictAudit.lean StrategicAudit.lean CoevolutionAudit.lean ResistanceAudit.lean SocialGeneticsAudit.lean ReproductiveEcologyAudit.lean ViableInvasionAudit.lean RecruitmentAccountingAudit.lean AbsorptionBoundsAudit.lean CircularResourcesAudit.lean GovernanceHeadroomAudit.lean InstitutionalAllowanceAudit.lean IntegratedLedgerAudit.lean ExitDisciplineAudit.lean BiasedRulerAudit.lean CredibleEnforcementAudit.lean CoalitionEnforcementAudit.lean CompositionBoundsAudit.lean BrierContrastAudit.lean DecompositionOrderAudit.lean RosterEnvelopeAudit.lean SignedExitLossAudit.lean AdmissionInformationAudit.lean ExitIdentificationAudit.lean SuccessionDepositionAudit.lean SuccessionAssignmentAudit.lean SuccessionRetentionAudit.lean OpenEndpointsAudit.lean TreasuryAdmissionAudit.lean TypedRentalCapacityAudit.lean WorkplaceReceiptOverlapAudit.lean AuditSignalDisciplineAudit.lean EligibilitySelectionAudit.lean EligibilityRetentionAudit.lean ScoreExitCapacityAudit.lean ReceivingCapacityGameAudit.lean PriorityBookingCapacityAudit.lean NoisyExitCapacityAudit.lean DualAuditSignalsAudit.lean AuditActionSubstitutionAudit.lean ProcurementProjectLinkAudit.lean ProcurementExitAudit.lean SharedReceiptStakeAudit.lean RetainedOwnershipAudit.lean ProcurementReviewWindowAudit.lean ProcurementWindowHoldAudit.lean InformativeAuditSilenceAudit.lean AuditBeliefEquilibriumAudit.lean AuditSilenceAttentionAudit.lean AuditExitJointDemandAudit.lean WaitMomentNonidentificationAudit.lean WaitDeadlineBoundsAudit.lean RegisterFlowReconciliationAudit.lean VoucherFunnelAudit.lean WaitPlacementSensitivityAudit.lean ActionDependentWaitAudit.lean CmtoDestinationAudit.lean CmtoPhaseTwoAudit.lean RecurringVoucherPayerAudit.lean RecurringVoucherLiquidityAudit.lean IntegerRouteCirculationAudit.lean UnequalRouteMarginsAudit.lean OneDirectedRouteAudit.lean)
regressions=(Regression.lean CoevolutionRegression.lean ResistanceRegression.lean SocialGeneticsRegression.lean ReproductiveEcologyRegression.lean ViableInvasionRegression.lean RecruitmentAccountingRegression.lean AbsorptionBoundsRegression.lean CircularResourcesRegression.lean GovernanceHeadroomRegression.lean InstitutionalAllowanceRegression.lean IntegratedLedgerRegression.lean ExitDisciplineRegression.lean BiasedRulerRegression.lean CredibleEnforcementRegression.lean CoalitionEnforcementRegression.lean CompositionBoundsRegression.lean BrierContrastRegression.lean DecompositionOrderRegression.lean RosterEnvelopeRegression.lean SignedExitLossRegression.lean AdmissionInformationRegression.lean ExitIdentificationRegression.lean SuccessionDepositionRegression.lean SuccessionAssignmentRegression.lean SuccessionRetentionRegression.lean OpenEndpointsRegression.lean TreasuryAdmissionRegression.lean TypedRentalCapacityRegression.lean WorkplaceReceiptOverlapRegression.lean AuditSignalDisciplineRegression.lean EligibilitySelectionRegression.lean EligibilityRetentionRegression.lean ScoreExitCapacityRegression.lean ReceivingCapacityGameRegression.lean PriorityBookingCapacityRegression.lean NoisyExitCapacityRegression.lean DualAuditSignalsRegression.lean AuditActionSubstitutionRegression.lean ProcurementProjectLinkRegression.lean ProcurementExitRegression.lean SharedReceiptStakeRegression.lean RetainedOwnershipRegression.lean ProcurementReviewWindowRegression.lean ProcurementWindowHoldRegression.lean InformativeAuditSilenceRegression.lean AuditBeliefEquilibriumRegression.lean AuditSilenceAttentionRegression.lean AuditExitJointDemandRegression.lean WaitMomentNonidentificationRegression.lean WaitDeadlineBoundsRegression.lean RegisterFlowReconciliationRegression.lean VoucherFunnelRegression.lean WaitPlacementSensitivityRegression.lean ActionDependentWaitRegression.lean CmtoDestinationRegression.lean CmtoPhaseTwoRegression.lean RecurringVoucherPayerRegression.lean RecurringVoucherLiquidityRegression.lean IntegerRouteCirculationRegression.lean UnequalRouteMarginsRegression.lean OneDirectedRouteRegression.lean)
if grep -En '\b(sorry|admit|axiom|unsafe|native_decide)\b' "${sources[@]}" "${regressions[@]}"; then
  echo 'Unexpected proof escape hatch or axiom declaration in theorem source.' >&2
  exit 1
fi
# Every named theorem must have an audit entry, with no extras or omissions.
diff -u <(awk '
  /^namespace / { depth++; ns[depth]=$2 }
  /^end([ ]|$)/ { depth-- }
  /^theorem / { name=$2; for (i=depth; i>0; i--) name=ns[i] "." name; print name }
' "${sources[@]}" | sort) \
  <(awk '/^#print axioms / { print $3 }' "${audits[@]}" | sort)
lake build
{ for audit in "${audits[@]}"; do lake env lean "$audit"; done; } | tee audit.log
if grep -Eq 'sorryAx|Lean.ofReduceBool|Lean.trustCompiler' audit.log; then
  echo 'Untrusted proof dependency in audit.' >&2
  exit 1
fi
# Reject all nonstandard dependencies, not only known proof escape hatches.
awk '/depends on axioms:/ {
  while (index($0, "]") == 0 && (getline nextline) > 0) $0=$0 " " nextline
  sub(/^.*\[/, ""); sub(/\].*$/, ""); n=split($0,a,/,[[:space:]]*/)
  for (i=1; i<=n; i++) if (a[i] != "propext" && a[i] != "Classical.choice" && a[i] != "Quot.sound") {
    print "Unexpected axiom dependency: " a[i] > "/dev/stderr"; bad=1
  }
} END { exit bad }' audit.log
for regression in "${regressions[@]}"; do lake env lean "$regression"; done

python3 ../validation/check_absorption_exact.py
