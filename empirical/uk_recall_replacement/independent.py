"""Recompute the bounded six-case audit from independently read public facts."""
from collections import Counter
from datetime import date
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
# Manual transcription, not a byte replay. Read SN05089; the two Parliament
# by-election calendars; members' career and candidate pages; and the
# Electoral Commission 2018, 2019 and 2023 reports. In particular Blackpool
# candidates: https://members.parliament.uk/constituency/3338/election/421.
FAIL,PASS,EARLY=("threshold_failed","threshold_passed","early_resignation")
C="Conservative"
I="Independent"
L="Labour"
FACTS=[
    ("North Antrim","Ian Paisley",FAIL,"2018-09-19",None,None,None,None,None,None,None,None),
    ("Peterborough","Fiona Onasanya",PASS,"2019-05-01","2019-05-01",L,I,4629,
     "2019-06-06","Lisa Forbes",L,False),
    ("Brecon and Radnorshire","Chris Davies",PASS,"2019-06-20","2019-06-21",C,C,4376,
     "2019-08-01","Jane Dodds","Liberal Democrats",True),
    ("Rutherglen and Hamilton West","Margaret Ferrier",PASS,"2023-07-31","2023-08-01","SNP",I,4386,
     "2023-10-05","Michael Shanks",L,False),
    ("Wellingborough","Peter Bone",PASS,"2023-12-19","2023-12-19",C,I,1581,
     "2024-02-15","Gen Kitchen",L,False),
    ("Blackpool South","Scott Benton",EARLY,"2024-03-25","2024-03-25",C,I,4793,
     "2024-05-02","Chris Webb",L,False),
]


def main():
    source=json.loads((HERE/"cases.json").read_bytes())
    report=json.loads((HERE/"report.json").read_bytes())
    rows=[]
    votes={}
    for c,f in zip(source["cases"],FACTS,strict=True):
        seat,name,route,end,career,prior,last,id_,poll,winner,party,ran=f
        declared=(c["seat"],c["incumbent"],c["route"],c["petition_end"],c["career_end"],
                  c["previous_winning_party"],c["final_recorded_affiliation"])
        assert declared==f[:7], (seat,declared,f[:7])
        assert c["incumbent_career"]==(None if id_ is None else
                                     f"https://members.parliament.uk/member/{id_}/career")
        ballot=dict(poll=poll,winner=winner,party=party,incumbent_ran=ran) if poll else None
        assert c["by_election"]==ballot, (seat,c["by_election"],ballot)
        fields=("person_changed","previous_party_changed","final_affiliation_changed",
                "incumbent_ran","days_from_petition_end","days_from_recorded_career_end")
        if poll:
            target=date.fromisoformat(poll).toordinal()
            assert date.fromisoformat(end)<=date.fromisoformat(career)<date.fromisoformat(poll)
            vals=(name!=winner,prior!=party,last!=party,ran,
                  target-date.fromisoformat(end).toordinal(),target-date.fromisoformat(career).toordinal())
            votes[seat]=(ran,name==winner)
        else:
            assert route==FAIL
            vals=(None,)*len(fields)
        rows.append(dict(seat=seat,route=route,**dict(zip(fields,vals,strict=True))))

    def totals(include):
        included=[r for r in rows if r["route"] in include]
        return dict(episodes=len(included),
                    **{k:len([r for r in included if r[k]]) for k in (
                        "person_changed","previous_party_changed","final_affiliation_changed")},
                    recontested=sum(votes[r["seat"]][0] for r in included),
                    incumbent_returned=sum(votes[r["seat"]][1] for r in included))

    expected=dict(case_count=len(FACTS),route_counts=dict(Counter(r["route"] for r in rows)),
                  rows=rows,threshold_only=totals({PASS}),
                  naive_resignation_as_success=totals({PASS,EARLY}))
    assert expected==report, (expected,report)
    print("Literal public-fact audit passed: 6 petitions, 5 vacancy clocks, "
          "2 party baselines, and 1 early-resignation negative control.")


if __name__=="__main__":
    main()
