"""Paired actual RecruitmentWorld meal-access controls; no minted food."""
import json
from institutional_lab.recruitment_ecology import RecruitmentConfig, RecruitmentWorld

class MealAccessFixture(RecruitmentWorld):
    def _govern(self, si, detected):
        if self.rescue and si == self.people[0].society:
            person = self.people[0]
            amount = min(max(0,2-person.food), self.societies[si]['bank'])
            self.societies[si]['bank'] -= amount
            person.food += amount


def run_case(rescue, available, age):
    config=RecruitmentConfig(environment='abundant',initial_food=0,
        maximum_age=24,maturity=4,monitoring_cost=0,resource_planning_enabled=False,
        conflict_enabled=False,resistance_enabled=False,social_genetics_enabled=False,
        exit_probability=0,institutional_learning=0,cultural_learning=0,
        genetic_strength=1,defection_temptation=4,
        fertility_probability_low=0,fertility_probability_high=0,
        bond_maintenance_cost=0,care_budget_low=0,care_budget_high=0)
    w=MealAccessFixture(config=config,initial_override={'gene':0,'culture':'D'})
    w.rescue=rescue
    for p in w.people.values(): p.hunger=2;p.age=5
    target=w.people[0];target.age=age
    si=target.society;gi=target.group
    # Declared initial inventory transfer; no injection and no baseline rewrite.
    w.groups[gi]['biomass']-=available
    w.societies[si]['bank']+=available
    w.check()
    before=w._can_work(target)
    rows=[]
    for _ in range(2):
        w.step();w.check()
        rows.append(dict(tick=w.tick,alive=target.alive,age=target.age,hunger=target.hunger,
            nutrition=target.nutrition,food=target.food,
            harvest=sum(e['amount'] for e in w.reproductive_events
                        if e['event']=='harvest' and e['tick']==w.tick and e['pid']==0)))
    return dict(rescue=rescue,initial_edible_food=available,initial_age=age,
                initially_can_work=before,rows=rows,ledger_pass=True)


def run_all():
    return [run_case(rescue,available,age) for age in (3,5)
            for available in (0,4) for rescue in (False,True)]

if __name__=='__main__': print(json.dumps(run_all(),indent=2))
