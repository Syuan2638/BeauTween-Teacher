import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from recommendation import recommend
from image_upload import decode
class Tests(unittest.TestCase):
 def test_beyond_twelve(self):
  def item(id,cat,lo=15,hi=35):return dict(id=id,category=cat,low=lo,high=hi,status='可用',last_worn='',rest=0,tags='[]',color='白',material='棉',kind='測試')
  items=[item(str(i),'上衣',0,10) for i in range(12)]+[item('13','上衣'),item('bottom','下身'),item('shoe','鞋子')]
  result=recommend(items,[],{},22,25,[],'晴','低');self.assertTrue(result);self.assertIn('13',result[0]['ids'])
 def test_errors(self):
  for raw,msg in [(b'','空檔案'),(b'bad','辨識')]:
   with self.assertRaisesRegex(ValueError,msg):decode(raw)
if __name__=='__main__':unittest.main(verbosity=2)
