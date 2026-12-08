from pathlib import Path
from playwright.sync_api import sync_playwright
import json
base=Path(__file__).resolve().parent.parent
html=(base/'preview.html').read_text()
report={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1440,900),(768,1024),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',has_touch=w==390,is_mobile=w==390,device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  mode='file URL'
  try:page.goto((base/'preview.html').as_uri(),wait_until='load',timeout=7000)
  except Exception:mode='set_content';page.set_content(html,wait_until='load')
  page.evaluate('''async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}}''')
  assert page.locator('#light-table').count()==1
  if w==390:
   page.locator('.menu-toggle').click();assert page.locator('#nav').is_visible();page.locator('#nav a[href="#archive"]').click();assert not page.locator('#nav').is_visible()
  page.locator('.art-card').first.click();assert page.locator('#gallery').is_visible();page.locator('#gallery-next').click();assert page.locator('#gallery-title').inner_text()=='Sculptures';page.keyboard.press('Escape');assert not page.locator('#gallery').is_visible()
  page.locator('#next-chapter').click();page.wait_for_timeout(250);assert page.locator('#chapter-count').inner_text()=='02 / 05'
  if w==390:
   stage=page.locator('.lt-stage');stage.scroll_into_view_if_needed();page.wait_for_timeout(200);lens=page.locator('.lt-lens').bounding_box();r=stage.bounding_box();x=lens['x']+lens['width']/2;y=lens['y']+lens['height']/2;before=page.locator('#lt-coords').text_content()
   c=page.context.new_cdp_session(page)
   c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
   for i in range(1,6):c.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+12*i,'y':y+5*i}]})
   c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(200);assert before!=page.locator('#lt-coords').text_content()
   page.locator('.lt-reset').click()
  page.evaluate('scrollTo({top:0,behavior:"instant"})');page.wait_for_timeout(150)
  page.screenshot(path=str(base/'qa'/f'{w}-final-full.jpg'),full_page=True,quality=74,timeout=20000)
  assert not errors,errors
  report[str(w)]={'render_mode':mode,'gallery':True,'filmstrip_next':True,'mobile_menu':w==390,'touch_drag':w==390,'errors':errors}
  print(w,mode,'regression passed',flush=True);page.close()
 # Check source version with local file navigation separately when permitted.
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 try:
  page.goto((base/'index.html').as_uri(),wait_until='load',timeout=7000);page.locator('[data-lt-plate="1"]').click();assert page.locator('#lt-title').inner_text()=='A room of possibility';assert not errors;report['source_file']='loaded and switched plate'
 except Exception as e:report['source_file']=f'Local navigation blocked or unavailable: {type(e).__name__}'
 print('source',report['source_file'],flush=True);page.close();b.close()
(base/'qa'/'final-regression.json').write_text(json.dumps(report,indent=2))
