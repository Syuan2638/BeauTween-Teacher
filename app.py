import streamlit as st
import requests
from PIL import Image, ImageOps
from datetime import date
from uuid import uuid4
from pathlib import Path
import json, base64, io, html
import database as db
from recommendation import recommend,available
st.set_page_config(page_title='依澗 BeauTween',page_icon=str(db.ROOT/'images/brand/logo_symbol.png'),layout='centered')
from teacher_license import allowed
if not allowed():
    st.error("教師展示授權已於 2027/01/06 結束，請聯絡開發者。")
    st.stop()
st.markdown('<style>.teacher-edition{position:fixed;bottom:0;left:0;right:0;text-align:center;font-size:10px;color:#795F41;background:#FAF6EF;z-index:99;pointer-events:none;padding:2px}</style><div class="teacher-edition">© 2026 依澗 BeauTween · 教師授權展示版 · 2027/01/06</div>', unsafe_allow_html=True)
db.upgrade()
st.markdown('''<style>
.block-container{max-width:850px;padding:2rem 1rem 3rem} h1,h2,h3{color:#795F41;letter-spacing:.03em} [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:.5rem} [data-testid="stColumn"]{min-width:0!important;flex-shrink:1!important} [data-testid="stButton"] button{min-height:32px;padding:3px 10px;justify-content:center} [data-testid="stTabs"] button{flex:1;justify-content:center} [data-testid="stVerticalBlockBorderWrapper"]{border-radius:14px} @media(max-width:600px){.block-container{padding:1rem .6rem} [data-testid="stColumn"]{width:0!important;flex:1 1 0!important} h3{font-size:1rem}}
[data-testid="stSegmentedControl"] [role="group"]{width:100%;display:flex} [data-testid="stSegmentedControl"] button{flex:1} .catalog-card{box-sizing:border-box;display:flex!important;flex-direction:column;gap:8px;padding:12px;width:100%;text-decoration:none!important;color:#795F41!important;border:1px solid #c7baaa;border-radius:12px;overflow:hidden;background:#FEF8F3;} .catalog-card img{box-sizing:border-box;width:100%;aspect-ratio:4/5;object-fit:contain;display:block;border:0!important;border-radius:8px;background:#eee5d8} .catalog-info{display:block!important;border:0!important;background:transparent!important;padding:0!important;line-height:1.4;font-size:.85rem;height:5.6em;overflow:hidden} .catalog-info strong,.catalog-info span{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.4} .catalog-card:focus-visible{outline:2px solid #795F41} [data-testid="stHorizontalBlock"]:has(.catalog-card){gap:12px!important;align-items:flex-start} [data-testid="stImage"] img{width:100%!important;height:auto!important} [data-testid="stImage"]{width:100%!important}
[data-testid="stAppViewContainer"], [data-testid="stHeader"], .stApp{background-color:#FEF8F3!important;color:#795F41;}

.forecast-line{display:flex;justify-content:space-between;align-items:center;gap:6px;font-size:.8rem;color:#795F41}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .inline-label){display:flex!important;flex-direction:row!important;align-items:center;gap:5px!important}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .inline-label)>[data-testid="stElementContainer"]:has(.inline-label){width:auto!important;flex:0 0 auto!important}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .inline-label)>[data-testid="stElementContainer"]:not(:has(.inline-label)){min-width:0!important;flex:1 1 0!important;width:0!important}
.inline-label{font-size:.78rem;white-space:nowrap;color:#795F41}
@media(max-width:600px){[data-testid="stNumberInput"] button{width:23px!important;min-width:23px!important;padding:0!important}[data-testid="stNumberInput"] input{padding:3px!important;min-width:0!important;font-size:.85rem}.inline-label{font-size:.72rem}}
[data-testid="stWidgetLabel"] p,[data-baseweb="select"] *,[data-testid="stNumberInput"] input,[data-testid="stNumberInput"] button{color:#795F41!important}

/* Keep the brand below Streamlit's fixed toolbar, including mobile. */
.block-container{padding-top:5rem!important}
@media(max-width:600px){.block-container{padding-top:4.75rem!important}}
.brand-header{padding-top:12px;overflow:visible!important}
.brand-header img{object-fit:contain!important;max-height:none!important;clip-path:none!important}
/* Equal label tracks and equal control tracks in each half. */
.inline-label{display:block;width:5.3em;font-size:.78rem;white-space:nowrap}
@media(max-width:600px){.inline-label{width:5.1em;font-size:.72rem}}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .inline-label)>[data-testid="stElementContainer"]:has(.inline-label){flex:0 0 auto!important}
[data-testid="stNumberInput"] [data-baseweb="input"], [data-testid="stNumberInput"] [data-baseweb="input"] > div, [data-testid="stNumberInput"] input, [data-testid="stNumberInput"] button{background-color:#EDE2D4!important;color:#795F41!important;box-shadow:none!important}
[data-testid="stNumberInput"] [data-baseweb="input"]{min-height:2.5rem;border-radius:.5rem!important;overflow:hidden}
[data-testid="stNumberInput"] input{height:2.5rem!important;padding-block:0!important}
[data-testid="stNumberInput"] button{height:2.5rem!important}
[data-testid="stSelectbox"] [data-baseweb="select"] > div{min-height:2.5rem;background:#EDE2D4!important}
/* Translate the visible native uploader labels without replacing its behavior. */
[data-testid="stFileUploaderDropzoneInstructions"] > div > span{font-size:0!important}
[data-testid="stFileUploaderDropzoneInstructions"] > div > span::after{content:"將圖片拖曳至此";font-size:.9rem;color:#795F41}
[data-testid="stFileUploaderDropzoneInstructions"] small{font-size:0!important}
[data-testid="stFileUploaderDropzoneInstructions"] small::after{content:"每張上限 200 MB・JPG / PNG / WEBP / HEIC";font-size:.72rem;color:#795F41;white-space:normal}
[data-testid="stFileUploaderDropzone"] button{font-size:0!important}
[data-testid="stFileUploaderDropzone"] button *{font-size:0!important}
[data-testid="stFileUploaderDropzone"] button::after{content:"選擇圖片";font-size:.9rem;color:#795F41;white-space:nowrap}

.st-key-outfit_actions [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:6px!important}
.st-key-outfit_actions [data-testid="stColumn"]{flex:1 1 0!important;min-width:0!important;width:0!important}
.st-key-outfit_actions button{width:100%!important;padding:4px 2px!important;min-height:38px!important}
.st-key-outfit_actions button p{white-space:nowrap!important;font-size:clamp(10px,3.2vw,14px)!important}

/* V192 mobile layout */
[data-testid="stMultiSelect"] [data-baseweb="tag"], [data-testid="stMultiSelect"] [data-baseweb="tag"] *{color:#fff!important;fill:#fff!important}
.forecast-line{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;text-align:left}
.st-key-wardrobe_head [data-testid="stColumn"]:first-child{flex: 0 0 43%!important}
.st-key-wardrobe_head [data-testid="stColumn"]:last-child{flex:1 1 0!important}
.st-key-wardrobe_filter [data-testid="stColumn"]:first-child{flex: 1 1 0!important}
.st-key-wardrobe_filter [data-testid="stColumn"]:last-child{flex:0 0 26%!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(1){flex:0 0 43%!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(2){flex:1 1 0!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(3){flex:0 0 20%!important}
.st-key-look_head [data-testid="stButton"]{padding-top:4px}
.st-key-look_head h3,.st-key-wardrobe_head h3{white-space:nowrap;margin:0;padding:0;font-size:1.75rem!important;letter-spacing:0}
.st-key-look_head [role="radiogroup"],.st-key-wardrobe_head [role="radiogroup"]{flex-wrap:nowrap!important;gap:4px!important}
.st-key-look_head [role="radiogroup"] label,.st-key-wardrobe_head [role="radiogroup"] label{margin:0!important;white-space:nowrap}
.st-key-look_head [role="radiogroup"] p,.st-key-wardrobe_head [role="radiogroup"] p{font-size:clamp(11px,3.1vw,15px)!important}
.st-key-look_head button,.st-key-wardrobe_filter button{padding-inline:2px!important;white-space:nowrap;min-height:2.5rem}
.st-key-calendar_grid [data-testid="stHorizontalBlock"]{gap:2px!important}
.st-key-calendar_grid button{width:100%!important;min-height:38px;padding:2px!important}
.st-key-calendar_grid button p{font-size:clamp(11px,3.4vw,16px)!important;white-space:nowrap}
.st-key-calendar_grid [data-testid="stVerticalBlock"]{gap:3px!important}

/* V193: native stretch navigation, compact shopping uploader */
[data-testid="stSegmentedControl"] [role="group"] button{min-width:0!important;flex:1 1 0!important;padding-inline:2px!important;white-space:nowrap}
[data-testid="stSegmentedControl"] [role="group"] button p{white-space:nowrap;font-size:clamp(12px,3.6vw,16px)}
.st-key-buy_upload [data-testid="stFileUploaderDropzoneInstructions"]{display:none!important}
.st-key-buy_upload [data-testid="stFileUploaderDropzone"]{padding:0!important;background:transparent!important;border:0!important;min-height:0!important}
.st-key-buy_upload [data-testid="stFileUploaderDropzone"] button{width:100%!important;min-height:2.5rem}
.st-key-buy_upload [data-testid="stButton"] button{min-height:2.5rem;padding-inline:3px!important}
.st-key-buy_upload [data-testid="stButton"] button p{font-size:clamp(12px,3.4vw,16px);white-space:nowrap}
@media(max-width:600px){.st-key-look_head h3,.st-key-wardrobe_head h3{font-size:clamp(20px,6.5vw,28px)!important}.st-key-look_head [role="radiogroup"],.st-key-wardrobe_head [role="radiogroup"]{gap:2px!important}.st-key-look_head [role="radiogroup"] label,.st-key-wardrobe_head [role="radiogroup"] label{gap:2px!important}.st-key-look_head [role="radiogroup"] p,.st-key-wardrobe_head [role="radiogroup"] p{font-size:clamp(10px,2.9vw,13px)!important}}
/* V194 */
.block-container{padding-top:3.5rem!important}
@media(max-width:600px){.block-container{padding-top:3.25rem!important}}
.st-key-wardrobe_head [data-testid="stColumn"]:first-child{flex:0 0 36%!important}
.st-key-wardrobe_head [data-testid="stHorizontalBlock"]{align-items:center!important}
.st-key-wardrobe_head [role="radiogroup"]{align-items:center!important;gap:8px!important}
.st-key-wardrobe_head [role="radiogroup"] label{align-items:center!important;gap:3px!important}
.st-key-wardrobe_head [role="radiogroup"] p{font-size:clamp(12px,3.5vw,16px)!important;margin:0!important}
.st-key-buy_head h3{margin:0;padding:0;white-space:nowrap;font-size:clamp(21px,6vw,28px)!important}
.st-key-buy_head button{padding-inline:3px!important;min-height:2.5rem}
.st-key-buy_head button p{font-size:clamp(11px,3.2vw,15px)!important;white-space:nowrap}
.st-key-buy_upload [data-testid="stFileUploaderDropzone"]{display:flex!important;width:100%!important}
.st-key-buy_upload [data-testid="stFileUploaderDropzone"] button{flex:1 1 auto!important;width:100%!important}
/* V195 */
.block-container{padding-top:2rem!important}
@media(max-width:600px){.block-container{padding-top:1.75rem!important}}
.st-key-wardrobe_head [role="radiogroup"]{align-items:center!important;transform:translateY(4px);gap:8px!important}
.st-key-wardrobe_head [role="radiogroup"] label{display:flex!important;align-items:center!important;margin:0!important}
.st-key-buy_head h3{font-size:clamp(25px,7vw,34px)!important;line-height:1.2!important}
.st-key-buy_head [data-testid="stFileUploaderDropzoneInstructions"]{display:none!important}
.st-key-buy_head [data-testid="stFileUploaderDropzone"]{padding:0!important;background:transparent!important;border:0!important;min-height:0!important;display:flex!important}
.st-key-buy_head [data-testid="stFileUploaderDropzone"] button{width:100%!important;flex:1 1 auto!important;min-height:2.5rem}
.st-key-look_head [data-testid="stHorizontalBlock"]{align-items:center!important;gap:4px!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(1){flex:1 1 auto!important;width:auto!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(2){flex:0 0 auto!important;width:auto!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(3){flex:0 0 100px!important;width:100px!important}
.st-key-look_head [data-baseweb="select"]{width:100%!important}
.st-key-look_head [data-baseweb="select"] > div{padding-left:4px!important;padding-right:2px!important;font-size:13px!important;min-height:2.5rem}
.st-key-look_head [data-baseweb="select"] svg{width:16px!important;flex-shrink:0!important}
.st-key-look_head [data-testid="stButton"]{padding-top:0!important}

/* V196: compact aligned calendar header and shopping upload */
.st-key-look_head [role="radiogroup"]{align-items:center!important;gap:4px!important;transform:translateY(3px)}
.st-key-look_head [role="radiogroup"] label{display:flex!important;align-items:center!important;gap:3px!important}
.st-key-look_head [role="radiogroup"] p{font-size:clamp(12px,3.5vw,16px)!important;margin:0!important;line-height:1.2!important}
.st-key-look_head [data-testid="stColumn"]:nth-child(3){flex:0 0 94px!important;width:94px!important}
.st-key-look_head [data-baseweb="select"] > div{min-height:32px!important;height:32px!important;font-size:14px!important;padding:0 2px!important}
.st-key-look_head [data-baseweb="select"] [role="combobox"]{font-size:14px!important;padding:0!important}
.st-key-look_head [data-baseweb="select"] svg{width:12px!important}
.st-key-calendar_grid [data-testid="stHorizontalBlock"]{gap:4px!important}
.st-key-calendar_grid button{width:94%!important;min-height:32px!important;height:32px!important;margin-inline:auto!important;padding:1px!important}
.st-key-calendar_grid button p{font-size:clamp(13px,3.7vw,17px)!important;line-height:1.1!important}
.st-key-calendar_grid [data-testid="stVerticalBlock"]{gap:2px!important}
.st-key-buy_head [data-testid="stHorizontalBlock"]{align-items:center!important}
.st-key-buy_head [data-testid="stFileUploaderDropzone"]{justify-content:flex-end!important;align-items:center!important;width:100%!important}
.st-key-buy_head [data-testid="stFileUploaderDropzone"] button{flex:0 0 auto!important;width:auto!important;margin-left:auto!important;padding-inline:12px!important}
.st-key-buy_head [data-testid="stFileUploader"]{width:100%!important}

/* V197: shopping-only spacing and continuous price background */
.st-key-shopping_panel [data-testid="stVerticalBlock"]{gap:.55rem!important}
.st-key-shopping_panel [data-testid="stWidgetLabel"]{margin-bottom:2px!important;min-height:0!important}
.st-key-shopping_panel [data-testid="stHorizontalBlock"]{gap:.5rem!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploader"],
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"]{width:100%!important;max-width:none!important;box-sizing:border-box!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"] button{width:100%!important;max-width:none!important;flex:1 1 0!important;margin:0!important;box-sizing:border-box!important}
.st-key-shopping_panel [data-testid="stNumberInput"] [data-baseweb="input"],
.st-key-shopping_panel [data-testid="stNumberInput"] [data-baseweb="input"] div,
.st-key-shopping_panel [data-testid="stNumberInput"] input,
.st-key-shopping_panel [data-testid="stNumberInput"] button{background:#EDE2D4!important;border-radius:0!important;box-shadow:none!important}
.st-key-shopping_panel [data-testid="stNumberInput"] [data-baseweb="input"]{border-radius:.5rem!important;overflow:hidden!important}
.st-key-shopping_panel [data-testid="stNumberInput"] [data-baseweb="input"]:focus-within{outline:1px solid #795F41;outline-offset:-1px}

/* V198: direct price entry and left-aligned upload */
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"]{justify-content:flex-start!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"] button{width:auto!important;flex:0 0 auto!important;margin:0!important}
.st-key-shopping_panel [data-testid="stNumberInput"] button{display:none!important}
.st-key-shopping_panel [data-testid="stNumberInput"] [data-baseweb="input"]{width:100%!important;flex:1 1 auto!important;background:#EDE2D4!important}
.st-key-shopping_panel [data-testid="stNumberInput"] input{width:100%!important;background:#EDE2D4!important;appearance:textfield;-moz-appearance:textfield}
.st-key-shopping_panel [data-testid="stNumberInput"] input::-webkit-inner-spin-button,.st-key-shopping_panel [data-testid="stNumberInput"] input::-webkit-outer-spin-button{-webkit-appearance:none;margin:0}

/* V199: right-aligned shopping upload */
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"]{justify-content:flex-end!important;align-items:center!important;width:100%!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"] button{width:auto!important;flex:0 0 auto!important;margin:0 0 0 auto!important}

/* V1910: align upload outer container */
.st-key-shopping_panel .st-key-buy_head [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"]{align-items:flex-end!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stColumn"]:last-child [data-testid="stElementContainer"]{width:100%!important;max-width:none!important;align-self:stretch!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploader"]{width:100%!important;max-width:none!important;display:flex!important;flex-direction:column!important;align-items:flex-end!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"]{display:flex!important;flex-direction:row!important;justify-content:flex-end!important;width:100%!important;max-width:none!important;padding:0!important;box-sizing:border-box!important}
.st-key-shopping_panel .st-key-buy_head [data-testid="stFileUploaderDropzone"] button{width:max-content!important;max-width:100%!important;flex:0 0 auto!important;margin-left:auto!important;margin-right:0!important;align-self:center!important}
</style>''',unsafe_allow_html=True)
brand_image=base64.b64encode((db.ROOT/'images/brand/header.png').read_bytes()).decode()
st.markdown(f'<div class="brand-header" style="text-align:center;margin:0 auto 1rem"><img alt="依澗 BeauTween" src="data:image/png;base64,{brand_image}" style="width:140px;max-width:45%;height:auto;object-fit:contain;display:block;margin:0 auto"></div>',unsafe_allow_html=True)
items=db.rows('SELECT * FROM wardrobe_items ORDER BY code'); lookup={i['id']:i for i in items}; outfits=db.rows('SELECT * FROM outfits ORDER BY id DESC'); links={o['id']:[r['item_id'] for r in db.rows('SELECT item_id FROM outfit_items WHERE outfit_id=?',(o['id'],))] for o in outfits}
# V182 deletion
import deletion
deletion.init()
archived_items={r['id'] for r in db.rows('SELECT id FROM archived_items')}
archived_outfits={r['id'] for r in db.rows('SELECT id FROM archived_outfits')}
all_outfits=outfits
items=[i for i in items if i['id'] not in archived_items]
outfits=[o for o in outfits if o['id'] not in archived_outfits]
active_lookup={i['id']:i for i in items}
options=sorted(set(r['tag'] for r in db.rows('SELECT * FROM tag_options'))|{t for i in items for t in db.tags(i['tags'])}|{t for o in outfits for t in db.tags(o['tags'])})
from image_upload import save as photo, FORMATS
def image_path(p,code=None):
    if p:
        q=Path(str(p).replace('\\','/'))
        for candidate in (db.ROOT/q,db.ROOT/'images'/q.name):
            if candidate.is_file():return candidate
        matches=list((db.ROOT/'images').rglob(q.name))
        if len(matches)==1:return matches[0]
    if code:
        matches=list((db.ROOT/'images').rglob(str(code)+'.jpg'))
        if len(matches)==1:return matches[0]
    return None
for item in items:
    resolved=image_path(item.get('photo'),item.get('code'))
    if resolved:item['photo']=resolved.relative_to(db.ROOT).as_posix() if resolved.is_relative_to(db.ROOT) else str(resolved)
def picture(p):
    im=Image.new('RGB',(360,420),'#EAE0D1')
    if image_path(p):
        try:im=ImageOps.pad(Image.open(image_path(p)).convert('RGB'),(720,900),color="#eee5d8")
        except OSError:pass
    st.image(im,width="stretch")
def label(i):return i['code']+' · '+i['kind']
def tags_input(key,default=()):
    return st.multiselect('場合與風格',sorted(set(options)|set(default)),default=list(default),key=key+'tags',placeholder='選擇或輸入新標籤後按 Enter',accept_new_options=True)

def save_look(o, worn_day=None):
    with db.connect() as c:
        ids=o['ids']; m='、'.join(lookup[i]['kind'] for i in ids if lookup[i]['category']=='妝容');h='、'.join(lookup[i]['kind'] for i in ids if lookup[i]['category']=='髮型');oid=db.save_outfit(c,'穿搭組合',ids,o['low'],o['high'],'',o['weather'],o['activity'],'',m,h,o.get('photo',''));c.execute('UPDATE outfits SET tags=? WHERE id=?',(json.dumps(o['tags'],ensure_ascii=False),oid));c.executemany('INSERT OR IGNORE INTO tag_options VALUES(?)',[(t,) for t in o['tags']]);
        if worn_day is not None:
            c.execute('INSERT INTO wear_logs(outfit_id,day,comfort,satisfaction) VALUES(?,?,?,?)',(oid,worn_day.isoformat(),None,None))
            c.execute("UPDATE wardrobe_items SET last_worn=MAX(COALESCE(last_worn,''),?) WHERE id IN (SELECT item_id FROM outfit_items WHERE outfit_id=?)",(worn_day.isoformat(),oid))
        return oid
@st.dialog('單品資料')
def edit(old):
    cat=st.selectbox('分類',list(db.CATS),index=list(db.CATS).index(old.get('category','上衣'))); styling=cat in ('妝容','髮型')
    a,b=st.columns(2);kind=a.text_input('品項',old.get('kind','')); colors=list(db.COLORS); color=b.selectbox('顏色',colors,index=colors.index(old.get('color')) if old.get('color') in colors else colors.index('無') if styling else 0)
    mat=fit='';lo,hi=-20,50
    if not styling:
        a,b=st.columns(2);mat=a.text_input('材質',old.get('material',''));fit=b.text_input('版型',old.get('fit',''));lo,hi=st.slider('適合氣溫 °C',-20,50,(old.get('low',15),old.get('high',30)))
    labels=tags_input('edit',db.tags(old.get('tags'))); statuses=['可用','清洗中','修改中','停用']; a,b=st.columns(2);status=a.selectbox('狀態',statuses,index=statuses.index(old.get('status','可用')) if old.get('status','可用') in statuses else 0,format_func=lambda x:{'可用':'可使用','清洗中':'送洗中'}.get(x,x));rest=b.number_input('穿著間隔天數',0,30,old.get('rest',2 if cat=='上衣' else 1 if cat=='下身' else 0)) if not styling else 0
    up=st.file_uploader('參考照片',type=FORMATS);
    if st.button('儲存單品',type='primary'):
        if not kind.strip():st.error('請填寫品項');return
        try:
            with db.connect() as c:db.put_item(c,old,cat,kind,color,mat,fit,lo,hi,labels,status,rest,photo(up,old.get('photo','')))
            st.session_state.pop('results',None);st.rerun()
        except Exception as e:st.error(str(e))
@st.dialog('新增穿搭')
def new_look(default_day=None):
    ids=st.multiselect('搭配單品（含妝容與髮型）',list(active_lookup),format_func=lambda x:label(lookup[x]),placeholder='請選擇單品');lo,hi=st.slider('適合氣溫 °C',-20,50,(15,25));labels=tags_input('look');a,b=st.columns(2);wea=a.selectbox('天氣',['皆可','晴','陰','雨']);act=b.selectbox('活動量',['低','中','高']);up=st.file_uploader('完整穿搭照片',type=FORMATS)
    worn_day=st.date_input('實際穿搭日期（選填）',value=default_day,max_value=date.today())
    if st.button('儲存穿搭',type='primary'):
        if not ids:st.error('請選擇單品');return
        try: save_look(dict(ids=ids,low=lo,high=hi,tags=labels,weather=wea,activity=act,photo=photo(up,folder='outfits')),worn_day=worn_day)
        except Exception as e: st.error(str(e));return
        st.session_state.pop('results',None);st.rerun()
def look_card(o,ids):
    picture(o.get('photo'));st.write(f"{o['low']}–{o['high']} °C");st.caption(' · '.join(o['tags'] if isinstance(o['tags'],list) else db.tags(o['tags'])));st.caption('、'.join(lookup[i]['kind'] for i in ids if i in lookup))
def summary(i):
    color=i['color']; color=color+'色' if color in ('黑','白','灰','米','棕','藍','紅','粉','綠','紫','黃','銀','金','橘') else ''
    return ' · '.join(x for x in [color,i['material'],i['fit']] if x and x not in ('未指定','一般','無'))
def montage(ids):
    images=[]
    for ident in ids:
        path=lookup.get(ident,{}).get('photo')
        if image_path(path):
            try:
                with Image.open(image_path(path)) as im: images.append(im.convert('RGB'))
            except OSError: pass
    if not images:return None
    from math import ceil
    cols=2 if len(images)>1 else 1; rows=ceil(len(images)/cols)
    canvas=Image.new('RGB',(480,600),'#eee5d8')
    w,h=480//cols,600//rows
    for j,im in enumerate(images):canvas.paste(ImageOps.pad(im,(w-8,h-8),color='#eee5d8'),((j%cols)*w+4,(j//cols)*h+4))
    return canvas

def card(path,title,lines,kind,ident,params=None,ids=None):
    from urllib.parse import urlencode
    im=Image.new('RGB',(480,600),'#eee5d8')
    if image_path(path):
        try:im=ImageOps.pad(Image.open(image_path(path)).convert('RGB'),(480,600),color='#eee5d8')
        except OSError:pass
    if not image_path(path):
        combined=montage(ids or [])
        if combined is not None:im=combined
        else:
            from PIL import ImageDraw
            ImageDraw.Draw(im).text((240,300),'—',anchor='mm',fill='#795F41')
    buf=io.BytesIO();im.save(buf,format='JPEG',quality=85)
    src=base64.b64encode(buf.getvalue()).decode();url='?'+urlencode({'detail':kind,'id':ident,**(params or {})})
    body=''.join('<span>'+html.escape(str(x))+'</span>' for x in lines if x)
    st.html(f'<a class="catalog-card" href="{html.escape(url)}" target="_self"><img src="data:image/jpeg;base64,{src}" alt="{html.escape(title)}"><span class="catalog-info"><strong>{html.escape(title)}</strong>{body}</span></a>')
@st.dialog('確認刪除')
def delete_dialog(kind, ident):
    if kind=='item':
        related=[o for o in all_outfits if ident in links[o['id']]]
        if related:
            st.warning(f'此單品涉及 {len(related)} 套搭配。將封存單品及相關搭配，保留歷史資料。')
            for o in related:st.caption(f"#{o['id']} · {o['name']}")
        else:st.warning('將刪除這件單品。')
    else:
        logged=db.rows('SELECT id FROM wear_logs WHERE outfit_id=?',(ident,))
        st.warning('已有穿著紀錄，將封存搭配並保留日曆。' if logged else '將刪除此搭配，不會刪除單品。')
    a,b=st.columns(2)
    if a.button('取消'):st.rerun()
    if b.button('確認刪除',type='primary'):
        deletion.remove(kind,ident)
        st.session_state.pop('results',None)
        st.query_params.clear()
        st.session_state['page']='我的衣櫃' if kind=='item' else '穿搭紀錄'
        st.rerun()

def item_detail(i):
    picture(i['photo']);st.subheader(i['kind']);st.caption(i['code']);st.write(summary(i));st.write(' · '.join(db.tags(i['tags'])));st.write({'可用':'可使用','清洗中':'送洗中'}.get(i['status'],i['status']))
    if i['category'] not in ('妝容','髮型'):st.write(f"適合氣溫：{i['low']}–{i['high']} °C");st.write(f"穿著間隔：{i['rest']} 天")
    if i['id'] in archived_items:st.info('已封存單品，僅供歷史查閱。')
    else:
        a,b=st.columns(2)
        if a.button('編輯單品',key='detail_edit'+i['id']):edit(i)
        if b.button('刪除單品'):delete_dialog('item',i['id'])
    st.subheader('曾搭配的穿搭')
    related=[o for o in outfits if i['id'] in links[o['id']]]
    if not related:st.caption('尚無穿搭紀錄')
    for k in range(0,len(related),2):
        for col,o in zip(st.columns(2),related[k:k+2]):
            with col:card(o['photo'],f"{o['low']}–{o['high']} °C",[' · '.join(db.tags(o['tags']))],'look',o['id'],ids=links.get(o['id'],[]))
@st.dialog('編輯穿搭')
def edit_look(o):
    ids=st.multiselect('搭配單品',list(active_lookup),default=links[o['id']],format_func=lambda x:label(lookup[x]),placeholder='請選擇單品');lo,hi=st.slider('適合氣溫 °C',-20,50,(o['low'],o['high']));labels=tags_input('editlook',db.tags(o['tags']));up=st.file_uploader('完整穿搭照片',type=FORMATS)
    if st.button('儲存修改'):
        if not ids:st.error('請選擇單品');return
        try:
            with db.connect() as c:
                c.execute('UPDATE outfits SET low=?,high=?,tags=?,photo=?,makeup=?,hair=? WHERE id=?',(lo,hi,json.dumps(labels,ensure_ascii=False),photo(up,o['photo'],folder='outfits'),'、'.join(lookup[i]['kind'] for i in ids if lookup[i]['category']=='妝容'),'、'.join(lookup[i]['kind'] for i in ids if lookup[i]['category']=='髮型'),o['id']))
                c.execute('DELETE FROM outfit_items WHERE outfit_id=?',(o['id'],));c.executemany('INSERT INTO outfit_items VALUES(?,?)',[(o['id'],i) for i in ids]);c.executemany('INSERT OR IGNORE INTO tag_options VALUES(?)',[(t,) for t in labels])
        except Exception as e: st.error(str(e));return
        st.session_state.pop("results",None)
        st.rerun()
@st.dialog('紀錄實際穿搭')
def record_dialog(oid):
    day=st.date_input('日期',max_value=date.today());comfort=st.slider('舒適度',1,5,3);sat=st.slider('滿意度',1,5,3)
    if st.button('確認穿著'):
        db.record(oid,day.isoformat(),comfort,sat);st.success('已記錄')

@st.dialog('造型詳情',width='large')
def recommend_detail(o):
    picture(o.get('photo'));st.caption(f"{o['low']}–{o['high']} °C · {o['source']}")
    if not o.get('photo'):st.caption('新組合尚無實穿照片，以下為搭配單品。')
    for k in range(0,len(o['ids']),2):
        for col,i in zip(st.columns(2),o['ids'][k:k+2]):
            with col:card(lookup[i]['photo'],lookup[i]['kind'],[lookup[i]['code'],summary(lookup[i])],'item',i)
    if st.button('紀錄實際穿搭',key='recommend_record'):
        fresh={i['id']:i for i in db.rows('SELECT * FROM wardrobe_items')}
        if not all(i in fresh and available(fresh[i],date.today()) for i in o['ids']):st.warning('狀態已變更，請重新推薦。')
        else:db.record(o['id'] or save_look(o),date.today().isoformat(),None,None);st.session_state.pop('results',None);st.session_state.notice='已記錄穿著';st.rerun()

def look_tile(o, origin='穿搭紀錄'):
    labels=o['tags'] if isinstance(o['tags'],list) else db.tags(o['tags'])
    params={'origin':origin}
    kind='look'; ident=o.get('id')
    if ident is None:
        kind='newlook';ident='new';params['data']=json.dumps({k:o[k] for k in ('ids','low','high','tags','weather','activity')},ensure_ascii=False)
    ids=o.get('ids',links.get(ident,[]))
    card(o.get('photo'),f"{o['low']}–{o['high']} °C",['接近條件（氣溫略有差異）' if o.get('gap') else '', ' · '.join(labels), '單品組合預覽' if not image_path(o.get('photo')) else '完整穿搭'],kind,ident,params,ids=ids)
def show_look(o,ids,new=False):
    combined=montage(ids) if not image_path(o.get('photo')) else None
    if combined is not None:st.image(combined,width='stretch')
    else:picture(o.get('photo'))
    st.write(f"{o['low']}–{o['high']} °C");st.caption(' · '.join(o['tags'] if isinstance(o['tags'],list) else db.tags(o['tags'])))
    if not image_path(o.get('photo')):st.caption('單品組合預覽，非實穿照片')
    if new:
        a,b=st.columns(2,vertical_alignment='center')
        if a.button('儲存並編輯穿搭'):
            oid=save_look(o);st.query_params.update(detail='look',id=str(oid));st.rerun()
        if b.button('紀錄實際穿搭'):
            if not all(available(lookup[i],date.today()) for i in ids):st.warning('單品目前不可使用，請重新推薦。')
            else:
                oid=save_look(o);db.record(oid,date.today().isoformat(),None,None);st.query_params.update(detail='look',id=str(oid));st.rerun()
    elif o['id'] in archived_outfits:st.info('已封存穿搭，僅供歷史查閱。')
    else:
        # V183 action row
        with st.container(key='outfit_actions'):
            a,b,c=st.columns(3,vertical_alignment='center')
            if a.button('編輯穿搭',width='stretch'):edit_look(o)
            if b.button('刪除穿搭',width='stretch'):delete_dialog('look',o['id'])
            if c.button('紀錄實際穿搭',width='stretch'):record_dialog(o['id'])
    st.subheader('搭配單品')
    for k in range(0,len(ids),2):
        for col,i in zip(st.columns(2),ids[k:k+2]):
            with col:card(lookup[i]['photo'],lookup[i]['kind'],[lookup[i]['code'],summary(lookup[i])],'item',i)
kind=st.query_params.get('detail');ident=st.query_params.get('id')
if kind in ('item','look','newlook'):
    if st.button('返回列表'):
        origin=st.query_params.get('origin','我的衣櫃' if kind=='item' else '穿搭紀錄');st.query_params.clear();st.session_state['page']=origin if origin in ('今日穿搭','我的衣櫃','穿搭紀錄','購物助手') else '穿搭紀錄';st.rerun()
    if kind=='item' and ident in lookup:item_detail(lookup[ident])
    elif kind=='look':
        o=next((x for x in all_outfits if str(x['id'])==ident),None)
        if o:show_look(o,links[o['id']])
    elif kind=='newlook':
        try:
            o=json.loads(st.query_params.get('data',''));ids=o['ids'];assert ids and len(ids)<=30 and all(i in active_lookup for i in ids);assert -20<=o['low']<=o['high']<=50;assert isinstance(o['tags'],list) and all(isinstance(t,str) for t in o['tags']);assert o['weather'] in ('皆可','晴','陰','雨') and o['activity'] in ('低','中','高')
        except (ValueError,TypeError,KeyError,AssertionError):st.error('推薦資料無效，請重新推薦。')
        else:show_look(o,ids,True)
    st.stop()
# segmented navigation retains active page on rerun
page=st.segmented_control('頁面',['今日穿搭','我的衣櫃','穿搭紀錄','購物助手'],default='今日穿搭',label_visibility='collapsed',key='page',width='stretch') or '今日穿搭'
if page=='今日穿搭':
    cities={'Taipei 台北市':(25.033,121.565),'New Taipei 新北市':(25.012,121.465),'Taoyuan 桃園市':(24.99,121.30),'Taichung 台中市':(24.147,120.674),'Tainan 台南市':(22.999,120.227),'Kaohsiung 高雄市':(22.627,120.301),'Hsinchu 新竹市':(24.804,120.968),'Keelung 基隆市':(25.128,121.74)}
    forecast_slot=st.empty()
    a,b=st.columns(2,vertical_alignment='center');city=a.selectbox('城市',list(cities),label_visibility='collapsed');refresh=b.button('更新天氣',width='stretch');
    changed=st.session_state.get('city_loaded')!=city
    if refresh or changed:
        st.session_state.city_loaded=city
        try:
            lat,lon=cities[city];r=requests.get('https://api.open-meteo.com/v1/forecast',params={'latitude':lat,'longitude':lon,'daily':'temperature_2m_min,temperature_2m_max,weather_code','timezone':'Asia/Taipei','forecast_days':1},timeout=8);r.raise_for_status();d=r.json()['daily'];st.session_state.update(temp_low=round(d['temperature_2m_min'][0]),temp_high=round(d['temperature_2m_max'][0]),wea='雨' if d['weather_code'][0]>=51 else '晴' if d['weather_code'][0]==0 else '陰',weather_note='預報日期：'+d['time'][0]);
        except Exception:st.session_state.update(temp_low=17,temp_high=25,wea='陰',weather_note='無法取得預報，請手動輸入（目前為預設值）')
    if refresh or changed or 'lo' not in st.session_state or 'hi' not in st.session_state:
        st.session_state.lo=st.session_state.get('temp_low',17);st.session_state.hi=st.session_state.get('temp_high',25)
    forecast_slot.markdown(f'<div class="forecast-line"><span>城市</span><span>{html.escape(st.session_state.weather_note)}</span></div>',unsafe_allow_html=True)
    # Labels and controls share each half of the row, including on mobile.
    a,b=st.columns(2,vertical_alignment='center')
    with a:
        st.markdown('<span class="inline-label">最低溫 °C</span>',unsafe_allow_html=True)
        lo=st.number_input('最低溫 °C',-20,50,key='lo',label_visibility='collapsed')
    with b:
        st.markdown('<span class="inline-label">最高溫 °C</span>',unsafe_allow_html=True)
        hi=st.number_input('最高溫 °C',-20,50,key='hi',label_visibility='collapsed')
    a,b=st.columns(2,vertical_alignment='center')
    with a:
        st.markdown('<span class="inline-label">天氣</span>',unsafe_allow_html=True)
        wea=st.selectbox('天氣',['晴','陰','雨'],key='wea',label_visibility='collapsed')
    with b:
        st.markdown('<span class="inline-label">活動量</span>',unsafe_allow_html=True)
        act=st.selectbox('活動量',['低','中','高'],label_visibility='collapsed')
    labels=tags_input('today')
    signature=(city,lo,hi,wea,act,tuple(sorted(labels)))
    if st.session_state.get('result_signature')!=signature:
        st.session_state.pop('results',None)
    if st.button('探索今日穿搭',type='primary'):
        if lo>hi:st.error('最低溫不可高於最高溫')
        else:
            st.session_state.results=recommend(items,outfits,links,lo,hi,labels,wea,act)
            st.session_state.result_signature=signature
    if 'results' in st.session_state:
        st.caption(f'本次推薦：{lo}–{hi} °C・{wea}・活動量{act}')
        if not st.session_state.results:st.info('沒有符合條件的穿搭。')
        for source,heading in [('歷史','歷史穿搭'),('新組合','全新搭配')]:
            st.subheader(heading)
            group=[o for o in st.session_state.results if o['source']==source][:2]
            if len(group)<2:st.caption(f'符合條件的造型：{len(group)} 套')
            for col,o in zip(st.columns(2),group):
                with col:look_tile(o,'今日穿搭')
    if 'notice' in st.session_state:st.success(st.session_state.pop('notice'))
elif page=='我的衣櫃':
    with st.container(key='wardrobe_head'):
        a,b=st.columns([2,3],vertical_alignment='center');a.subheader('我的衣櫃')
        mode=b.radio('衣櫃檢視',['單品型錄','衣櫃分析'],horizontal=True,label_visibility='collapsed')
    if mode=='衣櫃分析':
        from pages_extra import analysis_page
        analysis_page(items,db.rows('SELECT * FROM wear_logs'),links,options)
    else:
        with st.container(key='wardrobe_filter'):
            a,b=st.columns([3,1],vertical_alignment='center')
            cat=a.selectbox('分類',['全部']+list(db.CATS),format_func=lambda x:{'鞋子':'鞋品','配件':'飾品'}.get(x,x),label_visibility='collapsed')
            if b.button('＋ 新增',width='stretch'):edit({})
        filtered=[i for i in items if cat=='全部' or i['category']==cat]
        for k in range(0,len(filtered),2):
            for col,i in zip(st.columns(2),filtered[k:k+2]):
                with col:card(i['photo'],i['kind'],[i['code'],summary(i), ' · '.join(db.tags(i['tags']))], 'item',i['id'])
elif page=='購物助手':
    from pages_extra import shopping_page
    with st.container(key="shopping_panel"):
        shopping_page(items,options,db)
else:
    with st.container(key='look_head'):
        a,b,c=st.columns([3,3,2],vertical_alignment='center');a.subheader('穿搭紀錄')
        mode=b.radio('檢視方式',['穿搭型錄','穿搭日曆'],format_func=lambda x:'型錄' if x=='穿搭型錄' else '日曆',horizontal=True,label_visibility='collapsed')
        if mode=='穿搭日曆':
            today=date.today()
            months=[(y,m) for y in range(2000,2101) for m in range(1,13)]
            year,month=c.selectbox('選擇年月',months,index=months.index((today.year,today.month)),format_func=lambda v:f'{v[0]}/{v[1]:02d}',label_visibility='collapsed',key='calendar_month')
        elif c.button('＋ 新增',width='stretch'):new_look()
    if mode=='穿搭日曆':
        from pages_extra import calendar_page
        calendar_page(db.rows('SELECT * FROM wear_logs'),all_outfits,links,lookup,look_tile,year,month)
    else:
        for k in range(0,len(outfits),2):
            for col,o in zip(st.columns(2),outfits[k:k+2]):
                with col:look_tile(o)

