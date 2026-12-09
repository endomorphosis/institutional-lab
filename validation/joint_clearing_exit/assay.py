"""Frozen four-ticket comparisons and a separate historical custody note."""

from itertools import product
import json

from institutional_lab.joint_clearing_exit import SCHEDULES, compare, funded_paths


PATERSON = {
    "url": "https://www.hudoig.gov/sites/default/files/documents/2014-NY-1001.pdf#page=13",
    "issue_date": "2014-01-15", "report": "2014-NY-1001",
    "filename": "paterson.pdf", "pdf_pages": [13,15],
    "printed_pages": [11,13], "bytes": 1439617,
    "sha256": "182b29e864a0d2881c5dfa073691ebc21dffa0b1c064ce3ffd2ccd9d07b0ee94",
}


def source_summary():
    return {"source": PATERSON,
            "written_off_port_in_receivables_as_of_2012_03_31_dollars": 440173,
            "officials_reported_billing_without_collection_or_HUD_assistance_for_written_off_balance": True,
            "separate_past_due_receivables_without_recovery_action_as_of_2013_06_30_dollars": 90666,
            "joined_two_host_ready_probabilities": None,
            "matched_due_day_collections_for_this_model": None,
            "rule": "audit case only; no joint probability, cash timing or incumbent loss calibration"}


def report():
    names = {0:"offset",1:"independent",2:"coincident"}
    controls = {k:{name:compare(4,2,2,j,*args) for j,name in names.items()}
                for k,args in SCHEDULES.items()}
    fields = ("exit_count_probabilities_if_extracting","expected_exits_if_extracting",
              "expected_incumbent_loss_if_extracting","extraction_advantage_vs_restraint","best_actions")
    grid = []
    for schedule, args in SCHEDULES.items():
        for b,c in product(range(5),repeat=2):
            for j in range(max(0,b+c-4),min(b,c)+1):
                row = compare(4,b,c,j,*args)
                grid.append([schedule,b,c,j,*(row[k] for k in fields)])
    late, early = funded_paths()
    return {"historical_audit":source_summary(),
            "synthetic_only":{"named_equal_marginal_cases":controls,"full_grid":grid,"grid_tickets":4,
                              "grid_columns":["schedule","B early count","C early count","joint early count",*fields],
                              "precondition_demo":{"late":late,"early":early}},
            "boundary":"no observed host dependence, trigger loss, migration, or effect of any real regime"}


def pretty():
    return json.dumps(report(),indent=2,sort_keys=True)+"\n"


if __name__ == "__main__":
    print(pretty(),end="")
