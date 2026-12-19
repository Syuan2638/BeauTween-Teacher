from itertools import product
from collections import Counter
from datetime import date,timedelta
import json

def tags(i):
    return set(json.loads(i.get('tags') or '[]'))

def combinations(items,low,high,wanted=()):
    groups={c:[i for i in items if i['category']==c and i.get('status')!='停用' and i['low']<=low and i['high']>=high] for c in ('上衣','下身','洋裝','鞋子','外套')}
    bases=list(product(groups['上衣'],groups['下身']))+[(i,) for i in groups['洋裝']]
    coats=groups['外套'] if low<19 else [None]+groups['外套']
    for base,shoe,coat in product(bases,groups['鞋子'],coats):
        parts=base+(shoe,)+((coat,) if coat else ())
        if len({i['color'] for i in parts}-{'黑','白','灰','米','棕','無'})>1:continue
        if not set(wanted)<=set().union(*(tags(i) for i in parts)):continue
        yield parts

def usage(logs,links,today=None,days=30):
    today=today or date.today(); start=today-timedelta(days=days-1); seen=set()
    for log in logs:
        day=date.fromisoformat(log['day'])
        if start<=day<=today:
            seen.update((day,i) for i in links.get(log['outfit_id'],[]))
    return Counter(i for _,i in seen),len({l['day'] for l in logs if start.isoformat()<=l['day']<=today.isoformat()})

def purchase(items,candidate,low,high,wanted=()):
    before=sum(1 for _ in combinations(items,low,high,wanted))
    added=[]; count=0; partners=set()
    for parts in combinations(items+[candidate],low,high,wanted):
        if any(i['id']==candidate['id'] for i in parts):
            count+=1;partners.update(i['id'] for i in parts if i['id']!=candidate['id'])
            if len(added)<6:added.append(parts)
    similar=[i for i in items if all(i.get(k)==candidate.get(k) for k in ('category','kind','color')) and i.get('status')!='停用']
    return before,count,partners,similar,added
