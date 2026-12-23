"""Exercise the real static entrypoint, and a two-article synthetic preview; no lead requests."""
import contextlib, functools, json, os, pathlib, shutil, tempfile, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from test_content import ROOT, b, sample
from unittest.mock import patch
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
@contextlib.contextmanager
def serve(root):
 server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
 thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 try: yield 'http://127.0.0.1:'+str(server.server_port)
 finally: server.shutdown();server.server_close()
def test():
 with tempfile.TemporaryDirectory() as temp,sync_playwright() as pw:
  tmp=pathlib.Path(temp); preview=tmp/'preview'; fixture=tmp/'sources'; (fixture/'content/published').mkdir(parents=True);preview.mkdir()
  for name in ['index.html','404.html','css','js','assets']:
   src=ROOT/name
   if src.is_dir():shutil.copytree(src,preview/name)
   else:shutil.copyfile(src,preview/name)
  (fixture/'content/published/fixture-2.json').write_text(json.dumps(sample('fixture-2','College planning')),encoding='utf-8')
  draft=fixture/'draft.json';draft.write_text(json.dumps(sample('fixture-1','Career exploration','draft')),encoding='utf-8')
  with patch.object(b,'ROOT',fixture):b.build(preview,draft)
  browser=pw.chromium.launch(executable_path=os.environ.get('CM_CHROMIUM') or None,headless=True,args=['--no-sandbox'])
  with serve(ROOT) as origin,serve(preview) as pre:
   expected=['/','/insights/','/stream-selection-after-class-10/','/career-counselling-for-students/','/college-and-career-planning/']
   for width,height in [(320,720),(390,844),(768,1024),(1280,900)]:
    context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
    context.route('**/*',lambda route: route.continue_() if route.request.url.startswith((origin,pre)) else route.abort())
    page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    for path in expected:
     response=page.goto(origin+path,wait_until='domcontentloaded');assert response.status==200,(width,path)
     assert page.locator('h1').count()==1,(width,path)
     assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(width,path,'overflow')
     if path=='/':
      assert page.locator('#services-grid .service-card').count()==6
      assert 'Career counselling' in page.locator('h1').inner_text()
     if path=='/insights/':
      assert page.get_by_text('Our articles are coming soon.').is_visible()
    page.goto(pre+'/insights/')
    assert page.locator('.post-card:visible').count()==2
    page.locator('#post-search').fill('fixture-1');assert page.locator('.post-card:visible').count()==1
    page.locator('#post-topic').select_option('College planning');assert page.locator('.post-card:visible').count()==0;assert page.locator('#no-results').is_visible()
    page.locator('#post-search').fill('');assert page.locator('.post-card:visible').count()==1
    page.locator('#post-topic').select_option('Career exploration');page.locator('.post-card:visible h2 a').click()
    assert page.locator('.draft-banner').is_visible()
    assert page.locator('meta[name=robots]').get_attribute('content')=='noindex, nofollow'
    assert page.locator('.toc a').count()==2
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    assert not errors,errors
    if width in (390,1280):
     page.screenshot(path=str(ROOT.parent/f'career-momentum-article-{width}.png'),full_page=False)
     page.goto(pre+'/insights/');page.screenshot(path=str(ROOT.parent/f'career-momentum-index-{width}.png'),full_page=False)
    context.close();print(f'PASS {width}x{height}: five routes, search/filter, draft article, no overflow or page errors')
   context=browser.new_context(java_script_enabled=False)
   page=context.new_page();page.goto(origin+'/');assert page.locator('#services-grid .service-card').count()==6;assert page.locator('h1').count()==1
   page.goto(pre+'/insights/fixture-1/');assert page.locator('h1').count()==1 and page.locator('.sources a').count()==1
   context.close();print('PASS static HTML without JavaScript')
  browser.close()
if __name__=='__main__':test()
