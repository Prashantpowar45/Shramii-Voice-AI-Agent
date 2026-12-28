from dataclasses import dataclass
from datetime import date, timedelta
@dataclass
class Slot:
    technician_id: str
    time: str
    customer_id: str
class Scheduler:
    def __init__(self):
        self.technicians=["TECH-01","TECH-02","TECH-03"]
        self.slots=["09:00","11:00","14:00","16:00"]
    def build_schedule(self, visits: list[dict], waiting_list: list[dict], day: str | None=None) -> dict:
        day=day or (date.today()+timedelta(days=1)).isoformat()
        occupied={(v["technician_id"],v["time"]) for v in visits if v.get("status")=="confirmed"}
        schedule=[dict(v, date=day, source="existing") for v in visits if v.get("status")=="confirmed"]
        assigned=[]; remaining=[]
        for person in waiting_list:
            free=next(((t,s) for s in self.slots for t in self.technicians if (t,s) not in occupied),None)
            if free is None: remaining.append(person); continue
            tech,slot=free; occupied.add(free)
            item={"customer_id":person["customer_id"],"technician_id":tech,"time":slot,"date":day,"status":"proposed_waitlist_fill","source":"waiting_list","reason":"Freed capacity assigned to the next waiting-list customer."}
            schedule.append(item); assigned.append(item)
        keys=[(x["technician_id"],x["time"]) for x in schedule]
        if len(keys)!=len(set(keys)): raise ValueError("Duplicate technician slot detected")
        return {"date":day,"schedule":schedule,"waitlist_assigned":assigned,"waitlist_remaining":remaining,"unique_slots":True}
