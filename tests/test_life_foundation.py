"""v4.1 alpha1 life foundation integration; no real-time/offline waiting required."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'gameplay-preview'/'life-foundation'
out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'app/src/main/assets')))
Thread(target=server.serve_forever,daemon=True).start()
def ui(page, selector):
    """Navigate the actual game menu and pager before interacting with a control."""
    target=page.locator(selector)
    if selector.startswith('#world-interact') or selector=='#world-map':
        if page.locator('#world-dialog').is_visible():
            page.locator('#world-dialog-close').click()
    elif selector.startswith('#world-') and selector.split()[0] in ('#world-outfit','#world-skin','#world-hair','#world-legs','#world-hat','#world-performance','#world-reduce-motion','#world-back','#world-inventory','#world-story','#world-calendar'):
        if not target.is_visible():
            if page.locator('#world-dialog').is_visible():
                page.locator('#world-dialog-close').click()
            page.locator('#world-settings').click()
    if not target.is_visible() and page.locator('.life-hub-nav').is_visible():
        for tab in ('0','1','2'):
            page.locator('[data-hub-tab="'+tab+'"]').click()
            if target.is_visible():
                break
    if not target.is_visible() and page.locator('[data-browse-count]').is_visible():
        for direction in ('prev','next'):
            button=page.locator('[data-browse-'+direction+']')
            for _ in range(40):
                if target.is_visible() or not button.is_visible() or button.is_disabled():
                    break
                button.click()
            if target.is_visible():
                break
    return target

def verify_fps(page):
    page.locator('#world-settings').click()
    page.locator('#world-frame-stats').filter(has_text='FPS').wait_for(state='visible',timeout=10000)
    page.locator('#world-dialog-close').click()
    page.evaluate('document.activeElement.blur()')

with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    url=f'http://127.0.0.1:{server.server_port}/index.html'
    page.goto(url)
    # Seed actual v4-format data before first migration.
    page.evaluate("""()=>{localStorage.removeItem(LIFE_KEY);localStorage.removeItem(LIFE_BACKUP);localStorage.removeItem(LIFE_RECOVERY);localStorage.setItem('luto-household-v1',JSON.stringify({coins:123,stock:{Laurel:2}}));localStorage.setItem(recipes.adobo.key,'9')}""")
    page.reload()
    assert page.evaluate("household.coins===123 && household.stock.Laurel===2 && finished('adobo')")
    assert page.evaluate("lifeFoundation.sharedRecipe('adobo').teaching===1 && lifeFoundation.snapshot().economy.cents===10000")
    # Profile-backed preferences survive export, import and schema 15 upgrade.
    assert page.evaluate("""()=>{const m=new Map(),store={get length(){return m.size},key:i=>[...m.keys()][i],getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store),old=JSON.parse(f.exportBackup());delete old.checksum;delete old.preferences;old.schema=15;let h=2166136261,v=JSON.stringify(old);for(let i=0;i<v.length;i++)h=Math.imul(h^v.charCodeAt(i),16777619);const raw=JSON.stringify({...old,checksum:(h>>>0).toString(16).padStart(8,'0')});m.set(LIFE_KEY,raw);f=createLifeFoundation(store);if(f.snapshot().schema!==19||m.get('luto-life-schema15-backup')!==raw||f.preferenceStatus()!==null)return false;const a={guide:false,sound:false,music:true,detailed:true,motion:null,performance:'battery',controls:{side:'right',size:100,opacity:70,zoom:115}};if(!f.setPreferences(a)||!f.saveSlot(1))return false;const rev=f.snapshot().revision;if(!f.setPreferences(a)||f.snapshot().revision!==rev||f.setPreferences({...a,controls:{...a.controls,size:999}}))return false;f=createLifeFoundation(store);if(JSON.stringify(f.preferenceStatus())!==JSON.stringify(a)||!f.setPreferences({...a,sound:true,motion:true}))return false;return f.restoreSlot(1)&&JSON.stringify(f.preferenceStatus())===JSON.stringify(a)&&f.snapshot().economy.cents===10000}""")
    # A schema 14 profile and earned legacy achievements must survive migration and slot restore.
    assert page.evaluate("""()=>{const m=new Map(),store={get length(){return m.size},key:i=>[...m.keys()][i],getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store),old=JSON.parse(f.exportBackup());delete old.checksum;delete old.legacyAchievements;delete old.preferences;old.schema=14;let h=2166136261,v=JSON.stringify(old);for(let i=0;i<v.length;i++)h=Math.imul(h^v.charCodeAt(i),16777619);const raw=JSON.stringify({...old,checksum:(h>>>0).toString(16).padStart(8,'0')});m.set(LIFE_KEY,raw);f=createLifeFoundation(store);if(f.snapshot().schema!==19||m.get('luto-life-schema14-backup')!==raw)return false;const initial=f.exportBackup(),a={family:{'inay:adobo':true},events:{'sunday:adobo':true},stage:1};if(!f.mergeLegacyAchievements(a)||!f.saveSlot(1))return false;const rev=f.snapshot().revision;if(!f.mergeLegacyAchievements(a)||f.snapshot().revision!==rev||f.mergeLegacyAchievements({family:{'fake:adobo':true},events:{},stage:0})||f.mergeLegacyAchievements({family:{},events:{},stage:99}))return false;f=createLifeFoundation(store);if(!f.importBackup(initial)||!f.legacyAchievementStatus().family['inay:adobo']||f.legacyAchievementStatus().stage!==1)return false;return f.restoreSlot(1)&&f.legacyAchievementStatus().events['sunday:adobo']&&f.snapshot().economy.cents===10000}""")
    # Isolated journal test: migration, no lesson wages or teaching-stock injection, replay and restore.
    assert page.evaluate("""()=>{const m=new Map(),store={get length(){return m.size},key:i=>[...m.keys()][i],getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);const old=JSON.parse(f.exportBackup());delete old.checksum;delete old.journey;delete old.legacyAchievements;delete old.preferences;old.schema=13;let h=2166136261,v=JSON.stringify(old);for(let i=0;i<v.length;i++)h=Math.imul(h^v.charCodeAt(i),16777619);const raw=JSON.stringify({...old,checksum:(h>>>0).toString(16).padStart(8,'0')});m.set(LIFE_KEY,raw);f=createLifeFoundation(store);if(f.snapshot().schema!==19||m.get('luto-life-schema13-backup')!==raw)return false;if(!f.importLegacyJournal({adobo:{best:92}})||f.recordJourney('adobo',94)?.grant!==0)return false;const stock=JSON.stringify(f.snapshot().stock);if(f.recordJourney('sinigang',80)?.grant!==0||f.recordJourney('sinigang',97)?.grant!==0||f.recordJourney('invalid',100)!==null||JSON.stringify(f.snapshot().stock)!==stock||f.snapshot().economy.cents!==10000)return false;const backup=f.exportBackup();f=createLifeFoundation(store);if(f.sharedRecipe('sinigang').count!==2||f.sharedRecipe('sinigang').best!==97||f.recordJourney('sinigang',100)?.grant!==0)return false;return f.importBackup(backup)&&f.sharedRecipe('sinigang').count===2&&f.snapshot().economy.cents===10000&&f.recordJourney('sinigang',97)?.grant===0}""")
    # Illustrated displays use actual stock counts, not an always-full decorative shelf.
    assert page.evaluate("""()=>{const q=id=>({remaining:id==='tomato'||id==='salt'?0:id==='eggplant'?4:24,capacity:24});const m=shopScene('market',q),st=shopScene('store',q);return m.includes('data-display-item="tomato" data-display-stock="0" data-display-units="0"')&&m.includes('data-display-item="eggplant" data-display-stock="4" data-display-units="1"')&&st.includes('data-display-item="salt" data-display-stock="0" data-display-units="0"')&&m.includes('data-display-units="3"')&&!shopScene('market').includes('data-display-stock')}""")
    # Paid shifts are available before business ownership, never remote or repeatable on the same day.
    assert page.evaluate("""()=>{const check=(x,m)=>{if(!x)throw Error(m)},m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);const start=f.snapshot();check(!f.completeShift('sabel'),'remote denied');check(f.advanceMinutes(120),'morning');const visit=id=>{const n=barangayAt(f.snapshot().minute).find(n=>n.id===id);return f.saveWorld({region:'barangay',x:n.x,y:n.y,direction:2,outfit:'cream'})};check(visit('sabel'),'visit');check(!f.completeShift('sabel'),'greet first');check(f.talkVillager('sabel')&&f.shiftStatus('sabel').ready,'starter eligible');const before=f.snapshot();check(f.completeShift('sabel'),'complete');const after=f.snapshot();check(after.economy.cents===start.economy.cents+1800&&after.minute===before.minute+45&&JSON.stringify(after.stock)===JSON.stringify(before.stock)&&after.economy.ledger.at(-1).kind==='shift','paid time and stock');check(!f.completeShift('sabel'),'no duplicate');f=createLifeFoundation(store);check(!f.status().blocked&&f.snapshot().economy.cents===after.economy.cents&&f.shiftStatus('sabel').done&&!f.completeShift('sabel'),'reload');check(visit('nardo')&&f.talkVillager('nardo')&&!f.completeShift('nardo'),'one shift total per day');check(f.sleep()&&f.advanceMinutes(120)&&visit('nardo')&&f.talkVillager('nardo')&&f.completeShift('nardo'),'next day');check(f.snapshot().economy.cents===start.economy.cents+3400,'second wage');check(f.sleep()&&f.advanceMinutes(690)&&visit('lina')&&f.talkVillager('lina')&&!f.completeShift('lina'),'closing time');return f.snapshot().economy.ledger.filter(r=>r.kind==='shift').length===2}""")
    # Vendor stock is transactional, persists on reload, and restocks only at its delivery cycle.
    assert page.evaluate("""()=>{const check=(v,m)=>{if(!v)throw Error(m)},m=new Map(),store={getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store),before=f.snapshot().economy.cents;check(f.recordJourney('adobo',100).grant===0&&f.snapshot().economy.cents===before,'no lesson cash');let qt=f.marketQuote('salt');check(qt.zone==='store','store route');check(f.buy('salt',qt.remaining),'bulk sellout');check(f.marketQuote('salt').remaining===0,'sold out');const saved=f.snapshot();check(!f.buy('salt')&&f.snapshot().economy.cents===saved.economy.cents&&f.snapshot().stock.salt===saved.stock.salt,'sold out atomic');f=createLifeFoundation(store);check(f.marketQuote('salt').remaining===0,'reload');check(f.sleep()&&f.marketQuote('salt').remaining===0,'no premature store restock');check(f.sleep()&&f.marketQuote('salt').remaining===f.marketQuote('salt').capacity,'store restock');let deal=f.specialStatus(),q=f.marketQuote(deal.item);check(f.buySpecial()&&f.marketQuote(deal.item).remaining===q.remaining-1,'special uses same vendor stock');let tom=f.marketQuote('tomato');check(f.buy('tomato',1),'buy tomato');check(f.marketQuote('tomato').remaining===tom.remaining-1,'market decrement');check(f.sleep()&&f.marketQuote('tomato').bought===0,'daily restock');check(f.extendedFarmStatus().plots.length===15&&f.extendedFarmAction(14,'plant','papaya'),'expand garden');for(let i=0;i<16;i++){let p=f.extendedFarmStatus().plots[14];if(extendedPlotStage(p)==='ready')break;check(f.extendedFarmAction(14,'water')&&f.sleep(),'water fruit')}check(f.extendedFarmAction(14,'harvest'),'fruit harvest');check(f.snapshot().stock.papaya>0&&f.extendedFarmStatus().plots[14].crop==='papaya'&&f.extendedFarmStatus().plots[14].growth===11,'fruit regrow');check(f.sell('papaya')&&f.snapshot().economy.ledger.at(-1).kind==='sell','earned income');while(Math.floor(f.snapshot().minute/1440)<122)check(f.sleep(),'advance event');let fest=f.marketQuote('egg');check(fest.festival&&fest.price===600,'festival price');check(f.buy('egg'),'festival purchase');f=createLifeFoundation(store);check(f.snapshot().economy.ledger.at(-1).unitPrice===600&&f.marketQuote('egg').bought===1,'festival save ledger');check(f.advanceMinutes(900)&&f.marketQuote('egg').remaining<fest.remaining-1,'NPC demand');return Object.keys(EXTENDED_CROPS).length===21}""")
    assert page.evaluate("JSON.parse(localStorage.getItem(LIFE_BACKUP)).entries.some(([k,v])=>k==='luto-household-v1'&&JSON.parse(v).coins===123)")
    page.locator('#title-life').click()
    assert page.locator('#life-foundation').is_visible()
    page.locator('#life-livelihood').click()
    assert 'Earn your own savings' in page.locator('#panel').inner_text()
    assert page.locator('[data-shift-visit]').count()==3
    assert page.locator('[data-shift-visit]').first.is_disabled()
    page.screenshot(path=str(out/'livelihood-board.png'))
    page.locator('#livelihood-back').click()
    assert not page.locator('#life-offline').is_checked()
    ui(page,'#life-offline').check()
    assert page.evaluate('lifeFoundation.snapshot().offlineFarm.enabled')
    ui(page,'#life-offline').uncheck()
    assert not page.evaluate('lifeFoundation.snapshot().offlineFarm.enabled')
    page.screenshot(path=str(out/'offline-farm-setting.png'))
    ui(page,'[data-life-speed="48"]').click()
    assert page.evaluate('lifeFoundation.snapshot().speed===48')
    ui(page,'#life-plot-0').click()
    ui(page,'#life-plot-0').click()
    assert page.locator('#life-plot-0').is_disabled()
    page.screenshot(path=str(out/'watered.png'))
    for day in range(3):
        ui(page,'#life-sleep').click()
        if day<2:
            assert page.evaluate(f'lifeFoundation.snapshot().plots[0].growth==={day+1}')
            ui(page,'#life-plot-0').click()
    assert page.evaluate("lifeFoundation.stage(0)==='ready'")
    page.screenshot(path=str(out/'harvest-ready.png'))
    ui(page,'#life-plot-0').click()
    assert page.evaluate('lifeFoundation.snapshot().stock.tomato===3')
    assert 'Kamatis × 3' in page.locator('#life-stock').inner_text()
    page.screenshot(path=str(out/'harvest-storage.png'))
    ui(page,'#life-cook').click()
    before=page.evaluate('lifeFoundation.snapshot().minute')
    page.wait_for_timeout(1300)
    assert page.evaluate('lifeFoundation.snapshot().minute')==before
    assert page.locator('#detailed-prep').is_visible()
    page.reload()
    assert page.evaluate('lifeFoundation.snapshot().minute')==before
    assert page.evaluate("lifeFoundation.snapshot().stock.tomato===3 && household.coins===123 && finished('adobo')")
    page.locator('#title-life').click()
    # Ensure a last-good save containing harvested stock exists before corruption.
    ui(page,'#life-plot-1').click()
    page.evaluate("localStorage.setItem(LIFE_KEY,'corrupt')")
    page.reload()
    assert page.evaluate('lifeFoundation.snapshot().stock.tomato===3')
    assert 'Recovered' in page.evaluate('lifeFoundation.status().error')
    # Inventory and local save-management UI, using the harvested tomato fixture.
    page.locator('#title-life').click()
    ui(page,'#life-inventory').click()
    assert ui(page,'[data-life-item="tomato"]').is_visible()
    assert '3 available' in page.locator('[data-life-item="tomato"]').inner_text()
    assert page.locator('[data-life-item="egg"]').count()==0
    page.locator('#life-show-empty').check()
    assert ui(page,'[data-life-item="egg"]').is_visible()
    page.screenshot(path=str(out/'inventory.png'))
    ui(page,'[data-life-item="tomato"] [data-life-move]').click()
    assert 'Moved without resetting freshness' in page.locator('#life-storage-message').inner_text()
    page.locator('[data-life-storage="fridge"]').click()
    assert ui(page,'[data-life-item="tomato"]').is_visible()
    page.screenshot(path=str(out/'refrigerator.png'))
    page.locator('[data-life-storage="pantry"]').click()
    assert page.locator('[data-life-item="tomato"]').count()==0
    page.locator('[data-life-storage="all"]').click()
    page.locator('#life-inventory-back').click()
    ui(page,'#life-backups').click()
    page.locator('[data-life-save="1"]').click()
    assert page.evaluate("lifeFoundation.slotInfo(1).status==='ready'")
    page.locator('[data-life-restore="1"]').click()
    assert 'Confirm' in page.locator('#life-backup-message').inner_text()
    page.locator('#life-export').click()
    backup=page.locator('#life-backup-text').input_value()
    assert '"checksum"' in backup
    page.screenshot(path=str(out/'local-saves.png'))
    page.locator('#life-confirm-restore').check()
    page.locator('#life-backup-text').fill('invalid backup')
    page.locator('#life-import').click()
    assert 'rejected' in page.locator('#life-backup-message').inner_text()
    page.locator('#life-backup-text').fill(backup)
    page.locator('#life-import').click()
    assert 'imported' in page.locator('#life-backup-message').inner_text()
    assert page.evaluate('lifeFoundation.snapshot().stock.tomato===3')
    page.locator('#life-backup-back').click()
    # Economy screens: separate legacy balance, purchase, sale and daily coop.
    ui(page,'#life-market').click()
    assert '₱100.00' in page.locator('#life-wallet').inner_text()
    ui(page,'[data-life-buy="chicken"]').click()
    assert '₱65.00' in page.locator('#life-wallet').inner_text()
    page.locator('[data-life-market-tab="sell"]').click()
    ui(page,'[data-life-sell="tomato"]').click()
    assert '₱69.00' in page.locator('#life-wallet').inner_text()
    page.locator('[data-life-market-tab="coop"]').click()
    assert page.locator('#life-eggs').is_disabled()
    for _ in range(3):
        page.locator('#life-feed').click()
    page.locator('#life-eggs').click()
    assert page.locator('#life-eggs').is_disabled()
    assert page.evaluate("lifeFoundation.snapshot().stock.egg===2 && household.coins===123 && household.stock.Laurel===2")
    page.screenshot(path=str(out/'coop.png'))
    page.locator('[data-life-market-tab="ledger"]').click()
    purchase=page.locator('.supply-row:visible').filter(has_text='Purchase')
    for _ in range(32):
        if purchase.first.is_visible() or page.locator('[data-browse-next]').is_disabled(): break
        page.locator('[data-browse-next]').click()
    assert purchase.first.is_visible()
    assert page.evaluate("lifeFoundation.snapshot().economy.ledger.some(x=>x.kind==='buy')")
    page.screenshot(path=str(out/'ledger.png'))
    # Real browser reload (not only an isolated factory call): vendor data must
    # be available during bootstrap, without falling back or blocking the save.
    before_reload = page.evaluate("""()=>({economy:lifeFoundation.snapshot().economy,stock:lifeFoundation.snapshot().stock,vendors:lifeFoundation.snapshot().daily.vendorStock})""")
    page.reload()
    assert page.evaluate("!lifeFoundation.status().blocked"), page.evaluate("lifeFoundation.status()")
    assert page.evaluate("""()=>({economy:lifeFoundation.snapshot().economy,stock:lifeFoundation.snapshot().stock,vendors:lifeFoundation.snapshot().daily.vendorStock})""") == before_reload
    assert page.evaluate("lifeFoundation.marketQuote('chicken').bought===1")
    assert page.evaluate("lifeFoundation.snapshot().economy.cents===6900 && lifeFoundation.snapshot().stock.chicken===1 && lifeFoundation.snapshot().stock.tomato===2")
    assert page.evaluate('lifeFoundation.coopStatus().collected')
    # Early M2 renderer experiment: collision, walking, measured canvas and cleanup.
    page.locator('#title-life').click()
    ui(page,'#life-world-preview').click()
    assert page.locator('#world-preview-canvas').is_visible()
    for width,height in [(360,800),(393,873),(800,360),(873,393),(1024,600)]:
        page.set_viewport_size({'width':width,'height':height})
        assert page.evaluate("""()=>{const c=document.querySelector('#world-preview-canvas').getBoundingClientRect(),p=document.querySelector('#panel');return c.x===0&&c.y===0&&Math.abs(c.width-innerWidth)<1&&Math.abs(c.height-innerHeight)<1&&document.documentElement.scrollHeight<=innerHeight+1&&p.scrollHeight<=innerHeight+1&&['world-stick','world-interact'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.x>=0&&r.y>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1})}""")
    page.set_viewport_size({'width':900,'height':500})
    assert page.evaluate('window.lutoBack()')
    assert page.locator('#world-dialog').is_visible()
    assert page.evaluate('window.lutoBack()')
    assert page.locator('#world-dialog').is_hidden()
    page.evaluate('document.activeElement.blur()')

    assert page.evaluate("homeWorldCleanup!==null && homeWorldOpen(8,9) && !homeWorldOpen(3,3)")
    assert page.evaluate("""()=>{let p={x:6.5,y:4};for(let i=0;i<100;i++)p=homeWorldMove(p,-1,0,.05);return homeWorldOpen(p.x,p.y)&&p.x>=6.23&&p.x<6.35}""")
    assert page.evaluate("homeWorldNearest({x:4,y:6.5}).id==='kitchen'")
    # RC5: optimized nearest-point and idle movement must preserve reference behavior.
    assert page.evaluate("""()=>{for(const region of Object.keys(WORLD_REGIONS)){const layout=worldLayout(region);for(let y=.5;y<layout.size;y+=.5)for(let x=.5;x<layout.size;x+=.5){const p={x,y},expected=layout.places.map(z=>({...z,d:Math.hypot(x-z.x,y-z.y)})).filter(z=>z.d<1.45).sort((a,b)=>a.d-b.d)[0]||null;if(JSON.stringify(homeWorldNearest(p,region))!==JSON.stringify(expected))return false;if(worldWalkable(x,y,region)){const idle=homeWorldMove(p,0,0,.12,region);if(idle.x!==x||idle.y!==y)return false}}}return true}""")
    # All full-recipe customer payouts cover purchased ingredients through every season.
    assert page.evaluate("""()=>{const s=lifeFoundation.snapshot(),before=JSON.stringify(s);for(const [id,price] of Object.entries(CARINDERIA_MENU)){for(let day=0;day<336;day++){const e=recipeShoppingEstimate({...s,minute:day*1440+480},AUTHENTIC_RECIPES[id]);if(!Number.isFinite(e.cost)||e.cost<=0||e.cost>=price)return false}}const q=vendorQuote(s,'chicken'),e=recipeShoppingEstimate(s,{chicken:q.remaining+1});return e.unavailable.includes('chicken')&&e.cost===q.price*(q.remaining+1)&&recipeShoppingEstimate({...s,economy:{...s.economy,cents:0}},{chicken:1}).affordable===false&&JSON.stringify(s)===before}""")
    # Audit all market and store quotes across a complete game calendar without altering saves.
    assert page.evaluate("""()=>{const s=lifeFoundation.snapshot(),before=JSON.stringify(s),fresh=vendorFresh();for(const id of Object.keys(LIFE_MARKET)){const zone=fresh.has(id)?'market':'store';if(vendorZone(id)!==zone)return false;for(let day=0;day<336;day++){const q=vendorQuote({...s,minute:day*1440+480},id);if(q.zone!==zone||q.price!==vendorPrice(id,day)||q.remaining<0||q.remaining>q.capacity||q.nextDelivery<=day*1440+480)return false}}fresh.clear();return vendorFresh().size>0&&vendorZone('chicken')==='market'&&JSON.stringify(s)===before}""")

    assert page.evaluate("HOME_WORLD.places.every(p=>homeWorldOpen(p.x,p.y)) && !homeWorldOpen(1,7) && !homeWorldOpen(13,12)")
    assert page.evaluate("Array.from({length:8},(_,i)=>homeWorldDirection(Math.cos(i*Math.PI/4),Math.sin(i*Math.PI/4))).every((d,i)=>d===i)")
    assert page.locator('#world-clock').inner_text().startswith('Year ')
    clock_before=page.evaluate('lifeFoundation.snapshot().minute')
    verify_fps(page)
    page.screenshot(path=str(out/'world-renderer-experiment.png'))
    canvas=page.locator('#world-preview-canvas')
    initial_pos=canvas.get_attribute('data-position')
    page.keyboard.down('ArrowUp')
    page.wait_for_timeout(1050)
    page.keyboard.up('ArrowUp')
    assert canvas.get_attribute('data-direction')=='6'
    assert canvas.get_attribute('data-position')!=initial_pos
    assert page.evaluate('lifeFoundation.snapshot().minute')>clock_before
    # Joystick pointer input: rightward movement and clean release.
    page.locator('#world-stick').scroll_into_view_if_needed()
    bounds=page.locator('#world-stick').bounding_box()
    joystick_before=canvas.get_attribute('data-position')
    page.mouse.move(bounds['x']+bounds['width']*.82,bounds['y']+bounds['height']*.5)
    page.mouse.down()
    page.wait_for_timeout(500)
    page.mouse.up()
    assert canvas.get_attribute('data-direction')=='0'
    assert canvas.get_attribute('data-position')!=joystick_before
    page.wait_for_timeout(200)
    assert canvas.get_attribute('data-moving')=='false'
    page.set_viewport_size({'width':360,'height':720})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    page.screenshot(path=str(out/'world-mobile-portrait.png'))
    page.set_viewport_size({'width':900,'height':500})
    page.screenshot(path=str(out/'world-renderer-movement.png'))
    assert page.locator('#world-preview-canvas').is_visible()
    ui(page,'#world-back').click()
    assert page.evaluate('homeWorldCleanup===null')
    ui(page,'#life-title').click()
    paused_clock=page.evaluate('lifeFoundation.snapshot().minute')
    page.wait_for_timeout(500)
    assert page.evaluate('lifeFoundation.snapshot().minute')==paused_clock
    # Saved location, house transition, furniture collision, direct crop and outfit.
    assert page.evaluate("lifeFoundation.saveWorld({region:'yard',x:4,y:6.5,direction:2,outfit:'cream'})")
    page.locator('#title-life').click()
    ui(page,'#life-world-preview').click()
    page.locator('#world-interact').filter(has_text='Enter house').wait_for(state='visible')
    page.wait_for_function("!document.querySelector('#world-interact').disabled")
    assert page.evaluate("""()=>{const c=document.querySelector('#world-preview-canvas'),b=document.querySelector('#world-interact');b.click();if(c.dataset.reducedMotion==='true')return lifeFoundation.snapshot().world.region==='inside';b.click();document.querySelector('#world-settings').click();return c.dataset.focusState==='approaching'&&lifeFoundation.snapshot().world.region==='yard'&&document.querySelector('#world-dialog').hidden}""")
    page.locator('#world-heading').filter(has_text='Inside our home').wait_for(state='visible')
    assert page.locator('#world-heading').inner_text()=='Inside our home'
    assert page.evaluate("lifeFoundation.snapshot().world.region==='inside'")
    assert page.evaluate("!homeWorldOpen(4,3.5,'inside') && HOME_INTERIOR.places.every(p=>homeWorldOpen(p.x,p.y,'inside'))")
    ui(page,'#world-outfit').select_option('green')
    page.screenshot(path=str(out/'walkable-interior.png'))
    page.reload()
    page.locator('#title-life').click()
    ui(page,'#life-world-preview').click()
    assert page.locator('#world-heading').inner_text()=='Inside our home'
    assert page.locator('#world-outfit').input_value()=='green'
    if page.locator('#world-dialog').is_visible(): page.locator('#world-dialog-close').click()
    page.locator('#world-interact').filter(has_text='Go outside').click()
    page.locator('#world-heading').filter(has_text='A day at home').wait_for(state='visible')
    assert page.locator('#world-heading').inner_text()=='A day at home'
    assert page.evaluate("lifeFoundation.snapshot().world.region==='yard'")
    ui(page,'#world-back').click()
    assert page.evaluate("lifeFoundation.saveWorld({region:'yard',x:5.45,y:10.29,direction:2,outfit:'green'})")
    ui(page,'#life-world-preview').click()
    page.locator('#world-interact').filter(has_text='Plant Kalabasa').click()
    page.locator('.farm-focus[data-stage="empty"]').wait_for(state='visible')
    page.locator('#farm-focus-action').click()
    assert page.locator('.farm-focus[data-stage="seed"]').is_visible()
    page.locator('#farm-focus-action').click()
    assert page.locator('.farm-focus[data-action="water"]').is_visible()
    assert page.locator('.farm-focus .farm-droplet').count()==18
    assert page.locator('#farm-focus-action').is_disabled()
    assert page.evaluate("lifeFoundation.snapshot().plots[2].watered")
    page.locator('.farm-focus').evaluate("(el)=>Promise.all(el.getAnimations({subtree:true}).map(a=>a.finished))")
    page.screenshot(path=str(out/'farm-closeup-watering.png'))
    page.locator('#farm-focus-back').click()
    ui(page,'#world-inventory').click()
    page.locator('#life-inventory-world').click()
    assert page.evaluate("lifeFoundation.snapshot().world.x===5.45 && lifeFoundation.snapshot().world.y===10.29")
    page.screenshot(path=str(out/'direct-world-farming.png'))
    ui(page,'#world-back').click()
    ui(page,'#life-title').click()
    # Connected barangay: enter road, reopen, use market, return home.
    assert page.evaluate("lifeFoundation.saveWorld({region:'yard',x:13.1,y:6.7,direction:0,outfit:'green'})")
    page.locator('#title-life').click()
    ui(page,'#life-world-preview').click()
    page.locator('#world-interact').filter(has_text='Road to barangay').click()
    page.locator('#world-heading').filter(has_text='Our barangay').wait_for(state='visible')
    assert page.locator('#world-heading').inner_text()=='Our barangay'
    assert page.evaluate("lifeFoundation.snapshot().world.region==='barangay'")
    verify_fps(page)
    ui(page,'#world-map').click()
    assert 'Palengke' in page.locator('#world-map-panel').inner_text()
    page.screenshot(path=str(out/'barangay-entry.png'))
    page.reload()
    page.locator('#title-life').click()
    ui(page,'#life-world-preview').click()
    assert page.locator('#world-heading').inner_text()=='Our barangay'
    assert page.locator('#world-outfit').input_value()=='green'
    ui(page,'#world-back').click()
    assert page.evaluate("lifeFoundation.saveWorld({region:'barangay',x:12,y:7.65,direction:2,outfit:'green'})")
    ui(page,'#life-world-preview').click()
    page.locator('#world-interact').filter(has_text='Sari-sari store').click()
    assert page.locator('[data-life-market-tab="store"]').get_attribute('aria-pressed')=='true'
    page.locator('#life-market-world').click()
    assert page.locator('#world-heading').inner_text()=='Our barangay'
    ui(page,'#world-back').click()
    assert page.evaluate("lifeFoundation.saveWorld({region:'barangay',x:18.5,y:19.3,direction:2,outfit:'green'})")
    ui(page,'#life-world-preview').click()
    page.locator('#world-interact').filter(has_text='Riverside path').click()
    page.locator('#world-location').filter(has_text='not walkable').wait_for(state='visible',timeout=5000)
    page.screenshot(path=str(out/'barangay-riverside.png'))
    ui(page,'#world-back').click()
    assert page.evaluate("lifeFoundation.saveWorld({region:'barangay',x:1.1,y:10.5,direction:2,outfit:'green'})")
    ui(page,'#life-world-preview').click()
    page.locator('#world-interact').filter(has_text='Road home').click()
    page.locator('#world-heading').filter(has_text='A day at home').wait_for(state='visible')
    assert page.locator('#world-heading').inner_text()=='A day at home'
    assert page.evaluate("lifeFoundation.snapshot().world.region==='yard'")
    ui(page,'#world-back').click()
    ui(page,'#life-title').click()
    # Persistent kitchen: check inventory gate, real entry, cancel, reload recovery.
    page.locator('#title-life').click()
    ui(page,'#life-stock-cook').click()
    assert page.locator('[data-life-recipe]').count()==19
    assert page.locator('[data-life-cook-recipe="adobo"]').is_disabled()
    page.locator('#life-kitchen-market').click()
    for _ in range(3):
        ui(page,'[data-life-buy="garlic"]').click()
    page.locator('[data-life-market-tab="store"]').click()
    ui(page,'[data-life-buy="soy_vinegar"]').click()
    ui(page,'[data-life-buy="laurel"]').click()
    page.locator('#life-market-back').click()
    ui(page,'#life-stock-cook').click()
    assert page.locator('[data-life-cook-recipe="adobo"]').is_enabled()
    page.screenshot(path=str(out/'persistent-kitchen.png'))
    page.locator('[data-life-recipe="adobo"] details').evaluate("(el)=>el.open=true")
    ui(page,'[data-life-cook-recipe="adobo"]').click()
    assert page.locator('main').get_attribute('data-screen')=='cook'
    assert page.evaluate("lifeActiveRun==='adobo' && detailedRun && steps.every(t=>t.loc==='KUSINA') && lifeFoundation.snapshot().stock.chicken===0")
    page.screenshot(path=str(out/'persistent-cooking.png'))
    # Targeted thermal stage fixture; preserve real gameplay tests separately.
    assert page.evaluate("""()=>{step=steps.findIndex(t=>t.type==='stir');done=new Set();heat=40;render();const before=lifeFoundation.snapshot().minute;mark(0);mark(1);const w=cookWait;if(!w||w.target!==45||step!==w.step)return false;clearInterval(w.timer);const first=w.last;cookingWaitTick(w,first+500,true);if(w.elapsed!==0||lifeFoundation.snapshot().minute!==before)return false;const speed=lifeFoundation.snapshot().speed;for(let i=0;i<Math.ceil(10*speed/12);i++)cookingWaitTick(w,w.last+500,false);return w.elapsed>=9.9&&w.elapsed<=10.1&&Math.abs(lifeFoundation.snapshot().minute-before-w.elapsed)<.001&&step===w.step&&document.querySelector('[data-timed-progress]')!==null}""")
    page.screenshot(path=str(out/'timed-adobo-simmering.png'))
    # Reload a real active timed screen; clock and reservation must remain exactly in sync.
    saved_timing=page.evaluate("""()=>{if(!lifeFoundation.flush())throw Error('checkpoint flush');const s=lifeFoundation.snapshot();return {minute:s.minute,job:s.cookJob}}""")
    page.reload()
    page.locator('#title-life').click()
    ui(page,'#life-stock-cook').click()
    ui(page,'#life-resume-cook').click()
    resumed=page.evaluate("""()=>{const w=cookWait;if(!w)throw Error('missing resumed timer');clearInterval(w.timer);const s=lifeFoundation.snapshot();return {step,elapsed:w.elapsed,minute:s.minute,reservation:s.cookJob.reservation}}""")
    assert resumed['step']==saved_timing['job']['progress']['step']
    # The first timer callback may have run after click; elapsed and calendar deltas must agree.
    assert resumed['elapsed']>=saved_timing['job']['progress']['elapsed']
    assert abs((resumed['minute']-saved_timing['minute'])-(resumed['elapsed']-saved_timing['job']['progress']['elapsed']))<.001
    assert resumed['reservation']==saved_timing['job']['reservation']
    # Real touch-size heat controls and explicit save/exit, with deterministic time advancement.
    for w,h in [(873,393),(393,873),(800,360)]:
        page.set_viewport_size({'width':w,'height':h})
        assert page.evaluate("""()=>['#life-cook-pause','#life-heat-controls',...Array.from(document.querySelectorAll('[data-life-heat]')).map(e=>'[data-life-heat="'+e.dataset.lifeHeat+'"]')].every(sel=>{const r=document.querySelector(sel).getBoundingClientRect();return r.width>0&&r.height>0&&r.left>=0&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight+1})""")
    page.set_viewport_size({'width':873,'height':393})
    page.locator('[data-life-heat="off"]').click()
    assert page.evaluate("""()=>{const w=cookWait,a=w.elapsed,m=lifeFoundation.snapshot().minute;cookingWaitTick(w,w.last+500,false);return w.elapsed===a&&lifeFoundation.snapshot().minute>m&&heatEstimate(w,steps[step])===null}""")
    page.locator('[data-life-heat="low"]').click()
    assert page.evaluate("""()=>{const w=cookWait,a=w.elapsed,m=lifeFoundation.snapshot().minute;cookingWaitTick(w,w.last+500,false);return Math.abs((w.elapsed-a)*2-(lifeFoundation.snapshot().minute-m))<.001}""")
    page.locator('[data-life-heat="high"]').click()
    assert page.evaluate("""()=>{const w=cookWait,p=cookHeatStress;cookingWaitTick(w,w.last+500,false);return cookHeatStress>p&&heatBehavior(steps[step],heat).state==='high'}""")
    page.screenshot(path=str(out/'timed-adobo-high-heat.png'))
    page.locator('[data-life-heat="ideal"]').click()
    page.screenshot(path=str(out/'timed-adobo-ideal-heat.png'))
    page.locator('#life-cook-pause').click()
    paused=page.evaluate("lifeFoundation.snapshot()")
    assert paused['cookJob']['progress']['heatStress']>0 and paused['cookJob']['reservation']==resumed['reservation']
    page.wait_for_timeout(600)
    assert page.evaluate("lifeFoundation.snapshot().minute")==paused['minute']
    ui(page,'#life-resume-cook').click()
    assert page.evaluate("""()=>{if(!cookWait)return false;clearInterval(cookWait.timer);return cookHeatStress>0&&heatBehavior(steps[step],heat).state==='ideal'&&cookWait.elapsed>=10}""")
    assert page.evaluate("""()=>heatBehavior({type:'marinate'},100).rate===1&&heatBehavior({type:'prepFlanCool'},100).stress===0&&heatBehavior({type:'prepAuthentic',destination:'prep',vessel:'glass'},100).state==='passive'""")
    assert page.evaluate("""()=>{const w=cookWait,prev=step;while(cookWait===w&&w.elapsed<w.target)cookingWaitTick(w,w.last+500,false);return cookWait===null&&step===prev+1&&pending===null}""")
    assert page.evaluate("""()=>Object.keys(recipes).every(id=>Object.values(LIFE_COOK_MINUTES[id]).every(n=>Number.isFinite(n)&&n>0))&&timedStageMinutes('halo','stir')===0&&timedStageMinutes('inasal','marinate')===60""")
    page.locator('#menu').click()
    assert page.locator('[data-life-cook-recipe="adobo"]').is_enabled()
    assert page.evaluate("lifeFoundation.snapshot().cookJob===null && lifeFoundation.usable('chicken')===1 && !started && pending===null")
    page.locator('[data-life-recipe="adobo"] details').evaluate("(el)=>el.open=true")
    ui(page,'[data-life-cook-recipe="adobo"]').click()
    page.reload()
    page.locator('#title-life').click()
    ui(page,'#life-stock-cook').click()
    assert page.locator('#life-resume-cook').is_visible()
    assert page.evaluate("lifeFoundation.snapshot().cookJob.recipe==='adobo' && lifeFoundation.usable('chicken')===0")
    page.locator('#life-cancel-cook').click()
    assert page.evaluate("lifeFoundation.usable('chicken')===1 && lifeFoundation.snapshot().meals.adobo===0 && household.coins===123")
    # Alpha2 core invariants, isolated storage: no mutation of the real profile.
    report=page.evaluate("""()=>{
      const map=new Map();let fail=false,writes=0;
      const storage={get length(){return map.size},key:i=>[...map.keys()][i],getItem:k=>map.has(k)?map.get(k):null,setItem:(k,v)=>{if(fail&&k===LIFE_KEY)throw Error('test quota');writes++;map.set(k,v)}};
      const check=(v,m)=>{if(!v)throw Error(m)};
      const old={schema:1,revision:5,minute:1800,speed:48,plots:[{phase:'seed',growth:0,watered:false},{phase:'empty',growth:0,watered:false},{phase:'empty',growth:0,watered:false}],stock:{tomato:7,eggplant:1,squash:0}};
      map.set(LIFE_KEY,JSON.stringify(old));let f=createLifeFoundation(storage),id=f.snapshot().profileId;
      check(f.snapshot().schema===19&&f.snapshot().stock.tomato===7&&f.snapshot().minute===1800,'schema1 upgrade');
      check(map.get('luto-life-schema1-backup')===JSON.stringify(old),'raw schema1 backup');
      f=createLifeFoundation(storage);check(f.snapshot().profileId===id,'idempotent upgrade');
      check(Object.keys(LIFE_ITEM_CATALOG).length>40&&LIFE_ITEM_CATALOG.chicken_breast.unit==='portion','catalog');
      check(!f.reserve({tomato:8})&&!f.reserve({unknown:1})&&!f.reserve({tomato:-1}),'invalid reservation');
      const tx=f.reserve({tomato:4,eggplant:1});check(tx&&f.snapshot().stock.tomato===3,'reserve');
      f=createLifeFoundation(storage);check(f.snapshot().reservations[tx].tomato===4,'resume reservation');
      check(!f.settle(tx,{tomato:5}),'overconsumption blocked');
      check(f.settle(tx,{tomato:2})&&!f.settle(tx),'settle once');
      check(f.snapshot().stock.tomato===5&&f.snapshot().stock.eggplant===1,'return unused and conserve');
      const cancel=f.reserve({tomato:3});check(f.settle(cancel)&&f.snapshot().stock.tomato===5,'cancel returns stock');
      const raw=map.get(LIFE_KEY),count=writes;
      check(f.tick(0.25)&&f.tick(0.25)&&writes===count&&map.get(LIFE_KEY)===raw,'clock buffered');
      check(f.flush()&&writes===count+2,'checkpoint');
      const before=f.snapshot();fail=true;check(!f.reserve({tomato:1})&&f.snapshot().stock.tomato===before.stock.tomato,'failed storage no stock change');fail=false;
      check(f.setSpeed(12),'recover from write failure');
      const future=JSON.stringify({schema:99,payload:'preserve me'});map.set(LIFE_KEY,future);f=createLifeFoundation(storage);
      check(f.status().blocked&&!f.act(0)&&!f.reserve({tomato:1})&&map.get(LIFE_KEY)===future,'future schema protected');
      map.clear();f=createLifeFoundation(storage);check(f.setSpeed(48)&&f.setSpeed(12),'recovery fixture');
      let bad=JSON.parse(map.get(LIFE_KEY));bad.stock.tomato=9000;map.set(LIFE_KEY,JSON.stringify(bad));
      f=createLifeFoundation(storage);check(f.snapshot().stock.tomato===0&&f.status().error.includes('Recovered'),'checksum detects tampering');
      check(f.advanceMinutes(1080)&&f.clock().day===2&&f.clock().hour===0,'midnight rollover');
      check(f.sleep()&&f.clock().day===2&&f.clock().hour===6,'pre-dawn sleep');
      check(f.saveSlot(1)&&f.slotInfo(1).status==='ready','manual slot save');
      const transfer=f.exportBackup(),savedMinute=f.snapshot().minute,activeId=f.snapshot().profileId;
      check(f.advanceMinutes(120)&&f.saveSlot(2),'second independent slot');
      const slot2=map.get('luto-life-manual-slot-2'),beforeBad=map.get(LIFE_KEY);
      check(!f.importBackup('invalid')&&!f.importBackup(future)&&map.get(LIFE_KEY)===beforeBad,'reject invalid import');
      check(f.restoreSlot(1)&&f.snapshot().minute===savedMinute&&map.get('luto-life-manual-slot-2')===slot2,'restore slot isolation');
      check(f.importBackup(transfer)&&f.snapshot().profileId===activeId,'backup transfer identity');
      map.set('luto-life-manual-slot-3',future);
      check(!f.saveSlot(3)&&!f.restoreSlot(3)&&map.get('luto-life-manual-slot-3')===future,'protect future slot');
      const recoveryMinute=JSON.parse(map.get(LIFE_RECOVERY)).minute;
      map.delete(LIFE_KEY);f=createLifeFoundation(storage);
      check(f.snapshot().minute===recoveryMinute&&f.status().error.includes('Recovered'),'recover missing primary');
      check(f.slotInfo(1).status==='ready'&&f.slotInfo(2).status==='ready','slot persistence after reload');
      // Isolated economy and schema 2 -> 3 migration, with legacy fixture untouched.
      map.clear();map.set('luto-household-v1',JSON.stringify({coins:123,stock:{Laurel:2}}));
      f=createLifeFoundation(storage);let old2=JSON.parse(f.exportBackup());delete old2.checksum;delete old2.economy;old2.schema=2;old2.stock.tomato=4;
      let h=2166136261,raw2=JSON.stringify(old2);for(let i=0;i<raw2.length;i++)h=Math.imul(h^raw2.charCodeAt(i),16777619);
      raw2=JSON.stringify({...old2,checksum:(h>>>0).toString(16).padStart(8,'0')});map.set(LIFE_KEY,raw2);f=createLifeFoundation(storage);
      check(f.snapshot().schema===19&&f.snapshot().stock.tomato===4&&f.snapshot().economy.cents===10000,'schema2 migration');
      check(map.get('luto-life-schema2-backup')===raw2,'raw schema2 backup');
      check(f.buy('chicken')&&f.snapshot().economy.cents===6500,'purchase atomic');
      check(!f.buy('chicken',99)&&!f.buy('unknown')&&!f.buy('chicken',-1),'invalid purchase');
      const hold=f.reserve({tomato:4});check(hold&&!f.sell('tomato'),'reserved stock cannot sell');check(f.settle(hold),'release stock');
      check(f.sell('tomato',2)&&f.snapshot().economy.cents===7300&&f.snapshot().stock.tomato===2,'sale atomic');
      fail=true;check(!f.buy('garlic')&&f.snapshot().economy.cents===7300&&!f.snapshot().stock.garlic,'failed write no charge');fail=false;
      check(!f.collectEggs()&&f.feedHen()&&f.feedHen()&&f.feedHen()&&!f.feedHen()&&f.collectEggs()&&!f.collectEggs(),'egg daily limits');
      f=createLifeFoundation(storage);check(f.snapshot().economy.cents===7300&&f.snapshot().stock.chicken===1&&f.snapshot().stock.egg===2&&!f.collectEggs(),'reload no duplicate grant or collection');
      check(f.sleep()&&f.feedHen()&&f.feedHen()&&f.feedHen()&&f.collectEggs()&&f.snapshot().stock.egg===4,'next calendar day');
      check(JSON.parse(map.get('luto-household-v1')).coins===123&&JSON.parse(map.get('luto-household-v1')).stock.Laurel===2,'legacy unchanged');
      check(f.snapshot().economy.ledger.map(t=>t.id).join(',')==='1,2,3,4,5','ledger order');
      // Schema 3 migration preserves quantities, wallet, and outstanding reservations.
      const heldEgg=f.reserve({egg:1});check(heldEgg,'held egg fixture');
      let old3=JSON.parse(f.exportBackup());delete old3.checksum;delete old3.batches;delete old3.nextBatch;old3.schema=3;
      let h3=2166136261,raw3=JSON.stringify(old3);for(let i=0;i<raw3.length;i++)h3=Math.imul(h3^raw3.charCodeAt(i),16777619);
      raw3=JSON.stringify({...old3,checksum:(h3>>>0).toString(16).padStart(8,'0')});map.set(LIFE_KEY,raw3);f=createLifeFoundation(storage);
      check(f.snapshot().schema===19&&f.snapshot().economy.cents===7300&&f.snapshot().reservations[heldEgg].egg===1,'schema3 migration conservation');
      check(map.get('luto-life-schema3-backup')===raw3&&f.inventoryBatches().every(b=>b.source==='migration'),'migration provenance');
      check(f.settle(heldEgg)&&f.usable('egg')===4,'return migrated reservation');
      // Distinct purchase dates and earliest-expiring stock consumed first.
      map.clear();f=createLifeFoundation(storage);
      check(f.buy('tomato',3)&&f.sleep()&&f.buy('tomato',2),'two batches');
      let first=f.inventoryBatches()[0],second=f.inventoryBatches()[1];
      check(first.expires<second.expires&&first.source==='purchase','batch provenance');
      const freshTx=f.reserve({tomato:2});check(freshTx&&f.usable('tomato')===3,'batch reservation');
      const locked=f.inventoryBatches().find(b=>b.reservation===freshTx);
      check(locked.expires===first.expires&&!f.moveBatch(locked.id,'fridge'),'oldest batch reserved and protected');
      check(f.settle(freshTx,{tomato:1})&&f.usable('tomato')===4,'partial consumption conservation');
      check(f.inventoryBatches().filter(b=>b.expires===first.expires).reduce((n,b)=>n+b.qty,0)===2,'cancel preserves expiry');
      check(f.moveBatch(second.id,'fridge'),'refrigeration');
      const cooled=f.inventoryBatches().find(b=>b.id===second.id);
      check(cooled.expires>second.expires&&cooled.acquired===second.acquired,'remaining life extended');
      check(f.moveBatch(second.id,'pantry')&&f.inventoryBatches().find(b=>b.id===second.id).expires<=second.expires,'no freshness reset');
      f=createLifeFoundation(storage);check(f.usable('tomato')===4,'batch persistence');
      for(let i=0;i<5;i++)check(f.sleep(),'advance to expiry');
      check(f.usable('tomato')===0&&!f.sell('tomato')&&!f.reserve({tomato:1}),'expired sale and reservation blocked');
      const spoiled=f.inventoryBatches()[0];check(!f.moveBatch(spoiled.id,'fridge')&&f.discardBatch(spoiled.id),'expired cannot revive; compost');
      check(f.snapshot().stock.tomato===4-spoiled.qty,'compost conservation');
      // Offline time is injected for deterministic tests, never real-time waiting.
      map.clear();let wall=1000000;f=createLifeFoundation(storage,()=>wall);
      check(!f.snapshot().offlineFarm.enabled&&f.act(0)&&f.act(0),'offline disabled by default');
      check(f.suspendFarm(),'disabled suspension');wall+=48*60000;f=createLifeFoundation(storage,()=>wall);
      check(f.snapshot().plots[0].growth===0,'disabled no growth');
      check(f.setOfflineFarm(true)&&f.act(1)&&f.act(1)&&f.act(2),'opt in, two watered and one dry plot');
      check(f.buy('tomato')&&f.suspendFarm(),'leave with produce');
      const suspended=f.snapshot(),offlineBackup=f.exportBackup();
      wall+=12*60000;check(f.suspendFarm()&&f.snapshot().offlineFarm.awaySince===suspended.offlineFarm.awaySince,'duplicate suspension preserves anchor');
      check(f.resumeFarm()===0&&f.snapshot().plots[0].growth===0,'short absence no growth');
      check(f.suspendFarm(),'new absence');wall+=10*24*60*60000;
      f=createLifeFoundation(storage,()=>wall);let resumed=f.snapshot();
      check(resumed.plots[0].growth===1&&resumed.plots[1].growth===1&&resumed.plots[2].growth===0&&!resumed.plots[0].watered,'one growth step, watered crops only');
      check(resumed.minute===suspended.minute&&JSON.stringify(resumed.economy)===JSON.stringify(suspended.economy)&&JSON.stringify(resumed.batches)===JSON.stringify(suspended.batches)&&JSON.stringify(resumed.stock)===JSON.stringify(suspended.stock),'no time, currency, eggs, inventory or freshness advancement');
      check(f.resumeFarm()===0,'duplicate resume blocked');f=createLifeFoundation(storage,()=>wall);check(f.snapshot().plots[0].growth===1,'no repeated grant on reload');
      check(f.act(0)&&f.suspendFarm(),'water again');wall-=60000;check(f.resumeFarm()===0&&f.snapshot().plots[0].growth===1,'backward clock rejected');
      check(f.suspendFarm(),'new valid absence');wall+=24*60000;fail=true;check(f.resumeFarm()===0&&f.snapshot().plots[0].growth===1,'failed save no grant');fail=false;
      check(f.resumeFarm()===1&&f.snapshot().plots[0].growth===2,'retry grants once after write recovers');
      check(f.importBackup(offlineBackup)&&f.snapshot().offlineFarm.awaySince===null&&f.resumeFarm()===0,'restoring backup clears old absence');
      check(f.setOfflineFarm(false)&&f.suspendFarm()&&f.snapshot().offlineFarm.awaySince===null,'opt out');
      // Upgrade an actual schema 4 payload without changing stock, balance or clock.
      let old4=JSON.parse(f.exportBackup());delete old4.checksum;delete old4.offlineFarm;old4.schema=4;
      let h4=2166136261,raw4=JSON.stringify(old4);for(let i=0;i<raw4.length;i++)h4=Math.imul(h4^raw4.charCodeAt(i),16777619);
      raw4=JSON.stringify({...old4,checksum:(h4>>>0).toString(16).padStart(8,'0')});map.set(LIFE_KEY,raw4);f=createLifeFoundation(storage,()=>wall);
      check(f.snapshot().schema===19&&!f.snapshot().offlineFarm.enabled&&f.snapshot().stock.tomato===old4.stock.tomato&&f.snapshot().economy.cents===old4.economy.cents&&map.get('luto-life-schema4-backup')===raw4,'schema 4 migration');
      // Each recipe is independently exercised using a migrated fixture with exactly its inputs.
      check(Object.keys(LIFE_RECIPES).length===19,'nineteen recipe contracts');
      for(const [id,def] of Object.entries(LIFE_RECIPES)){
        map.clear();f=createLifeFoundation(storage);
        let fixture=JSON.parse(f.exportBackup());delete fixture.checksum;fixture.schema=2;
        for(const k of Object.keys(fixture.stock))fixture.stock[k]=def.inputs[k]||0;
        let raw=JSON.stringify(fixture),h=2166136261;for(let i=0;i<raw.length;i++)h=Math.imul(h^raw.charCodeAt(i),16777619);
        map.set(LIFE_KEY,JSON.stringify({...fixture,checksum:(h>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
        check(f.recipeStatus(id).ready,'ready '+id);
        check(f.beginCook(id)&&!f.beginCook(id),'reserve exactly once '+id);
        const job=f.snapshot().cookJob,parents=f.inventoryBatches().filter(b=>b.reservation===job.reservation);
        check(!f.settle(job.reservation),'recipe reservation protected');
        f=createLifeFoundation(storage);check(f.snapshot().cookJob.recipe===id&&f.cancelCook()&&f.recipeStatus(id).ready,'restart cancel conservation '+id);
        check(f.beginCook(id),'reserve again '+id);
        fail=true;check(!f.finishCook(id)&&f.snapshot().meals[id]===0&&f.snapshot().cookJob.recipe===id,'atomic failed write '+id);fail=false;
        check(f.finishCook(id)&&!f.finishCook(id),'serve once '+id);
        check(f.snapshot().meals[id]===1&&f.snapshot().economy.cents===10000&&!f.recipeStatus(id).ready,'meal no free money or replay '+id);
        for(const [k,n] of Object.entries(def.inputs))check(f.snapshot().stock[k]===0,'consume '+k);
        for(const [k,n] of Object.entries(def.leftovers)){const source=k.startsWith('chicken_')?'chicken':k==='pork_portion'?'pork':'egg';check(f.usable(k)===n&&f.inventoryBatches().find(b=>b.item===k).expires<=Math.min(...parents.filter(b=>b.item===source).map(b=>b.expires)),'leftover age '+k)}
        f=createLifeFoundation(storage);check(f.snapshot().meals[id]===1&&f.snapshot().cookJob===null,'reload completed '+id);
      }
      for(const [id,inputs] of Object.entries(LIFE_CUT_PLANS)){
        map.clear();f=createLifeFoundation(storage);
        let fixture=JSON.parse(f.exportBackup());delete fixture.checksum;fixture.schema=2;
        for(const k of Object.keys(fixture.stock))fixture.stock[k]=inputs[k]||0;
        let raw=JSON.stringify(fixture),h=2166136261;for(let i=0;i<raw.length;i++)h=Math.imul(h^raw.charCodeAt(i),16777619);
        map.set(LIFE_KEY,JSON.stringify({...fixture,checksum:(h>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
        check(!f.recipeStatus(id).ready&&f.recipeStatus(id,'cuts').ready,'stored cut alternative '+id);
        check(f.beginCook(id,'cuts'),'reserve cuts '+id);f=createLifeFoundation(storage);
        check(f.snapshot().cookJob.variant==='cuts'&&f.cancelCook()&&f.recipeStatus(id,'cuts').ready,'cut cancel '+id);
        check(f.beginCook(id,'cuts')&&f.finishCook(id)&&!f.finishCook(id),'serve stored cuts '+id);
        check(Object.values(f.snapshot().stock).every(n=>n===0)&&f.snapshot().meals[id]===1,'no minted leftovers '+id);
      }
      // New catalog migration preserves old packs, prices and outstanding reservations.
      map.clear();f=createLifeFoundation(storage);
      check(f.buy('soy_vinegar'),'legacy pack purchase');
      const oldReservation=f.reserve({soy_vinegar:1}),oldProfile=JSON.parse(f.exportBackup());
      delete oldProfile.checksum;oldProfile.schema=16;for(const [k] of AUTHENTIC_SUPPLIES)delete oldProfile.stock[k];
      let raw16=JSON.stringify(oldProfile),h16=2166136261;for(let i=0;i<raw16.length;i++)h16=Math.imul(h16^raw16.charCodeAt(i),16777619);
      raw16=JSON.stringify({...oldProfile,checksum:(h16>>>0).toString(16).padStart(8,'0')});map.set(LIFE_KEY,raw16);f=createLifeFoundation(storage);
      check(f.snapshot().schema===19&&map.get('luto-life-schema16-backup')===raw16&&f.snapshot().reservations[oldReservation].soy_vinegar===1&&f.snapshot().stock.peppercorn===0&&f.snapshot().economy.cents===8500,'catalog upgrade preserves ledger and reservation');
      check(f.settle(oldReservation)&&f.usable('soy_vinegar')===1,'legacy reservation return');
      // All 25 authentic whole/stored-cut transactions, including new independent seasonings.
      for(const id of Object.keys(AUTHENTIC_RECIPES))for(const variant of ['authentic','authentic-cuts']){
        const def=recipeContract(id,variant);if(!def)continue;
        map.clear();f=createLifeFoundation(storage);
        let fixture=JSON.parse(f.exportBackup());delete fixture.checksum;fixture.schema=2;
        for(const k of Object.keys(fixture.stock))fixture.stock[k]=def.inputs[k]||0;
        let raw=JSON.stringify(fixture),h=2166136261;for(let i=0;i<raw.length;i++)h=Math.imul(h^raw.charCodeAt(i),16777619);
        map.set(LIFE_KEY,JSON.stringify({...fixture,checksum:(h>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
        check(f.recipeStatus(id,variant).ready&&f.beginCook(id,variant),'authentic reserve '+id+' '+variant);
        f=createLifeFoundation(storage);
        check(f.snapshot().cookJob.variant===variant&&f.cancelCook()&&f.recipeStatus(id,variant).ready,'authentic cancel '+id);
        check(f.beginCook(id,variant)&&f.finishCook(id,100)&&!f.finishCook(id),'authentic serve once '+id);
        for(const k of Object.keys(def.inputs))check(f.snapshot().stock[k]===0,'authentic consume '+k);
        for(const [k,n] of Object.entries(def.leftovers))check(f.usable(k)===n,'authentic leftovers '+k);
      }
      map.clear();f=createLifeFoundation(storage);
      check(f.snapshot().world.region==='yard'&&f.snapshot().world.outfit==='cream','default world');
      const indoor={region:'inside',x:4,y:6.7,direction:2,outfit:'green'};
      check(f.saveWorld(indoor),'save interior');
      check(!f.saveWorld({...indoor,x:4,y:3.5})&&!f.saveWorld({...indoor,outfit:'invalid'})&&!f.saveWorld({...indoor,region:'missing'}),'reject invalid world locations and outfit');
      f=createLifeFoundation(storage);check(JSON.stringify(f.snapshot().world)===JSON.stringify(indoor),'persist location and outfit');
      check(f.saveSlot(1)&&f.saveWorld({region:'yard',x:8,y:9,direction:0,outfit:'blue'})&&f.restoreSlot(1)&&f.snapshot().world.region==='inside','slot includes world position');
      let schema7=JSON.parse(f.exportBackup());delete schema7.checksum;delete schema7.world;schema7.schema=7;
      let r7=JSON.stringify(schema7),h7=2166136261;for(let i=0;i<r7.length;i++)h7=Math.imul(h7^r7.charCodeAt(i),16777619);
      map.set(LIFE_KEY,JSON.stringify({...schema7,checksum:(h7>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
      check(f.snapshot().schema===19&&f.snapshot().world.region==='yard'&&f.snapshot().world.x===8,'schema7 world migration');
      // Flood-fill walkable positions at quarter-tile intervals to check all stations.
      for(const [region,layout] of Object.entries(WORLD_REGIONS)){
        const seen=new Set(),queue=[[Math.round(layout.spawn.x*4),Math.round(layout.spawn.y*4)]];
        for(let i=0;i<queue.length;i++){const [x,y]=queue[i],key=x+','+y;if(seen.has(key)||!homeWorldOpen(x/4,y/4,region))continue;seen.add(key);for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]])queue.push([x+dx,y+dy])}
        check(layout.places.every(p=>[...seen].some(k=>{const [x,y]=k.split(',').map(Number);return Math.hypot(x/4-p.x,y/4-p.y)<.6})),'reachable stations '+region);
      }
      check(Object.values(WORLD_LINKS).every(e=>homeWorldOpen(e.x,e.y,e.region)),'portal safe landing');
      let river={x:18.5,y:19};for(let i=0;i<100;i++)river=homeWorldMove(river,0,1,.05,'barangay');
      check(river.y<19.77&&river.y>19.6&&!homeWorldOpen(18.5,21,'barangay'),'river barrier');
      check(barangayPeople('Night').length===0&&barangayPeople('Morning').length===3&&barangayPeople('Afternoon').every(n=>homeWorldOpen(n.x,n.y,'barangay')),'daily schedule positions');
      for(let d=0;d<7;d++)for(let m=360;m<1140;m+=.5)check(barangayAt(d*1440+m).every(n=>homeWorldOpen(n.x,n.y,'barangay')),'safe NPC route');
      check(barangayAt(735).every(n=>n.moving)&&barangayAt(1200).length===0,'walk and rest schedule');
      check(barangayAt(4*1440+735).every(n=>!n.moving&&n.weather==='rain'),'rain shelter');
      check(barangayWeather(4)==='rain'&&barangayWeather(11)==='rain','deterministic weather');
      check(f.saveWorld({region:'barangay',x:12,y:12.4,direction:2,outfit:'green'}),'save village');
      f=createLifeFoundation(storage);check(f.snapshot().world.region==='barangay','reload village');
      map.clear();f=createLifeFoundation(storage);
      check(!f.careGoat('feed')&&!f.helpVillager('sabel'),'adoption and greeting required');
      check(f.adoptGoat()&&!f.adoptGoat()&&f.snapshot().economy.cents===6000,'single goat adoption');
      check(!f.careGoat('milk')&&f.careGoat('feed')&&!f.careGoat('feed')&&f.careGoat('water'),'daily care');
      fail=true;check(!f.careGoat('milk')&&f.usable('goat_milk')===0,'failed milk write atomic');fail=false;
      check(f.careGoat('milk')&&!f.careGoat('milk')&&f.usable('goat_milk')===1,'milk once');
      check(f.inventoryBatches().find(b=>b.item==='goat_milk').storage==='fridge'&&f.sell('goat_milk'),'milk storage and sale');
      check(f.talkVillager('sabel')&&!f.talkVillager('sabel')&&!f.helpVillager('sabel')&&f.buy('tomato',2),'greet once and require stock');
      fail=true;check(!f.helpVillager('sabel')&&f.usable('tomato')===2,'failed delivery atomic');fail=false;
      check(f.helpVillager('sabel')&&!f.helpVillager('sabel')&&f.usable('tomato')===0&&f.dailyStatus().relations.sabel.points===5,'delivery once');
      check(f.buyDecor('woven')&&!f.buyDecor('woven')&&!f.buyDecor('unknown'),'decor once');
      f=createLifeFoundation(storage);check(f.dailyStatus().goat.milk&&f.dailyStatus().decor.woven&&f.dailyStatus().relations.sabel.points===5,'daily life reload');
      check(f.sleep()&&f.talkVillager('sabel')&&!f.dailyStatus().goat.milk&&!f.dailyStatus().goat.feed,'daily reset');
      map.clear();f=createLifeFoundation(storage);
      let old9=JSON.parse(f.exportBackup());delete old9.checksum;delete old9.daily;delete old9.stock.goat_milk;old9.schema=9;old9.world.x=8;old9.world.y=2;
      let r9=JSON.stringify(old9),h9=2166136261;for(let i=0;i<r9.length;i++)h9=Math.imul(h9^r9.charCodeAt(i),16777619);
      map.set(LIFE_KEY,JSON.stringify({...old9,checksum:(h9>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
      check(!f.status().blocked&&f.snapshot().schema===19&&f.snapshot().stock.goat_milk===0&&homeWorldOpen(f.snapshot().world.x,f.snapshot().world.y),'schema9 migration');
      for(const [id,event] of Object.entries(LIFE_OCCASIONS)){
        map.clear();f=createLifeFoundation(storage);
        let fixture=JSON.parse(f.exportBackup());delete fixture.checksum;fixture.schema=2;fixture.minute=event.start*1440+360;
        for(const k of Object.keys(fixture.stock))fixture.stock[k]=0;
        for(const dish of event.dishes)for(const [k,n] of Object.entries(LIFE_RECIPES[dish].inputs))fixture.stock[k]+=n;
        let raw=JSON.stringify(fixture),h=2166136261;for(let i=0;i<raw.length;i++)h=Math.imul(h^raw.charCodeAt(i),16777619);
        map.set(LIFE_KEY,JSON.stringify({...fixture,checksum:(h>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
        check(f.occasionStatus().active===id&&!f.celebrateOccasion(id),'event preparation gate '+id);
        for(const dish of event.dishes){check(f.beginCook(dish),'start event dish '+dish);fail=true;check(!f.finishCook(dish),'event save failure');fail=false;check(f.finishCook(dish),'serve event dish '+dish)}
        check(f.occasionStatus().events.find(e=>e.id===id).ready,'all dishes ready '+id);
        fail=true;check(!f.celebrateOccasion(id)&&f.occasionStatus().album.length===0,'album rollback');fail=false;
        check(f.celebrateOccasion(id)&&!f.celebrateOccasion(id),'celebrate once '+id);
        f=createLifeFoundation(storage);check(f.occasionStatus().album.length===1&&f.occasionStatus().events.find(e=>e.id===id).progress.celebrated,'memory reload '+id);
        for(let d=0;d<336;d++)check(f.advanceMinutes(1440),'daily advance');
        check(!f.occasionStatus().events.find(e=>e.id===id).progress.celebrated&&!f.celebrateOccasion(id)&&f.occasionStatus().album.length===1,'annual reset '+id);
      }
      map.clear();f=createLifeFoundation(storage);
      for(let d=0;d<8;d++)check(f.advanceMinutes(1440),'daily advance');
      check(!f.occasionStatus().active&&!f.celebrateOccasion('birthday'),'missed event no forced penalty');
      map.clear();f=createLifeFoundation(storage);
      check(f.openCarinderia()&&!f.openCarinderia()&&f.carinderiaStatus().orders.length===3,'daily orders generated once');
      let customer=f.carinderiaStatus().orders[0],dish=customer.recipe;
      check(!f.beginCook(dish,'whole',customer.id),'customer stock gate');
      for(const [k,n] of Object.entries(LIFE_RECIPES[dish].inputs))check(f.buy(k,n),'buy customer stock');
      const balance=f.snapshot().economy.cents;
      check(!f.beginCook(dish,'whole',999)&&f.beginCook(dish,'whole',customer.id),'valid customer order only');
      f=createLifeFoundation(storage);check(f.snapshot().cookJob.orderId===customer.id&&f.cancelCook(),'customer reservation survives reload and cancels');
      check(f.snapshot().economy.cents===balance&&f.beginCook(dish,'whole',customer.id),'cancel returns inputs and no payment');
      fail=true;check(!f.finishCook(dish,93)&&f.carinderiaStatus().served===0&&f.snapshot().economy.cents===balance,'atomic customer payout rollback');fail=false;
      check(f.finishCook(dish,93)&&!f.finishCook(dish,93),'customer serves once');
      check(f.snapshot().economy.cents===balance+CARINDERIA_MENU[dish]&&f.carinderiaStatus().revenue===CARINDERIA_MENU[dish]&&f.carinderiaStatus().mastery[dish].best===93,'sales accounting and mastery');
      // Pre-RC5 customer payments must still import with their original balances.
      {
      const modern=f.exportBackup(),old=JSON.parse(modern);delete old.checksum;
      const sale=old.economy.ledger.at(-1),difference=sale.delta-LEGACY_CARINDERIA_MENU[dish];
      sale.delta-=difference;sale.balance-=difference;old.economy.cents-=difference;old.carinderia.revenue-=difference;
      const oldText=JSON.stringify(old);let oldHash=2166136261;for(let i=0;i<oldText.length;i++)oldHash=Math.imul(oldHash^oldText.charCodeAt(i),16777619);
      map.set(LIFE_KEY,JSON.stringify({...old,checksum:(oldHash>>>0).toString(16).padStart(8,'0')}));
      f=createLifeFoundation(storage);check(!f.status().blocked&&f.snapshot().economy.cents===balance+LEGACY_CARINDERIA_MENU[dish],'historical payout preserved');
      map.set(LIFE_KEY,modern);f=createLifeFoundation(storage);
      check(!f.status().blocked&&f.snapshot().economy.cents===balance+CARINDERIA_MENU[dish],'new payout preserved');
      }

      check(f.occasionStatus().events.find(e=>e.id==='birthday').progress.dishes.length===0,'customer food not double counted');
      f=createLifeFoundation(storage);check(f.carinderiaStatus().served===1&&f.carinderiaStatus().orders[0].status==='served','customer reload');
      check(f.sleep()&&f.openCarinderia()&&f.carinderiaStatus().orders.every(o=>o.id>customer.id&&o.status==='waiting'),'new daily orders');
      // Complete the story with actual gameplay transactions, no chapter skips.
      map.clear();f=createLifeFoundation(storage);
      check(!f.advanceStory(),'story initial gate');
      for(const [k,n] of Object.entries(LIFE_RECIPES.adobo.inputs))check(f.buy(k,n),'story ingredient');
      check(f.beginCook('adobo')&&f.finishCook('adobo',90)&&f.advanceStory(),'story first meal');
      check(!f.advanceStory()&&f.act(0)&&f.act(0),'plant and water');
      for(let i=0;i<3;i++){check(f.sleep(),'story crop day');if(i<2)check(f.act(0),'water crop')}
      check(f.act(0)&&f.advanceStory(),'harvest chapter');
      check(f.talkVillager('sabel')&&f.helpVillager('sabel')&&f.advanceStory(),'relationship chapter');
      // Fund further meals using a migrated fixture, preserving all previous progress.
      let fixture=JSON.parse(f.exportBackup());delete fixture.checksum;
      // At day 3 the first customer requests flan; buy required stock with accumulated savings
      // by earning repeat harvest/egg sales. For deterministic story testing use fresh stock
      // seeded through actual purchase and sale transactions in an independent fixture below.
      check(f.storyStatus().chapter===3,'ordered chapter progression');
      check(f.discoverHeritage('north')&&!f.discoverHeritage('north')&&f.discoverHeritage('central')&&f.discoverHeritage('south'),'unique heritage notes');
      check(f.saveWorld({region:'upland',x:2.2,y:9,direction:0,outfit:'green'}),'save upland');
      f=createLifeFoundation(storage);check(f.storyStatus().chapter===3&&f.storyStatus().discoveries.length===3&&f.snapshot().world.region==='upland','story and region persistence');
      // A checksummed late-game fixture tests every remaining gate without lengthy gameplay loops.
      let late=JSON.parse(f.exportBackup());delete late.checksum;late.carinderia.served=1;late.carinderia.revenue=9000;late.carinderia.ratingSum=90;
      late.occasions.progress.birthday={year:0,dishes:['adobo'],celebrated:true};late.occasions.album=[{id:'birthday',day:0}];late.meals.torta=1;late.meals.pinakbet=1;
      let rl=JSON.stringify(late),hl=2166136261;for(let i=0;i<rl.length;i++)hl=Math.imul(hl^rl.charCodeAt(i),16777619);
      map.set(LIFE_KEY,JSON.stringify({...late,checksum:(hl>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(storage);
      check(f.advanceStory()&&f.advanceStory()&&f.advanceStory(),'livelihood celebration heritage chapters');
      fail=true;check(!f.advanceStory()&&!f.storyStatus().complete,'ending save rollback');fail=false;
      check(f.advanceStory()&&f.storyStatus().complete&&!f.advanceStory(),'ending once');
      check(f.sleep()&&f.act(1)&&f.saveWorld({region:'yard',x:8,y:9,direction:2,outfit:'cream'}),'post-story free roam and farming');
      f=createLifeFoundation(storage);check(f.storyStatus().complete,'ending persistent');
      // v4.9: reject malformed checksummed backup without changing current profile.
      {
      map.clear();f=createLifeFoundation(storage);
      const qaRev=f.snapshot().revision,qaWorld=f.snapshot().world;
      check(f.saveWorld(qaWorld)&&f.snapshot().revision===qaRev,'unchanged world does not rewrite save');
      check(f.tick(1)&&f.saveWorld(qaWorld)&&!f.status().dirty&&f.snapshot().revision===qaRev+1,'unchanged position still flushes dirty clock');
      for(const mutation of [v=>delete v.meals,v=>{v.reservations=null},v=>{v.carinderia=null},v=>{v.story={chapter:99,discoveries:[],completedDay:0}},v=>{v.world.x=NaN}]){
        let bad=JSON.parse(f.exportBackup());delete bad.checksum;mutation(bad);let raw=JSON.stringify(bad),h=2166136261;for(let i=0;i<raw.length;i++)h=Math.imul(h^raw.charCodeAt(i),16777619);
        const prev=f.exportBackup();check(!f.importBackup(JSON.stringify({...bad,checksum:(h>>>0).toString(16).padStart(8,'0')}))&&f.exportBackup()===prev,'reject malformed backup atomically')
      }
      check(f.saveSlot(1)&&f.saveWorld({region:'upland',x:2.2,y:9,direction:2,outfit:'green'})&&f.restoreSlot(1)&&f.snapshot().world.region==='yard','cross-region manual backup restore');
      }
      return 'PASS 25 recipe variants, prior world and story regressions, malformed backup protection and save-write optimization';
    }""")
    print(report)
    # Independent browser profile: daily-life screens.
    daily_page=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    daily_page.on('pageerror',lambda e:errors.append(str(e)))
    daily_page.goto(url)
    daily_page.locator('#title-life').click()
    ui(daily_page,'#life-market').click()
    daily_page.locator('[data-life-market-tab="goats"]').click()
    daily_page.locator('#goat-adopt').click()
    assert daily_page.locator('[data-goat-care="milk"]').is_disabled()
    daily_page.locator('[data-goat-care="feed"]').click()
    daily_page.locator('[data-goat-care="water"]').click()
    daily_page.locator('[data-goat-care="milk"]').click()
    assert daily_page.locator('[data-goat-care="milk"]').is_disabled()
    assert daily_page.evaluate("lifeFoundation.usable('goat_milk')===1")
    daily_page.screenshot(path=str(out/'goat-care.png'))
    daily_page.locator('[data-life-market-tab="market"]').click()
    for _ in range(2):
        ui(daily_page,'[data-life-buy="tomato"]').click()
    daily_page.locator('#life-market-back').click()
    assert daily_page.evaluate("lifeFoundation.saveWorld({region:'barangay',x:5.6,y:8.6,direction:2,outfit:'cream'})")
    ui(daily_page,'#life-world-preview').click()
    daily_page.locator('#world-interact').filter(has_text='Talk to Aling Sabel').click()
    assert daily_page.locator('[data-neighbor-context="sabel"]').inner_text().strip()
    daily_page.locator('[data-community-tip="sabel"]').click()
    assert 'firm tomatoes' in daily_page.locator('#community-message').inner_text()
    assert daily_page.evaluate("lifeFoundation.dailyStatus().relations.sabel.points===0")
    daily_page.locator('[data-community-talk="sabel"]').click()
    daily_page.locator('[data-community-help="sabel"]').click()
    assert daily_page.locator('[data-community-help="sabel"]').is_disabled()
    assert daily_page.evaluate("lifeFoundation.dailyStatus().relations.sabel.points===5")
    daily_page.screenshot(path=str(out/'community-relationship.png'))
    daily_page.locator('#community-back').click()
    ui(daily_page,'#world-back').click()
    assert daily_page.evaluate("lifeFoundation.saveWorld({region:'inside',x:6.65,y:5.65,direction:2,outfit:'cream'})")
    ui(daily_page,'#life-world-preview').click()
    daily_page.locator('#world-interact').filter(has_text='Decorate home').click()
    daily_page.locator('[data-home-decor="woven"]').click()
    assert daily_page.locator('[data-home-decor="woven"]').is_disabled()
    daily_page.locator('#decor-back').click()
    daily_page.screenshot(path=str(out/'decorated-interior.png'))
    daily_page.reload()
    assert daily_page.evaluate("lifeFoundation.dailyStatus().decor.woven && lifeFoundation.dailyStatus().goat.milk && lifeFoundation.dailyStatus().relations.sabel.points===5")
    # New profile: event calendar, real venue interaction, persistence and album.
    event_page=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    event_page.on('pageerror',lambda e:errors.append(str(e)))
    event_page.goto(url)
    event_page.locator('#title-life').click()
    ui(event_page,'#life-celebrations').click()
    assert 'Kaarawan ni Inay' in event_page.locator('#occasion-current').inner_text()
    assert event_page.locator('[data-occasion-celebrate="birthday"]').is_disabled()
    event_page.locator('#occasion-album').click()
    assert event_page.locator('#album-empty').is_visible()
    event_page.locator('#album-back').click()
    event_page.locator('#occasion-back').click()
    assert event_page.evaluate("""()=>{for(const [k,n] of Object.entries(LIFE_RECIPES.adobo.inputs))if(!lifeFoundation.buy(k,n))return false;return lifeFoundation.beginCook('adobo')&&lifeFoundation.finishCook('adobo')&&lifeFoundation.saveWorld({region:'inside',x:4,y:5.2,direction:2,outfit:'cream'})}""")
    ui(event_page,'#life-world-preview').click()
    event_page.locator('#world-interact').filter(has_text='Family table').click()
    event_page.locator('[data-occasion-celebrate="birthday"]').click()
    assert 'Celebration complete' in event_page.locator('#occasion-message').inner_text()
    assert event_page.locator('[data-occasion-celebrate="birthday"]').is_disabled()
    event_page.screenshot(path=str(out/'celebration-calendar.png'))
    event_page.locator('#occasion-album').click()
    assert 'Kaarawan ni Inay' in event_page.locator('#panel').inner_text()
    event_page.screenshot(path=str(out/'family-memory-album.png'))
    event_page.reload()
    assert event_page.evaluate("lifeFoundation.occasionStatus().album.length===1")
    # Independent carinderia UI and reservation flow.
    cafe_page=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    cafe_page.on('pageerror',lambda e:errors.append(str(e)))
    cafe_page.goto(url)
    cafe_page.locator('#title-life').click()
    ui(cafe_page,'#life-carinderia').click()
    cafe_page.locator('#carinderia-open').click()
    assert cafe_page.locator('[data-carinderia-order]').count()==3
    assert cafe_page.locator('[data-carinderia-order="1"]').is_disabled()
    assert cafe_page.evaluate("""()=>{for(const [k,n] of Object.entries(LIFE_RECIPES.adobo.inputs))if(!lifeFoundation.buy(k,n))return false;return true}""")
    cafe_page.reload()
    cafe_page.locator('#title-life').click()
    ui(cafe_page,'#life-carinderia').click()
    assert cafe_page.locator('[data-carinderia-order="1"]').is_enabled()
    cafe_page.screenshot(path=str(out/'carinderia-orders.png'))
    cafe_page.locator('[data-carinderia-order="1"]').evaluate("(el)=>el.closest('details').open=true")
    cafe_page.locator('[data-carinderia-order="1"]').click()
    assert cafe_page.evaluate("lifeFoundation.snapshot().cookJob.orderId===1")
    cafe_page.locator('#menu').click()
    assert cafe_page.evaluate("lifeFoundation.snapshot().cookJob===null")
    assert cafe_page.evaluate("lifeFoundation.beginCook('adobo','whole',1)&&lifeFoundation.finishCook('adobo',95)")
    cafe_page.locator('#life-kitchen-carinderia').click()
    assert 'Lifetime meals sold: 1' in cafe_page.locator('#carinderia-stats').inner_text()
    cafe_page.locator('#carinderia-mastery').click()
    assert 'Best 95%' in cafe_page.locator('#panel').inner_text()
    cafe_page.screenshot(path=str(out/'recipe-mastery.png'))
    # Story journal and upland exchange interaction.
    story_page=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    story_page.on('pageerror',lambda e:errors.append(str(e)))
    story_page.goto(url)
    story_page.locator('#title-life').click()
    ui(story_page,'#life-story').click()
    assert story_page.locator('#story-advance').is_disabled()
    story_page.screenshot(path=str(out/'family-story.png'))
    story_page.locator('#story-back').click()
    assert story_page.evaluate("lifeFoundation.saveWorld({region:'barangay',x:23.1,y:10.5,direction:0,outfit:'cream'})")
    ui(story_page,'#life-world-preview').click()
    story_page.locator('#world-interact').filter(has_text='Road to upland sitio').click()
    story_page.locator('#world-heading').filter(has_text='Upland sitio').wait_for(state='visible')
    assert story_page.locator('#world-heading').inner_text()=='Upland sitio'
    ui(story_page,'#world-back').click()
    assert story_page.evaluate("lifeFoundation.saveWorld({region:'upland',x:5,y:6.65,direction:2,outfit:'cream'})")
    ui(story_page,'#life-world-preview').click()
    story_page.locator('#world-interact').filter(has_text='Luzon recipe exchange').click()
    story_page.locator('#heritage-record').click()
    assert story_page.locator('#heritage-record').is_disabled()
    story_page.screenshot(path=str(out/'regional-recipe-discovery.png'))
    story_page.locator('#heritage-back').click()
    story_page.reload()
    assert story_page.evaluate("lifeFoundation.storyStatus().discoveries.includes('north') && lifeFoundation.snapshot().world.region==='upland'")
    # Visual polish: every region shares the same controls and readable mobile HUD.
    polish_page=browser.new_page(viewport={'width':360,'height':720},has_touch=True)
    polish_page.on('pageerror',lambda e:errors.append(str(e)))
    polish_page.goto(url)
    polish_page.locator('#title-life').click()
    for region,x,y in [('yard',8,9),('inside',4,6.7),('barangay',12,10.5),('upland',2.2,9)]:
        assert polish_page.evaluate("p=>lifeFoundation.saveWorld(p)",{'region':region,'x':x,'y':y,'direction':2,'outfit':'cream'})
        ui(polish_page,'#life-world-preview').click()
        assert polish_page.locator('#world-preview-canvas').get_attribute('data-region')==region
        verify_fps(polish_page)
        assert polish_page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        assert polish_page.locator('#world-stick').bounding_box()['width']>=64
        assert polish_page.locator('#world-interact').bounding_box()['height']>=44
        ui(polish_page,'#world-reduce-motion').check()
        assert polish_page.locator('#world-preview-canvas').get_attribute('data-reduced-motion')=='true'
        ui(polish_page,'#world-map').click()
        assert polish_page.locator('#world-map-player').is_visible()
        polish_page.locator('#world-dialog-close').click()
        polish_page.locator('.world-stage').screenshot(path=str(out/('polished-'+region+'-portrait.png')))
        polish_page.set_viewport_size({'width':900,'height':500})
        polish_page.locator('.world-stage').screenshot(path=str(out/('polished-'+region+'-landscape.png')))
        polish_page.set_viewport_size({'width':360,'height':720})
        ui(polish_page,'#world-back').click()
        assert polish_page.evaluate('homeWorldCleanup===null')
    polish_page.reload()
    polish_page.locator('#title-life').click()
    ui(polish_page,'#life-world-preview').click()
    assert polish_page.locator('#world-reduce-motion').is_checked()
    # v4.9: cap preference, input focus, repeated transitions and external request checks.
    qa=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    qa.on('pageerror',lambda e:errors.append(str(e)))
    external=[]
    qa.on('request',lambda req: external.append(req.url) if req.url.startswith(('http://','https://')) and not req.url.startswith(url.rsplit('/',1)[0]+'/') else None)
    qa.goto(url)
    qa.locator('#title-life').click()
    ui(qa,'#life-world-preview').click()
    ui(qa,'#world-performance').select_option('battery')
    qa.locator('#world-preview-canvas[data-render-cap="30"]').wait_for(state='visible')
    ui(qa,'#world-performance').select_option('balanced')
    qa.locator('#world-preview-canvas[data-render-cap="60"]').wait_for(state='visible')
    ui(qa,'#world-performance').select_option('battery')
    ui(qa,'#world-performance').focus()
    before=qa.locator('#world-preview-canvas').get_attribute('data-position')
    qa.keyboard.press('ArrowUp')
    qa.wait_for_timeout(150)
    assert qa.locator('#world-preview-canvas').get_attribute('data-position')==before
    ui(qa,'#world-performance').select_option('battery')
    ui(qa,'#world-back').click()
    for _ in range(3):
        assert qa.evaluate("lifeFoundation.saveWorld({region:'yard',x:4,y:6.5,direction:0,outfit:'cream'})")
        ui(qa,'#life-world-preview').click()
        qa.locator('#world-interact').filter(has_text='Enter house').click()
        qa.locator('#world-heading').filter(has_text='Inside our home').wait_for(state='visible')
        assert qa.evaluate("lifeFoundation.snapshot().world.region==='inside' && lifeFoundation.snapshot().world.direction===2")
        qa.locator('#world-preview-canvas[data-camera="4.00,4.00"]').wait_for(state='visible')
        ui(qa,'#world-back').click()
        assert qa.evaluate('homeWorldCleanup===null')
    qa.reload()
    qa.locator('#title-life').click()
    ui(qa,'#life-world-preview').click()
    assert qa.locator('#world-performance').input_value()=='battery'
    qa.locator('#world-preview-canvas[data-render-cap="30"]').wait_for(state='visible')
    qa.locator('.world-stage').screenshot(path=str(out/'battery-saver.png'))
    assert not external,external
    # RC2 visual shelves cover all purchasable items and preserve explicit raw/processed identity.
    market=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    market.on('pageerror',lambda e:errors.append(str(e)))
    market.goto(url)
    market.locator('#title-life').click()
    ui(market,'#life-market').click()
    assert market.locator('[data-shop-scene="market"]').is_visible()
    assert market.locator('.shop-product [data-shop-item="chicken"][data-shop-state="dressed"]').count()==1
    assert market.locator('.shop-product [data-shop-item="carrot"][data-shop-state="whole"]').count()==1
    assert market.locator('.shop-product [data-shop-item="cooked_pork"][data-shop-state="pre-cooked"]').count()==1
    fresh_count=market.locator('.shop-product').count()
    market.locator('.shop-closeup').evaluate("(el)=>Promise.all(el.getAnimations().map(a=>a.finished))")
    assert market.locator('.shop-products').bounding_box()['x'] > market.locator('.shop-closeup').bounding_box()['x']
    assert market.locator('.shop-product button').first.bounding_box()['y'] < 500
    market.screenshot(path=str(out/'palengke-closeup.png'))
    market.locator('[data-life-market-tab="store"]').click()
    assert market.locator('[data-shop-scene="store"]').is_visible()
    assert fresh_count+market.locator('.shop-product').count()==market.evaluate('Object.keys(LIFE_MARKET).length')
    market.locator('.shop-closeup').evaluate("(el)=>Promise.all(el.getAnimations().map(a=>a.finished))")
    market.screenshot(path=str(out/'sari-sari-closeup.png'))
    market.set_viewport_size({'width':360,'height':720})
    assert market.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    market.screenshot(path=str(out/'sari-sari-mobile.png'))
    assert market.evaluate("""()=>{const svg=s=>s.replace(/data-ingredient-state="[^"]+"/g,'');return [1,3,7,9,10,11,13,14,15].every(k=>svg(preparedProduce(0,0,k,1,0,false))!==svg(preparedProduce(0,0,k,1,0,true)))&&['breast','wing','thigh','back','drumstick'].every(k=>svg(chickenPartArt(0,0,k,1,0,false))!==svg(chickenPartArt(0,0,k,1,0,true))) }""")
    assert market.evaluate("Object.keys(LIFE_ITEM_CATALOG).every(k=>shopItemArt(k).includes('data-shop-item'))")
    assert market.evaluate("""()=>[['pancit',0],['pancit',1],['binignit',0],['binignit',1]].every(([id,i])=>vegCutArt(0,0,producePlan[id][i],1,false)!==vegCutArt(0,0,producePlan[id][i],1,true))""")
    assert market.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--teal').trim()==='#279c98'")
    assert market.evaluate("""()=>rollArt(0,0,1,false).includes('data-roll-state="wrapped"')&&rollArt(0,0,1,true).includes('data-roll-state="fried"')&&rollArt(0,0,1,false)!==rollArt(0,0,1,true)""")
    # Validate all authentic cooking plans against independent supplies and chronological stage order.
    assert market.evaluate("""()=>{const previous=mode;mode='relax';try{for(const id of Object.keys(AUTHENTIC_RECIPES)){for(const variant of ['authentic','authentic-cuts']){const contract=recipeContract(id,variant);if(!contract)continue;let base=detailedSteps(id,true).filter(t=>t.loc==='KUSINA');if(variant==='authentic-cuts')base=base.filter(t=>!['prepChicken','prepCut','prepSort','prepPorkCut','prepPorkSort'].includes(t.type));const p=authenticSteps(id,base,variant),added=p.flatMap(t=>t.ingredients||[]);if(!p.length||p.at(-1).type!=='serve'||!p.every(t=>t.count>0&&Number.isFinite(t.minutes??0)))return false;for(const x of added)if(x.qty!==contract.inputs[x.id])return false;for(const [k] of AUTHENTIC_SUPPLIES)if(contract.inputs[k]&&!added.some(x=>x.id===k))throw Error('Missing measured stage: '+id+' '+k);const sum=p.reduce((n,t)=>n+(t.minutes||0),0),target=Object.values(LIFE_COOK_MINUTES[id]).reduce((n,v)=>n+v,0);if(sum!==target)throw Error('Timing mismatch '+id+' '+sum+' != '+target);for(const t of p.filter(t=>t.type==='prepExtraCut'))if(t.count!==extraCutPattern(t.cut).length||!contract.inputs[t.ingredient])return false}}return true}finally{mode=previous}}""")
    assert market.evaluate("""()=>{const plan=id=>authenticSteps(id,detailedSteps(id,true).filter(t=>t.loc==='KUSINA'),'authentic'),at=(p,k)=>p.findIndex(t=>t.ingredients?.some(x=>x.id===k)),s=plan('sinigang'),t=plan('tinola'),b=plan('binignit'),h=plan('halo'),k=plan('kare');return at(s,'pork')<at(s,'gabi')&&at(s,'gabi')<at(s,'kangkong')&&s.slice(at(s,'pork'),at(s,'gabi')).reduce((n,t)=>n+(t.minutes||0),0)===60&&at(t,'chicken')<at(t,'papaya')&&at(t,'papaya')<at(t,'malunggay')&&at(b,'gabi')<at(b,'saba')&&at(b,'saba')<at(b,'sago')&&at(h,'sweet_beans')<h.findIndex(t=>t.type==='shave')&&h.findIndex(t=>t.type==='shave')<at(h,'ice')&&at(h,'ice')<at(h,'evaporated_milk')&&at(h,'evaporated_milk')<at(h,'ice_cream')&&k.some(t=>t.vessel==='blanch'&&t.minutes===5)&&k.some(t=>t.vessel==='soup'&&t.ingredients?.some(x=>x.id==='pechay'))}""")
    # Checkpoint and clock are saved together, and an older reservation without progress stays compatible.
    assert market.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);const d=recipeContract('adobo','authentic');if(!Object.entries(d.inputs).every(([k,n])=>f.buy(k,n))||!f.beginCook('adobo','authentic'))return false;const p={version:1,plan:'12345678',step:2,done:[0],elapsed:0,score:3,mistakes:1,heat:40,prep:freshPrep()},minute=f.snapshot().minute;if(!f.saveCookProgress(p)||!f.tickCookProgress(2.5,{...p,elapsed:2.5})||!f.flush())return false;f=createLifeFoundation(store);const j=f.snapshot().cookJob;return j.progress.elapsed===2.5&&j.progress.step===2&&f.snapshot().minute===minute+2.5&&!f.saveCookProgress({...p,done:[0,0]})&&f.cancelCook()&&f.usable('peppercorn')===1}""")
    # Real drag into the authentic adobo vessel; use isolated profile and funded purchases.
    authentic=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    authentic.on('pageerror',lambda e:errors.append(str(e)))
    authentic.goto(url)
    authentic.locator('#title-life').click()
    assert authentic.evaluate("""()=>{const d=recipeContract('adobo','authentic');return Object.entries(d.inputs).every(([k,n])=>lifeFoundation.buy(k,n))}""")
    ui(authentic,'#life-stock-cook').click()
    ui(authentic,'[data-life-authentic-recipe="adobo"]').click()
    assert authentic.evaluate("lifeFoundation.snapshot().cookJob.variant==='authentic'")
    assert authentic.evaluate("""()=>{step=steps.findIndex(t=>t.type==='prepAuthentic'&&t.ingredients.some(v=>v.id==='peppercorn'));done=new Set();render();return step>=0}""")
    authentic.screenshot(path=str(out/'authentic-adobo-seasonings.png'))
    i=authentic.evaluate("steps[step].ingredients.findIndex(v=>v.id==='peppercorn')")
    start,end=authentic.evaluate("""(i)=>{const p=(x,y)=>{let q=scene.createSVGPoint();q.x=x;q.y=y;const a=q.matrixTransform(scene.getScreenCTM());return [a.x,a.y]};return [p(172,156+i*74),p(540,223)]}""",i)
    authentic.mouse.move(*start);authentic.mouse.down();authentic.mouse.move(*end,steps=12);authentic.mouse.up()
    assert authentic.locator('[data-authentic-added="peppercorn"]').count()==1
    authentic.screenshot(path=str(out/'authentic-adobo-pepper-added.png'))
    saved=authentic.evaluate("lifeFoundation.snapshot().cookJob.progress")
    assert saved['done']==[i] and saved['elapsed']==0
    authentic.reload()
    authentic.locator('#title-life').click()
    ui(authentic,'#life-stock-cook').click()
    ui(authentic,'#life-resume-cook').click()
    assert authentic.evaluate("step") == saved['step']
    assert authentic.locator('[data-authentic-added="peppercorn"]').count()==1
    # The actual timed vessel renderer changes continuously, with no heating of cold glass.
    assert authentic.evaluate("""()=>{const profiles=['soup','pan','caramel','custard','egg','batter','filling','marinade','prep'].map(v=>authenticCookware(v,540,223));const kinds=profiles.map(s=>s.match(/data-cookware-profile=\"([^\"]+)\"/)[1]);return new Set(kinds).size===9&&profiles.every(s=>s.includes('transform=\"translate(540 223)\"'))&&authenticVesselArt({destination:'prep',vessel:'glass'},540,223,['ice','ube_halaya','flan_topping']).includes('data-glass-topping=\"flan_topping\"')}""")
    # v5.2: deterministic material progression with no recipe or save contract changes.
    assert authentic.evaluate("""()=>{const raw=thermalMaterial('chicken',0,0,0),mid=thermalMaterial('chicken',.5,.5,0),done=thermalMaterial('chicken',1,1,0),hot=thermalMaterial('chicken',1,1,20),leaf=thermalMaterial('kangkong',1);return raw.colors[1]!==mid.colors[1]&&mid.colors[1]!==done.colors[1]&&hot.colors[1]!==done.colors[1]&&raw.scaleY===1&&leaf.scaleY<.8&&thermalMaterial('shrimp',.5).material==='shrimp'&&thermalMaterial('pork_portion',.5).material==='pork'}""")
    assert authentic.evaluate("""()=>{const old=recipe;try{recipe='adobo';const a=thermalPortionArt('chicken',540,223,.8,'thigh',.45,.3,0,0),b=thermalPortionArt('chicken',540,223,.8,'thigh',1,1,10,1);return a.includes('id="thermal-0-chicken"')&&a.includes('data-thermal-age="0.450"')&&b.includes('data-thermal-stress="0.500"')&&a!==b&&authenticSurfaceDetail({},540,223,['oil'],4,.5,true).includes('data-thermal-surface="oil"')&&authenticSurfaceDetail({},540,223,['water'],4,.5,false)===''}finally{recipe=old}}""")
    assert authentic.evaluate("""()=>{const saved=cookWait;try{const t={destination:'cook',vessel:'pan'};const art=[];for(const elapsed of [0,5,10]){cookWait={elapsed,target:10};art.push(authenticVesselArt(t,540,223,['chicken','oil','soy_sauce']))}const cold=authenticVesselArt({destination:'prep',vessel:'glass'},540,223,['ice','evaporated_milk']);return art.every((s,i)=>s.includes('data-authentic-heat-progress="'+i/2+'"'))&&art[0]!==art[1]&&art[1]!==art[2]&&!cold.includes('data-cooking-fx="steam"')}finally{cookWait=saved}}""")
    # Major visual clarity regression: use real renderer helpers rather than market icons in the vessel.
    assert authentic.evaluate("""()=>{const old=recipe,saved=cookWait,h=heat;try{recipe='adobo';cookWait=null;const sauce=authenticLiquidColor(['oil','soy_sauce','water','vinegar'],30),reverse=authenticLiquidColor(['water','vinegar','oil','soy_sauce'],30);const art=authenticVesselArt({destination:'cook',vessel:'pan'},540,223,['oil','chicken','garlic']);if(sauce!==reverse||sauce==='#a7c8cc'||!art.includes('data-vessel-piece="chicken"')||art.includes('data-shop-item="chicken"'))return false;heat=0;cookWait={elapsed:2,target:5};const paused=authenticVesselArt({destination:'cook',vessel:'pan'},540,223,['oil','chicken']);if(paused.includes('data-cooking-fx="steam"')||!paused.includes('data-authentic-heat-progress="0.4"'))return false;recipe='puto';if(!authenticFoodPortion('cheese',0,0,1).includes('data-ingredient-state="sliced"'))return false;recipe='sinigang';return extraCutPieces('okra','cross-sections',0,0).split('data-extra-cut-piece="okra"').length===5&&extraCutPieces('onion','wedges',0,0).split('data-extra-cut-piece="onion"').length===5}finally{recipe=old;cookWait=saved;heat=h}}""")
    # Previously heated ingredients retain progress when new seasonings/vegetables are added.
    assert authentic.evaluate("""()=>{const old=recipe,saved=cookWait;try{recipe='sinigang';cookWait=null;const prior=[{vessel:'soup',destination:'cook',minutes:60,ingredients:[{id:'pork'},{id:'water'}]},{vessel:'soup',destination:'cook',minutes:15,ingredients:[{id:'gabi'}]},{vessel:'prep',destination:'prep',minutes:30,ingredients:[{id:'kangkong'}]}],h=authenticHeatHistory('soup',prior);if(h.total!==75||h.amounts.pork!==75||h.amounts.gabi!==15||h.amounts.kangkong!==undefined)return false;const art=authenticVesselArt({destination:'cook',vessel:'soup'},540,223,['pork','water','gabi','kangkong'],h);return art.includes('data-authentic-portion="pork" data-portion-progress="1"')&&art.includes('data-vessel-piece="kangkong"')&&!art.includes('data-authentic-portion="kangkong"')&&authenticPortionProgress('kangkong',0,1.5,3)===.5}finally{recipe=old;cookWait=saved}}""")
    # All measured recipe stages share role-aware rendering, with no floating dry seasonings in mixed food.
    # Preparation details retain the existing timed plan and do not alter inventory.
    assert authentic.evaluate("""()=>{const old=recipe;try{recipe='sinigang';const t={vessel:'soup',ingredients:[{id:'pork'}]},w={elapsed:5,target:50};if(!sinigangSkimReady(t,w)||sinigangSkimReady(t,{...w,skimmed:true})||sinigangSkimReady(t,{...w,elapsed:40})||sinigangSkimReady({vessel:'pan',ingredients:t.ingredients},w))return false;if(!sinigangFoamArt(540,223,0).includes('data-sinigang-foam="18"')||!sinigangFoamArt(540,223,.2,true).includes('data-sinigang-foam="0"')||!sinigangFoamArt(540,223,1).includes('data-sinigang-foam="0"'))return false;return flanFoilArt(400,175,0).includes('data-flan-foil="ready"')&&flanFoilArt(400,175,.5).includes('data-flan-foil="covering"')&&flanFoilArt(400,175,1).includes('data-flan-foil="covered"')&&openLeaf(0,0,1,false).includes('data-ingredient-state="unwashed"')&&openLeaf(0,0,1,true,true).includes('data-ingredient-state="wilted"')}finally{recipe=old}}""")
    # Distinct seasoning actions and recipe-specific cues, without changing stage counts or quantities.
    # Build 64: measured transfers use distinct physical material feedback.
    assert authentic.evaluate("""()=>{const t={destination:'cook',vessel:'pan'},a=ingredientTransferFx(t,'soy_sauce',492,161,.25),b=ingredientTransferFx(t,'soy_sauce',492,161,.75);return a.includes('data-transfer-kind="liquid"')&&a.includes('data-fill-level="0.75"')&&b.includes('data-fill-level="0.25"')&&b.includes('data-transfer-stream="true"')&&ingredientTransferFx(t,'laurel',492,161,.5).includes('data-transfer-kind="leaf"')&&ingredientTransferFx(t,'peppercorn',492,161,.5).includes('data-transfer-kind="granules"')&&ingredientTransferFx(t,'bagoong',492,161,.5).includes('data-transfer-kind="paste"')&&ingredientTransferFx(t,'garlic',492,161,.5).includes('data-transfer-kind="solid"')&&mixingSurfaceDetail(400,219,.75).includes('data-mixing-progress="0.75"')&&prepEggBowl(400,219,3,1)!==prepEggBowl(400,219,3,2)}""")
    assert authentic.evaluate("""()=>{const actions={laurel:'drop leaves',peppercorn:'add whole pepper',shrimp_paste:'spoon paste',bagoong:'spoon paste',soy_sauce:'pour',vinegar:'pour',salt:'sprinkle',ground_pepper:'sprinkle',brown_sugar:'sprinkle'};for(const [id,action] of Object.entries(actions)){if(seasoningAction(id)!==action||!seasoningPourArt(id,400,150).includes('data-seasoning-action="'+action+'"'))return false}const cue=(dish,id,optional=false)=>seasoningStageCue(dish,{ingredients:[{id}],optional});return cue('adobo','vinegar').includes('before stirring')&&cue('tinola','malunggay').includes('near the end')&&cue('kare','bagoong').includes('separately')&&cue('ukoy','vinegar').includes('dipping')&&cue('adobo','salt',true).includes('only if needed')&&cue('flan','vanilla').includes('custard')&&cue('halo','ice')==='' }""")
    # All dishes must move as one portion, from the right vessel to the serving plate.
    assert authentic.evaluate("""()=>{const saved={recipe,mode,step,steps,prepState,cookWait};try{for(const id of order){recipe=id;mode='relax';prepState=freshPrep();cookWait=null;steps=fullKitchenPlan(id);step=steps.length-1;const expected=['sinigang','tinola','monggo','binignit','kare'].includes(id)?'stockpot':['halo','inasal','puto','pastil','flan','turon','lumpia','ukoy'].includes(id)?'tray':'pan';for(const [at,served,phase] of [[null,false,'ready'],[{x:400,y:200},false,'moving'],[null,true,'served']]){const art=servingScene(id,at,served);if(art.split('data-food="'+id+'"').length!==2||!art.includes('data-serving-source="'+expected+'"')||!art.includes('data-serving-transfer="'+phase+'"')||/NaN|undefined/.test(art))throw Error('Serving '+id+' '+phase)}}const halo=finishedHaloArt(0,0);return halo.split('data-halo-layer=').length===8&&halo.split('data-halo-topping=').length===5&&dishFood('halo',0,0).includes('data-halo-layer="macapuno"')}finally{({recipe,mode,step,steps,prepState,cookWait}=saved)}}""")
    # Cut profiles must preserve the ingredient and display individual cut surfaces.
    assert authentic.evaluate("""()=>{const profiles=[['sinigang','tomato','wedges'],['pinakbet','squash','rind-on wedges'],['tinola','papaya','chunks'],['tinola','ginger','thin slices'],['pancit','onion','thin slices'],['pinakbet','eggplant','diagonal slices']];for(const [dish,id,cut] of profiles){const v=producePlan[dish].find(v=>v.id===id),raw=vegCutArt(0,0,v,1,false,0),cooked=vegCutArt(0,0,v,1,true,0);if(raw.split('data-cut-face="'+cut+'"').length!==5||raw.split('data-prep-piece="true"').length!==5||raw===cooked||/NaN|undefined/.test(raw+cooked))return false}const leaves=vegCutArt(0,0,producePlan.tinola[2]);if(!leaves.includes('data-leaf-species="malunggay"'))return false;const wedges=extraCutPieces('onion','wedges',0,0),slices=extraCutPieces('onion','thin slices',0,0);if(wedges===slices)return false;const whole=connectedChickenCutArt([0,1,2,3,4]),partial=connectedChickenCutArt([0,2,3,4]);return whole.includes('data-chicken-body="whole"')&&!whole.includes('clip-path="url(#chicken-attached)"')&&partial.includes('data-chicken-body="partial"')&&partial.includes('clip-path="url(#chicken-attached)"')}""")
    # Heat is cumulative, but early browning is not full cooking and soy coating ages separately.
    assert authentic.evaluate("""()=>{const old=recipe,wait=cookWait,prep=prepState;try{recipe='adobo';cookWait=null;prepState=freshPrep();const t={vessel:'pan',destination:'cook'},early=authenticVesselContents(t,540,223,['chicken'],{amounts:{chicken:5},total:5},0),added=authenticVesselContents(t,540,223,['chicken','soy_sauce','laurel'],{amounts:{chicken:7},total:7},0),late=authenticVesselContents(t,540,223,['chicken','soy_sauce','laurel'],{amounts:{chicken:7},total:7},38);if(authenticPortionProgress('chicken',0,5,5)!==.38||authenticPortionProgress('chicken',0,35,35)!==1||!early.includes('data-thermal-phase="browning"')||!added.includes('data-sauce-coating="0.00"')||!added.includes('data-laurel-state="dry"')||!late.includes('data-sauce-coating="1.00"')||!late.includes('data-laurel-state="simmered"')||!late.includes('data-thermal-phase="cooked"'))return false;for(const id of ['kangkong','malunggay','pechay']){const a=authenticFoodPortion(id,0,0,1),b=authenticFoodPortion(id,0,0,1,true);if(!a.includes('data-ingredient-state="fresh"')||!b.includes('data-ingredient-state="wilted"')||a===b)return false}return new Set(['kangkong','malunggay','pechay'].map(id=>authenticFoodPortion(id,0,0,1).replaceAll(id,'leaf'))).size===3}finally{recipe=old;cookWait=wait;prepState=prep}}""")
    assert authentic.evaluate("""()=>{const saved={recipe,mode,step,steps,prepState,cookWait};try{if(Object.keys(FOOD_VISUAL_PROFILES).length!==order.length)return false;for(const id of order){recipe=id;mode='relax';prepState=freshPrep();cookWait=null;steps=fullKitchenPlan(id);if(!dishFood(id,400,219,1,true).includes('data-food-visual-profile="'+id+'"'))return false;for(const [i,t] of steps.entries()){if(t.type!=='prepAuthentic')continue;step=i;const items=[...new Set(steps.slice(0,i+1).filter(x=>x.type==='prepAuthentic'&&x.vessel===t.vessel).flatMap(x=>x.ingredients.map(v=>v.id)))];for(const elapsed of [0,2,30]){const a=authenticVesselContents(t,540,223,items,{amounts:{},total:elapsed},elapsed);if(/NaN|undefined/.test(a))return false;if(t.vessel!=='glass')for(const k of items.filter(k=>foodVisualRole(id,k)==='blend'))if(a.includes('data-vessel-piece="'+k+'"')||!a.includes('data-blended-ingredient="'+k+'"'))return false}}}return true}finally{({recipe,mode,step,steps,prepState,cookWait}=saved)}}""")
    assert authentic.evaluate("""()=>{const old=recipe,saved=cookWait;try{cookWait=null;recipe='puto';const t={destination:'prep',vessel:'batter'},dry=authenticVesselArt(t,540,223,['rice_flour','white_sugar','baking_powder']),wet=authenticVesselArt(t,540,223,['rice_flour','white_sugar','baking_powder','milk']);if(!dry.includes('data-mixture-state="dry"')||dry.includes('data-liquid-surface')||wet.includes('data-mixture-state="dry"')||!wet.includes('data-liquid-surface'))return false;recipe='adobo';const h=authenticHeatHistory('pan',[{vessel:'pan',destination:'cook',minutes:5,ingredients:[{id:'chicken'},{id:'garlic'}]},{type:'stir',minutes:38},{vessel:'prep',destination:'prep',minutes:10}]);const a=authenticVesselContents({vessel:'pan',destination:'cook'},540,223,['chicken','garlic','salt','soy_sauce'],h,0);return h.total===43&&h.amounts.chicken===43&&a.includes('data-softened-aromatic="garlic"')&&a.includes('data-blended-ingredient="salt"')&&!a.includes('data-vessel-piece="salt"')&&!a.includes('data-vessel-piece="garlic"')}finally{recipe=old;cookWait=saved}}""")
    # Capture real renderer at three controlled elapsed times (not a device recording).
    authentic.evaluate("""()=>{step=steps.findIndex(t=>t.type==='prepAuthentic'&&t.minutes>0);done=new Set(Array.from({length:steps[step].count},(_,i)=>i));const target=steps[step].minutes;heat=cookHeatTarget(steps[step]);cookWait={elapsed:0,target};render()}""")
    for phase,fraction in [('raw',0),('mid',.5),('complete',1)]:
        authentic.evaluate("(f)=>{cookWait.elapsed=cookWait.target*f;render()}",fraction)
        authentic.screenshot(path=str(out/('authentic-adobo-thermal-'+phase+'.png')))
    authentic.evaluate("()=>{cookWait=null;done=new Set()}")
    authentic.locator('#menu').click()
    assert authentic.evaluate("lifeFoundation.snapshot().cookJob===null&&lifeFoundation.usable('peppercorn')===1")
    # Isolated rendered cut fixture, with a real swipe for each crosswise sitaw cut.
    authentic.evaluate("""()=>{recipe='sinigang';steps=[{...prepStep('Hiwain ang Sitaw','Follow the cut guide','prepExtraCut',3),ingredient:'string_beans',cut:'lengths',minutes:0},prepStep('Done','Test fixture','prepAuthenticWait',1)];step=0;done=new Set();prepState=freshPrep();started=true;completed=false;document.querySelector('main').dataset.screen='cook';document.getElementById('overlay').classList.add('hidden');render()}""")
    for n in range(3):
        g=authentic.evaluate("(n)=>extraCutEndpoint(steps[step],n)",n)
        start,end=authentic.evaluate("""(g)=>{const p=([x,y])=>{let q=scene.createSVGPoint();q.x=x;q.y=y;const a=q.matrixTransform(scene.getScreenCTM());return [a.x,a.y]};return [p(g.start),p(g.end)]}""",g)
        authentic.mouse.move(*start);authentic.mouse.down();authentic.mouse.move(*end,steps=12);authentic.mouse.up()
        if n==0:
            assert authentic.locator('[data-partial-piece]').count()>=2
            authentic.screenshot(path=str(out/'authentic-sitaw-first-cut.png'))
    # The hidden recipe library now contains illustrations of cut sitaw as well.
    assert authentic.locator('#scene [data-final-cut-settle] [data-extra-cut-piece="string_beans"]').count()==8
    authentic.screenshot(path=str(out/'authentic-sitaw-cut.png'))
    authentic.close()
    # Capture all eight facing directions using valid saved positions and the actual renderer.
    cast=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    cast.on('pageerror',lambda e:errors.append(str(e)))
    cast.goto(url)
    cast.locator('#title-life').click()
    for direction in range(8):
        assert cast.evaluate("(d)=>lifeFoundation.saveWorld({region:'yard',x:8,y:9,direction:d,outfit:'blue'})", direction)
        ui(cast,'#life-world-preview').click()
        cast.locator('#world-preview-canvas[data-render-cap]').wait_for(state='visible')
        cast.locator('.world-stage').screenshot(path=str(out/f'araw-character-direction-{direction}.png'))
        ui(cast,'#world-back').click()
    cast.close()
    # Araw lighting: exact simulation clock drives every scene; capture distinct day/night states.
    lights=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    lights.on('pageerror',lambda e:errors.append(str(e)))
    lights.goto(url)
    lights.locator('#title-life').click()
    assert lights.evaluate("""()=>{const a=worldLight(0),b=worldLight(360),c=worldLight(720),d=worldLight(1050),e=worldLight(1200);return a.night===1&&b.night>0&&b.night<1&&c.night===0&&d.warm>0&&e.windows===1&&worldLight(1440).night===a.night}""")
    for name,minute,low,high in [('morning',420,0,.02),('noon',720,0,.02),('sunset',1095,0,.25),('night',1200,.98,1)]:
        assert lights.evaluate("(m)=>{const n=lifeFoundation.snapshot().minute;return m>=n&& (m===n||lifeFoundation.advanceMinutes(Math.ceil(m-n)))}",minute)
        assert lights.evaluate("lifeFoundation.saveWorld({region:'yard',x:4,y:6.5,direction:2,outfit:'cream'})")
        ui(lights,'#life-world-preview').click()
        lights.locator('#world-preview-canvas[data-light]').wait_for(state='visible')
        assert lights.evaluate("""()=>{const st=document.querySelector('.world-stage'),p=document.querySelector('#panel'),b=st.getBoundingClientRect(),v=p.getBoundingClientRect(),j=document.querySelector('#world-stick').getBoundingClientRect(),i=document.querySelector('#world-interact').getBoundingClientRect();return Number(getComputedStyle(st).opacity)===1&&b.bottom<=v.bottom+1&&j.bottom<=v.bottom+1&&i.bottom<=v.bottom+1}"""),'landscape scene and controls must fit on first view'
        level=float(lights.locator('#world-preview-canvas').get_attribute('data-light'))
        assert low<=level<=high,(name,level)
        lights.locator('.world-stage').screenshot(path=str(out/f'araw-light-{name}.png'))
        if name=='night':
            assert float(lights.locator('#world-preview-canvas').get_attribute('data-window-glow'))>.98
            lights.locator('#world-interact').filter(has_text='Enter house').click()
            lights.locator('#world-preview-canvas[data-region="inside"][data-light]').wait_for(state='visible')
            lights.locator('.world-stage').screenshot(path=str(out/'araw-interior-night.png'))
        ui(lights,'#world-back').click()
    lights.close()
    # Safe quick travel, outfit persistence, and non-destructive save transitions.
    travel=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    travel.on('pageerror',lambda e:errors.append(str(e)))
    travel.goto(url)
    travel.locator('#title-life').click()
    assert travel.evaluate("""()=>Object.keys(WORLD_TRAVEL).every(k=>{const t=worldTravelTarget(k);return t&&homeWorldOpen(t.x,t.y,k)})&&worldTravelTarget('missing')===null&&worldTravelTarget('toString')===null""")
    # Map travel must also work away from all interaction stations.
    assert travel.evaluate("""()=>{for(let y=1;y<13;y+=.5)for(let x=1;x<13;x+=.5){if(homeWorldOpen(x,y,'yard')&&!homeWorldNearest({x,y},'yard'))return lifeFoundation.saveWorld({region:'yard',x,y,direction:2,outfit:'cream'})}return false}""")
    ui(travel,'#life-world-preview').click()
    travel.locator('#world-preview-canvas[data-station=""]').wait_for(state='visible')
    ui(travel,'#world-outfit').select_option('violet')
    assert travel.evaluate("lifeFoundation.snapshot().world.outfit==='violet'")
    for destination in ['barangay','upland','inside','yard']:
        ui(travel,'#world-map').click()
        travel.locator('[data-world-travel="'+destination+'"]').click()
        travel.locator('#world-preview-canvas[data-region="'+destination+'"]').wait_for(state='visible')
        assert travel.evaluate("""d=>{const w=lifeFoundation.snapshot().world,t=worldTravelTarget(d);return w.region===d&&w.outfit==='violet'&&homeWorldOpen(w.x,w.y,d)&&Math.abs(w.x-t.x)<.1&&Math.abs(w.y-t.y)<.1&&lifeFoundation.snapshot().economy.cents===10000}""",destination)
    ui(travel,'#world-map').click()
    assert travel.locator('[data-world-travel="yard"]').is_disabled()
    travel.screenshot(path=str(out/'quick-travel.png'))
    travel.reload()
    assert travel.evaluate("lifeFoundation.snapshot().world.region==='yard'&&lifeFoundation.snapshot().world.outfit==='violet'")
    travel.close()
    # Rendering regressions: no in-world text, separated cast, safe coordinates.
    ground=browser.new_page(viewport={'width':900,'height':500},has_touch=True)
    ground.on('pageerror',lambda e:errors.append(str(e)))
    ground.goto(url)
    ground.locator('#title-life').click()
    assert ground.evaluate("""()=>{for(let d=0;d<7;d++)for(let m=360;m<1140;m+=30){const cast=barangayAt(d*1440+m);for(const p of cast){const separated=worldSeparateCast(cast,p,'barangay'),all=[p,...separated];if(separated.length!==cast.length||!separated.every(n=>homeWorldOpen(n.x,n.y,'barangay')))return false;for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){const a=all[i],b=all[j];if(Math.abs(a.x-a.y-b.x+b.y)<.86&&Math.abs(a.x+a.y-b.x-b.y)<3.25)return false}}}return true}""")
    assert ground.evaluate("lifeFoundation.advanceMinutes(120)&&lifeFoundation.saveWorld({region:'barangay',x:12,y:10.5,direction:2,outfit:'cream'})")
    ground.evaluate("""()=>{window.worldTextDraws=0;const original=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(...args){if(this.canvas.id==='world-preview-canvas')window.worldTextDraws++;return original.apply(this,args)}}""")
    ui(ground,'#life-world-preview').click()
    ground.locator('#world-preview-canvas[data-world-labels="0"]').wait_for(state='visible')
    ground.wait_for_timeout(350)
    assert ground.evaluate("window.worldTextDraws===0")
    ground.locator('.world-stage').screenshot(path=str(out/'grounded-bright-barangay.png'))
    ground.close()
    # Physical collision sweeps and front/side/rear visual regression.
    assert page.evaluate("WORLD_DEPTH_BLOCKS.upland.slice(0,3).every((d,i)=>{const b=UPLAND.blocks[i];return d===b.x+b.y+b.w+b.h})")
    collision=browser.new_page(viewport={'width':1050,'height':650},has_touch=True)
    collision.on('pageerror',lambda e:errors.append(str(e)))
    collision.goto(url)
    collision.locator('#title-life').click()
    assert collision.evaluate("""()=>{let count=0;for(const region of Object.keys(WORLD_REGIONS)){for(const b of worldPhysicalBlocks(region)){for(const f of [.2,.5,.8])for(const [x,y,dx,dy] of [[b.x-.8,b.y+b.h*f,1,0],[b.x+b.w+.8,b.y+b.h*f,-1,0],[b.x+b.w*f,b.y-.8,0,1],[b.x+b.w*f,b.y+b.h+.8,0,-1]]){if(!worldWalkable(x,y,region))continue;let q={x,y};for(let i=0;i<40;i++){q=homeWorldMove(q,dx,dy,.12,region);count++;if(!worldWalkable(q.x,q.y,region))return false}if(Math.hypot(q.x-x,q.y-y)>=.85)return false}}}return count>=11000}""")
    assert collision.evaluate("""()=>{let q={x:8,y:9},n={x:10,y:9};for(let i=0;i<120;i++)q=homeWorldMove(q,1,0,.12,'yard',[n]);return !worldFeetOverlap(q,n)&&q.x<n.x}""")
    # A scheduled NPC must travel toward a new target, not teleport across the player.
    assert collision.evaluate("""()=>{const p={x:8,y:9},old={id:'tatay',x:8.9,y:6.5},target={...old,x:10.2,y:6.5};const a=worldStableCast([target],p,'yard',[old],.05);if(a.length!==1||Math.hypot(a[0].x-old.x,a[0].y-old.y)>.161)return false;const paused=worldStableCast([target],p,'yard',a,0);return paused.length===1&&paused[0].x===a[0].x&&paused[0].y===a[0].y&&!worldFeetOverlap(paused[0],p)}""")
    # Visual overlap must not create invisible walls; escape an already-overlapping NPC.
    assert collision.evaluate("""()=>{const n={x:4,y:6};let q={x:4,y:6.2};for(let i=0;i<8;i++)q=homeWorldMove(q,1,0,.05,'inside',[n]);if(worldFeetOverlap(q,n)||q.x<4.7)return false;const a={x:4,y:6},b={x:5,y:7};return worldCastOverlap(a,b)&&!worldFeetOverlap(a,b)}""")
    assert collision.evaluate("""()=>{const n={id:'tatay',x:8.9,y:6.5},p={x:8,y:7.4},a=worldStableCast([n],p,'yard'),b=worldStableCast([n],{x:8.05,y:7.45},'yard',a);return a.length===1&&b.length===1&&a[0].x===n.x&&b[0].x===n.x}""")
    assert collision.evaluate("""()=>{for(const [region,layout] of Object.entries(WORLD_REGIONS)){const q=[[Math.round(layout.spawn.x*10),Math.round(layout.spawn.y*10)]],seen=new Set();for(let i=0;i<q.length;i++){let [x,y]=q[i],k=x+','+y;if(seen.has(k)||!worldWalkable(x/10,y/10,region))continue;seen.add(k);for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]])q.push([x+dx,y+dy])}for(const t of layout.places)if(![...seen].some(k=>{let [x,y]=k.split(',').map(Number);return Math.hypot(x/10-t.x,y/10-t.y)<1.1}))return false}return true}""")
    assert collision.evaluate("lifeFoundation.advanceMinutes(120)")
    for region,x,y,cutaway in [('yard',4,6.5,False),('yard',6.4,4,False),('yard',4,1.6,True),('yard',1.6,4,True),('yard',10.2,10.5,False),('barangay',12,7.65,False),('inside',4,5.2,False),('upland',5,6.65,False)]:
        assert collision.evaluate('p=>lifeFoundation.saveWorld(p)',{'region':region,'x':x,'y':y,'direction':2,'outfit':'cream'})
        ui(collision,'#life-world-preview').click()
        cv=collision.locator('#world-preview-canvas[data-collision-clear="true"]')
        cv.wait_for(state='visible')
        assert (int(cv.get_attribute('data-cutaways'))>0)==cutaway
        collision.locator('.world-stage').screenshot(path=str(out/f'collision-{region}-{x}-{y}.png'))
        ui(collision,'#world-back').click()
    collision.close()
    # Full modes use one authoritative plan. Legacy buttons must not be visible until deliberately expanded.
    assert page.evaluate("""()=>order.length===19&&order.every(id=>{const plan=fullKitchenPlan(id);return plan.length>0&&plan.every(t=>t.loc==='KUSINA'&&!['chop','mince'].includes(t.type))&&JSON.stringify(recipeContract(id,'authentic').inputs)===JSON.stringify(AUTHENTIC_RECIPES[id])})""")
    assert page.evaluate("""()=>{const a=fullKitchenPlan('adobo').find(t=>t.ingredient==='garlic'&&t.type==='prepExtraCut');return a?.count===4&&a.cut==='fine dice'}""")
    # Audit every complete recipe, not merely Adobo: no duplicated produce cuts, uncontracted produce, or excess non-transfer quantities.
    assert page.evaluate("""()=>order.every(id=>{const plan=fullKitchenPlan(id),grouped=plan.some(t=>t.type==='prepProduce')?(producePlan[id]||[]).map(v=>v.id.replace(/2$/,'').replace('-','_')):[],counts={};for(const t of plan)if(!t.transferFrom)for(const v of t.ingredients||[])counts[v.id]=(counts[v.id]||0)+v.qty;return grouped.every(k=>AUTHENTIC_RECIPES[id][k])&&plan.filter(t=>t.type==='prepExtraCut').every(t=>!grouped.includes(t.ingredient))&&Object.entries(counts).every(([k,n])=>n<=AUTHENTIC_RECIPES[id][k])&&JSON.stringify(fullJourneyPlan(id))===JSON.stringify(plan)})""")
    assert page.evaluate("""()=>{const m=fullKitchenPlan('monggo'),k=fullKitchenPlan('kare');return m.some(t=>t.transferFrom==='bean-pot'&&t.ingredients.some(v=>v.id==='water'))&&k.filter(t=>t.transferFrom==='blanch').flatMap(t=>t.ingredients.map(v=>v.id)).sort().join(',')==='banana_blossom,eggplant,pechay,string_beans'}""")
    assert page.evaluate("""()=>{const old=recipe,saved=cookWait;try{recipe='adobo';cookWait=null;const t={vessel:'pan',destination:'cook'},renderAt=n=>authenticVesselContents(t,540,223,['laurel'],{amounts:{laurel:n},total:n},0);return renderAt(0).includes('data-laurel-state="dry"')&&renderAt(9).includes('data-laurel-state="softening"')&&renderAt(38).includes('data-laurel-state="simmered"')&&dishFood('adobo',400,220,1,true).includes('data-laurel-state="simmered"')}finally{recipe=old;cookWait=saved}}""")
    # Default Cooking Journey must really use measured ingredient shopping and the full cooking plan.
    journey=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    journey.on('pageerror',lambda e:errors.append(str(e)))
    journey.goto(url)
    journey.evaluate("""()=>{localStorage.setItem('luto-pref-detailed-prep','0');localStorage.setItem('luto-pref-journey-authentic-v1','0');detailedEnabled=false;journeyAuthentic=false}""")
    journey.locator('#title-play').click()
    assert journey.locator('#detailed-prep').get_attribute('aria-pressed')=='true'
    assert journey.locator('#journey-authentic').get_attribute('aria-pressed')=='true'
    journey.locator('#start').click()
    assert journey.evaluate("supplyList().length===Object.keys(AUTHENTIC_RECIPES.adobo).length&&supplyList().some(r=>r[3]==='peppercorn')&&supplyList().some(r=>r[3]==='soy_sauce')")
    journey.screenshot(path=str(out/'full-journey-adobo-ingredients.png'))
    garlic=journey.evaluate("supplyList().findIndex(r=>r[3]==='garlic')")
    journey.locator('[data-source="market"]').click()
    journey.locator(f'[data-supply="{garlic}"]').click()
    journey.locator('[data-source="garden"]').click()
    assert journey.locator(f'[data-supply="{garlic}"]').is_disabled()
    assert journey.evaluate("i=>collectSupply(i,'garden')===false",garlic)
    journey.evaluate("""()=>{for(const [i,row] of supplyList().entries()){document.querySelector('[data-source="'+row[1].split('/')[0]+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()}}""")
    journey.locator('#gather-start').click()
    assert journey.evaluate("steps.every(t=>t.loc==='KUSINA')&&steps[0].type==='peel'&&steps.some(t=>t.ingredients?.some(v=>v.id==='peppercorn'))&&steps.some(t=>t.type==='prepChicken')")
    assert journey.evaluate("JSON.stringify(steps.filter(t=>t.loc==='KUSINA'))===JSON.stringify(fullKitchenPlan('adobo'))")
    assert journey.evaluate("""()=>order.every(id=>JSON.stringify(fullJourneyPlan(id).filter(t=>t.loc==='KUSINA'))===JSON.stringify(fullKitchenPlan(id)))""")
    journey.evaluate("mode='relax'")
    assert journey.evaluate("""()=>{const p=authenticSteps('inasal',detailedSteps('inasal',true).filter(t=>t.loc==='KUSINA'),'authentic'),g=p.map((t,i)=>[t,i]).filter(([t])=>t.type==='grill');return g.length===2&&g[0][0].minutes===15&&g[1][0].minutes===15&&p.slice(g[0][1]+1,g[1][1]).some(t=>t.type==='baste')}""")
    # Enter both modes normally and actually peel/cut garlic with pointer gestures.
    # No direct step assignment, mark(), or timer manipulation in this parity test.
    parity=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    parity.on('pageerror',lambda e:errors.append(str(e)))
    parity.goto(url)
    parity.locator('#title-life').click()
    assert parity.evaluate("""()=>Object.entries(recipeContract('adobo','authentic').inputs).every(([k,n])=>lifeFoundation.buy(k,n))""")
    ui(parity,'#life-stock-cook').click()
    ui(parity,'[data-life-authentic-recipe="adobo"]').click()
    assert parity.evaluate("lifeFoundation.snapshot().cookJob.variant==='authentic'")
    assert parity.evaluate("JSON.stringify(steps)")==journey.evaluate("JSON.stringify(steps.filter(t=>t.loc==='KUSINA'))")
    def cut_swipe(tab,a,b):
        def point(p):
            return tab.evaluate("""([x,y])=>{const q=scene.createSVGPoint();q.x=x;q.y=y;const r=q.matrixTransform(scene.getScreenCTM());return [r.x,r.y]}""",p)
        tab.mouse.move(*point(a));tab.mouse.down();tab.mouse.move(*point(b),steps=8);tab.mouse.up()
    def touch_cut(tab,session,a,b):
        def point(p):
            return tab.evaluate("""([x,y])=>{const q=scene.createSVGPoint();q.x=x;q.y=y;const r=q.matrixTransform(scene.getScreenCTM());return [r.x,r.y]}""",p)
        x,y=point(a)
        ex,ey=point(b)
        session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]})
        for k in range(1,9):
            session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+(ex-x)*k/8,'y':y+(ey-y)*k/8,'id':1}]})
        session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    def natural_cut(g,n):
        from math import hypot
        a,z=g['start'],g['end']
        dx,dy=z[0]-a[0],z[1]-a[1]
        length=hypot(dx,dy)
        ux,uy=dx/length,dy/length
        vx,vy=uy,-ux
        start=[a[0]-ux*12+vx*24,a[1]-uy*12+vy*24]
        end=[z[0]+ux*10-vx*8,z[1]+uy*10-vy*8]
        return (end,start) if n%2 else (start,end)
    def wait_game(tab,condition):
        from time import monotonic
        deadline=monotonic()+10
        while monotonic()<deadline:
            if tab.evaluate(condition):
                return
            tab.wait_for_timeout(60)
        raise AssertionError(f"Gameplay transition failed: {condition}; {tab.evaluate('({recipe,step,type:steps[step]?.type,done:[...done],feedback})')}")
    # Separately choose garden garlic, harvest only those three units, then enter the identical kitchen plan.
    garden=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    garden.on('pageerror',lambda e:errors.append(str(e)))
    garden.goto(url)
    garden.locator('#title-play').click()
    garden.locator('#start').click()
    garden.evaluate("""()=>{for(const [i,row] of supplyList().entries()){const z=row[3]==='garlic'?'garden':row[1].split('/')[0];document.querySelector('[data-source="'+z+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()}}""")
    assert garden.evaluate("journeyGardenPlots('adobo',basket).join(',')==='garlic,garlic,garlic'")
    garden.locator('#gather-start').click()
    assert garden.evaluate("steps[0].type==='water'&&steps[0].count===3&&steps[1].type==='harvest'")
    assert garden.locator('#scene [data-plant]').count()==3
    for x in (210,400,590):
        cut_swipe(garden,[132,110],[x,110])
    wait_game(garden,"steps[step].type==='harvest'")
    garden.screenshot(path=str(out/'parity-journey-harvest.png'))
    for x in (210,400,590):
        cut_swipe(garden,[x,236],[x,145])
    wait_game(garden,"steps[step].type==='peel'")
    assert garden.evaluate("JSON.stringify(steps.filter(t=>t.loc==='KUSINA'))===JSON.stringify(fullKitchenPlan('adobo'))")
    garden.close()
    # Purchased garlic bypasses farming, but its actual preparation is the same in both modes.
    for tab,label in [(journey,'journey'),(parity,'probinsya')]:
        assert tab.evaluate("steps[step].type==='peel'")
        for x in (245,400,555):
            cut_swipe(tab,[x-45,245],[x+40,245])
        tab.locator('[data-required-cut-guide="0"]').wait_for(state='visible',timeout=7000)
        assert tab.evaluate("steps[step].ingredient==='garlic'&&steps[step].count===4")
        if tab.locator('#hint').get_attribute('aria-pressed')=='true':
            tab.locator('#hint').click()
        assert tab.locator('[data-required-cut-guide="0"]').count()==1
        tab.screenshot(path=str(out/('parity-'+label+'-garlic-0.png')))
        session=tab.context.new_cdp_session(tab)
        g=tab.evaluate('extraCutEndpoint(steps[step],0)')
        a=g['start']
        touch_cut(tab,session,a,a)
        assert tab.evaluate('done.size')==0
        touch_cut(tab,session,a,[a[0],a[1]+12])
        assert tab.evaluate('done.size')==0
        touch_cut(tab,session,[a[0]+90,a[1]],[a[0]+90,g['end'][1]])
        assert tab.evaluate('done.size')==0
        for n in range(4):
            g=tab.evaluate("n=>extraCutEndpoint(steps[step],n)",n)
            start,end=natural_cut(g,n)
            touch_cut(tab,session,start,end)
            assert tab.evaluate("done.size")==n+1
            if n<3:
                assert tab.locator('[data-partial-piece]').count()>=2
                assert tab.locator('[data-required-cut-guide="'+str(n+1)+'"]').count()==1
            else:
                assert tab.locator('[data-extra-cut-piece="garlic"]').count()==9
            tab.screenshot(path=str(out/('parity-'+label+'-garlic-'+str(n+1)+'.png')))
        tab.locator('[data-prep-stage="prepChicken"]').wait_for(state='visible',timeout=7000)
        assert tab.evaluate("steps[step].type==='prepChicken'")
        if label=='probinsya':
            cut_swipe(tab,[180,212],[545,212])
            wait_game(tab,"steps[step].type==='prepCut'")
            assert tab.locator('#scene [data-chicken-body="whole"]').count()==1
            assert tab.locator('#scene [data-cut-part]').count()==0
            positions=tab.evaluate('chickenPositions')
            x,y=positions[0]
            touch_cut(tab,session,[x,y],[x,y+49])
            assert tab.evaluate('done.size')==1
            touch_cut(tab,session,[x,y],[x,y+49])
            assert tab.evaluate('done.size')==1
            for i,(x,y) in enumerate(positions[1:],1):
                touch_cut(tab,session,[x+13,y+30],[x-8,y-34])
                assert tab.evaluate('done.size')==i+1
            tab.screenshot(path=str(out/'parity-probinsya-touch-chicken.png'))
            wait_game(tab,"steps[step].type==='prepSort'")
        session.detach()
    # Check the known old Adobo checkpoint without discarding its reserved inventory.
    assert parity.evaluate("""()=>{const p=cookCheckpoint(),at=steps.findIndex(t=>t.type==='prepExtraCut'&&t.ingredient==='garlic'),old=steps.map((t,i)=>i===at?{type:'chop',count:4,minutes:0}:t),m=migrateKnownCookCheckpoint({...p,plan:cookPlanKey(old),step:at,done:[0,1],score:5});return m.plan===cookPlanKey(steps)&&m.step===at&&m.done.length===0&&m.score===3&&migrateKnownCookCheckpoint({...p,plan:'deadbeef'}).plan==='deadbeef'}""")
    # Reach the first timed cooking stage through actual gestures, not a stage fixture.
    cut_swipe(journey,[180,212],[545,212])
    wait_game(journey,"steps[step].type==='prepCut'")
    for x,y in journey.evaluate('chickenPositions'):
        cut_swipe(journey,[x,y],[x,y+49])
    wait_game(journey,"steps[step].type==='prepSort'")
    for i,part in enumerate(journey.evaluate('chickenParts')):
        use=journey.evaluate('p=>usePart(recipe,p)',part)
        cut_swipe(journey,[150+i*125,143],[235 if use else 565,267])
    wait_game(journey,"steps[step].type==='prepAuthentic'")
    while not journey.evaluate('steps[step].minutes>0'):
        previous=journey.evaluate('step')
        for i in range(journey.evaluate('steps[step].count')):
            cut_swipe(journey,[172,156+i*74],[540,223])
        wait_game(journey,f'step==={previous+1}')
    assert journey.evaluate('steps[step].minutes')==5
    before=journey.evaluate('lifeFoundation.snapshot().minute')
    for i in range(journey.evaluate('steps[step].count')):
        cut_swipe(journey,[172,156+i*74],[540,223])
    wait_game(journey,'!!cookWait')
    journey.locator('[data-life-heat="off"]').click()
    elapsed=journey.evaluate('cookWait.elapsed')
    journey.wait_for_timeout(350)
    assert journey.evaluate('cookWait.elapsed')==elapsed
    journey.screenshot(path=str(out/'parity-journey-heat-paused.png'))
    journey.locator('[data-life-heat="ideal"]').click()
    wait_game(journey,'!!cookWait&&cookWait.elapsed>0')
    journey.screenshot(path=str(out/'parity-journey-browning.png'))
    wait_game(journey,'!cookWait')
    assert journey.evaluate('lifeFoundation.snapshot().minute')==before
    parity.close()
    journey.close()
    # Schema 17 migration: new supplies start at zero, changed old reservations returned intact.
    assert page.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store),old=JSON.parse(f.exportBackup());delete old.checksum;old.schema=17;for(const k of AUDIT_NEW_ITEMS)delete old.stock[k];let hash=2166136261;for(const ch of JSON.stringify(old))hash=Math.imul(hash^ch.charCodeAt(0),16777619);const raw=JSON.stringify({...old,checksum:(hash>>>0).toString(16).padStart(8,'0')});m.set(LIFE_KEY,raw);f=createLifeFoundation(store);return !f.status().blocked&&f.snapshot().schema===19&&m.get('luto-life-schema17-backup')===raw&&AUDIT_NEW_ITEMS.every(k=>f.snapshot().stock[k]===0)}""")
    assert page.evaluate("""()=>{const old=mode;mode='relax';try{const plans=Object.fromEntries(Object.keys(AUTHENTIC_RECIPES).map(id=>[id,authenticSteps(id,detailedSteps(id,true).filter(t=>t.loc==='KUSINA'),'authentic')]));const at=(id,k)=>plans[id].findIndex(t=>t.ingredients?.some(v=>v.id===k));return at('flan','white_sugar')<at('flan','condensed_milk')&&at('binignit','glutinous_rice')<at('binignit','gabi')&&at('halo','macapuno')<at('halo','ice')&&at('pancit','fish_sauce')<at('pancit','bihon')&&at('pastil','turmeric')<at('pastil','cooked_chicken')&&plans.adobo.some(t=>t.minutes===2&&t.ingredients?.some(v=>v.id==='vinegar'))&&AUDIT_NEW_ITEMS.every(k=>shopItemArt(k).includes('data-shop-item'))}finally{mode=old}}""")
    assert page.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);const previous=recipeContract('flan','authentic',true).inputs;for(const [k,n] of Object.entries(previous))if(!f.buy(k,n))return false;const reservation=f.reserve(previous);if(!reservation)return false;const old=JSON.parse(f.exportBackup());delete old.checksum;old.schema=17;for(const k of AUDIT_NEW_ITEMS)delete old.stock[k];old.cookJob={recipe:'flan',variant:'authentic',reservation,orderId:null};let hash=2166136261;for(const ch of JSON.stringify(old))hash=Math.imul(hash^ch.charCodeAt(0),16777619);const raw=JSON.stringify({...old,checksum:(hash>>>0).toString(16).padStart(8,'0')});m.set(LIFE_KEY,raw);m.delete(LIFE_RECOVERY);f=createLifeFoundation(store);return !f.status().blocked&&f.snapshot().schema===19&&f.snapshot().cookJob===null&&!f.snapshot().reservations[reservation]&&Object.entries(previous).every(([k,n])=>f.usable(k)===n)&&f.usable('vanilla')===0&&m.get('luto-life-schema17-backup')===raw}""")
    # Recipe-specific seasoning sequence and actual optional seasoning gesture.
    assert page.evaluate("""()=>{const old=mode;mode='relax';try{const p=id=>authenticSteps(id,detailedSteps(id,true).filter(t=>t.loc==='KUSINA'),'authentic'),at=(plan,k)=>plan.findIndex(t=>t.ingredients?.some(v=>v.id===k));const a=p('adobo'),s=p('sinigang'),n=p('tinola'),l=p('lumpia'),b=p('bicol'),m=p('monggo');return at(a,'oil')<at(a,'garlic')&&at(a,'vinegar')<at(a,'soy_sauce')&&a[at(a,'vinegar')].minutes===2&&a[at(a,'salt')].optional&&at(s,'fish_sauce')<at(s,'gabi')&&at(s,'salt')<at(s,'kangkong')&&at(n,'chicken')<at(n,'fish_sauce')&&at(n,'papaya')<at(n,'salt')&&at(n,'salt')<at(n,'malunggay')&&at(l,'soy_sauce')<l.findIndex(t=>t.type==='prepFillingMix')&&at(b,'shrimp_paste')<at(b,'coconut_milk')&&at(m,'fish_sauce')<at(m,'munggo')&&Object.keys(OPTIONAL_FINAL_SEASONING).every(id=>p(id).some(t=>t.optional&&t.ingredients.length===2))}finally{mode=old}}""")
    season=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    season.on('pageerror',lambda e:errors.append(str(e)))
    season.goto(url)
    season.locator('#title-life').click()
    assert season.evaluate("""()=>Object.entries(recipeContract('adobo','authentic').inputs).every(([k,n])=>lifeFoundation.buy(k,n))""")
    ui(season,'#life-stock-cook').click()
    ui(season,'[data-life-authentic-recipe="adobo"]').click()
    assert season.evaluate("""()=>{step=steps.findIndex(t=>t.optional);done=new Set();render();return step>=0}""")
    assert season.locator('[data-seasoning-container="salt"]').count()==1
    assert season.locator('[data-seasoning-container="ground_pepper"]').count()==1
    season.screenshot(path=str(out/'seasoning-adobo-final-taste.png'))
    points=season.evaluate("""()=>{const p=(x,y)=>{const a=scene.createSVGPoint();a.x=x;a.y=y;const b=a.matrixTransform(scene.getScreenCTM());return [b.x,b.y]};return [p(172,156),p(340,303)]}""")
    season.mouse.move(*points[0]);season.mouse.down();season.mouse.move(*points[1],steps=8);season.mouse.up()
    assert season.locator('[data-seasoning-outcome="set-aside"]').count()==1
    assert season.evaluate("lifeFoundation.snapshot().cookJob.progress.prep.seasoningSkipped.includes('salt')")
    season.screenshot(path=str(out/'seasoning-adobo-salt-set-aside.png'))
    season.reload()
    season.locator('#title-life').click()
    ui(season,'#life-stock-cook').click()
    ui(season,'#life-resume-cook').click()
    assert season.locator('[data-seasoning-outcome="set-aside"]').count()==1
    assert season.evaluate("lifeFoundation.finishCook('adobo',100)&&lifeFoundation.usable('salt')===1&&lifeFoundation.usable('ground_pepper')===0")
    season.close()
    # Actual torta order must be shared by quick, detailed and persistent measured paths.
    assert page.evaluate("""()=>{const old=mode,pref=detailedEnabled;try{for(const m of ['relax','challenge','daily'])for(const enabled of [false,true]){mode=m;detailedEnabled=enabled;const p=detailedSteps('torta'),seq=p.filter(t=>t.loc==='KUSINA').map(t=>t.type);if(seq.join(',')!=='roast,prepTortaCool,peel,prepFlatten,prepEgg,prepWhisk,prepAuthentic,prepCoat,heat,prepAuthentic,prepTortaLoad,flip,serve'||p.find(t=>t.type==='flip').count!==3)return false}mode='relax';const p=authenticSteps('torta',detailedSteps('torta',true).filter(t=>t.loc==='KUSINA'),'authentic');return p.filter(t=>t.type==='prepAuthentic').flatMap(t=>t.ingredients.map(x=>x.id)).join(',')==='salt,ground_pepper,oil'&&p.reduce((n,t)=>n+(t.minutes||0),0)===23}finally{mode=old;detailedEnabled=pref}}""")
    # Rendered motion regression: use actual pointer gestures on the real SVG cooking surface.
    motion=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    motion.on('pageerror',lambda e:errors.append(str(e)))
    motion.goto(url)
    motion.evaluate("""()=>{recipe='torta';mode='relax';detailedRun=true;steps=authenticSteps('torta',detailedSteps('torta',true).filter(t=>t.loc==='KUSINA'),'authentic');step=steps.findIndex(t=>t.type==='peel');done=new Set();prepState=freshPrep();started=true;completed=false;document.querySelector('main').dataset.screen='cook';document.getElementById('overlay').classList.add('hidden');render()}""")
    def motion_point(x,y):
        return motion.evaluate("""([x,y])=>{const q=scene.createSVGPoint();q.x=x;q.y=y;const a=q.matrixTransform(scene.getScreenCTM());return [a.x,a.y]}""",[x,y])
    motion.screenshot(path=str(out/'motion-torta-charred.png'))
    motion.mouse.move(*motion_point(245,245));motion.mouse.down()
    motion.mouse.move(*motion_point(277,245),steps=8)
    motion.locator('[data-talong-peel]').wait_for()
    assert 0<float(motion.locator('[data-talong-peel]').first.get_attribute('data-talong-peel'))<1
    motion.screenshot(path=str(out/'motion-torta-peeling.png'))
    motion.mouse.move(*motion_point(315,245),steps=8);motion.mouse.up()
    assert motion.locator('[data-talong-peel="1.00"]').count()==1
    motion.screenshot(path=str(out/'motion-torta-peeled.png'))
    motion.evaluate("""()=>{step=steps.findIndex(t=>t.type==='flip');done=new Set();cutTimes.clear();heat=65;render()}""")
    motion.screenshot(path=str(out/'motion-torta-pan.png'))
    motion.mouse.move(*motion_point(210,220));motion.mouse.down()
    motion.mouse.move(*motion_point(210,180),steps=8)
    motion.locator('[data-food-turn]').wait_for()
    assert 0<float(motion.locator('[data-food-turn]').first.get_attribute('data-food-turn'))<.49
    motion.screenshot(path=str(out/'motion-torta-turning.png'))
    motion.mouse.move(*motion_point(210,145),steps=8);motion.mouse.up()
    assert motion.evaluate("done.has(0)")
    motion.wait_for_timeout(500)
    motion.screenshot(path=str(out/'motion-torta-turned.png'))
    # Heat and cut motion must remain phase-locked across SVG replacement.
    assert motion.evaluate("""()=>{const p=cookingFxPhase(2);return p<=0&&p>-2&&steamArt(400,220).includes('animation-delay:')&&thermalSurface(400,220,65).includes('animation-delay:')}""")
    motion.close()
    # Final mobile QA: fixed navigation, no document scroll, staged crop artwork, NPC separation.
    release_qa=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    release_qa.on('pageerror',lambda e:errors.append(str(e)))
    release_qa.goto(url)
    release_qa.locator('#title-life').click()
    assert release_qa.evaluate("""()=>{for(const id of Object.keys(EXTENDED_CROPS)){const art=[{crop:null,growth:0,watered:false},{crop:id,growth:0,watered:false},{crop:id,growth:1,watered:false},{crop:id,growth:EXTENDED_CROPS[id].days,watered:false}].map(expandedPlotArt);if(new Set(art).size!==4||!art[3].includes('data-expanded-crop-stage="ready"'))return false}const p={x:2,y:6},a={id:'a',x:4,y:6},b={id:'b',x:4.8,y:6};let old=[a,b];for(let i=0;i<50;i++){old=worldStableCast([{...a,x:5,y:6},{...b,x:5.4,y:6}],p,'inside',old,.05);if(old.length!==2||worldFeetOverlap(old[0],old[1]))return false}return true}""")
    for width,height in [(873,393),(393,873),(800,360),(360,640)]:
        release_qa.set_viewport_size({'width':width,'height':height})
        for screen,back in [('lifeExtendedFarm','#extended-home'),('lifeAnimalCare','#animal-back'),('lifeBusinessSettings','#business-back'),('lifeMilestones','#milestone-back')]:
            release_qa.evaluate('name=>window[name]()',screen)
            release_qa.locator(back).wait_for(state='visible')
            assert release_qa.evaluate("""sel=>{const p=document.querySelector('#panel'),b=document.querySelector(sel).getBoundingClientRect(),c=document.querySelector('.management-content').getBoundingClientRect();return p.classList.contains('management-screen')&&b.left>=0&&b.right<=innerWidth+1&&b.top>=0&&b.bottom<=innerHeight+1&&c.height>0&&document.documentElement.scrollHeight<=innerHeight+1&&p.scrollHeight<=p.clientHeight+1}""",back),(screen,width,height)
            if width==873: release_qa.screenshot(path=str(out/f'final-mobile-{screen}.png'))
    release_qa.close()
    # Consolidated gameplay: custom menu/hours, persisted optional celebration tasks and goals.
    business=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    business.on('pageerror',lambda e:errors.append(str(e)))
    business.goto(url)
    business.locator('#title-life').click()
    assert business.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);if(f.configureCarinderia(12,10,'merienda')||!f.configureCarinderia(8,17,'merienda')||f.openCarinderia()||!f.advanceMinutes(120)||!f.openCarinderia())return false;let c=f.carinderiaStatus();if(!c.acceptingOrders||c.orders.some(o=>!BUSINESS_MENUS.merienda.includes(o.recipe))||f.configureCarinderia(6,19,'classic'))return false;if(!f.advanceMinutes(600)||f.carinderiaStatus().acceptingOrders||!f.closeCarinderia()||!f.configureCarinderia(6,19,'regional'))return false;if(!f.prepareOccasion('birthday','table')||f.prepareOccasion('birthday','table')||f.claimLifeBadge('story'))return false;f=createLifeFoundation(store);return !f.status().blocked&&f.carinderiaStatus().serviceMenu==='merienda'&&f.carinderiaStatus().schedule.menu==='regional'&&f.occasionStatus().events.find(e=>e.id==='birthday').preparation.tasks.includes('table')&&f.lifeGoalsStatus().badges.length===0}""")
    ui(business,'#life-carinderia').click()
    business.locator('#carinderia-settings').click()
    business.locator('#business-menu').select_option('regional')
    business.locator('#business-save').click()
    assert business.evaluate("lifeFoundation.carinderiaStatus().schedule.menu==='regional'")
    business.screenshot(path=str(out/'carinderia-business-plan.png'))
    business.locator('#business-back').click()
    business.locator('#carinderia-open').click()
    assert business.evaluate("lifeFoundation.carinderiaStatus().orders.every(o=>BUSINESS_MENUS.regional.includes(o.recipe))")
    business.screenshot(path=str(out/'carinderia-regional-orders.png'))
    business.close()
    # Build 56: same full ingredient and step contracts in all cooking modes.
    discovery=browser.new_page(viewport={'width':360,'height':740},has_touch=True)
    discovery.on('pageerror',lambda e:errors.append(str(e)))
    discovery.goto(url)
    discovery.locator('#title-play').click()
    assert discovery.locator('.recipe-category-heading').count()==4
    assert discovery.locator('[data-recipe]').count()==19
    assert discovery.locator('main').get_attribute('data-hud-context')=='map'
    discovery.locator('[data-recipe-filter="Merienda & desserts"]').click()
    assert discovery.locator('[data-recipe]:visible').count()==5
    assert discovery.locator('[data-recipe="turon"]').is_visible()
    assert discovery.locator('[data-recipe="adobo"]').is_hidden()
    discovery.screenshot(path=str(out/'recipe-filter-build58.png'))
    discovery.locator('[data-recipe-filter="All"]').click()
    discovery.locator('#book').click()
    discovery.locator('[data-recipe-filter="Regional specialties"]').click()
    assert discovery.locator('[data-notebook-recipe]:visible').count()==5
    discovery.screenshot(path=str(out/'recipe-notebook-build58.png'))
    discovery.locator('#bookback').click()
    assert discovery.evaluate("""()=>{const before=mode,old=recipe;try{for(const id of order){recipe=id;mode='relax';const list=JSON.stringify(supplyList());for(const m of ['challenge','daily']){mode=m;if(!fullJourneyRecipe()||JSON.stringify(supplyList())!==list||challengeTimeLimit(fullKitchenPlan(id),true)<120)return false}}return true}finally{mode=before;recipe=old}}""")
    discovery.locator('#challenge').click()
    discovery.locator('#start').click()
    assert discovery.evaluate("supplyList().length===Object.keys(AUTHENTIC_RECIPES.adobo).length")
    discovery.evaluate("""()=>{for(const [i,row] of supplyList().entries()){document.querySelector('[data-source="'+row[1].split('/')[0]+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()}document.querySelector('#gather-start').click()}""")
    assert discovery.evaluate("runMode==='challenge'&&detailedRun&&fullJourneyTimedRun()&&JSON.stringify(steps)===JSON.stringify(fullKitchenPlan('adobo'))")
    discovery.locator('#menu').click()
    discovery.locator('#garden-explore').click()
    assert discovery.locator('[data-garden-discover]').count()==6
    assert discovery.locator('main').get_attribute('data-hud-context')=='garden'
    assert discovery.evaluate("""()=>{for(let i=0;i<100;i++){const p=gardenTripPlan();if(p.length!==6)return false;const h=Object.fromEntries(p.filter(s=>s.id).map(s=>[s.id,s.qty]));if(!Object.keys(h).length||!gardenTripRecipes(h).length)return false}return true}""")
    assert discovery.evaluate("""()=>{for(const b of GARDEN_BEDS){if(gardenWalkable(b.x+b.w/2,b.y+b.h/2)||!gardenWalkable(b.approach.x,b.approach.y))return false;const route=gardenWalkRoute({x:380,y:210},b.approach);if(!route.length||!route.every(p=>gardenWalkable(p.x,p.y)))return false}return true}""")
    stage=discovery.locator('.garden-immersive-stage')
    assert stage.get_attribute('data-garden-camera')=='follow'
    assert discovery.evaluate("Number(document.querySelector('#garden-world-svg').getAttribute('viewBox').split(' ')[2])<GARDEN_W")
    discovery.locator('#garden-view-toggle').click()
    assert stage.get_attribute('data-garden-camera')=='overview'
    assert discovery.locator('[data-garden-discover]:visible').count()==6
    discovery.locator('#garden-view-toggle').click()
    assert stage.get_attribute('data-garden-camera')=='follow'
    assert discovery.locator('[data-garden-plant]').count()==72
    assert discovery.locator('[data-garden-ripe="true"]').count()==discovery.evaluate("gardenTrip.reduce((n,p)=>n+p.qty,0)")
    assert discovery.locator('[data-garden-material="paths"]').count()==1
    assert discovery.locator('#garden-arm-a').count()==1
    assert discovery.evaluate("""()=>{for(const b of GARDEN_BEDS){const p={x:b.x-12.1,y:b.y+35};if(gardenWalkable(p.x,p.y)&&!gardenWalkRoute(p,b.approach).length)return false}return true}""")
    discovery.wait_for_function("document.querySelector('.garden-immersive-stage').dataset.playerX")
    discovery.keyboard.down('ArrowLeft')
    discovery.wait_for_timeout(350)
    discovery.keyboard.up('ArrowLeft')
    assert float(stage.get_attribute('data-player-x'))<365
    discovery.screenshot(path=str(out/'garden-walk-portrait-build61.png'))
    discovery.set_viewport_size({'width':873,'height':393})
    discovery.screenshot(path=str(out/'garden-walk-landscape-build61.png'))
    for i in range(6):
        marker=discovery.locator(f'[data-garden-discover="{i}"]')
        marker.click()
        discovery.wait_for_function("(i)=>gardenTrip[i].visited",arg=i,timeout=7000)
        discovery.wait_for_timeout(460)
        assert discovery.locator(f'[data-garden-bed="{i}"] [data-garden-ripe="true"]').count()==0
        assert discovery.locator(f'[data-garden-bed="{i}"] .gulayan-picked').count()==discovery.evaluate("(i)=>gardenTrip[i].qty",i)
        assert discovery.locator(f'[data-garden-bed-label="{i}"] text').text_content().strip() in ('Harvested','Not ripe')
    assert discovery.locator('[data-garden-discover]:disabled').count()==6
    discovery.locator('#garden-basket-open').click()
    discovery.screenshot(path=str(out/'garden-discovery-build59.png'))
    assert discovery.locator('[data-garden-recipe]').count()>0
    discovery.locator('[data-garden-recipe]').first.click()
    assert discovery.evaluate("[...basket.values()].includes('explore')&&spent===0&&fullJourneyRecipe()")
    assert discovery.locator('main').get_attribute('data-hud-context')=='shopping'
    assert discovery.evaluate("""()=>{const rows=supplyList();return allowance===rows.reduce((n,r,i)=>n+(basket.has(i)?0:r[2]),0)}""")
    discovery.screenshot(path=str(out/'garden-discovery-shopping-build58.png'))
    assert discovery.evaluate("""()=>{const rows=[...document.querySelectorAll('[data-journey-item]')];return rows.length===supplyList().length&&rows.every(el=>{const i=Number(el.dataset.journeyItem),r=supplyList()[i];return (getComputedStyle(el).display!=='none')===r[1].split('/').includes(shoppingZone)})}""")
    discovery.locator('#journey-basket-open').click()
    assert discovery.locator('[data-basket-ready="true"]').count()==discovery.evaluate("basket.size")
    assert discovery.locator('.journey-check-row').count()==discovery.evaluate("supplyList().length")
    discovery.screenshot(path=str(out/'shopping-basket-build58.png'))
    discovery.locator('#journey-basket-close').click()
    assert discovery.locator('#gather-start').is_visible()
    discovery.set_viewport_size({'width':360,'height':740})
    discovery.screenshot(path=str(out/'shopping-portrait-build58.png'))
    assert discovery.evaluate("""()=>{const p=document.querySelector('#panel').getBoundingClientRect(),b=document.querySelector('#gather-start').getBoundingClientRect();return b.bottom<=p.bottom+1&&b.top>=p.top}""")
    # A purchase refresh must retain the exact scroll offset on whichever container scrolls.
    assert discovery.evaluate("""()=>{const rows=supplyList(),i=rows.findIndex((r,i)=>!basket.has(i)&&r[1].split('/').includes('store'));if(i<0)return false;document.querySelector('[data-source="store"]').click();const selectors=['#panel','.supply-list'];for(const sel of selectors){const node=document.querySelector(sel);if(node)node.scrollTop=Math.min(120,Math.max(0,node.scrollHeight-node.clientHeight))}const before=captureBrowseScroll();if(!collectSupply(i,'store'))return false;return before.every(([sel,y])=>{const node=document.querySelector(sel);return !node||Math.abs(node.scrollTop-Math.min(y,Math.max(0,node.scrollHeight-node.clientHeight)))<=1})}""")
    discovery.evaluate("""()=>{for(const [i,row] of supplyList().entries()){if(basket.has(i))continue;document.querySelector('[data-source="'+row[1].split('/')[0]+'"]').click();document.querySelector('[data-supply="'+i+'"]').click()}document.querySelector('#gather-start').click()}""")
    assert discovery.evaluate("started&&detailedRun&&fullJourneyTimedRun()&&JSON.stringify(steps)===JSON.stringify(fullKitchenPlan(recipe))")
    assert discovery.locator('main').get_attribute('data-hud-context')=='cooking'
    assert discovery.locator('#hud-recipe-title').text_content()==discovery.evaluate('recipes[recipe].name')
    assert discovery.evaluate("document.querySelector('#scene').getBoundingClientRect().height>document.querySelector('#portrait-lesson').getBoundingClientRect().height")
    discovery.screenshot(path=str(out/'unified-cooking-hud-build61.png'))
    discovery.close()
    # Extended farm is an optional save field, with rain growth and one daily bonus per animal.
    farm=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    farm.on('pageerror',lambda e:errors.append(str(e)))
    farm.goto(url)
    farm.locator('#title-life').click()
    assert farm.locator('main').get_attribute('data-hud-context')=='home'
    assert farm.locator('#life-hub-wallet').text_content()==farm.evaluate('lifePeso(lifeFoundation.snapshot().economy.cents)')
    assert farm.locator('.life-home-feature svg').count()==1
    assert farm.locator('.life-home-feature #life-world-preview').is_visible()
    farm.screenshot(path=str(out/'unified-home-hud-build61.png'))
    assert farm.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);if(!f.extendedFarmAction(0,'plant','pechay')||f.extendedFarmAction(0,'plant','okra')||!f.extendedFarmAction(0,'water')||f.extendedFarmAction(0,'water')||!f.sleep())return false;for(let i=0;i<2;i++){if(!f.extendedFarmAction(0,'water')||!f.sleep())return false}if(!f.extendedFarmAction(0,'harvest')||f.usable('pechay')!==3||f.extendedFarmAction(0,'harvest'))return false;for(let i=0;i<3;i++)if(!f.feedHen())return false;if(!f.collectEggs()||f.extraAnimalCare('eggBonus')||!f.extraAnimalCare('coopWater')||!f.extraAnimalCare('coopClean')||!f.extraAnimalCare('eggBonus')||f.extraAnimalCare('eggBonus')||f.usable('egg')!==3)return false;f=createLifeFoundation(store);return f.extendedFarmStatus().harvests===1&&f.animalCareStatus().eggBonus&&f.usable('egg')===3}""")
    farm.locator('[data-hub-tab="1"]').click()
    farm.locator('#life-expanded-garden').click()
    assert farm.locator('[data-extended-stage]').count()==15
    assert farm.evaluate("lifeFoundation.extendedFarmStatus().plots.length===15")
    farm.locator('#extended-crop-0').select_option('string_beans')
    farm.locator('[data-extended-plant="0"]').click()
    farm.locator('[data-extended-action="0"]').click()
    assert farm.evaluate("lifeFoundation.extendedFarmStatus().plots[0].watered")
    farm.screenshot(path=str(out/'seasonal-expanded-garden.png'))
    farm.locator('#extended-home').click()
    farm.locator('[data-hub-tab="2"]').click()
    farm.locator('#life-animal-care').click()
    farm.locator('[data-extra-animal="coopWater"]').click()
    assert farm.locator('[data-extra-animal="coopWater"]').is_disabled()
    farm.screenshot(path=str(out/'expanded-livestock-care.png'))
    farm.close()
    # Family rosters, checked static navigation, and a real indoor conversation.
    household_page=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    household_page.on('pageerror',lambda e:errors.append(str(e)))
    household_page.goto(url)
    household_page.locator('#title-life').click()
    assert household_page.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);const check=(ok,label)=>{if(!ok)throw Error(label)};check(f.saveWorld({region:'yard',x:1,y:1,direction:2,outfit:'cream'}),'remote setup');check(!f.completeFamilyActivity('bunso')&&!f.completeFamilyActivity('invalid'),'reject remote and invalid activity');check(f.advanceMinutes(840),'advance to evening');for(const id of Object.keys(FAMILY_BOND_ACTIVITIES)){const n=familyWorldAt(f.snapshot().minute,'inside').find(v=>v.person===id);check(n&&f.saveWorld({region:'inside',x:n.x,y:n.y,direction:2,outfit:'cream'}),'visit '+id);const before=f.snapshot(),a=f.familyActivityStatus(id);check(a.ready,'ready '+id+': '+a.reason);check(f.completeFamilyActivity(id),'complete '+id);check(!f.completeFamilyActivity(id)&&!f.talkFamily(id),'daily limit '+id);const after=f.snapshot();check(after.minute===before.minute+a.minutes&&after.daily.familyBonds[id].points===2&&JSON.stringify(after.stock)===JSON.stringify(before.stock)&&after.economy.cents===before.economy.cents,'accounting '+id)}f=createLifeFoundation(store);return !f.status().blocked&&Object.values(f.dailyStatus().familyBonds).every(b=>b.points===2)}""")
    assert household_page.evaluate("""()=>{const plain={minute:7*1440+480},rain={minute:11*1440+480},night={minute:1200},event={minute:480},empty=()=>({remaining:0}),full=()=>({remaining:8});return !activeOccasion(plain.minute)&&!activeOccasion(rain.minute)&&familyContextLine('inay',event).includes('Kaarawan ni Inay')&&neighborContextLine('sabel',event,full).includes('Kaarawan ni Inay')&&familyContextLine('inay',rain).includes('Ulan')&&familyContextLine('bunso',night).includes('Good night')&&neighborContextLine('sabel',plain,empty).includes('Sold out')&&neighborContextLine('nardo',plain,empty).includes('sold out')&&neighborContextLine('sabel',plain,full)!==neighborContextLine('sabel',plain,empty)&&neighborContextLine('lina',night).includes('Resting')&&new Set(familyWorldAt(rain.minute,'inside').map(n=>n.activity)).size===6}""")
    assert household_page.evaluate("""()=>{const n={x:4,y:4,direction:2};return npcInteractionFacing(n,{x:5,y:4})===1&&npcInteractionFacing(n,{x:3,y:4})===5&&npcInteractionFacing(n,n)===2}""")
    assert household_page.evaluate("""()=>{const cases=[['Reading quietly','read'],['Preparing family meals','mix'],['Checking the livestock','water'],['Playing in the yard','play']];return cases.every(([activity,pose])=>npcActivityPose({activity,moving:false},0)===pose&&npcActivityPose({activity,moving:false},0,true)==='idle')&&npcActivityPose({activity:'Checking the garden'},1)==='inspect'&&npcActivityPose({activity:'Playing indoors'},1)==='wave'&&npcActivityPhase({person:'inay'},0)!==npcActivityPhase({person:'tatay'},0)&&npcActivityPhase({person:'inay'},2)-npcActivityPhase({role:'inay'},0)===2}""")
    assert household_page.evaluate("""()=>{for(let day=0;day<7;day++)for(let m=0;m<1440;m+=15){const y=familyWorldAt(day*1440+m,'yard'),i=familyWorldAt(day*1440+m,'inside'),all=[...y,...i];if(all.length!==6||new Set(all.map(n=>n.person)).size!==6||!y.every(n=>worldWalkable(n.x,n.y,'yard'))||!i.every(n=>worldWalkable(n.x,n.y,'inside')))return false;if((m<360||m>=1110||day===4)&&y.length)return false}const path=npcRoute({x:1.8,y:4},{x:6.5,y:4},'yard');return path.length>2&&path.every((p,i)=>i===0||npcSegmentClear(path[i-1],p,'yard'))}""")
    assert household_page.evaluate("lifeFoundation.advanceMinutes(840)&&lifeFoundation.saveWorld({region:'inside',x:3.05,y:2.15,direction:2,outfit:'cream'})")
    ui(household_page,'#life-world-preview').click()
    household_page.locator('#world-preview-canvas[data-region="inside"][data-collision-clear="true"]').wait_for(state='visible')
    assert household_page.evaluate("""()=>JSON.parse(document.querySelector('#world-preview-canvas').dataset.visibleCast).length===6""")
    assert household_page.locator('#world-preview-canvas').get_attribute('data-visual-pass')=='material-and-cast-v2'
    assert household_page.locator('#world-preview-canvas').get_attribute('data-character-art')=='activity-and-distance-gait-v1'
    assert household_page.evaluate("""()=>JSON.parse(document.querySelector('#world-preview-canvas').dataset.visibleCast).every(n=>Number.isFinite(n.gait)&&n.gait>=0)""")
    household_page.locator('.world-stage').screenshot(path=str(out/'living-family-interior-night.png'))
    household_page.locator('#world-interact').filter(has_text='Talk to Bunso').click()
    assert household_page.locator('[data-family-context]').inner_text().strip()
    household_page.locator('#family-world-greet').click()
    assert household_page.evaluate("lifeFoundation.dailyStatus().familyBonds.bunso.points===1&&!lifeFoundation.talkFamily('bunso')")
    assert household_page.locator('#family-world-greet').is_disabled()
    assert household_page.locator('#family-world-activity').is_disabled()
    household_page.screenshot(path=str(out/'living-family-conversation.png'))
    household_page.reload()
    household_page.locator('#title-life').click()
    assert household_page.evaluate("lifeFoundation.dailyStatus().familyBonds.bunso.points===1")
    assert household_page.evaluate("""()=>{if(!lifeFoundation.sleep()||!lifeFoundation.advanceMinutes(840))return false;const n=familyWorldAt(lifeFoundation.snapshot().minute,'inside').find(v=>v.person==='bunso');return !!n&&lifeFoundation.saveWorld({region:'inside',x:3.05,y:2.15,direction:2,outfit:'cream'})}""")
    household_page.evaluate("lifeFamilyConversation('bunso')")
    household_page.locator('#family-world-activity').click()
    assert household_page.evaluate("""()=>{const tray=document.querySelector('.family-activity-tray');return !!tray&&tray.scrollWidth<=tray.clientWidth+1&&[...tray.querySelectorAll('button')].every(b=>b.getBoundingClientRect().width>40)}""")
    household_page.set_viewport_size({'width':360,'height':740})
    assert household_page.evaluate("""()=>{const tray=document.querySelector('.family-activity-tray');return tray.scrollWidth<=tray.clientWidth+1&&[...tray.querySelectorAll('button')].every(b=>b.getBoundingClientRect().width>40)}""")
    household_page.set_viewport_size({'width':873,'height':393})
    household_page.locator('[data-family-activity-item="2"]').click()
    assert household_page.locator('#family-activity-count').inner_text()=='0/3'
    household_page.screenshot(path=str(out/'living-family-activity.png'))
    for i in range(3):
        household_page.locator('[data-family-activity-item="'+str(i)+'"]').click()
    assert household_page.evaluate("lifeFoundation.dailyStatus().familyBonds.bunso.points===3")
    assert household_page.locator('#family-world-activity').is_disabled()
    assert household_page.locator('#family-world-greet').is_disabled()
    assert household_page.locator('[data-character-mood="joy"]').count()==1
    household_page.close()
    # Consolidated living barangay: customization, old saves, animation, no text.
    living=browser.new_page(viewport={'width':1000,'height':650},has_touch=True)
    living.on('pageerror',lambda e:errors.append(str(e)))
    living.goto(url)
    living.locator('#title-life').click()
    assert living.evaluate("worldAvatar(lifeFoundation.snapshot().world).skin==='warm' && !lifeFoundation.status().blocked")
    assert living.evaluate("""()=>{const w=lifeFoundation.snapshot().world;return !lifeFoundation.saveWorld({...w,avatar:{...DEFAULT_AVATAR,skin:'invalid'}})&&!lifeFoundation.saveWorld({...w,avatar:{...DEFAULT_AVATAR,hat:'yes'}})}""")
    assert living.evaluate("""()=>{const n=barangayAt(480).find(n=>n.id==='sabel');return npcActivityPose(n,0)==='carry'&&npcActivityPose(n,1)==='sort'&&npcActivityPose(n,0,true)==='idle'&&npcActivityPose({...n,moving:true},0)==='walk'}""")
    ui(living,'#life-world-preview').click()
    ui(living,'#world-skin').select_option('deep')
    ui(living,'#world-hair').select_option('tied')
    ui(living,'#world-legs').select_option('earth')
    ui(living,'#world-hat').uncheck()
    ui(living,'#world-outfit').select_option('coral')
    assert living.evaluate("JSON.stringify(lifeFoundation.snapshot().world.avatar)===JSON.stringify({skin:'deep',hair:'tied',legs:'earth',hat:false})")
    living.locator('#world-dialog-close').click()
    living.locator('.world-stage').screenshot(path=str(out/'living-avatar-yard.png'))
    ui(living,'#world-map').click()
    living.locator('[data-world-travel="barangay"]').click()
    living.locator('#world-preview-canvas[data-region="barangay"][data-collision-clear="true"]').wait_for(state='visible')
    assert living.locator('#world-hair').input_value()=='tied'
    assert not living.locator('#world-hat').is_checked()
    ui(living,'#world-back').click()
    assert living.evaluate("lifeFoundation.saveWorld({region:'barangay',x:12,y:10.5,direction:2,outfit:'coral'})")
    ui(living,'#life-world-preview').click()
    living.locator('#world-preview-canvas[data-world-labels="0"][data-collision-clear="true"]').wait_for(state='visible')
    living.locator('.world-stage').screenshot(path=str(out/'living-barangay.png'))
    living.reload()
    assert living.evaluate("lifeFoundation.snapshot().world.avatar.skin==='deep' && lifeFoundation.snapshot().world.avatar.hair==='tied' && !lifeFoundation.snapshot().world.avatar.hat")
    living.close()
    # Mobile immersion: persisted controls, profile identity, pause and zoom across all regions.
    mobile=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    mobile.on('pageerror',lambda e:errors.append(str(e)))
    mobile.goto(url)
    mobile.locator('#title-life').click()
    ui(mobile,'#life-world-preview').click()
    mobile.locator('#world-settings').click()
    mobile.locator('#world-preview-canvas[data-clock-paused="true"]').wait_for()
    before=mobile.evaluate('lifeFoundation.snapshot().minute')
    mobile.wait_for_timeout(650)
    assert mobile.evaluate('lifeFoundation.snapshot().minute')==before
    mobile.locator('#world-player-name').fill('Maya')
    mobile.locator('#world-gender').select_option('girl')
    mobile.locator('#world-control-side').select_option('right')
    mobile.locator('#world-control-size').select_option('100')
    mobile.locator('#world-control-opacity').select_option('70')
    mobile.locator('#world-control-zoom').select_option('130')
    mobile.locator('#world-dialog-close').click()
    mobile.locator('#world-preview-canvas[data-clock-paused="false"][data-zoom="130"]').wait_for()
    assert 'Maya' in mobile.locator('#world-player-status').inner_text()
    assert mobile.locator('#world-stick').bounding_box()['x']>mobile.locator('#world-interact').bounding_box()['x']
    assert mobile.evaluate("lifeFoundation.snapshot().world.avatar.name==='Maya'&&lifeFoundation.snapshot().world.avatar.gender==='girl'")
    for region in ['barangay','upland','inside','yard']:
        mobile.locator('#world-map').click()
        mobile.locator('[data-world-travel="'+region+'"]').click()
        mobile.locator('#world-preview-canvas[data-region="'+region+'"][data-zoom="130"][data-collision-clear="true"]').wait_for()
        for w,h in [(873,393),(393,873)]:
            mobile.set_viewport_size({'width':w,'height':h})
            assert mobile.evaluate("""()=>['world-stick','world-interact'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1})""")
        mobile.locator('.world-stage').screenshot(path=str(out/('mobile-immersive-'+region+'.png')))
    mobile.reload()
    mobile.locator('#title-life').click()
    ui(mobile,'#life-world-preview').click()
    mobile.locator('#world-preview-canvas[data-control-side="right"][data-control-size="100"][data-zoom="130"]').wait_for()
    assert 'Maya' in mobile.locator('#world-player-status').inner_text()
    mobile.locator('#world-settings').click()
    mobile.locator('#world-control-reset').click()
    mobile.locator('#world-dialog-close').click()
    mobile.locator('#world-preview-canvas[data-control-side="left"][data-zoom="100"]').wait_for()
    mobile.close()
    # Art pass: perimeter rendering stays decorative and raw pork stays raw on the cutting board.
    art=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    art.on('pageerror',lambda e:errors.append(str(e)))
    art.goto(url)
    assert art.evaluate("""()=>{const v=b=>worldProjectedVisible(b,800,430);return v({left:-20,right:5,top:20,bottom:50})&&v({left:795,right:900,top:20,bottom:50})&&v({left:100,right:200,top:-100,bottom:2})&&!v({left:900,right:1000,top:10,bottom:50})&&!v({left:10,right:50,top:-200,bottom:-100})&&Object.keys(WORLD_REGIONS).every(id=>worldPhysicalBlocks(id)===worldPhysicalBlocks(id)&&worldPhysicalBlocks(id).length===worldLayout(id).blocks.length+(WORLD_EXTRA_BLOCKS[id]||[]).length)}""")
    assert art.evaluate("""()=>{const dawn=worldShadowProfile(360),noon=worldShadowProfile(720),night=worldShadowProfile(0),rain=worldShadowProfile(720,'rain');return dawn.dx>noon.dx&&dawn.dy>noon.dy&&night.alpha<noon.alpha&&rain.alpha<noon.alpha&&[dawn,noon,night,rain].every(v=>Object.values(v).every(Number.isFinite))}""")
    assert art.evaluate("""()=>{const q=(id)=>({capacity:10,remaining:({tomato:0,eggplant:2,soy_sauce:10,vinegar:0})[id]??0});return worldShelfFraction('tomato',q)===0&&worldShelfFraction('eggplant',q)===.2&&worldShelfFraction('soy_sauce',q)===1&&worldShelfFraction('vinegar',q)===0&&worldShelfFraction('unknown',()=>null)===0}""")
    art.locator('#title-life').click()
    assert art.evaluate("""()=>{const a=cutHalf(100,100,0,true,-1,0);return a.includes('data-ingredient-state="raw"')&&!a.includes('data-ingredient-state="cooked"')}""")
    assert art.evaluate("lifeFoundation.advanceMinutes(150)")
    for region,x,y in [('yard',8,9),('barangay',12,10.5),('inside',4,5.2),('upland',8,9),('barangay',2.2,10.5)]:
        assert art.evaluate('p=>lifeFoundation.saveWorld(p)',{'region':region,'x':x,'y':y,'direction':2,'outfit':'coral'})
        ui(art,'#life-world-preview').click()
        art.locator('#world-preview-canvas[data-collision-clear="true"][data-world-labels="0"]').wait_for()
        if region!='inside':
            assert art.locator('#world-preview-canvas').get_attribute('data-world-art')=='grounded-materials-v3'
        assert art.locator('#world-preview-canvas').get_attribute('data-landscape-art')=='botanical-and-interior-v1'
        assert art.locator('#world-preview-canvas').get_attribute('data-community-art')=='plaza-and-signage-v1'
        assert art.locator('#world-preview-canvas').get_attribute('data-render-optimized')=='viewport-and-stock-cache-v1'
        assert int(art.locator('#world-preview-canvas').get_attribute('data-culled-props'))>=0
        assert art.evaluate("!worldWalkable(-1,1,'barangay') && !worldWalkable(1,-1,'yard')")
        art.screenshot(path=str(out/f'visual-art-{region}-{x}-{y}.png'))
        ui(art,'#world-back').click()
    art.close()
    # The exact original silhouette is shared by both cut pieces, including garlic.
    assert page.evaluate("""()=>{for(const [kind,pork] of [[-1,false],[0,false],[4,false],[7,false],[9,false],[10,false],[11,false],[13,false],[14,false],[0,true]]){const raw=wholeCutArt(kind,pork),l=cutHalf(0,0,kind,pork,-1,0),r=cutHalf(0,0,kind,pork,1,0);const name=pork?'pork':CUT_INGREDIENT_NAMES[kind]||'greens';if(!l.includes(raw)||!r.includes(raw)||!l.includes('x="-55"')||!r.includes('x="0"')||!l.includes('data-cut-face')||![l,r].every(h=>h.includes('data-ingredient="'+name+'" data-ingredient-state="cut"')))return false}return true}""")
    # Real outdoor activities: safe station, finite daily rewards, reload, fresh inventory and business closure.
    province=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    province.on('pageerror',lambda e:errors.append(str(e)))
    province.goto(url)
    province.locator('#title-life').click()
    assert province.evaluate("!lifeFoundation.collectProvince('fishing')")
    assert province.evaluate("lifeFoundation.advanceMinutes(120)&&lifeFoundation.saveWorld({region:'barangay',x:16.8,y:19.3,direction:2,outfit:'cream'})")
    ui(province,'#life-world-preview').click()
    province.locator('#world-interact').filter(has_text='Go fishing').click()
    province.locator('#province-cast').click()
    province.locator('#province-reel').click()
    assert province.evaluate("lifeFoundation.provinceStatus().uses.fishing===0")
    for _ in range(2):
        province.locator('#province-cast').click()
        province.locator('#province-reel.bite-ready').wait_for()
        province.locator('#province-reel').click()
    assert province.evaluate("lifeFoundation.provinceStatus().uses.fishing===2&&lifeFoundation.usable('river_fish')===2&&!lifeFoundation.collectProvince('fishing')")
    assert province.evaluate("lifeFoundation.inventoryBatches().filter(b=>b.item==='river_fish').every(b=>b.storage==='fridge'&&b.source==='fishing')")
    province.screenshot(path=str(out/'province-fishing.png'))
    province.locator('#province-back').click()
    ui(province,'#world-back').click()
    for site,x,y,label in [('orchard',9.5,11,'Gather fruit'),('herbs',15.5,11.5,'Gather herbs')]:
        assert province.evaluate('p=>lifeFoundation.saveWorld(p)',{'region':'upland','x':x,'y':y,'direction':2,'outfit':'cream'})
        ui(province,'#life-world-preview').click()
        province.locator('#world-interact').filter(has_text=label).click()
        for i in range(3): province.locator('[data-province-pick="'+str(i)+'"]').click()
        assert province.evaluate('id=>lifeFoundation.provinceStatus().uses[id]===1&&!lifeFoundation.collectProvince(id)',site)
        province.screenshot(path=str(out/('province-'+site+'.png')))
        province.locator('#province-back').click()
        ui(province,'#world-back').click()
    assert province.evaluate("lifeFoundation.usable('calamansi')===2&&lifeFoundation.usable('malunggay')===2&&lifeFoundation.sell('river_fish')&&lifeFoundation.snapshot().economy.cents===11600")
    assert province.evaluate("lifeFoundation.openCarinderia()&&lifeFoundation.closeCarinderia()&&!lifeFoundation.openCarinderia()&&lifeFoundation.carinderiaStatus().closedToday")
    province.reload()
    assert province.evaluate("lifeFoundation.provinceStatus().uses.fishing===2&&lifeFoundation.provinceStatus().uses.herbs===1&&lifeFoundation.carinderiaStatus().closedToday")
    assert province.evaluate("lifeFoundation.sleep()&&lifeFoundation.provinceStatus().uses.fishing===0&&lifeFoundation.openCarinderia()")
    province.close()
    assert page.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)},f=createLifeFoundation(store),raw=JSON.parse(f.exportBackup());delete raw.checksum;delete raw.stock.river_fish;let h=2166136261,v=JSON.stringify(raw);for(let i=0;i<v.length;i++)h=Math.imul(h^v.charCodeAt(i),16777619);m.set(LIFE_KEY,JSON.stringify({...raw,checksum:(h>>>0).toString(16).padStart(8,'0')}));const old=createLifeFoundation(store);return !old.status().blocked&&old.snapshot().stock.river_fish===0&&old.snapshot().economy.cents===10000}""")
    # Expansion: daily specials and bulk farm care, preserving persistent state.
    expanded=browser.new_page(viewport={'width':873,'height':393},has_touch=True)
    expanded.on('pageerror',lambda e:errors.append(str(e)))
    expanded.goto(url)
    expanded.locator('#title-life').click()
    assert expanded.evaluate("lifeFoundation.specialStatus().price===450")
    ui(expanded,'#life-market').click()
    for w,h in [(800,360),(873,393),(393,873)]:
        expanded.set_viewport_size({'width':w,'height':h})
        assert expanded.evaluate("""()=>{const b=document.querySelector('#market-special-buy'),r=b?.getBoundingClientRect();return !!r&&r.width>0&&r.height>0&&r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1}""")
    expanded.set_viewport_size({'width':873,'height':393})
    expanded.locator('#market-special-buy').click()
    assert expanded.locator('#market-special-buy').is_disabled()
    assert expanded.evaluate("lifeFoundation.snapshot().economy.cents===9550&&lifeFoundation.usable('tomato')===1")
    expanded.screenshot(path=str(out/'province-market-special.png'))
    expanded.locator('[data-life-market-tab="coop"]').click()
    assert expanded.locator('.livestock-art svg').is_visible()
    for w,h in [(800,360),(393,873),(873,393)]:
        expanded.set_viewport_size({'width':w,'height':h})
        assert expanded.evaluate("""()=>['.livestock-art','#life-feed','#life-eggs'].every(sel=>{const r=document.querySelector(sel)?.getBoundingClientRect();return !!r&&r.width>0&&r.height>0&&r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1})""")
    for i in range(3): expanded.locator('#life-feed').click()
    expanded.locator('#life-eggs').click()
    assert expanded.evaluate("lifeFoundation.usable('egg')===2")
    expanded.screenshot(path=str(out/'province-hen-care.png'))
    expanded.locator('[data-life-market-tab="goats"]').click()
    expanded.locator('#goat-adopt').click()
    for action in ['feed','water','milk']: expanded.locator('[data-goat-care="'+action+'"]').click()
    assert expanded.evaluate("lifeFoundation.usable('goat_milk')===1")
    expanded.screenshot(path=str(out/'province-goat-care.png'))
    expanded.locator('#life-market-back').click()
    expanded.locator('[data-hub-tab="1"]').click()
    expanded.locator('#life-plot-0').click()
    expanded.locator('#life-plot-1').click()
    expanded.locator('#garden-batch-water').click()
    assert expanded.evaluate("lifeFoundation.snapshot().plots.slice(0,2).every(p=>p.watered)&&!lifeFoundation.gardenBatch('water')")
    assert expanded.locator('#garden-batch-water').is_disabled()
    expanded.close()
    # Isolated profile checks cover earned business expansion and local NPC activity rewards.
    assert page.evaluate("""()=>{const m=new Map(),store={getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)};let f=createLifeFoundation(store);let raw=JSON.parse(f.exportBackup());delete raw.checksum;raw.carinderia.served=3;raw.carinderia.revenue=27000;raw.carinderia.ratingSum=240;raw.daily.relations.sabel.points=5;raw.daily.relations.sabel.talkDay=0;raw.minute=480;const n=barangayAt(480).find(n=>n.id==='sabel');raw.world={region:'barangay',x:n.x,y:n.y,direction:2,outfit:'cream'};let h=2166136261,v=JSON.stringify(raw);for(let i=0;i<v.length;i++)h=Math.imul(h^v.charCodeAt(i),16777619);m.set(LIFE_KEY,JSON.stringify({...raw,checksum:(h>>>0).toString(16).padStart(8,'0')}));f=createLifeFoundation(store);if(f.status().blocked||!f.workWithVillager('sabel')||f.workWithVillager('sabel')||f.usable('malunggay')!==1||!f.openCarinderia()||f.carinderiaStatus().orders.length!==5)return false;f=createLifeFoundation(store);return !f.status().blocked&&f.carinderiaStatus().orders.length===5&&f.snapshot().daily.relations.sabel.points===7}""")
    # Botanical identity: real renderer geometry, unique foliage and mature/sprout artwork.
    leaves=browser.new_page(viewport={'width':1000,'height':750})
    leaves.on('pageerror',lambda e:errors.append(str(e)))
    leaves.goto(url)
    assert leaves.evaluate("""()=>{const ids=[-1,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17],shapes=ids.map(i=>cropLeaf(0,0,i));const geometry=shapes.map(a=>a.replace(/data-leaf-profile="[^"]+"/g,''));return new Set(geometry).size===ids.length&&ids.every(i=>[.38,.7,1].every(p=>botanicalPlant(0,0,i,p).includes('data-leaf-profile="'+cropLeafProfile(i)+'"')))&&provinceGatherScene('orchard').includes('citrus-ovate')&&provinceGatherScene('orchard').includes('banana-oblong')&&provinceGatherScene('herbs').includes('moringa-compound')&&vegetable(0,0,6).includes('moringa-compound')&&vegetable(0,0,11).includes('cabbage-crinkled')}""")
    leaves.evaluate("""()=>{const ids=[0,3,7,1,13,11,4,16,6,8,2,9,14,15,12,5],names=['Kamatis','Talong','Kalabasa','Okra','Sili','Repolyo','Papaya','Calamansi','Malunggay','Saba','Kangkong','Carrot','Kamote','Ube','Monggo','Luya'];document.body.innerHTML='<div style="background:#fff5dc;color:#304833;padding:14px;font:600 14px sans-serif;display:grid;grid-template-columns:repeat(4,1fr);gap:8px">'+ids.map((i,j)=>'<div style="border:1px solid #d0b58d;padding:5px;text-align:center;background:#fff9ec;border-radius:8px">'+names[j]+'<svg viewBox="0 0 200 135" style="display:block;width:100%;height:128px">'+defs+cropLeaf(41,60,i,1.0,0)+ell(138,117,48,9,'#ba9567')+botanicalPlant(138,111,i,1)+'</svg></div>').join('')+'</div>'}""")
    leaves.screenshot(path=str(out/'botanical-species-atlas.png'),full_page=True)
    leaves.close()
    assert not errors,errors
    browser.close()
server.shutdown()
print('PASS: v4.1 migration backup, farm, clock, UI, pause, reload, last-good recovery and legacy compatibility')
