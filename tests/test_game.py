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
    preview=ROOT/'gameplay-preview'/'finished-dishes';preview.mkdir(parents=True,exist_ok=True)
    moods=ROOT/'gameplay-preview'/'environments';moods.mkdir(parents=True,exist_ok=True)
    def moodshot(id,loc):
        assert page.locator('#scene').get_attribute('data-mood')==id+'-'+loc
        assert page.locator('#scene [data-atmosphere]').count()==1
        if loc=='GULAYAN':
            assert page.locator('#scene [data-environment-layer="garden-depth"]').count()==1
            assert page.locator('#scene [data-environment-prop="nipa-house"]').count()==1
        elif loc=='KUSINA':
            assert page.locator('#scene [data-environment-layer="kitchen-depth"]').count()==1
        page.screenshot(path=str(moods/(id+'-'+loc+'.png')))
    def capture_dish(id):
        assert page.locator('#scene [data-food="'+id+'"]').count()==1
        assert page.locator('#inay').evaluate("el=>el.classList.contains('proud')")
        page.wait_for_timeout(600)
        page.screenshot(path=str(preview/(id+'.png')))
    page.on('pageerror',lambda e:errors.append(str(e)))
    if os.getenv("INJECT_HTML"):
        page.evaluate("Object.defineProperty(window, 'localStorage', {value: {getItem:k=>window._store?.[k],setItem:(k,v)=>(window._store??={})[k]=v}})")
        page.set_content((ROOT/'app/src/main/assets/index.html').read_text())
    else: page.goto(URL)
    def enter_title():
        page.locator('#title-play').click()
        if page.locator('#detailed-prep').get_attribute('aria-pressed')=='true':
            page.locator('#detailed-prep').click()
    def gather():
        # All acquisitions use the real source and collect button handlers.
        page.evaluate("""()=>{for(const [i,row] of supplyList().entries()){const zone=row[1].split('/')[0];document.querySelector('[data-source="'+zone+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()}document.querySelector('#gather-start').click()}""")
    assert page.locator('#title-play').is_visible()
    assert page.locator('main').get_attribute('data-screen')=='title'
    assert page.locator('header').is_hidden()
    assert page.locator('.instruction').is_hidden()
    assert page.locator('.bar').is_hidden()
    ui_art=ROOT/'gameplay-preview'/'ui-polish';ui_art.mkdir(parents=True,exist_ok=True)
    page.screenshot(path=str(ui_art/'title.png'))
    art=ROOT/'gameplay-preview'/'cozy-color';art.mkdir(parents=True,exist_ok=True)
    assert page.locator('#title-play').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(185, 76, 23)'
    assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--cream').trim().toLowerCase()")== '#f8e9d2'
    def contrast(fg,bg):
        def lum(rgb):
            v=[int(rgb[i:i+2],16)/255 for i in (0,2,4)]
            return sum(a*b for a,b in zip([c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in v],(.2126,.7152,.0722)))
        a,b=sorted((lum(fg),lum(bg)))
        return (b+.05)/(a+.05)
    assert contrast('fffaf0','b94c17')>=4.5
    assert contrast('4a3427','fff6e8')>=4.5
    env_art=ROOT/'gameplay-preview'/'environment-art';env_art.mkdir(parents=True,exist_ok=True)
    assert page.locator('.title-art [data-environment-prop="nipa-house"]').count()==1
    page.screenshot(path=str(art/'title.png'))
    page.screenshot(path=str(env_art/'title.png'))
    page.locator('#title-credits').click()
    assert 'LokiJ07' in page.locator('#panel').inner_text()
    page.locator('#credits-back').click()
    enter_title()
    assert page.locator('#sinigang').is_disabled()
    assert page.locator('#torta').is_disabled()
    assert page.locator('.dish-icon').count()==19
    assert page.locator('main').get_attribute('data-screen')=='map'
    assert page.locator('.instruction').is_hidden()
    assert page.locator('.bar').is_hidden()
    assert page.locator('.map-layout .recipe-library').count()==1
    # Verify every original shortcut plus the intentional v4.1 life-mode entry.
    shortcut_ids=page.locator('.map-layout nav.map-shortcuts button').evaluate_all('els=>els.map(e=>e.id)')
    assert len(shortcut_ids)==10 and set(shortcut_ids)=={'title-home','living-home-link','life-link','household','legacy','events','family','book','tools','decor'}
    assert page.locator('#life-link').is_visible() and page.locator('#life-link').is_enabled()
    page.screenshot(path=str(ui_art/'recipe-map.png'))
    page.screenshot(path=str(art/'recipe-map.png'))
    assert page.locator('#relax').get_attribute('aria-pressed')=='true'
    page.locator('#family').click()
    assert page.locator('.family-card').count()==6
    cast_shots=ROOT/'gameplay-preview'/'family-art';cast_shots.mkdir(parents=True,exist_ok=True)
    assert page.locator('#inay [data-family-character="inay"][data-character-mood="mentor"]').count()==1
    assert page.locator('#inay-mouth').count()==1
    cast_ids=page.locator('.family-card [data-family-character]').evaluate_all("els=>els.map(e=>e.dataset.familyCharacter)")
    assert set(cast_ids)=={'inay','tatay','lola','lolo','ate','bunso'}
    assert page.evaluate("new Set(Object.values(castArt).map(a=>a.jaw)).size")==6
    assert page.evaluate("new Set(Object.values(castArt).map(a=>a.hair)).size")==6
    page.screenshot(path=str(cast_shots/'family-table.png'))
    assert page.locator('#family-count').inner_text().startswith('0/19 meal memories')
    assert page.locator('[data-request-person="inay"][data-request-recipe="adobo"]').is_enabled()
    assert page.locator('[data-request-person="bunso"][data-request-recipe="halo"]').is_disabled()
    page.locator('#family-back').click()
    page.locator('#decor').click()
    assert page.locator('[data-theme="fiesta"]').is_disabled()
    assert page.locator('[data-garden="copper"]').is_disabled()
    page.locator('#decorback').click()
    page.locator('#book').click()
    assert page.locator('#book-count').inner_text().startswith('0/19 collected')
    assert page.locator('[data-collected="false"]').count()==19
    page.locator('#bookback').click()
    page.get_by_role('button',name='Magsimula').click()
    assert page.locator('#gather-start').is_disabled()
    assert page.locator('#basket-count').inner_text().startswith('0/3')
    assert page.evaluate("collectSupply(0,'store')") is False
    page.locator('[data-source="market"]').click()
    assert page.locator('[data-shop-scene="market"]').is_visible()
    assert page.locator('[data-shop-scene="market"] [data-shop-item="chicken"][data-shop-state="dressed"]').count()==1
    assert page.locator('[data-shop-scene="market"] [data-shop-item="pork"][data-shop-state="raw-slab"]').count()==1
    assert page.locator('[data-shop-scene="market"] [data-shop-item="egg"][data-shop-state="whole"]').count()==1
    assert page.locator('[data-shop-scene="market"] [data-shop-item="tomato"][data-shop-state="whole"]').count()==1
    assert page.locator('[data-shop-scene="market"] [data-shop-item="eggplant"][data-shop-state="whole"]').count()==1
    market_items = page.locator('[data-shop-scene="market"] [data-shop-item]').evaluate_all("(nodes) => nodes.map(node => node.dataset.shopItem)")
    assert sorted(market_items) == sorted(['tomato','eggplant','squash','malunggay','kangkong','calamansi','cabbage','saba','okra','chicken','pork','shrimp','egg']), market_items
    page.screenshot(path=str(art/'market.png'))
    page.screenshot(path=str(env_art/'market.png'))
    page.locator('[data-supply="0"]').click()
    assert page.evaluate("basket.get(0)==='market' && spent===35")
    assert page.evaluate("collectSupply(0,'market')") is False
    page.locator('[data-source="store"]').click()
    page.locator('[data-supply="1"]').click()
    page.locator('[data-supply="2"]').click()
    assert page.locator('#gather-start').is_enabled()
    page.locator('#gather-start').click()
    # Wait on the actual screen transition, not the pre-rendered background SVG.
    def assert_cooking_screen():
        try:
            page.locator('main[data-screen="cook"]').wait_for(state='visible',timeout=5000)
            page.locator('#overlay').wait_for(state='hidden',timeout=5000)
        except Exception as exc:
            raise AssertionError(f"Cooking transition failed: {page.evaluate('({screen:document.querySelector(\"main\").dataset.screen,started,shopping,recipe,step})')}; JS errors: {errors}") from exc
    assert_cooking_screen()
    assert page.evaluate('musicSource!==null && musicBuffer.duration>25')
    page.locator('#music').click()
    assert page.evaluate('musicSource===null')
    page.locator('#music').click()
    assert page.evaluate('musicSource!==null')
    assert_cooking_screen()
    def coord(x,y):
        return page.locator('#scene').evaluate('(s,p)=>{let q=s.createSVGPoint();q.x=p[0];q.y=p[1];let r=q.matrixTransform(s.getScreenCTM());return [r.x,r.y]}',[x,y])
    def gesture(points):
        page.mouse.move(*coord(*points[0]));page.mouse.down()
        for q in points[1:]:page.mouse.move(*coord(*q),steps=2)
        page.mouse.up()
    def wait_step(name):
        page.get_by_text(name,exact=True).wait_for(timeout=3000)
    def swipe(a,b):gesture([a,b])
    moodshot('adobo','GULAYAN')
    page.screenshot(path=str(art/'garden.png'))
    page.screenshot(path=str(env_art/'garden.png'))
    assert page.locator('[data-growth="seed"]').count()==3
    assert page.locator('main').get_attribute('data-screen')=='cook'
    assert page.locator('.instruction').is_visible()
    assert page.locator('.bar').is_visible()
    page.screenshot(path=str(ui_art/'cooking-hud.png'))
    # Portrait cooking HUD fits without page scroll, with full-size touch targets.
    original_size=page.viewport_size
    for width,height in [(320,568),(390,844),(412,915)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight+1&&['hint','sound','music','menu'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.width>=44&&r.height>=44&&r.left>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight})"""), (width,height)
        assert page.locator('#portrait-lesson').is_visible() and page.locator('#portrait-progress').is_visible()
        assert page.locator('#scene').get_attribute('viewBox')=='0 0 800 360' # retain watering can AND rake
        page.locator('#portrait-dots span').nth(2).wait_for(state='visible')
        assert page.locator('#portrait-dots span').count()==3
        page.screenshot(path=str(ui_art/f'cooking-hud-{width}x{height}.png'))
    page.set_viewport_size(original_size)
    assert page.locator('.garden-life').count()==1
    assert page.evaluate('ambience!==null')
    assert page.evaluate("ambienceKey==='garden'")
    immersion=ROOT/'gameplay-preview'/'immersion';immersion.mkdir(parents=True,exist_ok=True)
    assert page.evaluate("thermalSurface(400,219,0)===''")
    assert page.evaluate("thermalSurface(400,219,85).split('surface-bubble').length>thermalSurface(400,219,25).split('surface-bubble').length")
    def adjust_heat(wrong_first=False):
        wait_step('Ayusin ang apoy')
        assert page.evaluate('!fullJourneyTimedRun()') # quick practice must never inherit full recipe timers
        assert page.evaluate('heat')==0
        if wrong_first:
            swipe((200,298),(600,298))
            assert page.locator('#instruction').inner_text()=='Ayusin ang apoy'
            assert page.evaluate('heat')==100
        start=200+4*page.evaluate('heat')
        target=200+4*page.evaluate('targetHeat()')
        swipe((start,298),(target,298))
    swipe((746,111),(590,255));assert page.locator('#counter').inner_text()=='1/9 · 0/3'
    assert page.evaluate('tilled.has(2)')
    swipe((700,310),(210,110));assert page.locator('#counter').inner_text()=='1/9 · 0/3'
    page.locator('#hint').click();assert page.locator('.guide').count()==0
    page.locator('#hint').click();assert page.locator('.guide').count()>0
    gesture([(132,110),(210,110)])
    assert page.locator('[data-growth="seed"]').count()==2
    # Intermediate stage timing is verified deterministically in capture_gameplay.py.
    # Here test the natural final state and independent growth without polling short-lived states.
    page.locator('[data-plant="0"][data-growth="ready"]').wait_for(timeout=5000)
    assert page.locator('[data-growth="seed"]').count()==2
    assert page.evaluate('growthProgress(0)')==1
    assert page.locator('#instruction').inner_text()=='Diligan ang bawang'
    gesture([(132,110),(210,110),(400,110),(590,110)])
    assert page.locator('#instruction').inner_text()=='Diligan ang bawang'
    wait_step('Ani na!')
    assert page.locator('[data-growth="ready"]').count()==3
    farm_art=ROOT/'gameplay-preview'/'natural-farm';farm_art.mkdir(parents=True,exist_ok=True)
    assert page.locator('[data-growth="ready"] [data-botanical-kind="underground"][data-produce-visible="false"]').count()==3
    page.screenshot(path=str(farm_art/'garlic-before-harvest.png'))
    swipe((210,236),(210,145))
    assert page.locator('[data-harvest-kind="underground"]').count()==1
    assert page.locator('[data-plant="0"][data-growth="picked"]').count()==1
    page.wait_for_timeout(350)
    page.screenshot(path=str(farm_art/'garlic-pulled-from-soil.png'))
    for x in (400,590):swipe((x,236),(x,145))
    wait_step('Balatan ang bawang')
    cooking_fx=ROOT/'gameplay-preview'/'cooking-fx';cooking_fx.mkdir(parents=True,exist_ok=True)
    assert page.locator('[data-peel-state="removed"]').count()==0
    swipe((210,245),(290,245))
    assert page.locator('[data-peel-state="removed"]').count()==1
    page.screenshot(path=str(cooking_fx/'garlic-peeling.png'))
    for x in (400,555):swipe((x-35,245),(x+45,245))
    wait_step('Hiwain ang bawang');moodshot('adobo','KUSINA')
    page.screenshot(path=str(art/'kitchen.png'))
    page.screenshot(path=str(env_art/'kitchen.png'))
    assert page.locator('.kitchen-life').count()==1
    ingredient_art=ROOT/'gameplay-preview'/'ingredient-art';ingredient_art.mkdir(parents=True,exist_ok=True)
    def check_cut(name,shot):
        portrait_check=shot=='garlic-cut'
        if portrait_check:
            old=page.viewport_size
            page.set_viewport_size({'width':390,'height':844})
            page.locator('#scene[viewBox="78 70 644 275"]').wait_for(state='visible')
        swipe((280,165),(280,275))
        if portrait_check:
            assert page.locator('#portrait-dots .done').count()==1
            page.screenshot(path=str(ui_art/'portrait-cutting-action.png'))
            page.set_viewport_size(old)
            page.locator('#scene[viewBox="0 0 800 360"]').wait_for(state='visible')
        assert page.locator('[data-slice="0"][data-cut="split"] [data-ingredient="'+name+'"][data-ingredient-state="cut"]').count()==2
        assert page.locator('[data-slice="1"][data-cut="whole"]').count()==1
        page.wait_for_timeout(400)
        page.screenshot(path=str(ingredient_art/(shot+'.png')))
        for x in (360,440,520):swipe((x,165),(x,275))
    check_cut('garlic','garlic-cut')
    wait_step('Ilagay ang bawang at manok')
    assert page.locator('#scene [data-ingredient="chicken"][data-ingredient-state="raw"]').count()==1
    page.screenshot(path=str(ingredient_art/'raw-chicken.png'))
    swipe((118,175),(540,215));swipe((118,275),(540,215))
    wait_step('Timplahan ang adobo')
    for y in (155,229,303):swipe((125,y),(540,215))
    adjust_heat();wait_step('Pakuluan at haluin')
    assert page.locator('#scene [data-cooking-fx="simmer"]').count()==1
    assert page.locator('#scene [data-cooking-fx="steam"]').count()==1
    assert page.evaluate("ambienceKey==='simmer'")
    page.screenshot(path=str(immersion/'adobo-simmer.png'))
    gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
    wait_step('Ihain na!');swipe((230,215),(600,211));wait_step('Masarap! ★★★')
    assert page.locator('[data-meal-reaction="delighted"]').count()==1
    assert page.evaluate("ambience===null && ambienceKey===''")
    page.screenshot(path=str(immersion/'meal-reaction.png'))
    assert page.locator('.track').get_attribute('aria-valuenow')=='100'
    assert '22 successful actions' in page.locator('#panel').inner_text()
    assert page.locator('#scene [data-food="adobo"] [data-ingredient="chicken"][data-ingredient-state="cooked"]').count()>0
    capture_dish('adobo')
    page.screenshot(path=str(art/'adobo.png'))
    page.get_by_role('button',name='Lutuin ulit').click();wait_step('Diligan ang bawang')
    assert page.locator('.track').get_attribute('aria-valuenow')=='0'
    page.get_by_role('button',name='Menu').click();assert 'Best: 22 actions' in page.locator('#panel').inner_text()
    if not os.getenv('INJECT_HTML'):
        page.reload();enter_title();assert 'Best: 22 actions' in page.locator('#panel').inner_text()
    else: assert page.evaluate("localStorage.getItem('luto-best')")=='22'
    for w,h in [(720,360),(360,720),(1280,720)]:
        page.set_viewport_size({'width':w,'height':h});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.set_viewport_size({'width':900,'height':500})
    page.get_by_role('button',name='Magsimula').click();gather()
    cdp=page.context.new_cdp_session(page)
    x,y=coord(132,110)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]})
    for target in range(160,621,15):
        x,y=coord(target,110)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y,'id':1}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    wait_step('Ani na!')
    page.locator('#menu').click()
    page.get_by_role('button',name='Sinigang na Baboy').click();gather()
    wait_step('Diligan ang gulay');moodshot('sinigang','GULAYAN')
    page.locator('#sound').click()
    assert page.locator('#sound').get_attribute('aria-pressed')=='false'
    gesture([(132,110),(210,110),(400,110),(590,110)]);wait_step('Anihin ang gulay')
    for x in (210,400,590):swipe((x,236),(x,145))
    wait_step('Hugasan ang gulay');moodshot('sinigang','KUSINA')
    for x in (245,400,555):swipe((x-35,245),(x+45,245))
    wait_step('Hiwain ang kamatis')
    check_cut('tomato','tomato-cut')
    wait_step('Ilagay ang sabaw at baboy')
    assert page.locator('#scene [data-ingredient="pork"][data-ingredient-state="raw"]').count()==1
    page.screenshot(path=str(ingredient_art/'raw-pork.png'))
    swipe((118,175),(540,215));swipe((118,275),(540,215))
    wait_step('Timplahan ang sinigang')
    for y in (155,229,303):swipe((125,y),(540,215))
    adjust_heat();wait_step('Pakuluan ang sinigang')
    gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
    wait_step('Ihain ang sinigang');swipe((230,215),(600,211));wait_step('Masarap! ★★★')
    assert page.locator('.track').get_attribute('aria-valuenow')=='100'
    assert 'Sinigang na Baboy is ready' in page.locator('#panel').inner_text()
    capture_dish('sinigang')
    assert page.evaluate("localStorage.getItem('luto-best-sinigang')")=='22'
    assert page.evaluate("localStorage.getItem('luto-best')")=='22'
    page.get_by_role('button',name='Lutuin ulit').click();wait_step('Diligan ang gulay')
    page.locator('#menu').click()
    page.get_by_role('button',name='Magsimula').click();gather();wait_step('Diligan ang bawang')
    def run_new(recipe, water, harvest, third, fourth, fifth, sixth, seventh, last, actions, torta=False):
        page.locator('#menu').click()
        page.locator('#'+recipe).click();gather()
        wait_step(water);moodshot(recipe,'GULAYAN')
        gesture([(132,110),(210,110),(400,110),(590,110)]);wait_step(harvest)
        if recipe=='tinola':
            assert page.locator('[data-growth="ready"] [data-crop-type="4"][data-botanical-kind="tree"][data-produce-visible="true"]').count()==1
            assert page.locator('[data-growth="ready"] [data-crop-type="5"][data-produce-visible="false"]').count()==1
        if recipe=='pinakbet':
            assert page.locator('[data-growth="ready"] [data-crop-type="7"][data-botanical-kind="vine"][data-produce-visible="true"]').count()==1
        page.screenshot(path=str(farm_art/(recipe+'-ready.png')))
        for x in (210,400,590):swipe((x,236),(x,145))
        wait_step(third);moodshot(recipe,'KUSINA')
        if torta:
            for x in (210,400,590):swipe((x,236),(x,145))
        else:
            for x in (245,400,555):swipe((x-35,245),(x+45,245))
        wait_step(fourth)
        if torta:
            # Whole eggplants cool before peeling; each later phase is verified below.
            for x in (210,400,590):swipe((x,150),(x,245))
            wait_step('Balatan ang inihaw na talong')
            for x in (245,400,555):swipe((x-35,245),(x+45,245))
            wait_step('Laparin ang inihaw na talong')
            for x in (210,400,590):swipe((x,177),(x,249))
            wait_step('Basagin ang itlog sa mangkok')
            for x in (105,145,185):swipe((x,210),(440,230))
        else:
            check_cut({'tinola':'papaya','pinakbet':'squash'}[recipe],recipe+'-cut')
        wait_step(fifth)
        if torta:
            for _ in range(4):swipe((335,219),(465,219))
            wait_step('Timplahan ang binating itlog')
            for y in (156,230):swipe((172,y),(540,223))
            wait_step('Isawsaw ang talong')
            for x in (108,160,212):swipe((x,210),(540,215))
        else:
            swipe((118,175),(540,215));swipe((118,275),(540,215))
        wait_step(sixth)
        if torta:
            adjust_heat()
            wait_step('Painitin ang mantika')
            swipe((172,156),(540,223))
            wait_step('Iprito ang unang bahagi')
            for x in (210,400,590):swipe((x,135),(x,220))
        else:
            for y in (155,229,303):swipe((125,y),(540,215))
            adjust_heat()
        wait_step(seventh)
        if torta:
            for x in (210,400,590):swipe((x,240),(x,140))
        else: gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
        wait_step(last)
        swipe((230,215),(600,211));wait_step('Masarap! ★★★')
        assert page.locator('#quality').inner_text()=='Accuracy: 100% · 0 retry attempts'
        assert page.evaluate("(key)=>localStorage.getItem(key)",'luto-best-'+recipe)==str(actions)
        assert page.evaluate("(key)=>localStorage.getItem(key)",'luto-best-'+recipe+'-quality')=='100'
        if recipe=='tinola':assert page.locator('#scene [data-food="tinola"] [data-ingredient="papaya"]').count()>0
        if recipe=='pinakbet':assert page.locator('#scene [data-food="pinakbet"] [data-ingredient="squash"]').count()>0
        capture_dish(recipe)
    run_new('torta','Diligan ang talong','Anihin ang talong','Ihawin ang buong talong','Palamigin ang inihaw na talong','Batihin ang itlog','Ayusin ang apoy','Baliktarin ang bawat torta','Ihain ang torta',19,True)
    run_new('tinola','Diligan ang sangkap','Anihin ang sangkap','Hugasan ang papaya at dahon','Hiwain ang papaya','Igisa ang luya at manok','Idagdag ang sabaw at gulay','Pakuluan ang tinola','Ihain ang tinola',22)
    run_new('pinakbet','Diligan ang pinakbet','Anihin ang pinakbet','Hugasan ang gulay para sa pinakbet','Hiwain ang kalabasa','Igisa ang bawang at kamatis','Ilagay ang gulay at bagoong','Haluin ang pinakbet','Ihain ang pinakbet',22)
    page.locator('#menu').click();page.locator('#start').click();gather()
    gesture([(132,110),(210,110),(400,110),(590,110)]);wait_step('Ani na!')
    for _ in range(5):swipe((210,236),(210,325))
    for x in (210,400,590):swipe((x,236),(x,145))
    wait_step('Balatan ang bawang')
    for x in (245,400,555):swipe((x-35,245),(x+45,245))
    wait_step('Hiwain ang bawang')
    for x in (280,360,440,520):swipe((x,165),(x,275))
    wait_step('Ilagay ang bawang at manok')
    swipe((118,175),(540,215));swipe((118,275),(540,215))
    wait_step('Timplahan ang adobo')
    for y in (155,229,303):swipe((125,y),(540,215))
    adjust_heat(wrong_first=True);wait_step('Pakuluan at haluin')
    gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
    wait_step('Ihain na!');swipe((230,215),(600,211));wait_step('Masarap! ★★☆')
    assert page.locator('[data-meal-reaction="encouraged"]').count()==1
    assert page.locator('#quality').inner_text()=='Accuracy: 79% · 6 retry attempts'
    assert page.evaluate("localStorage.getItem('luto-best-quality')")=='100'
    page.locator('#backmap').click()
    assert page.locator('.map-progress').inner_text()=='5/19 dishes cooked'
    page.locator('#book').click()
    assert page.locator('[data-collected="true"]').count()==5
    assert page.locator('#book-count').inner_text().startswith('5/19 collected')
    assert 'Sampalok' in page.locator('.recipe-entry').nth(1).inner_text() or 'sampalok' in page.locator('.recipe-entry').nth(1).inner_text()
    page.locator('#bookback').click()
    for id in ('start','sinigang','torta','tinola','pinakbet'):assert page.locator('#'+id).is_enabled()
    # Fullscreen recipe navigation must retain the global game controls.
    prior_viewport=page.viewport_size
    for w,h in [(360,800),(873,393),(1024,600)]:
        page.set_viewport_size({'width':w,'height':h})
        for control in ('hint','sound','music','menu'):
            box=page.locator('#'+control).bounding_box()
            assert box and box['x']>=0 and box['y']>=0 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1,(control,w,h,box)
    page.set_viewport_size(prior_viewport)
    page.locator('#hint').click();assert page.locator('#hint').get_attribute('aria-pressed')=='false'
    if not os.getenv('INJECT_HTML'):
        page.reload();enter_title()
        assert page.locator('#hint').get_attribute('aria-pressed')=='false'
        assert page.locator('#sound').get_attribute('aria-pressed')=='false'
        assert page.locator('.map-progress').inner_text()=='5/19 dishes cooked'
    # Full gesture-level completion for the five added dishes.
    page.locator('#menu').click()
    page.locator('#tools').click()
    assert page.locator('[data-utensil="ladle"]').is_enabled()
    assert page.locator('[data-utensil="spatula"]').is_disabled()
    page.locator('[data-utensil="ladle"]').click()
    assert page.evaluate("localStorage.getItem('luto-utensil')")=='ladle'
    page.locator('#toolback').click()
    new_actions=ROOT/'gameplay-preview'/'new-actions';new_actions.mkdir(parents=True,exist_ok=True)
    def play_added(id, already_started=False):
        if not already_started:
            page.locator('#menu').click()
            page.locator('#'+id).click();gather()
        data=page.evaluate("steps.map(s=>({name:s.name,type:s.type,count:s.count}))")
        seen=set()
        for s in data:
            wait_step(s['name'])
            loc=page.locator('#location').inner_text()
            if not already_started and loc not in seen:
                moodshot(id,loc);seen.add(loc)
            kind=s['type']
            if not already_started and kind in ('shave','layer','milk','top','squeeze','marinate','grill','baste','grind','mince','mold','cheese','press','fritter','shred','leafFill','leafFold'):
                page.screenshot(path=str(new_actions/(id+'-'+kind+'.png')))
            if kind=='water':gesture([(132,110),(210,110),(400,110),(590,110)])
            elif kind in ('harvest','fry','roast'):
                for i,x in enumerate((210,400,590)):
                    swipe((x,236),(x,145))
                    if kind=='fry' and i==0:
                        assert page.locator('[data-roll-state="golden"]').count()==1
                        assert page.locator('[data-roll-state="raw"]').count()==2
                        if id=='turon' and not already_started:
                            assert page.locator('#scene [data-cooking-fx="oil"]').count()==1
                            page.screenshot(path=str(cooking_fx/'turon-frying.png'))
                            page.screenshot(path=str(immersion/'turon-oil.png'))
            elif kind=='peel':
                for x in (245,400,555):swipe((x-35,245),(x+45,245))
            elif kind=='wrap':
                for x in (245,400,555):swipe((x,245),(x,155))
            elif kind=='crack':
                assert page.locator('[data-egg-state="whole"]').count()==3
                for i,x in enumerate((245,400,555)):
                    swipe((x,165),(x,275))
                    if i==0:
                        assert page.locator('[data-egg-state="cracked"]').count()==1
                        assert page.locator('[data-egg-state="whole"]').count()==2
                        if id=='flan' and not already_started:page.screenshot(path=str(cooking_fx/'egg-cracking.png'))
            elif kind=='chop':
                check_cut({'adobo':'garlic','sinigang':'tomato','tinola':'papaya','pinakbet':'squash','lumpia':'carrot','pancit':'carrot','monggo':'tomato','bicol':'chili','binignit':'sweet-potato','ukoy':'sweet-potato'}[id],id+'-cut')
            elif kind in ('add','fill'):
                swipe((118,175),(540,215));swipe((118,275),(540,215))
            elif kind=='season':
                for y in (155,229,303):swipe((125,y),(540,215))
            elif kind=='heat':adjust_heat()
            elif kind in ('stir','mix','caramel'):
                gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
            elif kind=='shave':
                for _ in range(3):swipe((300,200),(500,200))
            elif kind in ('layer','top'):
                for y in (155,229,303):swipe((125,y),(540,226))
            elif kind=='milk':swipe((125,229),(540,226))
            elif kind=='squeeze':
                for x in (245,400,555):swipe((x-45,220),(x+20,220))
            elif kind in ('marinate','baste'):
                for x in (210,400,590):swipe((x-44,223),(x+44,223))
            elif kind=='grill':
                for x in (210,400,590):swipe((x,236),(x,145))
            elif kind=='grind':
                for _ in range(3):swipe((400,165),(400,250))
            elif kind=='mince':
                for x in (280,360,440,520):swipe((x,165),(x,275))
            elif kind in ('mold','cheese'):
                for x in (245,400,555):swipe((125,150),(x,220))
            elif kind=='press':
                for x in (210,400,590):swipe((x,165),(x,255))
            elif kind in ('fritter','leafFold'):
                for x in (210,400,590):swipe((x,236),(x,145))
            elif kind=='shred':
                for x in (210,400,590):swipe((x-44,220),(x+44,220))
            elif kind=='leafFill':
                for y in (175,275):swipe((118,y),(540,215))
            elif kind=='prepTortaCool':
                for x in (210,400,590):swipe((x,150),(x,245))
            elif kind=='prepFlatten':
                for x in (210,400,590):swipe((x,177),(x,249))
            elif kind=='prepEgg':
                for x in (105,145,185):swipe((x,210),(440,230))
            elif kind=='prepWhisk':
                for _ in range(4):swipe((335,219),(465,219))
            elif kind=='prepAuthentic':
                for i in range(s['count']):swipe((172,156+i*74),(540,223))
            elif kind=='prepCoat':
                for x in (108,160,212):swipe((x,210),(540,215))
            elif kind=='prepTortaLoad':
                for x in (210,400,590):swipe((x,135),(x,220))
            elif kind=='flip':
                for x in (210,400,590):swipe((x,240),(x,140))
            elif kind=='steam':swipe((400,90),(400,180))
            elif kind=='serve':swipe((230,215),(600,211))
            else:raise AssertionError(kind)
        wait_step('Masarap! ★★★')
        assert page.locator('#quality').inner_text()=='Accuracy: 100% · 0 retry attempts'
        assert page.evaluate("(id)=>localStorage.getItem(recipes[id].key)",id)==str(page.evaluate('recipes[recipe].steps.reduce((n,t)=>n+t.count,0)') if id=='torta' else sum(s['count'] for s in data))
        if id=='binignit':
            for name in ('sweet-potato','ube','banana','jackfruit'):
                assert page.locator('#scene [data-food="binignit"] [data-ingredient="'+name+'"]').count()>0
            assert page.locator('#scene [data-food="binignit"] [data-ingredient="squash"]').count()==0
        if not already_started:capture_dish(id)
    for id in ('turon','lumpia','pancit','monggo','flan','bicol','binignit','halo','inasal','sisig','kare','puto','ukoy','pastil'):play_added(id)
    page.locator('#backmap').click()
    assert page.locator('.map-progress').inner_text()=='19/19 dishes cooked'
    page.locator('#book').click()
    assert page.locator('[data-collected="true"]').count()==19
    page.locator('#bookback').click()
    page.locator('#tools').click()
    assert page.locator('[data-utensil="spatula"]').is_enabled()
    page.locator('[data-utensil="spatula"]').click()
    assert page.evaluate("localStorage.getItem('luto-utensil')")=='spatula'
    if not os.getenv('INJECT_HTML'):
        page.reload();enter_title()
        assert page.evaluate("utensil")=='spatula'
        assert page.locator('.map-progress').inner_text()=='19/19 dishes cooked'
    page.locator('#menu').click()
    page.locator('#decor').click()
    assert page.locator('[data-theme="fiesta"]').is_enabled()
    page.locator('[data-theme="fiesta"]').click()
    page.locator('[data-garden="festival"]').click()
    assert page.evaluate("theme")=='fiesta'
    assert page.evaluate("gardenSkin")=='festival'
    page.locator('#decorback').click()
    page.locator('#challenge').click()
    page.locator('#start').click();gather()
    assert page.locator('#clock').is_visible()
    assert page.locator('.guide').count()==0
    # Force elapsed time past the target; completing remains possible.
    page.evaluate('runStart-=121000;updateClock()')
    assert page.locator('#clock').inner_text()=='0:00'
    play_added('adobo',True)
    assert page.locator('#challenge-result').get_attribute('data-passed')=='false'
    assert page.locator('#clock').is_hidden()
    page.locator('#backmap').click()
    page.locator('#daily').click()
    assert 'Today' in page.locator('#daily-status').inner_text()
    daily=page.evaluate('dailyPlan().id')
    page.locator('#daily-start').click();gather()
    play_added(daily,True)
    assert page.locator('#challenge-result').get_attribute('data-passed')=='true'
    assert page.evaluate('dailyWins()')==1
    page.locator('#replay').click()
    play_added(daily,True)
    assert page.evaluate('dailyWins()')==1
    page.locator('#backmap').click()
    page.locator('#daily').click()
    assert page.locator('#daily-status').inner_text()=='Completed today'
    page.locator('#daily-back').click()
    if not os.getenv('INJECT_HTML'):
        page.reload();enter_title()
        assert page.evaluate('theme')=='fiesta'
        assert page.evaluate('gardenSkin')=='festival'
        assert page.evaluate('dailyWins()')==1
    page.locator('#menu').click()
    for width,height in [(720,360),(960,432),(1280,720)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate('document.documentElement.scrollHeight <= innerHeight+1')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        for control in ('start','daily','family','events','legacy','book','tools','decor'):
            assert page.locator('#'+control).is_visible()
    assert len(list(preview.glob('*.png')))==19
    assert page.evaluate("window.lutoBack()") is True
    assert page.locator('#title-play').is_visible()
    assert page.evaluate("window.lutoBack()") is False
    page.locator('#title-how').click()
    assert page.evaluate("window.lutoBack()") is True
    assert page.locator('#title-play').is_visible()
    enter_title()
    page.locator('#book').click()
    assert page.evaluate("window.lutoBack()") is True
    assert page.locator('#start').is_visible()
    page.locator('#start').click();gather()
    assert page.evaluate("window.lutoBack()") is True
    assert page.locator('#start').is_visible()
    assert len(list(moods.glob('*.png')))==35
    assert len(set(page.evaluate('Object.values(atmospheres).map(x=>x[0])')))==19
    assert page.evaluate('growthFrame')==0
    # Cancelling another pointer must not cancel the active watering gesture.
    page.locator('#relax').click()
    # Difficulty selection must not overwrite the explicitly chosen preparation mode.
    assert page.locator('#detailed-prep').get_attribute('aria-pressed')=='false'
    page.locator('#start').click();gather()
    assert page.evaluate("steps[step].type==='water'")
    page.mouse.move(*coord(132,110));page.mouse.down()
    assert page.evaluate('active!==null')
    page.evaluate("scene.dispatchEvent(new PointerEvent('pointercancel',{pointerId:999,bubbles:true}))")
    assert page.evaluate('active!==null')
    page.mouse.move(*coord(210,110));page.mouse.up()
    assert page.evaluate('plantedAt[0]!==null')
    # Back during an active growth frame must cancel the old run and reset seeds on replay.
    assert page.evaluate('window.lutoBack()') is True
    assert page.evaluate('growthFrame===0 && motionFrame===0 && active===null')
    page.locator('#start').click();gather()
    assert page.locator('[data-growth="seed"]').count()==3
    page.locator('#menu').click()
    assert page.evaluate('growthFrame===0 && motionFrame===0 && active===null')
    # Recipe-specific vessel and pre-cook art checks, without changing score or progression.
    assert page.evaluate("(()=>{let old=recipe;recipe='flan';let v=partialPan(540,215,'add').includes('data-vessel=\"mixing-bowl\"');recipe=old;return v})()")
    assert page.evaluate("(()=>{let old=recipe;recipe='lumpia';let v=partialPan(540,215,'add').includes('data-vessel=\"mixing-bowl\"');recipe=old;return v})()")
    assert len(list(new_actions.glob('*.png')))==18
    # Full optional request playthrough, repeat and save persistence.
    family_preview=ROOT/'gameplay-preview'/'family';family_preview.mkdir(parents=True,exist_ok=True)
    page.locator('#family').click()
    assert page.locator('[data-request-person]').count()==19
    page.screenshot(path=str(family_preview/'01-family-table.png'))
    page.locator('[data-request-person="inay"][data-request-recipe="adobo"]').click();gather()
    assert page.locator('#clock').is_hidden()
    assert page.evaluate("runRequest.person==='inay' && runRequest.id==='adobo'")
    play_added('adobo',True)
    assert page.locator('#family-result').get_attribute('data-new-memory')=='true'
    assert page.locator('#family-result [data-character-mood="joy"]').count()==1
    page.screenshot(path=str(cast_shots/'family-reaction.png'))
    assert page.evaluate('memoryCount()')==1
    assert page.locator('#scene .family-table').count()==1
    page.screenshot(path=str(family_preview/'02-inay-meal.png'))
    page.locator('#replay').click()
    play_added('adobo',True)
    assert page.locator('#family-result').get_attribute('data-new-memory')=='false'
    assert page.evaluate('memoryCount()')==1
    page.locator('#backmap').click()
    page.locator('#family').click()
    page.locator('[data-request-person="bunso"][data-request-recipe="halo"]').click();gather()
    play_added('halo',True)
    assert page.locator('#family-result').get_attribute('data-new-memory')=='true'
    assert page.evaluate('memoryCount()')==2
    page.screenshot(path=str(family_preview/'03-bunso-meal.png'))
    page.locator('#backmap').click()
    if not os.getenv('INJECT_HTML'):page.reload();enter_title()
    assert page.evaluate('memoryCount()')==2
    page.locator('#family').click()
    assert page.locator('#family-count').inner_text().startswith('2/19 meal memories')
    page.locator('[data-request-person="lola"][data-request-recipe="kare"]').click();gather()
    page.locator('#menu').click()
    assert page.evaluate('memoryCount()')==2
    assert page.evaluate('runRequest===null && selectedRequest===null')
    page.locator('#start').click();gather()
    assert page.evaluate('runRequest===null')
    page.locator('#menu').click()
    # Two real completed meal memories unlock the first garden and kitchen reward.
    home_preview=ROOT/'gameplay-preview'/'home';home_preview.mkdir(parents=True,exist_ok=True)
    page.locator('#decor').click()
    page.locator('#home-upgrades').click()
    assert page.locator('#home-progress').inner_text().startswith('2/19 meal memories')
    assert page.locator('[data-home-choice="herbs"]').is_enabled()
    assert page.locator('[data-home-choice="ceramics"]').is_enabled()
    assert page.locator('[data-home-choice="orchard"]').is_disabled()
    assert page.evaluate("equipHome('garden','orchard')") is False
    assert page.evaluate("equipHome('kitchen','herbs')") is False
    page.locator('[data-home-choice="herbs"]').click()
    page.locator('[data-home-choice="ceramics"]').click()
    assert page.evaluate("homeChoice('garden')==='herbs' && homeChoice('kitchen')==='ceramics'")
    page.screenshot(path=str(home_preview/'01-home-upgrades.png'))
    page.locator('#home-back').click()
    page.locator('#decorback').click()
    page.locator('#start').click();gather()
    assert page.locator('#scene [data-home-slot="garden"][data-home-decor="herbs"]').count()==1
    page.screenshot(path=str(home_preview/'02-upgraded-garden.png'))
    gesture([(132,110),(210,110),(400,110),(590,110)])
    wait_step('Ani na!')
    for x in (210,400,590):swipe((x,236),(x,145))
    wait_step('Balatan ang bawang')
    assert page.locator('#scene [data-home-slot="kitchen"][data-home-decor="ceramics"]').count()==1
    page.screenshot(path=str(home_preview/'03-upgraded-kitchen.png'))
    page.locator('#menu').click()
    if not os.getenv('INJECT_HTML'):page.reload();enter_title()
    assert page.evaluate("homeChoice('garden')==='herbs' && homeChoice('kitchen')==='ceramics'")
    # Fixture high-memory profiles for later cosmetic milestones (not real earned rewards).
    real_memories=page.evaluate("JSON.stringify(familyRecords)")
    page.evaluate("Object.entries(family).forEach(([p,f])=>f.favorites.forEach(id=>familyRecords[requestKey(p,id)]=true))")
    for slot,id in [('garden','trellis'),('garden','orchard'),('kitchen','window'),('kitchen','heirloom')]:
        assert page.evaluate("([slot,id])=>equipHome(slot,id)",[slot,id])
        assert page.evaluate("([slot,id])=>homeChoice(slot)===id",[slot,id])
        page.locator('#start').click();gather()
        if slot=='kitchen':
            gesture([(132,110),(210,110),(400,110),(590,110)])
            wait_step('Ani na!')
            for x in (210,400,590):swipe((x,236),(x,145))
            wait_step('Balatan ang bawang')
        assert page.locator('#scene [data-home-decor="'+id+'"]').count()==1
        page.screenshot(path=str(home_preview/('fixture-'+id+'.png')))
        page.locator('#menu').click()
    assert page.evaluate("equipHome('garden','classic')")
    assert page.evaluate("homeChoice('garden')")== 'classic'
    page.evaluate("(raw)=>{familyRecords=JSON.parse(raw)}",real_memories)
    assert page.evaluate("memoryCount()") == 2
    # Real multi-dish celebration, persistence, replay and no family-memory cross-credit.
    event_preview=ROOT/'gameplay-preview'/'celebrations';event_preview.mkdir(parents=True,exist_ok=True)
    page.locator('#events').click()
    assert page.locator('.event-card').count()==6
    assert page.locator('#event-count').inner_text().startswith('0/6 celebrations complete')
    page.screenshot(path=str(event_preview/'01-celebration-menu.png'))
    before=page.evaluate('memoryCount()')
    for i,dish in enumerate(('adobo','tinola','pinakbet')):
        page.locator('[data-event-id="sunday"][data-event-dish="'+dish+'"]').click();gather()
        assert page.locator('#clock').is_hidden()
        assert page.locator('#scene [data-celebration-art="sunday"]').count()==1
        play_added(dish,True)
        assert page.locator('#event-result').get_attribute('data-new-dish')=='true'
        assert page.evaluate('eventProgress("sunday")')==i+1
        assert page.locator('#event-result').get_attribute('data-complete')==('true' if i==2 else 'false')
        assert page.locator('#family-result').count()==0
        if i==2:page.screenshot(path=str(event_preview/'02-sunday-complete.png'))
        page.locator('#backmap').click()
    assert page.evaluate('eventCount()')==1
    assert page.evaluate('memoryCount()')==before
    page.locator('[data-event-id="sunday"][data-event-dish="adobo"]').click();gather()
    play_added('adobo',True)
    assert page.locator('#event-result').get_attribute('data-new-dish')=='false'
    assert page.evaluate('eventCount()')==1
    page.locator('#backmap').click()
    page.locator('[data-event-id="noche"][data-event-dish="adobo"]').click();gather()
    assert page.locator('#scene [data-celebration-art="noche"]').count()==1
    page.screenshot(path=str(event_preview/'03-noche-buena.png'))
    page.locator('#menu').click()
    assert page.evaluate('eventProgress("noche")')==0
    assert page.evaluate('runEvent===null && chosenEvent===null')
    if not os.getenv('INJECT_HTML'):page.reload();enter_title()
    assert page.evaluate('eventCount()')==1
    page.locator('#events').click()
    assert page.locator('#event-count').inner_text().startswith('1/6 celebrations complete')
    page.locator('#events-back').click()
    page.locator('#start').click();gather()
    assert page.locator('#scene [data-celebration-art]').count()==0
    page.locator('#menu').click()
    # Story uses actual completed dishes, memories and events, then explicit later milestone fixtures.
    legacy_preview=ROOT/'gameplay-preview'/'legacy';legacy_preview.mkdir(parents=True,exist_ok=True)
    page.locator('#legacy').click()
    assert page.locator('[data-chapter]').count()==6
    assert page.locator('[data-chapter="1"]').is_disabled()
    assert page.evaluate('advanceLegacy(5)') is False
    page.screenshot(path=str(legacy_preview/'01-story-map.png'))
    for i in (0,1):
        page.locator('[data-chapter="'+str(i)+'"]').click()
        assert page.locator('#legacy-continue').is_enabled()
        page.locator('#legacy-continue').click()
        assert page.evaluate('legacyStage')==i+1
        page.locator('#legacy-chapter-back').click()
    page.locator('[data-chapter="2"]').click()
    assert page.locator('#legacy-continue').is_disabled()
    page.screenshot(path=str(legacy_preview/'02-chapter-goals.png'))
    page.locator('#legacy-chapter-back').click()
    page.locator('#legacy-collections').click()
    assert page.locator('[data-collection-dish]').count()==19
    assert page.locator('[data-collection-dish][data-collected="true"]').count()==19
    page.screenshot(path=str(legacy_preview/'03-collections.png'))
    page.locator('#collections-back').click()
    # Later requirements are fixture-backed, so the test does not claim that
    # all six events and all memories have been played by hand.
    page.evaluate("Object.entries(family).forEach(([p,f])=>f.favorites.forEach(id=>familyRecords[requestKey(p,id)]=true));celebrations.noche.dishes.forEach(id=>eventRecords['noche:'+id]=true);putSave('luto-family-memories',familyRecords);putSave('luto-celebrations',eventRecords)")
    for i in (2,3,4):
        page.locator('[data-chapter="'+str(i)+'"]').click()
        assert page.locator('#legacy-continue').is_enabled()
        page.locator('#legacy-continue').click()
        assert page.evaluate('legacyStage')==i+1
        page.locator('#legacy-chapter-back').click()
    if not os.getenv('INJECT_HTML'):
        page.reload();enter_title()
        assert page.evaluate('legacyStage')==5
        page.locator('#legacy').click()
    page.locator('[data-chapter="5"]').click()
    page.locator('#legacy-continue').click();gather()
    assert page.evaluate('runLegacy') is True
    assert page.locator('#clock').is_hidden()
    page.locator('#menu').click()
    assert page.evaluate('legacyStage')==5
    assert page.evaluate('runLegacy===false && chosenLegacy===false')
    page.locator('#legacy').click()
    page.locator('[data-chapter="5"]').click()
    page.locator('#legacy-continue').click();gather()
    play_added('adobo',True)
    assert page.locator('#legacy-result').count()==1
    assert page.locator('#scene .legacy-finale-table [data-family-character]').count()==6
    page.screenshot(path=str(cast_shots/'legacy-family-table.png'))
    assert page.evaluate('legacyDone()') is True
    page.screenshot(path=str(legacy_preview/'04-family-finale.png'))
    page.locator('#backmap').click()
    assert page.locator('#legacy-ending').is_visible()
    page.screenshot(path=str(legacy_preview/'05-epilogue.png'))
    page.locator('#legacy-freecook').click()
    if not os.getenv('INJECT_HTML'):page.reload();enter_title()
    assert page.evaluate('legacyDone()') is True
    page.locator('#start').click();gather()
    assert page.evaluate('runLegacy') is False
    gesture([(132,110),(210,110),(400,110),(590,110)])
    wait_step('Ani na!')
    for x in (210,400,590):swipe((x,236),(x,145))
    wait_step('Balatan ang bawang')
    assert page.locator('#scene [data-legacy-keepsake="true"]').count()==1
    page.locator('#menu').click()
    # Release QA: invalid IDs cannot become unlocked; no duplicate family member at the table.
    assert page.evaluate("unlocked('missing')===false && unlocked('__proto__')===false")
    assert page.evaluate("legacyReady(1.5)===false")
    assert page.evaluate("familyTableArt('inay',100).split('data-family-character=\\\"inay\\\"').length-1")==1
    page.set_viewport_size({'width':720,'height':360})
    page.locator('#legacy').click()
    page.locator('[data-chapter="5"]').click()
    page.locator('#legacy-replay').click();gather()
    assert page.evaluate('runLegacy && legacyDone()')
    play_added('adobo',True)
    assert page.locator('#legacy-result').get_attribute('data-replay')=='true'
    assert page.locator('#scene .legacy-finale-table [data-family-character]').count()==6
    assert page.locator('#panel').evaluate("el=>el.getBoundingClientRect().height<=el.parentElement.clientHeight")
    page.locator('#backmap').click()
    assert page.locator('#legacy-ending').is_visible()
    page.locator('#legacy-freecook').click()
    assert page.evaluate('legacyDone()')
    page.locator('#events').click()
    page.locator('#events-back').click()
    assert page.locator('#panel').evaluate('el=>el.scrollTop')==0
    # Every recipe has an explicit non-garden supply plan and legitimate sources.
    assert page.evaluate("order.every(id=>supplyPlans[id]?.length && supplyPlans[id].every(row=>row[1].split('/').every(z=>sourceInfo[z]) && row[2]>=0))")
    page.locator('#title-home').click()
    assert page.locator('#title-play').is_visible()
    enter_title()
    # Cooking lessons do not mint personal income. Earn savings by harvesting a real garden crop.
    assert page.evaluate('household.coins === 0')
    page.locator('#household').click()
    page.locator('#open-garden').click()
    page.locator('[data-plot="0"]').click()
    page.locator('[data-plot="0"]').click()
    page.locator('.home-plot[data-plot-stage="ready"]').first.wait_for(timeout=15000)
    page.locator('[data-plot="0"]').click()
    assert page.evaluate('household.coins === 8')
    page.locator('#garden-back').click()
    # Actual feed/collect, earned savings, storage purchase and cancel-safe use.
    page.locator('[data-house-zone="farm"]').click()
    for _ in range(3): page.locator('#feed-hen').click()
    assert page.locator('#collect-egg').is_enabled()
    page.locator('#collect-egg').click()
    assert page.evaluate('household.stock.Itlog===1 && household.feed===0')
    assert page.locator('#collect-egg').is_disabled()
    page.locator('[data-house-zone="store"]').click()
    coins=page.evaluate('household.coins')
    page.locator('[data-house-buy="Laurel"]').click()
    assert page.evaluate('household.stock.Laurel===1 && household.coins=== '+str(coins-5))
    page.locator('#house-back').click()
    if not os.getenv('INJECT_HTML'): page.reload();enter_title()
    assert page.evaluate('household.stock.Itlog===1 && household.stock.Laurel===1')
    page.locator('#start').click()
    page.locator('[data-pantry-use="2"]').click()
    assert page.evaluate('basket.has(2) && spent===0 && household.stock.Laurel===1')
    page.locator('#gather-back').click()
    assert page.evaluate('household.stock.Laurel===1')
    page.locator('#start').click()
    page.locator('[data-pantry-use="2"]').click()
    page.locator('[data-source="farm"]').click()
    page.locator('[data-supply="0"]').click()
    page.locator('[data-source="store"]').click()
    page.locator('[data-supply="1"]').click()
    page.locator('#gather-start').click()
    assert page.evaluate('started && household.stock.Laurel===0 && household.stock.Itlog===1')
    page.locator('#menu').click()
    # Persistent garden: real planting, watering, growth stages, restart and one harvest.
    page.locator('#household').click()
    page.locator('#open-garden').click()
    plot=page.locator('.home-plot').first
    assert plot.get_attribute('data-plot-stage')=='empty'
    page.locator('[data-plot="0"]').click()
    assert plot.get_attribute('data-plot-stage')=='seed'
    page.locator('[data-plot="0"]').click()
    assert plot.get_attribute('data-plot-stage')=='watered'
    assert page.locator('[data-plot="0"]').is_disabled()
    # Use native DOM locator waits instead of eval-based polling (blocked by release CSP).
    page.locator('.home-plot[data-plot-stage="sprout"]').first.wait_for(timeout=10000)
    assert page.evaluate("homeCropStage(0)==='sprout'")
    page.screenshot(path=str(moods/'home-garden-sprout.png'))
    page.locator('#garden-back').click()
    page.locator('#house-back').click()
    if not os.getenv('INJECT_HTML'): page.reload();enter_title()
    page.locator('#household').click()
    page.locator('#open-garden').click()
    page.locator('.home-plot[data-plot-stage="ready"]').first.wait_for(timeout=15000)
    assert page.evaluate("homeCropStage(0)==='ready'")
    assert plot.locator('[data-botanical-kind="fruiting"][data-crop-type="0"][data-produce-visible="true"]').count()==1
    page.screenshot(path=str(moods/'home-garden-ready.png'))
    page.screenshot(path=str(farm_art/'home-tomato-ready.png'))
    coins=page.evaluate('household.coins')
    page.locator('[data-plot="0"]').click()
    assert page.evaluate('household.coins=== '+str(min(9999,coins+8)))
    assert plot.get_attribute('data-plot-stage')=='empty'
    page.locator('#garden-back').click()
    page.locator('#house-back').click()
    # Living home: real entry and conversations, deterministic time transitions.
    page.locator('#living-home-link').click()
    assert page.locator('.living-home-art [data-environment-prop="nipa-house"]').count()==1
    assert page.locator('.living-home-art [data-environment-prop="bamboo-fence"]').count()==1
    assert page.locator('.home-layout .home-conversation').count()==1
    assert page.locator('.instruction').is_hidden()
    page.screenshot(path=str(ui_art/'living-home.png'))
    old_size=page.viewport_size
    for width,height in [(720,360),(960,432),(360,720)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        page.locator('#home-dialogue').scroll_into_view_if_needed()
        assert page.locator('#home-dialogue').evaluate("e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1}")
        page.screenshot(path=str(ui_art/('home-'+str(width)+'x'+str(height)+'.png')))
    page.set_viewport_size(old_size)
    page.locator('#panel').evaluate("e=>e.scrollTop=0")
    page.screenshot(path=str(art/'living-home.png'))
    page.screenshot(path=str(env_art/'living-home.png'))
    assert page.locator('[data-home-person]').count()==6
    page.locator('[data-home-person="lola"]').click()
    assert page.locator('#home-dialogue').inner_text().startswith('Lola:')
    assert page.locator('[data-home-person="lola"] [data-character-mood="talk"]').count()==1
    page.screenshot(path=str(cast_shots/'lola-dialogue.png'))
    assert page.locator('[data-home-person="lola"]').get_attribute('aria-pressed')=='true'
    page.evaluate("homeEpoch=Date.now()-homeDayMs/4-1000;refreshHome()")
    assert page.locator('#living-home').get_attribute('data-period')=='Afternoon'
    page.evaluate("homeEpoch=Date.now()-homeDayMs*.75-1000;refreshHome()")
    assert page.locator('#living-home').get_attribute('data-period')=='Night'
    living=ROOT/'gameplay-preview'/'living-home';living.mkdir(parents=True,exist_ok=True)
    page.screenshot(path=str(living/'night.png'))
    page.screenshot(path=str(env_art/'home-night.png'))
    page.evaluate("homeEpoch=Date.now()-homeDayMs-1000;refreshHome()")
    assert page.locator('#living-home').get_attribute('data-weather')=='rain'
    page.screenshot(path=str(living/'rain.png'))
    page.screenshot(path=str(env_art/'home-rain.png'))
    page.evaluate("putSave('luto-home-clock-v1',homeEpoch)")
    page.locator('#home-farm').click()
    assert page.evaluate('homePulse===0')
    page.locator('#house-back').click()
    if not os.getenv('INJECT_HTML'):page.reload();enter_title()
    page.locator('#living-home-link').click()
    assert page.locator('#living-home').get_attribute('data-weather')=='rain'
    page.locator('#home-cook').click()
    assert page.evaluate('homePulse===0')
    assert page.locator('#start').is_enabled()
    # Offline assurance: all gameplay assets are embedded; external connection blocked.
    assert page.locator('meta[http-equiv="Content-Security-Policy"]').count()==1
    attempted=[]
    page.on('request',lambda req:attempted.append(req.url) if not req.url.startswith(URL.rsplit('/',1)[0]) else None)
    assert page.evaluate("async()=>{try{await fetch('https://example.invalid/luto');return false}catch{return true}}")
    assert not attempted,attempted
    page.context.set_offline(True)
    page.locator('#living-home-link').click()
    page.locator('#home-cook').click()
    page.locator('#start').click();gather()
    wait_step('Diligan ang bawang')
    gesture([(132,110),(210,110),(400,110),(590,110)])
    wait_step('Ani na!')
    page.locator('#menu').click()
    page.context.set_offline(False)
    assert not errors,errors
    print('PASS: complete recipe, invalid input, guidance, replay, score storage, responsive widths, emulated touch watering, no JavaScript errors')
    browser.close()
