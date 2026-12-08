from pathlib import Path
from playwright.sync_api import sync_playwright
import json
base=Path(__file__).resolve().parent.parent
html=(base/'preview.html').read_text(); report={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1920,1080),(1440,900),(1280,800),(1024,768),(768,1024),(430,932),(390,844),(360,800),(320,700)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',has_touch=w<=430,is_mobile=w<=430,device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html,wait_until='load');page.evaluate('''async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}}''')
  page.locator('#final-frame').scroll_into_view_if_needed();dial=page.locator('#rf-dial');assert dial.is_visible()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
  assert page.locator('.rf-plate').count()==(12 if w<=560 else 24)
  page.locator('.rf-replay').click();assert dial.input_value()=='0'
  dial.focus();page.keyboard.press('End');assert dial.input_value()=='100';assert page.locator('.rf-stage').evaluate("e=>e.classList.contains('rf-complete')")
  if w in (1440,768,390):
   page.locator('.rf-installation').screenshot(path=str(base/'qa'/f'{w}-restoration-complete.jpg'),quality=85)
   page.locator('.rf-replay').click();page.locator('.rf-installation').screenshot(path=str(base/'qa'/f'{w}-restoration-fragments.jpg'),quality=85)
  broken=page.evaluate('Array.from(document.images).filter(i=>!i.complete||!i.naturalWidth).map(i=>i.alt)');assert not broken,broken;assert not errors,errors
  report[str(w)]={'overflow':False,'plate_count':page.locator('.rf-plate').count(),'keyboard':True,'reduced_motion_toggle':True,'missing_images':broken,'errors':errors};print(w,'passed',flush=True);page.close()
 for w,h in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='no-preference',has_touch=w==390,is_mobile=w==390,device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load');page.wait_for_timeout(400)
  assert page.locator('#opening').is_visible();page.locator('.opening-skip').click();page.wait_for_timeout(900)
  page.locator('#rf-stage').scroll_into_view_if_needed();page.wait_for_timeout(1300)
  val=int(page.locator('#rf-dial').input_value());assert 0<val<100,val
  page.locator('.rf-stage').screenshot(path=str(base/'qa'/f'{w}-restoration-in-motion.jpg'),quality=88)
  page.wait_for_timeout(2900);assert page.locator('#rf-dial').input_value()=='100'
  page.locator('.rf-replay').click();page.wait_for_timeout(1050);assert int(page.locator('#rf-dial').input_value())<100
  page.locator('.rf-replay').click();v=page.locator('#rf-dial').input_value();page.wait_for_timeout(250);assert page.locator('#rf-dial').input_value()==v
  dial=page.locator('#rf-dial');dial.focus();page.keyboard.press('Home');assert dial.input_value()=='0';page.keyboard.press('End');assert dial.input_value()=='100'
  assert not errors,errors;report[str(w)]['normal_motion']={'intro_visible':True,'automatic_reconstruction':True,'replay_pause':True,'keyboard_scrub':True,'errors':errors};print(w,'normal motion passed',flush=True);page.close()
 b.close()
(base/'qa'/'restoration-results.json').write_text(json.dumps(report,indent=2))
