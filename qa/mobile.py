from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parent.parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);html=(base/'preview.html').read_text()
 for w,h in [(1440,900),(390,844),(768,1024)]:
  page=b.new_page(viewport={'width':w,'height':h});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content(html,wait_until='load');page.wait_for_function('performance.now()-introStart >= 6300');page.screenshot(path=str(base/'qa'/f'{w}-opening-final.jpg'),quality=90);page.wait_for_function("document.querySelector('#opening').hidden",timeout=5000);assert page.evaluate('document.documentElement.scrollWidth')==w
  for i in [0,.5,1]:
   page.evaluate('''i=>{let e=document.querySelector('.cinema'),s=document.querySelector('.cinema-pin');scrollTo({top:e.getBoundingClientRect().top+scrollY+(e.offsetHeight-s.offsetHeight)*i,behavior:'instant'})}''',i);page.wait_for_timeout(160)
  assert page.locator('.cinema-nav button[aria-current=true]').inner_text()=='03';page.screenshot(path=str(base/'qa'/f'{w}-scene-final.jpg'),quality=85)
  # Eager loading for visual QA only; production retains lazy loading.
  page.evaluate('''()=>{Array.from(document.images).forEach(x=>x.loading='eager')}''');page.wait_for_function('Array.from(document.images).every(x=>!x.getAttribute("src")||(x.complete&&x.naturalWidth>0))',timeout=10000);page.emulate_media(reduced_motion='reduce');page.wait_for_timeout(200);page.evaluate('scrollTo({top:0,behavior:"instant"})');page.screenshot(path=str(base/'qa'/f'{w}-full.jpg'),full_page=True,quality=77);assert not errs,errs;print(w,'motion, intro and all images passed',flush=True);page.close()
 b.close()
