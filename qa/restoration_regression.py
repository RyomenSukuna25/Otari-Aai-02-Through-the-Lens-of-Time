from pathlib import Path
from playwright.sync_api import sync_playwright
import json
base=Path(__file__).resolve().parent.parent;html=(base/'preview.html').read_text();out={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',has_touch=w==390,is_mobile=w==390,device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load')
  if w==390:
   page.locator('.menu-toggle').click();assert page.locator('#nav').is_visible();page.locator('#nav a[href="#archive"]').click();assert not page.locator('#nav').is_visible()
  page.locator('.art-card').first.click();assert page.locator('#gallery').is_visible();page.locator('#gallery-next').click();assert page.locator('#gallery-title').inner_text()=='Sculptures';page.keyboard.press('Escape');assert not page.locator('#gallery').is_visible()
  page.locator('#next-chapter').click();page.wait_for_timeout(200);assert page.locator('#chapter-count').inner_text()=='02 / 05'
  page.locator('[data-lt-plate="1"]').click();assert page.locator('#lt-title').inner_text()=='A room of possibility'
  dial=page.locator('#rf-dial');dial.scroll_into_view_if_needed();dial.focus();page.keyboard.press('Home');
  if w==390:
   r=dial.bounding_box();c=page.context.new_cdp_session(page);x=r['x']+12;y=r['y']+r['height']/2;c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
   for i in range(1,9):c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+(r['width']-26)*i/8,'y':y}]})
   c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});assert int(dial.input_value())>65,dial.input_value()
  page.keyboard.press('End');page.locator('#rf-heading').click();page.locator('#final-frame').screenshot(path=str(base/'qa'/f'{w}-restoration-section.jpg'),quality=85)
  assert not errors,errors;out[str(w)]={'gallery':True,'filmstrip':True,'light_table_plate':True,'mobile_menu':w==390,'touch_dial':w==390,'errors':errors};page.close()
 b.close()
(base/'qa'/'restoration-regression.json').write_text(json.dumps(out,indent=2));print(out)
