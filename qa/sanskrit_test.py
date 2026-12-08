from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parent.parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content((base/'preview.html').read_text(),wait_until='load')
  page.wait_for_function("document.querySelector('#opening').hidden",timeout=18000)
  page.evaluate('''()=>{let e=document.querySelector('.cinema');scrollTo({top:e.getBoundingClientRect().top+scrollY,behavior:'instant'})}''')
  page.wait_for_timeout(600)
  page.locator('.cinema-slide').first.locator('img').evaluate('(x)=>x.decode()')
  assert page.locator('.cinema-slide').first.locator('img').evaluate('(x)=>x.naturalWidth')==1396
  assert page.evaluate('document.documentElement.scrollWidth')==w
  assert not errors,errors
  page.screenshot(path=str(base/'qa'/f'{w}-sanskrit-scene.jpg'),quality=90)
  print(w,'intro finished, manuscript decoded, no page errors or overflow',flush=True)
  page.close()
 b.close()
