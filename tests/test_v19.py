import sys,tempfile,shutil,os,io,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import database as db, deletion, image_upload, photo_analysis
from recommendation import recommend
from wardrobe_analysis import purchase
from PIL import Image
class Upload:
    def __init__(self,b):self.b=b
    def getvalue(self):return self.b
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=db.ROOT;self.old=db.DB;db.ROOT=Path(self.tmp.name);db.DB=db.ROOT/'outfit.db';shutil.copy2(self.old,db.DB);deletion.init()
    def tearDown(self):db.ROOT=self.root;db.DB=self.old;self.tmp.cleanup()
    def test_upload_crud(self):
        for fmt in ['JPEG','PNG','WEBP']:
            b=io.BytesIO();Image.new('RGB',(1500,800),'white').save(b,fmt);u=Upload(b.getvalue());p=image_upload.save(u);q=image_upload.save(u,folder='outfits');self.assertNotEqual(p,q);self.assertFalse(Path(p).is_absolute());
            with Image.open(db.ROOT/p) as im:self.assertEqual(im.size,(1200,640))
        with self.assertRaises(ValueError):image_upload.save(Upload(b'bad'))
        with db.connect() as c:
            ident=db.put_item(c,{},'上衣','測試','白','棉','直筒',15,35,[],'可用',0,p)
            old=dict(c.execute('select * from wardrobe_items where id=?',(ident,)).fetchone());db.put_item(c,old,'上衣','測試修改','白','棉','直筒',15,35,[],'可用',0,p)
            oid=db.save_outfit(c,'測試',[ident],15,35,'','皆可','低','',photo=q)
            c.execute('update outfits set photo=? where id=?',(q,oid))
        deletion.remove('look',oid);deletion.remove('item',ident);self.assertEqual(len(db.rows('select * from wardrobe_items')),35)
    def test_archive(self):
        before=db.rows('select * from wear_logs');oid=before[0]['outfit_id'];deletion.remove('look',oid);self.assertEqual(before,db.rows('select * from wear_logs'));self.assertTrue(db.rows('select * from archived_outfits where id=?',(oid,)));self.assertFalse(db.rows('pragma foreign_key_check'))
    def test_recommend(self):
        items=db.rows('select * from wardrobe_items');out=db.rows('select * from outfits');links={o['id']:[r['item_id'] for r in db.rows('select item_id from outfit_items where outfit_id=?',(o['id'],))] for o in out};lookup={i['id']:i for i in items}
        for lo,hi,w,a in [(28,34,'雨','低'),(20,26,'晴','低'),(8,15,'陰','低'),(25,30,'晴','高')]:
            rs=recommend(items,out,links,lo,hi,[],w,a);print('推薦',lo,hi,w,a,[(s,sum(r['source']==s for r in rs)) for s in ['歷史','新組合']]);self.assertLessEqual(len(rs),4)
            for r in rs:
                if r['source']=='歷史':self.assertEqual(r['ids'],links[r['id']])
                if w=='雨':self.assertFalse(any('涼鞋' in lookup[i]['kind'] for i in r['ids']))
        self.assertEqual(recommend(items,out,links,30,20,[],'晴','低'),[])
    def test_no_key(self):
        old=os.environ.pop('OPENAI_API_KEY',None)
        try:
            b=io.BytesIO();Image.new('RGB',(1,1),'white').save(b,'PNG');guess,note=photo_analysis.analyze(b.getvalue());self.assertEqual(guess['color'],'白');items=db.rows('select * from wardrobe_items');candidate=dict(id='test',category='上衣',color='白',kind='測試',low=15,high=35,tags='[]',status='可用');self.assertGreaterEqual(purchase(items,candidate,20,25)[1],0)
        finally:
            if old is not None:os.environ['OPENAI_API_KEY']=old
    def test_exif(self):
        im=Image.new('RGB',(80,40));ex=im.getexif();ex[274]=6;b=io.BytesIO();im.save(b,'JPEG',exif=ex);self.assertEqual(image_upload.decode(b.getvalue()).size,(40,80))
if __name__=='__main__':unittest.main(verbosity=2)
