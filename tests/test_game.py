from pathlib import Path
import os, math
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'app/src/main/assets')))
Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}/index.html'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None, args=['--no-sandbox'])
    page=browser.new_page(viewport={'width': 900,'height': 500}, has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    if os.getenv("INJECT_HTML"):
        page.evaluate("Object.defineProperty(window, 'localStorage', {value: {getItem:k=>window._store?.[k],setItem:(k,v)=>(window._store??={})[k]=v}})")
        page.set_content((ROOT/'app/src/main/assets/index.html').read_text())
    else: page.goto(URL)
    page.get_by_role('button',name='Magsimula').click()
    def coord(x,y):
        return page.locator('#scene').evaluate('(s,p)=>{let q=s.createSVGPoint();q.x=p[0];q.y=p[1];let r=q.matrixTransform(s.getScreenCTM());return [r.x,r.y]}',[x,y])
    def gesture(points):
        page.mouse.move(*coord(*points[0]));page.mouse.down()
        for q in points[1:]:page.mouse.move(*coord(*q),steps=2)
        page.mouse.up()
    def wait_step(name):
        page.get_by_text(name,exact=True).wait_for(timeout=3000)
    def swipe(a,b):gesture([a,b])
    swipe((700,310),(210,110));assert page.locator('#counter').inner_text()=='1/8 · 0/3'
    page.locator('#hint').click();assert page.locator('.guide').count()==0
    page.locator('#hint').click();assert page.locator('.guide').count()>0
    gesture([(132,110),(210,110),(400,110),(590,110)]);wait_step('Ani na!')
    for x in (210,400,590):swipe((x,236),(x,145))
    wait_step('Balatan ang bawang')
    for x in (245,400,555):swipe((x-35,245),(x+45,245))
    wait_step('Hiwain ang bawang')
    for x in (280,360,440,520):swipe((x,165),(x,275))
    wait_step('Ilagay ang bawang at manok')
    swipe((118,175),(540,215));swipe((118,275),(540,215))
    wait_step('Timplahan ang adobo')
    for y in (155,229,303):swipe((125,y),(540,215))
    wait_step('Pakuluan at haluin')
    gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
    wait_step('Ihain na!');swipe((230,215),(600,211));wait_step('Masarap! ★★★')
    assert page.locator('.track').get_attribute('aria-valuenow')=='100'
    assert '21 successful actions' in page.locator('#panel').inner_text()
    page.get_by_role('button',name='Lutuin ulit').click();wait_step('Diligan ang bawang')
    assert page.locator('.track').get_attribute('aria-valuenow')=='0'
    page.get_by_role('button',name='Menu').click();assert 'Best: 21 actions' in page.locator('#panel').inner_text()
    if not os.getenv('INJECT_HTML'):
        page.reload();assert 'Best: 21 actions' in page.locator('#panel').inner_text()
    else: assert page.evaluate("localStorage.getItem('luto-best')")=='21'
    for w,h in [(720,360),(360,720),(1280,720)]:
        page.set_viewport_size({'width':w,'height':h});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.set_viewport_size({'width':900,'height':500})
    page.get_by_role('button',name='Magsimula').click()
    cdp=page.context.new_cdp_session(page)
    x,y=coord(132,110)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]})
    for target in range(160,621,15):
        x,y=coord(target,110)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y,'id':1}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    wait_step('Ani na!')
    page.locator('#menu').click()
    page.get_by_role('button',name='Sinigang na Baboy').click()
    wait_step('Diligan ang gulay')
    page.locator('#sound').click()
    assert page.locator('#sound').get_attribute('aria-pressed')=='false'
    gesture([(132,110),(210,110),(400,110),(590,110)]);wait_step('Anihin ang gulay')
    for x in (210,400,590):swipe((x,236),(x,145))
    wait_step('Hugasan ang gulay')
    for x in (245,400,555):swipe((x-35,245),(x+45,245))
    wait_step('Hiwain ang kamatis')
    for x in (280,360,440,520):swipe((x,165),(x,275))
    wait_step('Ilagay ang sabaw at baboy')
    swipe((118,175),(540,215));swipe((118,275),(540,215))
    wait_step('Timplahan ang sinigang')
    for y in (155,229,303):swipe((125,y),(540,215))
    wait_step('Pakuluan ang sinigang')
    gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
    wait_step('Ihain ang sinigang');swipe((230,215),(600,211));wait_step('Masarap! ★★★')
    assert page.locator('.track').get_attribute('aria-valuenow')=='100'
    assert 'Sinigang na Baboy is ready' in page.locator('#panel').inner_text()
    assert page.evaluate("localStorage.getItem('luto-best-sinigang')")=='21'
    assert page.evaluate("localStorage.getItem('luto-best')")=='21'
    page.get_by_role('button',name='Lutuin ulit').click();wait_step('Diligan ang gulay')
    page.locator('#menu').click()
    page.get_by_role('button',name='Magsimula').click();wait_step('Diligan ang bawang')
    assert not errors,errors
    print('PASS: complete recipe, invalid input, guidance, replay, score storage, responsive widths, emulated touch watering, no JavaScript errors')
    browser.close()
