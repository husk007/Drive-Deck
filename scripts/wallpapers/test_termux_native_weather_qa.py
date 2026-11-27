import tempfile, unittest, json, base64
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import termux_native_weather_qa as qa
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.out=self.root/qa.OUT;self.out.mkdir(parents=True)
  for name in qa.NAMES|{'contact_sheet.png'}:
   Image.new('RGBA',(4,3),(30,50,70,255)).save(self.out/name)
  self.report={'task_id':'shared:PREVIEW','production_ready':False,'runtime_package':False,'visual_review':'PENDING','new_done':0,'app_integration':False,'animation_tested':False,'sources':[{}]*13,'base':{'rgba_master_reconstruction':'PASS_EXACT_BYTES','production_approved':False},'outputs':[{'path':f'{qa.OUT}/{p}',**qa.receipt(self.out/p)} for p in sorted(qa.NAMES)],'contact_sheet':{'path':f'{qa.OUT}/contact_sheet.png',**qa.receipt(self.out/'contact_sheet.png')}}
  self.save()
 def tearDown(self): self.tmp.cleanup()
 def save(self): (self.out/'report.json').write_text(json.dumps(self.report))
 def test_valid(self): self.assertEqual(len(qa.validate(self.root)),12)
 def test_changed_bytes(self):
  (self.out/'day-baseline.png').write_bytes(b'wrong')
  with self.assertRaises(ValueError):qa.validate(self.root)
 def test_duplicate(self):
  self.report['outputs'][1]=self.report['outputs'][0];self.save()
  with self.assertRaises(ValueError):qa.validate(self.root)
 def test_extra(self):
  (self.out/'unexpected.png').touch()
  with self.assertRaises(ValueError):qa.validate(self.root)
 def test_wrong_status(self):
  self.report['production_ready']=True;self.save()
  with self.assertRaises(ValueError):qa.validate(self.root)
 def test_missing_sources(self):
  self.report['sources'].pop();self.save()
  with self.assertRaises(ValueError):qa.validate(self.root)
 def test_wrong_base(self):
  self.report['base']['rgba_master_reconstruction']='FAIL';self.save()
  with self.assertRaises(ValueError):qa.validate(self.root)
 def test_remote_equal(self):
  rel=f'{qa.OUT}/day-baseline.png';raw=(self.root/rel).read_bytes()
  with patch.object(qa,'run',side_effect=['abcdef',json.dumps({'encoding':'base64','content':base64.b64encode(raw).decode()})]):qa.verify_remote(self.root,'commit',{rel:qa.receipt(self.root/rel)})
 def test_remote_mismatch(self):
  rel=f'{qa.OUT}/day-baseline.png'
  with patch.object(qa,'run',side_effect=['abcdef',json.dumps({'encoding':'base64','content':base64.b64encode(b'wrong').decode()})]):
   with self.assertRaises(ValueError):qa.verify_remote(self.root,'commit',{rel:qa.receipt(self.root/rel)})
 def test_remote_wrong_encoding(self):
  rel=f'{qa.OUT}/day-baseline.png'
  with patch.object(qa,'run',side_effect=['abcdef',json.dumps({'encoding':'utf-8','content':'wrong'})]):
   with self.assertRaises(ValueError):qa.verify_remote(self.root,'commit',{rel:qa.receipt(self.root/rel)})
if __name__ == '__main__':
 unittest.main(verbosity=2)
