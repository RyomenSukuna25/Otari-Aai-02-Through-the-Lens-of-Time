from playwright.sync_api import sync_playwright
from pathlib import Path
import json
base=Path(__file__).resolve().parent.parent
html=(base/'preview.html').read_text(); results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load');assert page.locator('#opening').is_visible()
 for n,ms in [('opening-01',700),('opening-02',2300),('opening-03',3700),('opening-04',6500)]:
  page.wait_for_function(f'performance.now()-introStart >= {ms}',timeout=10000);page.screenshot(path=str(base/'qa'/f'{n}.jpg'),quality=90)
 page.wait_for_function("document.querySelector('#opening').hidden",timeout=6000); page.screenshot(path=str(base/'qa/hero.jpg'),quality=90)
 for i in [0,.25,.5,.75,1]:
  page.evaluate('''i=>{let e=document.querySelector('.cinema'),s=document.querySelector('.cinema-pin');window.scrollTo({top:e.getBoundingClientRect().top+scrollY+(e.offsetHeight-s.offsetHeight)*i,behavior:'instant'})}''',i);page.wait_for_timeout(200);page.screenshot(path=str(base/'qa'/f'scene-{i}.jpg'),quality=85)
  print('scene',i,page.locator('.cinema-nav button[aria-current=true]').inner_text(),page.locator('.cinema-slide').last.evaluate('(e)=>getComputedStyle(e).clipPath'),flush=True)
 page.locator('.art-card').first.scroll_into_view_if_needed();page.wait_for_timeout(900);page.locator('.art-card').first.click();assert page.locator('#gallery').is_visible();page.locator('#gallery-next').click();assert page.locator('#gallery-title').inner_text()=='Sculptures';page.keyboard.press('Escape');assert not page.locator('#gallery').is_visible(); assert not errors,errors
 results['desktop']={'opening':'played','scroll_scenes':'checked','gallery':'passed','errors':errors};page.close()
 for w,h in [(1920,1080),(1440,900),(1280,800),(1024,768),(768,1024),(430,900),(390,844),(360,800),(320,720)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce');err=[];page.on('pageerror',lambda e:err.append(str(e)));page.set_content(html,wait_until='load');width=page.evaluate('document.documentElement.scrollWidth');assert width==w,(w,width);bad=page.evaluate('''()=>[...document.images].filter(i=>i.complete&&!i.naturalWidth).length''');assert not bad;assert not err,err
  if w in [1440,768,390]:page.screenshot(path=str(base/'qa'/f'{w}-full.jpg'),full_page=True,quality=75)
  if w==390:
   page.locator('.menu-toggle').click();assert page.locator('#nav').is_visible();page.locator('#nav a[href="#archive"]').click();assert not page.locator('#nav').is_visible()
  results[str(w)]={'overflow':False,'missing_images':bad,'errors':err};page.close();print(w,'pass',flush=True)
 b.close()
(base/'qa/results.json').write_text(json.dumps(results,indent=2))
