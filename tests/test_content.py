import importlib.util, json, pathlib, tempfile, shutil, unittest, xml.etree.ElementTree as ET
from unittest.mock import patch
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('builder',ROOT/'scripts/build_content.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
def sample(slug='fixture-note',topic='Career exploration',status='published'):
 return {'slug':slug,'title':'Synthetic preview note: '+slug,'summary':'Placeholder only for testing the article pathway.','topic':topic,'author':b.AUTHOR,'date':'2026-01-01','updated':'2026-01-02','status':status,'sections':[{'heading':'Testing the first section','paragraphs':['This is synthetic development content, not career advice.']},{'heading':'Second section','paragraphs':['The generated page demonstrates the reading experience.']}],'sources':[{'label':'Source (test)','url':'https://www.cbse.gov.in/'}]}
class TestBuild(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name);(self.root/'content/published').mkdir(parents=True)
  shutil.copyfile(ROOT/'index.html',self.root/'index.html')
  self.patch=patch.object(b,'ROOT',self.root);self.patch.start()
 def tearDown(self):self.patch.stop();self.temp.cleanup()
 def put(self,obj,name=None):
  p=self.root/'content/published'/(name or obj['slug']+'.json');p.write_text(json.dumps(obj),encoding='utf-8');return p
 def test_empty(self):
  b.build(self.root);self.assertIn('noindex, nofollow',(self.root/'insights/index.html').read_text(encoding='utf-8'));self.assertNotIn('/insights/',(self.root/'sitemap.xml').read_text(encoding='utf-8'));self.assertNotIn('404.html',(self.root/'sitemap.xml').read_text(encoding='utf-8'));self.assertEqual(len(ET.parse(self.root/'sitemap.xml').getroot()),4)
 def test_public_and_rss(self):
  self.put(sample());b.build(self.root);a=(self.root/'insights/fixture-note/index.html').read_text(encoding='utf-8');self.assertIn('BlogPosting',a);self.assertIn('index, follow',a);self.assertIn('datePublished',a);self.assertIn('href="#section-1"',a);self.assertIn('/insights/fixture-note/',(self.root/'index.html').read_text(encoding='utf-8'));self.assertIn('/insights/fixture-note/',(self.root/'sitemap.xml').read_text(encoding='utf-8'));self.assertEqual(len(ET.parse(self.root/'feed.xml').findall('channel/item')),1)
 def test_unpublish(self):
  p=self.put(sample());b.build(self.root);p.unlink();b.build(self.root);self.assertFalse((self.root/'insights/fixture-note/index.html').exists());self.assertNotIn('fixture-note',(self.root/'index.html').read_text(encoding='utf-8'))
 def test_duplicate(self):
  self.put(sample());self.put(sample(),'duplicate.json')
  with self.assertRaises(ValueError):b.build(self.root)
 def test_draft_rejected(self):
  self.put(sample(status='draft'))
  with self.assertRaises(ValueError):b.build(self.root)
  self.assertFalse((self.root/'insights/index.html').exists())
 def test_preview_isolation(self):
  f=self.root/'draft.json';f.write_text(json.dumps(sample(status='draft')),encoding='utf-8');p=self.root/'preview';b.build(p,f)
  self.assertIn('noindex, nofollow',(p/'insights/fixture-note/index.html').read_text(encoding='utf-8'));self.assertEqual(len(ET.parse(p/'feed.xml').findall('channel/item')),0);self.assertNotIn('fixture-note',(p/'sitemap.xml').read_text(encoding='utf-8'));self.assertFalse((self.root/'insights').exists())
 def test_script_escaping(self):
  p=sample();p['title']='<script>alert(1)</script>';self.put(p);b.build(self.root);a=(self.root/'insights/fixture-note/index.html').read_text(encoding='utf-8');self.assertNotIn('<script>alert(1)</script>',a);self.assertIn('&lt;script&gt;',a);self.assertIn('\\u003cscript',a)
 def test_unsafe_source(self):
  p=sample();p['sources'][0]['url']='javascript:alert(1)';self.put(p)
  with self.assertRaises(ValueError):b.build(self.root)
 def test_invalid_slug(self):
  p=sample();p['slug']='../../test';self.put(p,'bad.json')
  with self.assertRaises(ValueError):b.build(self.root)
 def test_date_order(self):
  p=sample();p['updated']='2025-01-01';self.put(p)
  with self.assertRaises(ValueError):b.build(self.root)
 def test_idempotent(self):
  self.put(sample());b.build(self.root);files={p.relative_to(self.root):p.read_bytes() for p in self.root.rglob('*') if p.is_file()};b.build(self.root);self.assertEqual(files,{p.relative_to(self.root):p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
 def test_related_unique_and_order(self):
  self.put(sample('note-1'));self.put(sample('note-2','College planning'));self.put(sample('note-3'));b.build(self.root);a=(self.root/'insights/note-1/index.html').read_text(encoding='utf-8');self.assertIn('Related insights',a);self.assertIn('/insights/note-3/',a)
 def test_future_date(self):
  p=sample();p['date']=p['updated']='2099-01-01';self.put(p)
  with self.assertRaises(ValueError):b.build(self.root)
 def test_extra_fields_rejected(self):
  p=sample();p['unexpected']='yes';self.put(p)
  with self.assertRaises(ValueError):b.build(self.root)
if __name__=='__main__':unittest.main()
