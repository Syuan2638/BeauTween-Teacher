from image_upload import decode, FORMATS
import streamlit as st
import calendar,json
from datetime import date
from collections import Counter
from wardrobe_analysis import combinations,usage,purchase

def calendar_page(logs,outfits,links,lookup,look_tile,year,month):
    today=date.today()
    days={l['day'] for l in logs}; cells=calendar.Calendar().monthdayscalendar(year,month)
    key=f'calendar_selected_{year}_{month}'
    if key not in st.session_state:st.session_state[key]=date(year,month,min(today.day,calendar.monthrange(year,month)[1]))
    with st.container(key='calendar_grid'):
        for col,weekday in zip(st.columns(7),'一二三四五六日'):
            col.markdown(f'<div style="text-align:center;font-weight:bold">{weekday}</div>',unsafe_allow_html=True)
        for week in cells:
            for col,d in zip(st.columns(7),week):
                if not d:col.markdown('<div style="height:32px"></div>',unsafe_allow_html=True);continue
                candidate=date(year,month,d)
                if col.button(str(d)+(' •' if candidate.isoformat() in days else ''),key=f'cal_btn_{candidate}',type='primary' if candidate==st.session_state[key] else 'secondary',width='stretch'):
                    st.session_state[key]=candidate;st.rerun()
    day=st.session_state[key]
    st.caption('• 代表已有實際穿搭紀錄')
    st.markdown(f'**{day:%Y/%m/%d} 穿搭紀錄**')
    matches=[l for l in logs if l['day']==day.isoformat()]; byid={o['id']:o for o in outfits}
    if not matches:st.info('這天尚無實際穿搭紀錄。請從穿搭詳情紀錄。')
    for l in matches:
        if l['outfit_id'] in byid:
            look_tile(byid[l['outfit_id']]);st.caption(f"舒適度：{l['comfort'] or '未填'} ／ 滿意度：{l['satisfaction'] or '未填'}")

def conditions(options,key):
    low,high=st.slider('需求氣溫 °C',-20,50,(20,26),key=key+'temp');wanted=st.multiselect('場合與風格',options,key=key+'tags');return low,high,wanted

def analysis_page(items,logs,links,options):
    st.subheader('衣櫃缺口與過剩')
    active=[i for i in items if i['status']!='停用' and i['category'] not in ('妝容','髮型')]
    missing=[]
    for low,high,season in [(5,12,'冬季'),(15,23,'換季'),(28,35,'夏季')]:
        counts=Counter(i['category'] for i in active if i['low']<=low and i['high']>=high)
        required=['鞋子']+(['外套'] if low<19 else [])
        if not counts['洋裝']:required+=['上衣','下身']
        missing.extend(f'{season}{cat}：缺少涵蓋 {low}–{high}°C 的單品' for cat in required if not counts[cat])
    st.write('可能缺少的類型')
    for msg in missing:st.write(msg)
    if not missing:st.caption('未發現基本季節類別缺口')
    st.write('可能過剩的類型')
    freq,days=usage(logs,links); groups={}
    for i in active:groups.setdefault((i['category'],i['kind'],i['color']),[]).append(i)
    found=False
    for (cat,kind,color),group in groups.items():
        if len(group)>=2:
            found=True;st.write(f'{color}色{kind}：{len(group)} 件，可能用途重疊。')
    if not found:st.caption('未發現同類同色同品項的重複群組')
    st.caption(f'近30天有 {days} 天穿著紀錄；季節性衣物不因未穿著而直接判定過剩。示範紀錄不代表真實需求。')

def shopping_page(items,options,db):
    with st.container(key='buy_head'):
        a,b=st.columns(2,vertical_alignment='center')
        a.subheader('我需要它嗎？')
        up=b.file_uploader('商品照片（選填）',type=FORMATS,label_visibility='collapsed')
    # Reserve visual positions; instantiate uploader before fields so photo guesses apply on this run.
    fields=st.container()
    with st.container(key='buy_upload'):
        a,b=st.columns(2,vertical_alignment='bottom')
        tag_slot=a.empty()
        run_analysis=b.button('重新分析搭配價值',type='primary',width='stretch')
    preview=st.container()
    import hashlib
    from photo_analysis import analyze
    if up:
        try: preview.image(decode(up.getvalue()),width=150)
        except ValueError as e: preview.warning(str(e))
        raw=up.getvalue(); sig=hashlib.sha256(raw).hexdigest()
        if st.session_state.get('buy_photo_sig')!=sig:
            try: result,note=analyze(raw)
            except Exception: result,note={},'照片分析失敗，請手動填寫。'
            st.session_state.buy_photo_sig=sig;st.session_state.buy_guess=result;st.session_state.buy_note=note
            for k in ('cat','color','kind','temp','tags','price','material'):st.session_state.pop('buy_field_'+k,None)
        preview.caption(st.session_state.buy_note)
    guess=st.session_state.get('buy_guess',{}) if up else {}
    cats=['上衣','下身','洋裝','鞋子','外套']; colors=list(db.COLORS)
    with fields:
        a,b=st.columns(2);cat=a.selectbox('類別',cats,index=cats.index(guess['category']) if guess.get('category') in cats else None,key='buy_field_cat',placeholder='請選擇類別');color=b.selectbox('顏色',colors,index=colors.index(guess['color']) if guess.get('color') in colors else None,key='buy_field_color',placeholder='請選擇顏色')
        a,b=st.columns(2);kind=a.text_input('品項',value=guess.get('kind') or '',key='buy_field_kind');material=b.text_input('材質（推估）',value=guess.get('material') or '',key='buy_field_material')
        try: limits=tuple(sorted(max(-20,min(50,int(guess.get(k)))) for k in ('low','high')))
        except (TypeError,ValueError):limits=(15,30)
        a,b=st.columns(2,vertical_alignment='center')
        lo,hi=a.slider('商品適合氣溫 °C',-20,50,limits,key='buy_field_temp')
        price=b.number_input('價格（元）',min_value=0,value=safe_price(guess.get('price')),key='buy_field_price')
    proposed=guess.get('tags') or []; proposed=proposed if isinstance(proposed,list) else []
    labels=tag_slot.multiselect('商品標籤',list(dict.fromkeys(list(options)+proposed)),default=proposed,accept_new_options=True,key='buy_field_tags',placeholder='選擇或輸入標籤')
    low,high,wanted=lo,hi,[]
    if run_analysis or (up and cat and color and kind.strip()):
        if not cat or not color or not kind.strip():st.warning('請填寫品項');return
        candidate=dict(id='__candidate__',category=cat,color=color,kind=kind,low=lo,high=hi,tags=json.dumps(labels),status='可用');before,count,partners,similar,examples=purchase(items,candidate,low,high,wanted)
        a,b=st.columns(2);a.metric('原有搭配',before);b.metric('新增搭配',count);a,b=st.columns(2);a.metric('可搭配單品',len(partners));b.metric('同類同色同品項',len(similar))
        st.write('搭配價值：'+('值得進一步考慮' if count and not similar else '先檢視重複衣物' if similar else '目前條件下搭配有限'))
        if price and count:st.caption(f'每新增一種理論搭配的購買成本：約 {price/count:,.0f} 元（非實際穿著成本）')
        for parts in examples:st.write(' ＋ '.join(i['color']+i['kind'] for i in parts))
        st.caption('以氣溫、顏色及標籤規則估算基礎服裝組合；不含妝髮配件，不代表實際試穿效果。')


def safe_price(value):
    try: return max(0,min(100000000,int(value or 0)))
    except (ValueError,TypeError,OverflowError): return 0
