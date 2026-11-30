from pathlib import Path
import math, shutil, os, base64
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
from PIL import Image, ImageOps, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'gameplay-preview'; OUT.mkdir(exist_ok=True)
ASSETS=ROOT/'app/src/main/assets'
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ASSETS)))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':960,'height':540},record_video_dir=str(OUT),record_video_size={'width':960,'height':540},device_scale_factor=1)
    page=context.new_page()
    page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
    shots=[]
    def snap(name):
        page.wait_for_timeout(300)
        path=OUT/(name+'.png');page.screenshot(path=str(path));shots.append(path)
    def coord(x,y):
        return page.locator('#scene').evaluate('(s,p)=>{let q=s.createSVGPoint();q.x=p[0];q.y=p[1];let r=q.matrixTransform(s.getScreenCTM());return [r.x,r.y]}',[x,y])
    def gesture(points):
        page.mouse.move(*coord(*points[0]));page.mouse.down()
        for q in points[1:]:page.mouse.move(*coord(*q),steps=4)
        page.mouse.up()
    def swipe(a,b):gesture([a,b])
    def wait(name):page.get_by_text(name,exact=True).wait_for(timeout=5000)
    page.screenshot(path=str(OUT/'title-screen.png'))
    page.locator('#title-play').click()
    if page.locator('#detailed-prep').get_attribute('aria-pressed')=='true':page.locator('#detailed-prep').click()
    snap('01-recipe-map')
    page.locator('#start').click()
    page.screenshot(path=str(OUT/'farm-supplies.png'))
    page.locator('[data-source="market"]').click()
    page.screenshot(path=str(OUT/'market-supplies.png'))
    page.locator('[data-supply="0"]').click()
    page.locator('[data-source="store"]').click()
    page.screenshot(path=str(OUT/'store-supplies.png'))
    page.locator('[data-supply="1"]').click();page.locator('[data-supply="2"]').click()
    page.locator('#gather-start').click();wait('Diligan ang bawang');snap('02-garden')
    # Record the real-time growth sequence without waiting for narrow intermediate states.
    gesture([(132,110),(210,110)])
    page.locator('[data-plant="0"][data-growth="ready"]').wait_for(timeout=5000)
    gesture([(132,110),(210,110),(400,110),(590,110)])
    wait('Ani na!');snap('03-harvest')
    for x in (210,400,590):swipe((x,236),(x,145))
    wait('Balatan ang bawang')
    for x in (245,400,555):swipe((x-35,245),(x+45,245))
    wait('Hiwain ang bawang');snap('04-chopping')
    swipe((280,165),(280,275))
    assert page.locator('[data-slice="0"][data-cut="split"]').count()==1
    assert page.locator('[data-slice="1"][data-cut="whole"]').count()==1
    page.wait_for_timeout(380)
    page.screenshot(path=str(OUT/'slice-separated.png'))
    for x in (360,440,520):swipe((x,165),(x,275))
    wait('Ilagay ang bawang at manok')
    swipe((118,175),(540,215));swipe((118,275),(540,215))
    wait('Timplahan ang adobo');snap('05-seasoning')
    for y in (155,229,303):swipe((125,y),(540,215))
    wait('Ayusin ang apoy');snap('06-stove')
    swipe((200,298),(360,298))
    wait('Pakuluan at haluin');snap('07-stirring')
    gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
    wait('Ihain na!');snap('08-serving')
    swipe((230,215),(600,211));wait('Masarap! ★★★');snap('09-finished-adobo')
    page.wait_for_timeout(1200)
    video=page.video;context.close()
    video.save_as(str(OUT/'adobo-gameplay.webm'))
    old=Path(video.path())
    if old.name!='adobo-gameplay.webm':old.unlink(missing_ok=True)
    # Capture exact intermediate growth states in a separate browser page with
    # Playwright's controlled clock. All watering still uses real pointer gestures.
    # The video above is real-time and is not clock-controlled.
    from datetime import datetime, timezone, timedelta
    frame_context=browser.new_context(viewport={'width':960,'height':540},device_scale_factor=1)
    page=frame_context.new_page()
    epoch=datetime(2026,1,1,tzinfo=timezone.utc)
    page.clock.install(time=epoch)
    page.clock.pause_at(epoch+timedelta(seconds=5))
    page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
    page.locator('#title-play').evaluate('el=>el.click()')
    if page.locator('#detailed-prep').get_attribute('aria-pressed')=='true':page.locator('#detailed-prep').evaluate('el=>el.click()')
    page.locator('#start').evaluate('el=>el.click()')
    page.evaluate("""()=>{for(const [i,row] of supplyList().entries()){document.querySelector('[data-source="'+row[1].split('/')[0]+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()}document.querySelector('#gather-start').click()}""")
    growth_shots=[]
    cdp=frame_context.new_cdp_session(page)
    def growth_snap(name):
        dest=OUT/(name+'.png');dest.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png','fromSurface':True})['data']));growth_shots.append(dest)
    assert page.locator('[data-growth="seed"]').count()==3
    growth_snap('growth-01-seed')
    # Single pointer move avoids any dependency on browser frame pacing.
    page.mouse.move(*coord(132,110));page.mouse.down()
    page.mouse.move(*coord(210,110));page.mouse.up()
    page.clock.run_for(430)
    assert page.locator('[data-plant="0"][data-growth="sprout"]').count()==1
    growth_snap('growth-02-sprout')
    page.clock.run_for(470)
    assert page.locator('[data-plant="0"][data-growth="growing"]').count()==1
    growth_snap('growth-03-growing')
    page.clock.run_for(600)
    assert page.locator('[data-plant="0"][data-growth="ready"]').count()==1
    page.mouse.move(*coord(132,110));page.mouse.down()
    page.mouse.move(*coord(590,110));page.mouse.up()
    page.clock.run_for(1600)
    assert page.locator('[data-growth="ready"]').count()==3
    assert page.locator('#instruction').inner_text()=='Ani na!'
    growth_snap('growth-04-ready')
    frame_context.close()
    browser.close()
shutil.copyfile(ASSETS/'index.html',OUT/'playable.html')
sheet=Image.new('RGB',(1440,900),'#203c32')
for i,path in enumerate(shots):
    im=Image.open(path).convert('RGB');im.thumbnail((472,265))
    x=(i%3)*480+4;y=(i//3)*300+4
    sheet.paste(im,(x,y))
    ImageDraw.Draw(sheet).text((x+6,y+270),path.stem,fill='white')
sheet.save(OUT/'gameplay-contact-sheet.jpg',quality=92)
print('Captured actual browser gameplay: 9 screenshots, silent WebM video, playable HTML and contact sheet')

# Actual recipe completion frames captured by the regression suite.
dishes=sorted((OUT/'finished-dishes').glob('*.png'))
assert len(dishes)==19
gallery=Image.new('RGB',(1500,1750),'#203c32')
for i,path in enumerate(dishes):
    im=Image.open(path).convert('RGB');im.thumbnail((490,270))
    x=(i%3)*500+5;y=(i//3)*250+4
    im.thumbnail((490,218));gallery.paste(im,(x,y))
    ImageDraw.Draw(gallery).text((x+5,y+225),path.stem,fill='white')
gallery.save(OUT/'finished-dishes-gallery.jpg',quality=93)

# Actual environment screenshots from completed regression playthroughs.
scenes=sorted((OUT/'environments').glob('*.png'))
assert len(scenes)==37
assert {'home-garden-sprout.png','home-garden-ready.png'} <= {p.name for p in scenes}
mosaic=Image.new('RGB',(1500,((len(scenes)+2)//3)*260),'#203c32')
for i,p in enumerate(scenes):
    im=Image.open(p).convert('RGB');im.thumbnail((490,235));x=(i%3)*500+5;y=(i//3)*260+4
    mosaic.paste(im,(x,y));ImageDraw.Draw(mosaic).text((x+6,y+238),p.stem,fill='white')
mosaic.save(OUT/'environment-gallery.jpg',quality=92)

# Seed-to-harvest captures from a separate, clock-controlled gameplay session.
growth_sheet=Image.new('RGB',(1440,850),'#203c32')
for i,p in enumerate(growth_shots):
    im=Image.open(p).convert('RGB');im.thumbnail((710,400));x=(i%2)*720+5;y=(i//2)*425+4
    growth_sheet.paste(im,(x,y));ImageDraw.Draw(growth_sheet).text((x+6,y+404),p.stem,fill='white')
growth_sheet.save(OUT/'seed-to-harvest.jpg',quality=94)

# Actual new interaction screenshots, captured through the regression playthrough.
new_actions=sorted((OUT/'new-actions').glob('*.png'))
assert len(new_actions)==18
sheet=Image.new('RGB',(1440,3825),'#203c32')
for i,p in enumerate(new_actions):
    im=Image.open(p).convert('RGB');im.thumbnail((710,400));x=(i%2)*720+5;y=(i//2)*425+4
    sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+6,y+404),p.stem,fill='white')
sheet.save(OUT/'new-actions-gallery.jpg',quality=94)

# Family screens from real request playthroughs.
family=sorted((OUT/'family').glob('*.png'))
assert len(family)==3
sheet=Image.new('RGB',(1440,1275),'#203c32')
for i,p in enumerate(family):
    im=Image.open(p).convert('RGB');im.thumbnail((1430,400));x=(1440-im.width)//2;y=i*425+4
    sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+6,y+404),p.stem,fill='white')
sheet.save(OUT/'family-gallery.jpg',quality=94)

# Home reward previews: first three from earned memories; later milestones use test fixtures.
home=sorted((OUT/'home').glob('*.png'))
assert len(home)==7
sheet=Image.new('RGB',(1440,((len(home)+1)//2)*425),'#203c32')
for i,p in enumerate(home):
    im=Image.open(p).convert('RGB');im.thumbnail((710,400));x=(i%2)*720+5;y=(i//2)*425+4
    sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+6,y+404),p.stem,fill='white')
sheet.save(OUT/'home-gallery.jpg',quality=94)

# Celebration gameplay evidence, including a completed three-dish menu.
events=sorted((OUT/'celebrations').glob('*.png'))
assert len(events)==3
sheet=Image.new('RGB',(1440,1275),'#203c32')
for i,p in enumerate(events):
    im=Image.open(p).convert('RGB');im.thumbnail((1430,400));x=(1440-im.width)//2;y=i*425+4
    sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+6,y+404),p.stem,fill='white')
sheet.save(OUT/'celebration-gallery.jpg',quality=94)

# Story evidence: ordinary progress, fixture-backed milestone gates, real playable finale.
legacy=sorted((OUT/'legacy').glob('*.png'))
assert len(legacy)==5
sheet=Image.new('RGB',(1440,1275),'#203c32')
for i,p in enumerate(legacy):
    im=Image.open(p).convert('RGB');im.thumbnail((710,400));x=(i%2)*720+5;y=(i//2)*425+4
    sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+6,y+404),p.stem,fill='white')
sheet.save(OUT/'legacy-gallery.jpg',quality=94)

# Title, source locations, and a genuinely separated slice from real gesture gameplay.
extras=['title-screen','farm-supplies','market-supplies','store-supplies','slice-separated']
sheet=Image.new('RGB',(1440,1275),'#203c32')
for i,name in enumerate(extras):
    im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((710,400));x=(i%2)*720+5;y=(i//2)*425+4
    sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+6,y+404),name,fill='white')
sheet.save(OUT/'life-gallery.jpg',quality=94)
