import sqlite3
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parent
DB=ROOT/'outfit.db'
class ClosingConnection(sqlite3.Connection):
    def __exit__(self, *args):
        try: return super().__exit__(*args)
        finally: self.close()
def connect():
    c=sqlite3.connect(DB,factory=ClosingConnection); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS wardrobe_items(id TEXT PRIMARY KEY,name TEXT,category TEXT,color TEXT,fit TEXT,material TEXT,season TEXT,thickness INTEGER,warmth INTEGER,photo TEXT,style TEXT,status TEXT,rest INTEGER,last_worn TEXT);
CREATE TABLE IF NOT EXISTS outfits(id INTEGER PRIMARY KEY,name TEXT,photo TEXT,low INTEGER,high INTEGER,occasion TEXT,weather TEXT,activity TEXT,style TEXT,makeup TEXT,hair TEXT,comfort INTEGER,satisfaction INTEGER,created TEXT);
CREATE TABLE IF NOT EXISTS outfit_items(outfit_id INTEGER REFERENCES outfits(id),item_id TEXT REFERENCES wardrobe_items(id),PRIMARY KEY(outfit_id,item_id));
CREATE TABLE IF NOT EXISTS wear_logs(id INTEGER PRIMARY KEY,outfit_id INTEGER REFERENCES outfits(id),day TEXT,comfort INTEGER,satisfaction INTEGER,UNIQUE(outfit_id,day));
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);''')
        if not c.execute("SELECT 1 FROM settings WHERE key='seeded'").fetchone():
            data=[('白色短T','上衣','白',1,'簡約'),('黑色短T','上衣','黑',1,'休閒'),('藍色帽T','上衣','藍',4,'休閒'),('米色針織','上衣','米',4,'簡約'),('白色襯衫','上衣','白',2,'正式'),('黑色直筒褲','下身','黑',3,'簡約'),('藍色牛仔褲','下身','藍',2,'休閒'),('灰色西裝褲','下身','灰',2,'正式'),('咖啡風衣','外套','棕',3,'簡約'),('黑色厚外套','外套','黑',5,'休閒'),('白色運動鞋','鞋子','白',1,'休閒'),('黑色樂福鞋','鞋子','黑',1,'正式'),('米色圍巾','配件','米',2,'簡約'),('黑色皮帶','配件','黑',1,'正式'),('灰色薄外套','外套','灰',2,'簡約')]
            for i,(n,k,col,w,s) in enumerate(data,1): c.execute('INSERT INTO wardrobe_items VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(f'W{i:03}',n,k,col,'一般','未指定','四季',w,w,'',s,'可用',2 if k=='上衣' else 1 if k=='下身' else 0,''))
            for n,ids,lo,hi,occ,sty in [('日常簡約',[1,6,9,11],15,23,'上課','簡約'),('休閒保暖',[3,7,10,11],8,18,'日常','休閒'),('正式報告',[5,8,9,12],16,25,'報告','正式'),('輕便外出',[2,7,11],22,32,'日常','休閒'),('針織層次',[4,6,15,12],12,21,'約會','簡約')]:
                save_outfit(c,n,[f'W{i:03}' for i in ids],lo,hi,occ,'皆可','中',sty,'自然淡妝','自然整理')
            c.execute("INSERT INTO settings VALUES('seeded','1')")
def save_outfit(c,name,ids,low,high,occasion,weather,activity,style,makeup='',hair='',photo=''):
    oid=c.execute('INSERT INTO outfits(name,photo,low,high,occasion,weather,activity,style,makeup,hair,comfort,satisfaction,created) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(name,photo,low,high,occasion,weather,activity,style,makeup,hair,None,None,date.today().isoformat())).lastrowid
    c.executemany('INSERT INTO outfit_items VALUES(?,?)',[(oid,i) for i in dict.fromkeys(ids)]); return oid
def rows(sql,args=()):
    with connect() as c:return [dict(r) for r in c.execute(sql,args)]
def record(oid,day,comfort,satisfaction):
    with connect() as c:
        c.execute('INSERT INTO wear_logs(outfit_id,day,comfort,satisfaction) VALUES(?,?,?,?) ON CONFLICT(outfit_id,day) DO UPDATE SET comfort=excluded.comfort,satisfaction=excluded.satisfaction',(oid,day,comfort,satisfaction))
        c.execute('UPDATE wardrobe_items SET last_worn=MAX(COALESCE(last_worn,\'\'),?) WHERE id IN (SELECT item_id FROM outfit_items WHERE outfit_id=?)',(day,oid))

import json
from datetime import datetime
CATS={'上衣':'TOP','下身':'BTM','外套':'OUT','洋裝':'DRS','鞋子':'SHO','包包':'BAG','配件':'ACC','妝容':'MKP','髮型':'HAI'}
COLORS={'黑':'BLK','白':'WHT','灰':'GRY','米':'BEG','棕':'BRN','藍':'BLU','紅':'RED','粉':'PNK','綠':'GRN','紫':'PUR','黃':'YLW','銀':'SLV','金':'GLD','橘':'ORG','其他':'OTH','無':'NA'}
def tags(s):
    try:return json.loads(s or '[]')
    except (ValueError,TypeError):return [s] if s else []
def code(c,cat,color):
    prefix=CATS[cat]+'-'+COLORS.get(color,'OTH')+'-'
    nums=[int(r[0].split('-')[-1]) for r in c.execute('SELECT code FROM wardrobe_items WHERE code LIKE ?',(prefix+'%',))]
    return prefix+str(max(nums,default=0)+1).zfill(3)
def upgrade():
    init()
    with connect() as c:
        if c.execute("SELECT 1 FROM settings WHERE key='v11'").fetchone():return
        backup=DB.with_name('outfit_v10_backup_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.db')
        with sqlite3.connect(backup) as b:c.backup(b)
        c.execute('BEGIN')
        for field,typ in [('code','TEXT'),('kind','TEXT'),('low','INTEGER'),('high','INTEGER'),('tags','TEXT')]:c.execute('ALTER TABLE wardrobe_items ADD COLUMN '+field+' '+typ)
        c.execute('ALTER TABLE outfits ADD COLUMN tags TEXT')
        c.execute('CREATE TABLE tag_options(tag TEXT PRIMARY KEY)')
        for i in c.execute('SELECT * FROM wardrobe_items').fetchall():
            center=30-3*i['warmth']; c.execute('UPDATE wardrobe_items SET code=?,kind=?,low=?,high=?,tags=? WHERE id=?',(code(c,i['category'],i['color']),i['name'],max(-5,center-9),min(40,center+9),json.dumps([i['style']],ensure_ascii=False),i['id']))
        for o in c.execute('SELECT * FROM outfits').fetchall():
            c.execute('UPDATE outfits SET tags=? WHERE id=?',(json.dumps(list(dict.fromkeys([o['occasion'],o['style']])),ensure_ascii=False),o['id']))
        for cat,field in [('妝容','makeup'),('髮型','hair')]:
            for r in c.execute('SELECT DISTINCT '+field+' FROM outfits').fetchall():
                if r[0]:
                    ident=put_item(c,{},cat,r[0],'無','','',-20,50,['日常','簡約'],'可用',0,'')
                    c.execute('INSERT OR IGNORE INTO outfit_items SELECT id,? FROM outfits WHERE '+field+'=?',(ident,r[0]))
        c.executemany('INSERT OR IGNORE INTO tag_options VALUES(?)',[(t,) for t in ['上課','報告','練舞','約會','聚餐','日常','簡約','休閒','正式','知性','甜美','個性']])
        c.execute('CREATE UNIQUE INDEX wardrobe_code ON wardrobe_items(code)')
        c.execute("INSERT INTO settings VALUES('v11','1')")
def put_item(c,old,cat,kind,color,material,fit,lo,hi,labels,status,rest,photo):
    from uuid import uuid4
    ident=old.get('id',uuid4().hex); display=old.get('code') if old.get('category')==cat and old.get('color')==color else code(c,cat,color)
    c.execute('''INSERT INTO wardrobe_items(id,name,category,color,fit,material,season,thickness,warmth,photo,style,status,rest,last_worn,code,kind,low,high,tags) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,category=excluded.category,color=excluded.color,fit=excluded.fit,material=excluded.material,photo=excluded.photo,status=excluded.status,rest=excluded.rest,code=excluded.code,kind=excluded.kind,low=excluded.low,high=excluded.high,tags=excluded.tags''',(ident,kind,cat,color,fit,material,'',2,2,photo,'',status,rest,old.get('last_worn',''),display,kind,lo,hi,json.dumps(labels,ensure_ascii=False)))
    c.executemany('INSERT OR IGNORE INTO tag_options VALUES(?)',[(t,) for t in labels]);return ident
