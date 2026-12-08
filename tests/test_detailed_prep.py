from pathlib import Path
import math
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'gameplay-preview'/'detailed-prep'
out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'app/src/main/assets')))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
    page.locator('#title-play').click()
    assert page.locator('#detailed-prep').get_attribute('aria-pressed')=='true'
    assert page.locator('#journey-authentic').get_attribute('aria-pressed')=='true'
    # Continue the established legacy gesture regression; complete measured path is tested separately.
    page.locator('#journey-authentic').click()
    def coord(x,y):
        return page.locator('#scene').evaluate('(s,p)=>{let q=s.createSVGPoint();q.x=p[0];q.y=p[1];let r=q.matrixTransform(s.getScreenCTM());return [r.x,r.y]}',[x,y])
    def gesture(points):
        page.mouse.move(*coord(*points[0]));page.mouse.down()
        for q in points[1:]:page.mouse.move(*coord(*q),steps=2)
        page.mouse.up()
    def swipe(a,b):gesture([a,b])
    def checked_pour(a,b,name):
        assert page.locator('[data-transfer-source="filled"]').count()==1
        page.mouse.move(*coord(*a));page.mouse.down()
        page.mouse.move(*coord(*b),steps=6)
        assert page.locator('[data-transfer-stream="true"]').count()>=1
        assert page.locator('[data-fill-level="0.48"]').count()==1
        shot(name+'-pouring')
        page.mouse.up()
        assert page.locator('[data-transfer-source="empty"]').count()==1
        assert page.locator('[data-transfer-target="filled"]').count()==1
    full=False
    def natural_cut(g,n):
        a,z=g['start'],g['end']
        dx,dy=z[0]-a[0],z[1]-a[1]
        length=math.hypot(dx,dy)
        ux,uy=dx/length,dy/length
        vx,vy=uy,-ux
        start=(a[0]-ux*12+vx*24,a[1]-uy*12+vy*24)
        end=(z[0]+ux*10-vx*8,z[1]+uy*10-vy*8)
        return (end,start) if n%2 else (start,end)
    def guided_swipe(g,n):
        a,z=natural_cut(g,n) if full else (tuple(g['start']),tuple(g['end']))
        swipe(a,z)
    def shot(name):page.screenshot(path=str(out/(('full-' if full else '')+name+'.png')))
    def wait_next(old):
        try:
            from time import monotonic
            deadline=monotonic()+10
            while monotonic()<deadline:
                if page.evaluate("previous => completed || step === previous + 1",old):
                    break
                page.wait_for_timeout(60)
            else:
                raise AssertionError("Cooking stage did not finish")
        except Exception as exc:
            shot('failure-'+page.evaluate('recipe')+'-'+str(old))
            state=page.evaluate("({recipe,step,type:steps[step]?.type,done:[...done],pending:!!pending,score,mistakes,completed})")
            raise AssertionError(f"Step transition failed after {old}: {state}; JS errors: {errors}") from exc
    def launch(id,source='farm'):
        page.evaluate("order.forEach(id=>localStorage.setItem(recipes[id].key,'1'))") # unlock fixture only
        page.locator('#menu').click()
        page.locator('[data-recipe="'+id+'"]').click()
        page.evaluate("""source=>{for(const [i,row] of supplyList().entries()){let zones=row[1].split('/'),z=zones.includes(source)?source:zones[0];document.querySelector('[data-source="'+z+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()} }""",source)
        page.locator('#gather-start').click()
        assert page.locator('main').get_attribute('data-screen')=='cook'
    def ordinary(t):
        if t=='water':gesture([(132,110),(210,110),(400,110),(590,110)])
        elif t in ('harvest','roast','grill','fry'):
            for x in (210,400,590):swipe((x,236),(x,145))
        elif t=='grind':
            for _ in range(3):swipe((400,165),(400,250))
        elif t=='press':
            for x in (210,400,590):swipe((x,165),(x,255))
        elif t in ('fritter','leafFold'):
            for x in (210,400,590):swipe((x,236),(x,145))
        elif t=='wrap':
            for x in (245,400,555):swipe((x,245),(x,145))
        elif t=='shave':
            for _ in range(3):swipe((300,200),(500,200))
        elif t in ('layer','top'):
            for y in (155,229,303):swipe((125,y),(540,226))
        elif t=='milk':swipe((125,229),(540,226))
        elif t in ('mold','cheese'):
            for x in (245,400,555):swipe((125,150),(x,220))
        elif t=='peel':
            for x in (245,400,555):swipe((x-45,245),(x+40,245))
        elif t=='chop':
            for x in (280,360,440,520):swipe((x,165),(x,275))
        elif t in ('add','fill'):
            for y in ([175] if page.evaluate('steps[step].count')==1 else [175,275]):swipe((118,y),(540,215))
        elif t=='season':
            for y in (155,229,303):swipe((125,y),(540,215))
        elif t=='heat':
            current=page.evaluate('heat')
            target=page.evaluate('targetHeat()')
            # A correctly preheated stove must accept confirmation without a fake adjustment.
            swipe((200+4*current,298),(200+4*target,298))
            assert page.evaluate('done.has(0)'), 'Heat control did not accept target/confirmation'
        elif t in ('stir','mix','caramel'):
            gesture([(400+70*math.cos(i*math.pi/16),219+70*math.sin(i*math.pi/16)) for i in range(69)])
        elif t=='squeeze':
            for x in (245,400,555):swipe((x-45,220),(x+20,220))
        elif t in ('marinate','baste'):
            for x in (210,400,590):swipe((x-44,223),(x+44,223))
        elif t=='flip':
            for x in (210,400,590):swipe((x,245),(x,141))
        elif t=='steam':swipe((400,90),(400,180))
        elif t=='serve':swipe((230,215),(600,211))
        else:raise AssertionError(t)
    styles=set()
    for full in (False,True):
        page.evaluate('value=>{journeyAuthentic=value;savePref("journey-authentic-v1",value)}',full)
        for id in ('adobo','tinola','pancit','inasal','torta','flan','sinigang','bicol','pinakbet','turon','lumpia','monggo','binignit','halo','puto','sisig','kare','ukoy','pastil'):
            launch(id,'market' if id=='tinola' else 'farm')
            while not page.evaluate('completed'):
                t=page.evaluate('steps[step].type');old=page.evaluate('step')
                if t=='prepChicken':
                    swipe((180,212),(545,212))
                    assert page.locator('[data-ingredient="whole-chicken"]').count()>=1
                    shot(id+'-whole')
                elif t=='prepCut':
                    assert page.locator('#scene [data-chicken-body="whole"]').count()==1
                    assert page.locator('#scene [data-cut-part]').count()==0
                    for i,(x,y) in enumerate(page.evaluate('chickenPositions')):
                        swipe((x,y),(x,y+49))
                        assert page.evaluate('prepState.cut.length')==i+1
                        assert page.locator('#scene [data-cut-part]').count()==i+1
                        assert page.locator('#scene [data-attached-chicken]').count()==4-i
                        if i==0:shot(id+'-cut')
                elif t=='prepSort':
                    for i,part in enumerate(page.evaluate('chickenParts')):
                        use=page.evaluate('p=>usePart(recipe,p)',part)
                        swipe((150+i*125,143),(235 if use else 565,267))
                    assert page.evaluate('prepState.used.length+prepState.reserved.length')==5
                    assert page.evaluate("prepState.reserved.includes('back')")
                    shot(id+'-trays')
                elif t in ('prepEgg','prepSeparate'):
                    for i,x in enumerate((105,145,185)):
                        swipe((x,210),(440,230))
                        assert page.evaluate('prepState.shells')==i+1
                        if i==0:shot(id+'-egg')
                    assert page.evaluate('prepState.eggs===3' if t=='prepEgg' else 'prepState.yolks===3&&prepState.whites===3')
                elif t=='prepWhisk':
                    for _ in range(4):swipe((335,219),(465,219))
                    assert page.evaluate('prepState.whisk')==4
                    shot(id+'-whisked')
                elif t=='prepTortaCool':
                    for x in (210,400,590):swipe((x,150),(x,245))
                    shot(id+'-charred-cooling')
                elif t=='prepAuthentic':
                    if page.evaluate('!!steps[step].optional'):
                        assert page.locator('[data-taste-panel="ready"]').count()==1
                        swipe((340,165),(540,223))
                        assert page.evaluate('tasteSampled')
                        assert page.locator('[data-taste-panel="sampled"]').count()==1
                        for i in range(page.evaluate('steps[step].count')):
                            wanted=page.evaluate('i=>tasteChoice(recipe,steps[step].ingredients[i].id)',i)
                            swipe((172,156+i*74),(540,223) if wanted else (340,303))
                        assert page.evaluate('tasteQualityPenalty(recipe,steps,step,done,prepState.seasoningSkipped,tasteSampled)')==0
                    else:
                        if page.evaluate('!!flavorStage(recipe,steps[step])'):
                            assert page.locator('[data-flavor-dose="1"]').count()==1
                            swipe((384,197),(296,197))
                            assert page.locator('[data-flavor-dose="0.5"]').count()==1
                            swipe((296,197),(340,197))
                            assert page.locator('[data-flavor-dose="0.75"]').count()==1
                            assert page.evaluate('validFlavorDoses(flavorDoses)')
                            shot(id+'-flavor-dose')
                        for i in range(page.evaluate('steps[step].count')):swipe((172,156+i*74),(540,223))
                    shot(id+'-measured-'+str(old))
                elif t=='prepExtraCut':
                    count=page.evaluate('steps[step].count')
                    for i in range(count):
                        cut=page.evaluate('i=>extraCutEndpoint(steps[step],i)',i)
                        guided_swipe(cut,i)
                        assert page.evaluate('done.size')==i+1
                    shot(id+'-extra-cut-'+str(old))
                elif t=='prepAuthenticWait':swipe((400,132),(400,200))
                elif t=='prepTortaLoad':
                    for x in (210,400,590):swipe((x,135),(x,220))
                    shot(id+'-first-side')
                elif t=='prepCoat':
                    for x in (108,160,212):swipe((x,210),(540,215))
                    assert page.evaluate('prepState.coated')==3
                elif t=='prepStrain':
                    checked_pour((170,215),(555,184),id+'-strain')
                    assert page.evaluate('prepState.strained')
                    shot(id+'-strained')
                elif t=='prepProduce':
                    for i,x in enumerate((210,400,590)):
                        pattern=page.evaluate("(i)=>produceCutPattern(producePlan[recipe][i])",i)
                        for n in range(len(pattern)):
                            g=page.evaluate("([i,n])=>produceStrokeEndpoints(i,n)",[i,n])
                            guided_swipe(g,n)
                            assert page.evaluate("(i)=>prepState.produceStrokes[i]",i)==n+1
                            if n+1<len(pattern):
                                assert page.evaluate('prepState.produceCuts.length')==i
                                assert page.locator('[data-partial-piece]').count()>=2
                                if i==0 and n==0:shot(id+'-first-cut')
                        assert page.evaluate('prepState.produceCuts.length')==i+1
                    assert page.locator('[data-action-reveal="cut"]').count()==3
                    for i in range(3):
                        assert page.locator(f'[data-prep-cut-group="{i}"] [data-prep-piece]').count() >= 2
                    shot(id+'-produce-cuts')
                elif t=='prepVegSort':
                    for x in (210,400,590):swipe((x,156),(x,274))
                    assert page.evaluate('prepState.produceTrays.length')==3
                    shot(id+'-vegetable-trays')
                elif t=='prepPorkCut':
                    assert page.locator('#scene [data-pork-body="whole"]').count()==1
                    assert page.locator('#scene [data-separated-pork]').count()==0
                    shot(id+'-whole-pork')
                    for i,x in enumerate((190,330,470,610)):
                        if full:guided_swipe(page.evaluate("i=>cuttingGuide('prepPorkCut',i)",i),i)
                        else:swipe((x,190),(x,263))
                        assert page.evaluate('prepState.porkCuts.length')==i+1
                        assert page.locator('[data-separated-pork]').count()==i+1
                        assert page.locator('[data-attached-pork]').count()==3-i
                    shot(id+'-pork-cuts')
                elif t=='prepPorkSort':
                    for i,x in enumerate((190,330,470,610)):swipe((x,157),(565 if i==3 else 235,273))
                    assert page.evaluate('prepState.porkUsed.length===3 && prepState.porkReserved.length===1')
                    shot(id+'-pork-trays')
                elif t=='prepTamarind':
                    checked_pour((175,215),(555,181),id+'-tamarind')
                    assert page.evaluate('prepState.tamarind')
                    shot(id+'-strained-tamarind')
                elif t=='prepBananaCut':
                    for i,x in enumerate((210,400,590)):
                        if full:guided_swipe(page.evaluate("i=>cuttingGuide('prepBananaCut',i)",i),i)
                        else:swipe((x,195),(x,270))
                    assert page.evaluate('prepState.produceCuts.length')==3
                    assert page.locator('[data-prep-cut-group]').count()==3
                    for i in range(3):
                        assert page.locator(f'[data-prep-cut-group="{i}"] [data-prep-piece]').count()==2
                    shot(id+'-lengthwise-saba')
                elif t=='prepSugar':
                    for x in (120,195,270):swipe((x,171),(540,222))
                    assert page.evaluate('prepState.sugar.length')==3
                    shot(id+'-sugar-coated')
                elif t=='prepFillingMix':
                    for _ in range(4):swipe((335,219),(465,219))
                    assert page.evaluate('prepState.mixed')==4
                    shot(id+'-mixed-filling')
                elif t=='prepFillWrap':
                    for i,y in enumerate((166,214,262)):swipe((115,y),(300+i*180,221))
                    assert page.evaluate('prepState.filled.length')==3
                    shot(id+'-filled-wrappers')
                elif t=='prepSeal':
                    for x in (210,400,590):swipe((x-35,220),(x+40,220))
                    assert page.evaluate('prepState.sealed.length')==3
                    shot(id+'-sealed')
                elif t=='prepDrain':
                    for x in (105,200,295):swipe((x,180),(555,252))
                    assert page.evaluate('prepState.drained.length')==3
                    shot(id+'-drained')
                elif t=='prepBeanSort':
                    for x in (220,300,380):swipe((x,200),(620,229))
                    assert page.evaluate('prepState.beanRejects.length')==3
                    shot(id+'-sorted')
                elif t=='prepBeanRinse':
                    for _ in range(3):swipe((335,219),(465,219))
                    assert page.evaluate('prepState.beanRinses')==3
                    shot(id+'-rinsed')
                elif t in ('prepBeanSoak','prepBeanSoft'):
                    checked_pour((175,215),(555,240),id+'-'+t)
                    assert page.evaluate('prepState.beansSoaked' if t=='prepBeanSoak' else 'prepState.beansSoft')
                    shot(id+'-'+t)
                elif t=='prepRootPeel':
                    for x in (210,400,590):swipe((x-38,218),(x+40,218))
                    assert page.evaluate('prepState.peeledRoots.length')==3
                    shot(id+'-peeled')
                elif t=='prepSago':
                    checked_pour((175,215),(555,184),id+'-sago')
                    assert page.evaluate('prepState.sagoReady')
                    shot(id+'-drained-sago')
                elif t=='prepHaloTops':
                    for x in (210,400,590):swipe((x,150),(x,272))
                    assert page.evaluate('prepState.toppings.length')==3
                    shot(id+'-topping-cups')
                elif t=='prepMeasure':
                    for x in (225,575):swipe((x,154),(x,273))
                    assert page.evaluate('prepState.measured.length')==2
                    shot(id+'-measured')
                elif t=='prepUnmold':
                    for x in (105,200,295):swipe((x,180),(555,252))
                    assert page.evaluate('prepState.unmolded.length')==3
                    shot(id+'-cooling-rack')
                elif t in ('prepSisigMince','prepBeefCut'):
                    assert page.locator('#scene [data-ingredient-state="whole-cooked"]').count()==3
                    for x in (210,400,590):swipe((x,195),(x,270))
                    assert page.evaluate('prepState.mincedPork.length' if t=='prepSisigMince' else 'prepState.beefCuts.length')==3
                    shot(id+'-'+t)
                elif t=='prepJuice':
                    for x in (210,400,590):swipe((x-40,165),(x+40,165))
                    assert page.evaluate('prepState.juice.length')==3
                    shot(id+'-calamansi')
                elif t=='prepJuicePour':
                    swipe((175,215),(555,245))
                    assert page.evaluate('prepState.juiceAdded')
                    shot(id+'-juice-pour')
                elif t=='prepBlanch':
                    for x in (115,210,305):swipe((x,180),(555,245))
                    assert page.evaluate('prepState.blanched.length')==3
                    shot(id+'-blanched')
                elif t in ('prepPeanutMix','prepUkoyMix'):
                    for _ in range(4):swipe((335,219),(465,219))
                    assert page.evaluate('prepState.peanutMixed' if t=='prepPeanutMix' else 'prepState.batterMixed')==4
                    shot(id+'-'+t)
                elif t in ('prepShrimpPeel','prepPastilShred','prepLeafClean'):
                    for x in (210,400,590):swipe((x-38,220),(x+40,220))
                    key={'prepShrimpPeel':'peeledShrimp','prepPastilShred':'shreddedChicken','prepLeafClean':'cleanLeaves'}[t]
                    assert page.evaluate('prepState.'+key+'.length')==3
                    shot(id+'-'+t)
                elif t=='prepFritterDrain':
                    for x in (105,200,295):swipe((x,180),(555,252))
                    assert page.evaluate('prepState.fritterDrained.length')==3
                    shot(id+'-draining-rack')
                elif t in ('prepRicePortion','prepPastilFill'):
                    for x in (210,400,590):swipe((x,150),(x,272))
                    assert page.evaluate('prepState.ricePortions.length' if t=='prepRicePortion' else 'prepState.pastilFilling.length')==3
                    shot(id+'-'+t)
                elif t=='prepMarinadeMix':
                    for _ in range(4):swipe((335,219),(465,219))
                    assert page.evaluate('prepState.marinadeMix')==4
                    assert page.locator('[data-utensil="wire-whisk"]').count()==1
                    shot(id+'-marinade-bowl')
                elif t=='prepCustardPour':
                    checked_pour((175,215),(555,244),id+'-custard')
                    assert page.evaluate('prepState.custardPoured')
                    shot(id+'-filled-llanera')
                elif t=='prepFlatten':
                    for x in (210,400,590):swipe((x,195),(x,270))
                    assert page.evaluate('prepState.flattened.length')==3
                    assert page.locator('[data-action-reveal="press"]').count()==3
                    shot(id+'-flattened')
                elif t in ('prepNoodleSoak','prepNoodleDrain'):
                    swipe((175,215),(555,240))
                    assert page.evaluate('prepState.noodlesSoaked' if t=='prepNoodleSoak' else 'prepState.noodlesDrained')
                    assert page.locator('[data-ingredient="bihon"][data-ingredient-state="'+('soaked' if t=='prepNoodleSoak' else 'drained')+'"]').count()==1
                    shot(id+'-'+t)
                elif t in ('prepFlanCool','prepFlanInvert'):
                    swipe((175,215),(555,244))
                    assert page.evaluate('prepState.flanCooled' if t=='prepFlanCool' else 'prepState.flanUnmolded')
                    assert page.locator('[data-flan-state="'+('cooled' if t=='prepFlanCool' else 'unmolded')+'"]').count()==1
                    shot(id+'-'+t)
                else:
                    if t=='stir' and page.evaluate('currentCorrections().length>0'):
                        before=page.evaluate('score')
                        correction=page.evaluate('currentCorrections()[0].id')
                        assert page.locator('[data-correction-item="'+correction+'"]').count()==1
                        swipe((150,166),(400,219))
                        assert page.evaluate('id=>flavorDoses[id]===1',correction)
                        assert page.evaluate('score')==before
                        assert page.evaluate('currentCorrections().length')==0
                        assert page.evaluate('id=>cookCheckpoint().flavorDoses[id]===1',correction)
                    ordinary(t)
                if not page.evaluate('completed'):wait_next(old)
            assert page.locator('#quality').inner_text().startswith('Accuracy: 100%')
            assert page.evaluate('getSave("luto-detailed-best-"+recipe,0)>0')
            if id in ('sinigang','bicol'):
                assert page.locator('#scene [data-ingredient="'+('pork-strip' if id=='bicol' else 'pork-portion')+'"][data-ingredient-state="cooked"]').count()==3
            if id in ('tinola','pancit','monggo'):
                assert page.evaluate('prepState.produceCuts.length===3 && prepState.produceTrays.length===3')
            if id=='pancit':
                assert page.evaluate('prepState.noodlesSoaked && prepState.noodlesDrained')
            if id=='flan':
                assert page.evaluate('prepState.custardPoured && prepState.flanCooled && prepState.flanUnmolded')
            if id=='halo':
                if full:assert page.evaluate("steps.findIndex(t=>t.ingredients?.some(v=>v.id==='macapuno'))<steps.findIndex(t=>t.type==='shave')&&steps.findIndex(t=>t.type==='shave')<steps.findIndex(t=>t.ingredients?.some(v=>v.id==='ice'))")
                else:assert page.evaluate("steps.findIndex(t=>t.type==='layer')<steps.findIndex(t=>t.type==='shave')")
            if id=='torta':
                assert page.evaluate('prepState.flattened.length===3')
            if id=='inasal':
                assert page.evaluate('prepState.used.length===3 && prepState.reserved.length===2 && prepState.marinadeMix===4 && prepState.marinated.length===3')
                assert page.locator('#scene [data-food="inasal"] [data-grill-part]').count()==3
            if id=='torta':
                assert page.locator('#scene [data-food="torta"] [data-ingredient-state="cooked-omelet"]').count()==3
            if id=='pancit':
                assert page.locator('#scene [data-food="pancit"] [data-ingredient-state="cooked-strips"]').count()>0
            style=page.locator('#scene [data-kitchen-style]').get_attribute('data-kitchen-style')
            styles.add(style)
            assert page.locator('#scene [data-environment-layer="kitchen-depth"]').count()==1
            assert page.locator('#scene #rc-counter-'+style).count()==1
            assert page.locator('#scene [data-rc2-props="aligned"]').count()==1
            assert page.locator('#scene [data-serving-mat="woven"]').count()==1
            assert page.locator('#scene [data-serving-profile="'+page.evaluate('servingProfile(recipe)')+'"]').count()>=1
            assert page.locator('#scene #rc-raw-meat').count()==1
            assert page.locator('#scene #rc-cooked-meat').count()==1
            shot(id+'-finished')
    full=False
    page.evaluate('()=>{journeyAuthentic=false;savePref("journey-authentic-v1",false)}')
    # Staged thermal rendering: new food is not displayed fully cooked on the first frame.
    assert page.evaluate("COOK_TRANSITION_MS>=900 && ['stir','fry','fritter','grill','steam','flip','caramel','roast','baste'].every(t=>COOK_STAGES.has(t))")
    # Build 63: blade contact follows vertical and horizontal cut guides; colors remain ingredient-specific.
    assert page.evaluate("""()=>{const v=cutBladePose({start:[400,170],end:[400,270]},{x:420,y:220}),h=cutBladePose({start:[340,221],end:[460,221]},{x:430,y:250});return v.x===400&&v.y===220&&v.angle===90&&v.progress===.5&&h.x===430&&h.y===221&&h.angle===0&&h.progress===.75&&cutFacePalette('tomato')[0]!==cutFacePalette('onion')[0]&&cutFacePalette('ginger')[0]!==cutFacePalette('chili')[0]}""")
    assert page.evaluate("""()=>{const art=extraCutPieces('garlic','fine dice',400,221),settled=settledExtraPieces(art,0);return settled.split('class="extra-cut-piece-settle"').length===10&&settled.includes('--settle-x:')&&extraCutPieces('tomato','fine dice',0,0).includes('#f38d60')&&extraCutPieces('onion','fine dice',0,0).includes('#f2dcec')}""")
    assert page.evaluate("""()=>{const saved=new Map(cutTimes);cutTimes.set(0,performance.now());const a=cookingLayers('<circle/>','<rect/>',0,1,0);cutTimes.clear();for(const [k,v] of saved)cutTimes.set(k,v);return a.includes('data-cook-phase="cooking"')&&a.includes('--cook-from:1;--cook-to:0')&&a.includes('--cook-from:0;--cook-to:1')}""")
    # Build 70: corrections use only previously measured or set-aside ingredients.
    assert page.evaluate("""()=>{const a=[{type:'prepAuthentic',ingredients:[{id:'vinegar'}]},{type:'stir',minutes:38},{type:'serve'}],b=[{type:'prepAuthentic',optional:true,ingredients:[{id:'salt'},{id:'ground_pepper'}]},{type:'serve'}];return correctionOptions('adobo',a,1,{vinegar:.5},[],false)[0].id==='vinegar'&&correctionOptions('adobo',a,1,{vinegar:1},[],false).length===0&&correctionOptions('adobo',a,2,{vinegar:.5},[],false).length===0&&correctionOptions('tinola',b,1,{},['salt','ground_pepper'],true).length===2&&correctionOptions('tinola',b,1,{},['salt'],false).length===0&&correctionOptions('adobo',b,1,{},['salt'],true).length===0}""")
    # Build 69: aligned utensil grips, gravity-like transfer and material sounds.
    assert page.evaluate("""()=>{const p=utensilHandlePoint(100,100,10,0,90),a=transferTrajectory(100,100,500,220,0),b=transferTrajectory(100,100,500,220,.5),c=transferTrajectory(100,100,500,220,1);return Math.abs(p.x-100)<1e-7&&p.y===110&&a.x===100&&a.y===100&&b.x===300&&b.y<160&&c.x===500&&Math.abs(c.y-220)<1e-7&&kitchenGrip(100,100,0,'pinch').includes('data-kitchen-grip="pinch"')&&transferImpact(540,223,.5,'#ad7831').includes('data-transfer-impact="0.50"')}""")
    assert page.evaluate("""()=>{const t={type:'prepAuthentic',ingredients:[{id:'soy_sauce'},{id:'salt'},{id:'laurel'},{id:'garlic'},{id:'bagoong'}]};return t.ingredients.map((_,i)=>cookingActionSound(t,i)).join(',')==='fill,season,wrap,add,mix'&&cookingActionSound({type:'chop'},0)==='chop'}""")
    # Build 68: adjustable dose values, concentration and save validation.
    assert page.evaluate("""()=>{const plan=[{type:'prepAuthentic',ingredients:[{id:'tamarind'}]}];return validFlavorDoses({tamarind:.5,brown_sugar:.75,vinegar:1})&&!validFlavorDoses({salt:1})&&!validFlavorDoses({tamarind:1.5})&&flavorDoseAt(296)===.5&&flavorDoseAt(340)===.75&&flavorDoseAt(384)===1&&flavorQualityPenalty('sinigang',plan,0,new Set(),{tamarind:.5})===0&&flavorQualityPenalty('sinigang',plan,0,new Set([0]),{tamarind:.5})===3&&flavorQualityPenalty('sinigang',plan,0,new Set([0]),{tamarind:.75})===0}""")
    assert page.evaluate("""()=>{for(const [dish,items] of [['adobo',['soy_sauce']],['bicol',['coconut_milk']],['kare',['peanuts']],['monggo',['munggo']],['binignit',['coconut_milk']],['sinigang',['water']],['tinola',['water']]]){const a=sauceReduction(dish,items,0),b=sauceReduction(dish,items,100),c=sauceReduction(dish,items,100,20);if(!(a.fill>b.fill&&b.fill>c.fill&&a.thickness===0&&b.thickness===1&&c.excess===1&&reductionDetail(540,223,c).includes('data-sauce-reduction="'+a.kind+'"')))return false}return sauceReduction('adobo',['oil'],10)===null}""")
    # Build 67: all nineteen dishes have a serving profile, and serving transfers do not duplicate food.
    assert page.evaluate("""()=>{const profiles=order.map(servingProfile);return order.length===19&&Object.keys(SERVING_PROFILES).length===19&&new Set(profiles).size>=9&&order.every(id=>plateArt(id,0,0,1,true).includes('data-serving-profile="'+servingProfile(id)+'"')&&!plateArt(id,0,0,1,false).includes('data-food='))}""")
    assert page.evaluate("""()=>order.every(id=>['ready','moving','served'].every((phase,i)=>{const art=servingScene(id,i===1?{x:400,y:210}:null,i===2);return art.includes('data-serving-transfer="'+phase+'"')&&art.split('data-food="'+id+'"').length===2&&!/NaN|undefined/.test(art)}))""")
    assert page.evaluate("""()=>['adobo','sinigang','tinola','monggo','bicol','kare','binignit'].every(id=>dishFood(id,0,0,1,true).includes('data-finished-sauce=')&&!dishFood(id,0,0,1,false).includes('data-finished-sauce='))&&mealReaction(100)==='delighted'&&mealReaction(90)==='joy'&&mealReaction(80)==='encouraged'&&mealReaction(50)==='gentle'""")
    # Build 66: measured taste decisions and bounded quality penalties.
    assert page.evaluate("""()=>{const plan=[{optional:true,ingredients:[{id:'salt'},{id:'ground_pepper'}]},{type:'serve'}],d=new Set([0,1]);return Object.keys(TASTE_PROFILES).length===8&&tasteQualityPenalty('adobo',plan,1,new Set(),[],true)===8&&tasteQualityPenalty('adobo',plan,0,d,['salt','ground_pepper'],true)===0&&tasteQualityPenalty('tinola',plan,0,new Set([0]),['salt'],true)===4&&tasteQualityPenalty('adobo',plan,1,d,[],false)===0&&tasteStatus('adobo','salt',true,[])==='Too salty'&&tasteStatus('tinola','salt',true,['salt'])==='Still bland'}""")
    # Build 65: deterministic material progression for every new timed cooking profile.
    assert page.evaluate("""()=>{for(const kind of ['roll','roast','fritter','torta','grill','caramel','puto','flan']){const arts=[0,.25,.5,.75,1].map(p=>stageMaterialArt(kind,400,220,1,p));if(new Set(arts).size!==5||arts.some((a,i)=>!a.includes('data-stage-progress="'+(i/4).toFixed(3)+'"')||/NaN|undefined/.test(a)))return false;if(stageMaterialArt(kind,400,220,1,1,20)===stageMaterialArt(kind,400,220,1,1,0))return false}return stageMaterialArt('roll',400,220,1,1).includes('#d79843')&&stageMaterialArt('roast',400,220,1,1).includes('#463c40')&&stageMaterialArt('caramel',400,220,1,1).includes('#ba772e')}""")
    assert page.evaluate("heatMix('#000000','#ffffff',.5)==='#808080'")
    # Rapid consecutive stirring gestures must resume from the visible blend,
    # not jump straight to the previous action's target.
    assert page.evaluate("""()=>{const d=COOK_TRANSITION_MS, times=new Map([[0,100],[1,100+d/4],[2,100+d/2]]);const a=wholeCookSegment([0,1],4,times), b=wholeCookSegment([0,1,2],4,times), slow=wholeCookSegment([0,1],4,new Map([[0,100],[1,100+d*2]])), final=wholeCookSegment([0,1,2,3],4,new Map([[0,100],[1,100],[2,100],[3,100]])), empty=wholeCookSegment([],4,new Map());return a.from===.0625&&a.to===.5&&b.from===.171875&&b.to===.75&&slow.from===.25&&final.from===0&&final.to===1&&empty.to===0}""")
    assert styles=={'home','rain','fiesta','grill','dessert','summer','evening'},styles
    # A separate run deliberately tests incorrect and duplicate gestures,
    # without weakening the perfect-accuracy checks for the 19 normal playthroughs.
    launch('adobo')
    while page.evaluate('steps[step].type')!='prepChicken':
        old=page.evaluate('step')
        ordinary(page.evaluate('steps[step].type'))
        wait_next(old)
    old=page.evaluate('step')
    swipe((180,212),(545,212))
    wait_next(old)
    x,y=page.evaluate('chickenPositions[0]')
    swipe((x,y),(x,y+49))
    assert page.evaluate('prepState.cut.length')==1
    score_before=page.evaluate('score')
    swipe((x,y),(x,y+49))
    assert page.evaluate('prepState.cut.length')==1
    assert page.evaluate('score')==score_before
    for x,y in page.evaluate('chickenPositions.slice(1)'):
        swipe((x,y),(x,y+49))
    wait_next(old+1)
    score_before=page.evaluate('score')
    swipe((150,143),(565,267))
    assert page.evaluate('prepState.used.length+prepState.reserved.length')==0
    assert page.evaluate('score')==score_before
    assert page.evaluate('mistakes')>=1
    # Cancel an active drag using the scene's actual pointer-cancellation listener.
    page.mouse.move(*coord(150,143));page.mouse.down()
    page.mouse.move(*coord(235,267))
    page.locator('#scene').evaluate("el=>el.dispatchEvent(new PointerEvent('pointercancel',{pointerId:active.id,bubbles:true}))")
    page.mouse.up()
    assert page.evaluate('active===null && done.size===0')
    assert page.evaluate('prepState.used.length+prepState.reserved.length')==0
    swipe((150,143),(235,267))
    assert page.evaluate("prepState.used.includes('breast')")
    shot('beta1-correct-transfer-after-retry')
    page.locator('#menu').click()
    assert page.evaluate('prepState===null && !started && pending===null')
    launch('adobo')
    assert page.evaluate('prepState.cut.length===0 && prepState.used.length===0 && prepState.reserved.length===0')
    # Accessibility: new reveals must stop when reduced motion is requested.
    page.emulate_media(reduced_motion='reduce')
    assert page.evaluate("""()=>{let e=document.createElement('div');e.className='rc-action-cut';document.body.appendChild(e);let v=getComputedStyle(e).animationName;e.remove();return v==='none'}""")
    assert not errors,errors
    browser.close()
print('PASS: nineteen legacy detailed and nineteen full measured recipes, actual gesture playthroughs and ingredient-state regression')
