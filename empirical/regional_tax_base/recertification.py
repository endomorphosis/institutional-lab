"""Prior metric recertification and staged rounding of published tax capacity."""
from fractions import Fraction as F
import json

INDEX_RULE = "https://www.revisor.mn.gov/statutes/cite/473F.07"
FISCAL_CAPACITY = "https://www.revisor.mn.gov/statutes/cite/473F.02"
TABLE = ("https://www.lmc.org/wp-content/uploads/documents/"
         "Fiscal-Disparities-Pay-2026-Table-VII-for-Metro-Cities.pdf#page=2")
AVERAGE, INDEX_TOTAL, POOL = F("167738.47"), 3560230, 622016844
AUDITOR = {
    "Andover": (32596, "160679.28", 34028, "0.0095578095", 5945119),
    "Hilltop": (1004, "49110.56", 3429, "0.0009631400", 599089),
    "Columbia Heights": (21570, "103424.43", 34983, "0.0098260506", 6111969),
}


def normalized_shares(population, capacity_per_capita):
    """Model fully included members only; cancel common regional average."""
    pop, fc = tuple(map(F, population)), tuple(map(F, capacity_per_capita))
    if (not pop or len(pop) != len(fc) or min(pop) < 0
            or min(fc) <= 0 or not sum(pop)):
        raise ValueError("invalid population or per-capita fiscal capacity")
    indices = tuple(p / c for p,c in zip(pop,fc))
    total = sum(indices)
    return tuple(i/total for i in indices)


def nearest(x, places=0):
    """Nearest nonnegative value, with half rounded up, for these examples."""
    scale = 10**places
    return F(int(x*scale+F(1,2)),scale)


def auditor_rows():
    result = {}
    for site,(p,fc,i,s,value) in AUDITOR.items():
        index = int(nearest(p*AVERAGE/F(fc)))
        ratio = nearest(F(index,INDEX_TOTAL),10)
        result[site] = {
            "population_2024": p, "fiscal_capacity": fc, "published_index": i,
            "published_ratio": s, "published_distribution": value,
            "replayed_index": index, "replayed_ratio": str(ratio),
            "replayed_distribution_with_printed_precision": int(nearest(ratio*POOL)),
            "distribution_without_ratio_rounding": int(nearest(F(index,INDEX_TOTAL)*POOL)),
        }
    return result


def matched(multiplier):
    """Equal internal reallocation, with a separately specified index shock."""
    k = F(multiplier)
    if k <= 0:
        raise ValueError("index multiplier must be positive")
    pop = (3,1,4)
    prior = normalized_shares(pop,(1,1,1))
    new = normalized_shares(pop,(1/k,1,1))
    # Gross base and pool unchanged; local retained base shifts 60 from A to B.
    regional_pool, local_change = 400, (-60,60,0)
    change = tuple(x+regional_pool*(b-a) for x,a,b in zip(local_change,prior,new))
    return {"index_multiplier": k, "certified_shares": new,
            "change_in_allocated_capacity": change, "origin_loss": -change[0]}


def report():
    return {
        "source_rules": [INDEX_RULE,FISCAL_CAPACITY],
        "observed_preliminary_payable_2026": {
            "table": TABLE, "metro_average_fiscal_capacity": AVERAGE,
            "sum_of_distribution_indices": INDEX_TOTAL, "pool": POOL, "rows": auditor_rows(),
        },
        "synthetic": {"pool": 400, "eligible_capacity_reallocated_inside_region": 100,
                      "origin_loss_zero_multiplier": F(35,19),
                      "frozen_certification": matched(1),
                      "tie_after_recertification": matched(F(35,19)),
                      "doubled_index_after_recertification": matched(2)},
    }


if __name__ == "__main__":
    print(json.dumps(report(),indent=1,sort_keys=True,default=str))
