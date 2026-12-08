from pathlib import Path
from playwright.sync_api import sync_playwright
import json
base=Path(__file__).resolve().parent.parent
html=(base/'preview.html').read_text()
results=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    for w,h in [(1920,1080),(1440,900),(1280,800),(1024,768),(768,1024),(430,932),(390,844),(360,800),(320,740)]:
        page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce',has_touch=w<=430,is_mobile=w<=430,device_scale_factor=1)
        errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
        page.set_content(html,wait_until='load')
        page.evaluate('''async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})}}''')
        page.locator('#light-table').scroll_into_view_if_needed();page.wait_for_timeout(180)
        assert page.evaluate('document.documentElement.scrollWidth')==w,(w,page.evaluate('document.documentElement.scrollWidth'))
        assert page.evaluate('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)'),w
        assert page.locator('.lt-macro').evaluate('(x)=>parseFloat(x.style.width)>0')
        for i,title in [(1,'A room of possibility'),(2,'The intelligence of hands'),(0,'The written word')]:
            page.locator(f'[data-lt-plate="{i}"]').click();page.wait_for_function('(t)=>document.querySelector("#lt-title").textContent===t',arg=title)
            assert page.locator('.lt-photo').evaluate('(x)=>x.src')==page.locator('.lt-macro').evaluate('(x)=>x.src')
        page.locator('[data-lt-target="1"]').click();page.wait_for_timeout(100)
        assert page.locator('[data-lt-target="1"]').get_attribute('aria-pressed')=='true'
        assert 'weave' in page.locator('[data-lt-target="1"]').inner_text()
        page.locator('[data-lt-zoom="1"]').click();assert page.locator('#lt-magnification').inner_text()=='2.3×'
        page.locator('.lt-stage').focus();before=page.locator('#lt-coords').text_content();page.keyboard.press('ArrowLeft');page.wait_for_timeout(100);after=page.locator('#lt-coords').text_content();assert before!=after,(w,before,after)
        page.locator('.lt-reset').click();assert page.locator('#lt-magnification').inner_text()=='2.0×'
        assert not errs,(w,errs)
        if w in [1440,768,390]:page.locator('.lt-desk').screenshot(path=str(base/'qa'/f'{w}-light-table.jpg'),quality=88,timeout=20000)
        results.append({'width':w,'height':h,'overflow':False,'missing_images':False,'plate_switch':True,'guided_detail':True,'keyboard':True,'zoom':True,'errors':errs});print(w,'passed',flush=True);page.close()
    (base/'qa'/'final-results.json').write_text(json.dumps(results,indent=2))
    for w,h in [(1440,900),(390,844)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=w==390,is_mobile=w==390,device_scale_factor=1)
        errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
        page.set_content(html,wait_until='load');page.wait_for_function('!document.querySelector("#opening").hidden');page.wait_for_function('document.querySelector("#opening").hidden',timeout=20000)
        page.evaluate('''async()=>{for(const i of document.images){i.loading='eager';await i.decode().catch(()=>{})} document.querySelector('#light-table').scrollIntoView({behavior:'instant'})}''');page.wait_for_timeout(1100)
        page.locator('[data-lt-plate="1"]').click();page.wait_for_function('document.querySelector("#lt-title").textContent==="A room of possibility"');page.wait_for_timeout(650)
        stage=page.locator('.lt-stage');stage.scroll_into_view_if_needed();box=stage.bounding_box();before=page.locator('#lt-coords').text_content()
        if w==390: page.touchscreen.tap(box['x']+box['width']*.28,box['y']+box['height']*.70)
        else: page.mouse.move(box['x']+box['width']*.28,box['y']+box['height']*.70)
        page.wait_for_timeout(450);after=page.locator('#lt-coords').text_content();assert before!=after,(w,before,after)
        assert not errs,errs
        page.locator('.lt-desk').screenshot(path=str(base/'qa'/f'{w}-light-table-studio.jpg'),quality=88)
        page.locator('[data-lt-plate="0"]').click();page.wait_for_timeout(950)
        page.evaluate('document.querySelector("#light-table").scrollIntoView({behavior:"instant"})');page.wait_for_timeout(300)
        page.screenshot(path=str(base/'qa'/f'{w}-final-viewport.jpg'),quality=88)
        print(w,'normal motion: intro, shutter, lens interaction passed',flush=True);page.close()
    b.close()
