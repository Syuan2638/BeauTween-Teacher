from datetime import date
from itertools import product, chain
from database import tags

def available(i,today):
    return i['status']=='可用' and (not i['last_worn'] or (today-date.fromisoformat(i['last_worn'])).days>=i['rest'])
def recommend(items,outfits,links,low,high,labels,weather,activity,today=None):
    if low>high:return []
    pool={i['id']:i for i in items if available(i,today or date.today())}; results=[]; seen=set(); wanted=set(labels)
    def match(i):return len(wanted.intersection(tags(i['tags'])))
    def add(ids,lo,hi,labels,source,oid=None,photo='',act='中',wea='皆可'):
        if not ids or not all(i in pool for i in ids):return
        if weather=='雨' and any(pool[i]['category']=='鞋子' and (pool[i]['material']=='麂皮' or any(t in pool[i]['kind'] for t in ('涼鞋','拖鞋'))) for i in ids):return
        gap=max(0,lo-low)+max(0,high-hi)
        if gap>2 or high>hi+1 or low<lo-1:return
        if wea not in ("皆可",weather):return
        if activity=="高" and act!="高":return
        if wanted and not wanted.issubset(set(labels)):return
        if weather=="雨" and any(pool[i]["category"]=="鞋子" and pool[i]["material"] in ("麂皮","絨面") for i in ids):return
        if source=="歷史" and not (any(pool[i]["category"]=="鞋子" for i in ids) and (any(pool[i]["category"]=="洋裝" for i in ids) or {"上衣","下身"}.issubset({pool[i]["category"] for i in ids}))):return
        key=tuple(sorted(i for i in ids if pool[i]['category'] in ('上衣','下身','洋裝','外套','鞋子')))
        if key in seen or (source=="新組合" and key in historical_keys):return
        if source=="歷史":seen.add(key)
        score=max(0,50-gap*4)+30*len(wanted.intersection(labels))/max(1,len(wanted))+10*(act==activity)+10*(wea in ('皆可',weather))
        results.append(dict(id=oid,ids=ids,low=lo,high=hi,tags=labels,source=source,photo=photo,score=round(score),gap=gap,activity=act,weather=wea))
        if source=='新組合':
            fresh=sorted((r for r in results if r['source']=='新組合'),key=lambda r:(r['gap'],-r['score']))[:2]
            results[:]=[r for r in results if r['source']=='歷史']+fresh
    all_items={i["id"]:i for i in items}
    historical_keys={tuple(sorted(i for i in links.get(o["id"],[]) if i in all_items and all_items[i]["category"] in ("上衣","下身","洋裝","外套","鞋子"))) for o in outfits}
    for o in outfits:add(links.get(o['id'],[]),o['low'],o['high'],tags(o['tags']),'歷史',o['id'],o['photo'],o['activity'],o['weather'])
    def group(cat):return sorted([i for i in pool.values() if i['category']==cat],key=match,reverse=True)
    extras=[g[0] for cat in ['妝容','髮型','配件','包包'] if (g:=group(cat))]
    bases=chain(product(group('上衣'),group('下身')),((i,) for i in group('洋裝')))
    shoes=group('鞋子'); coats=[None]+group('外套')
    for base in bases:
      for shoe,coat in product(shoes,coats):
        if low<19 and coat is None:continue
        parts=list(base)+[shoe]+([coat] if coat else []); thermal=list(base)+([coat] if coat else [])
        lo=max(i['low'] for i in thermal)-(4 if coat else 0); hi=min(i['high'] for i in parts)
        if shoe['low']>low:continue
        if weather=='雨' and any(t in shoe['kind'] for t in ('涼鞋','拖鞋')):continue
        if high>=30 and coat and coat['material'] in ('羽絨','羊毛','針織'):continue
        if lo>hi:continue
        colors={i['color'] for i in parts if i['color'] not in ['黑','白','灰','米','棕','無']}
        if len(colors)>1:continue
        allparts=parts+[i for i in extras if not (high>=28 and any(t in i['kind'] for t in ('圍巾','毛帽','手套')))]; labels=list(dict.fromkeys(t for i in allparts for t in tags(i['tags'])))
        add([i['id'] for i in allparts],lo,hi,labels,'新組合',act='高' if any('運動' in tags(i['tags']) for i in base) and shoe['material'] not in ('皮革','麂皮') else '低')
    ranked=sorted(results,key=lambda x:(x['gap'],-x['score']))
    return [r for r in ranked if r['source']=='歷史'][:2]+[r for r in ranked if r['source']=='新組合'][:2]
