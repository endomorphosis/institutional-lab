"""Verify shadow thresholds and source route parity without importing either engine."""
import json
from pathlib import Path

HERE=Path(__file__).parent


def review():
    retained=json.loads((HERE/"report.json").read_text())
    source=json.loads((HERE.parent/"diversion_signal_swap"/"report.json").read_text())
    assert len(retained["states"])==len(source["states"])==8
    assert retained["thresholds"]==[0,1,2]
    totals={mode:{str(n):dict(willing=0,admitted=0) for n in range(3)}
            for mode in ("all","nonexecutive")}
    for state, trial in zip(retained["states"],source["states"],strict=True):
        assert (state["seed"],state["environment"])==(trial["seed"],trial["environment"])
        x,y = [{pid:(role,v) for pid,role,v in rows} for rows in state["components"]]
        assert x.keys()==y.keys()
        changed=[(pid,x[pid][0],x[pid][1],y[pid][1]) for pid in x if x[pid]!=y[pid]]
        assert len(trial["stock_delta"])==1
        fact=trial["stock_delta"][0]
        assert fact["site"]==0 and fact["executive"] and fact["claimholder"]
        assert changed==[(fact["pid"],True,fact["before"],fact["after"])]
        assert fact["after"]==fact["before"]+1
        for view, rows in zip(("baseline","requested"),(x,y),strict=True):
            unreported=sum(v for role,v in rows.values() if role)
            reported=sum(v for role,v in rows.values() if not role)
            assert state[view]==dict(all=reported+unreported,nonexecutive=reported)
        for key,index in (("control",0),("requested",3)):
            routes=trial["cells"][index]["flow"]
            assert state["native"][key]==routes
            assert state["native_gross"][key]=={
                "focal_departures":sum(len(ids) for i,j,ids in routes if not i),
                "focal_arrivals":sum(len(ids) for i,j,ids in routes if not j)}
        for mode,k in (("all",1),("nonexecutive",0)):
            r=state["shadow"][mode]
            assert r["shock"]==k and len(r["slots"])==3
            for cap,a in enumerate(r["slots"]):
                assert a["capacity"]==cap
                for name,n in (("control",1),("requested",1+k)):
                    inside=[f"shadow_{j}" for j in range(min(n,cap))]
                    eligible=[f"shadow_{j}" for j in range(n)]
                    assert a[name]==dict(willing=eligible,admitted=inside,spending=len(inside),
                                         decisions={f"shadow_{j}":("withdrawn_offer" if j>=n
                                                        else "admitted" if j<cap else "deadline")
                                                    for j in range(3)})
                for c in ("willing","admitted"):
                    totals[mode][str(cap)][c]+=len(a["requested"][c])-len(a["control"][c])
    assert retained["additional_shadow_events"]==totals
    print("Eight native opening pairs and all 48 shadow contrasts independently verified")


if __name__=="__main__":
    review()
