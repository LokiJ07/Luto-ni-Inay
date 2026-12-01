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
    assert page.evaluate("JSON.parse(localStorage.getItem(LIFE_BACKUP)).entries.some(([k,v])=>k==='luto-household-v1'&&JSON.parse(v).coins===123)")
    page.locator('#title-life').click()
    assert page.locator('#life-foundation').is_visible()
    page.locator('[data-life-speed="48"]').click()
    assert page.evaluate('lifeFoundation.snapshot().speed===48')
    page.locator('#life-plot-0').click()
    page.locator('#life-plot-0').click()
    assert page.locator('#life-plot-0').is_disabled()
    page.screenshot(path=str(out/'watered.png'))
    for day in range(3):
        page.locator('#life-sleep').click()
        if day<2:
            assert page.evaluate(f'lifeFoundation.snapshot().plots[0].growth==={day+1}')
            page.locator('#life-plot-0').click()
    assert page.evaluate("lifeFoundation.stage(0)==='ready'")
    page.screenshot(path=str(out/'harvest-ready.png'))
    page.locator('#life-plot-0').click()
    assert page.evaluate('lifeFoundation.snapshot().stock.tomato===3')
    assert 'Kamatis × 3' in page.locator('#life-stock').inner_text()
    page.screenshot(path=str(out/'harvest-storage.png'))
    page.locator('#life-cook').click()
    before=page.evaluate('lifeFoundation.snapshot().minute')
    page.wait_for_timeout(1300)
    assert page.evaluate('lifeFoundation.snapshot().minute')==before
    assert page.locator('#detailed-prep').is_visible()
    page.reload()
    assert page.evaluate('lifeFoundation.snapshot().minute')==before
    assert page.evaluate("lifeFoundation.snapshot().stock.tomato===3 && household.coins===123 && finished('adobo')")
    page.locator('#title-life').click()
    # Ensure a last-good save containing harvested stock exists before corruption.
    page.locator('#life-plot-1').click()
    page.evaluate("localStorage.setItem(LIFE_KEY,'corrupt')")
    page.reload()
    assert page.evaluate('lifeFoundation.snapshot().stock.tomato===3')
    assert 'Recovered' in page.evaluate('lifeFoundation.status().error')
    # Alpha2 core invariants, isolated storage: no mutation of the real profile.
    report=page.evaluate("""()=>{
      const map=new Map();let fail=false,writes=0;
      const storage={get length(){return map.size},key:i=>[...map.keys()][i],getItem:k=>map.has(k)?map.get(k):null,setItem:(k,v)=>{if(fail&&k===LIFE_KEY)throw Error('test quota');writes++;map.set(k,v)}};
      const check=(v,m)=>{if(!v)throw Error(m)};
      const old={schema:1,revision:5,minute:1800,speed:48,plots:[{phase:'seed',growth:0,watered:false},{phase:'empty',growth:0,watered:false},{phase:'empty',growth:0,watered:false}],stock:{tomato:7,eggplant:1,squash:0}};
      map.set(LIFE_KEY,JSON.stringify(old));let f=createLifeFoundation(storage),id=f.snapshot().profileId;
      check(f.snapshot().schema===2&&f.snapshot().stock.tomato===7&&f.snapshot().minute===1800,'schema1 upgrade');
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
      return 'PASS alpha2 schema, integrity, future guard, transaction conservation, reload, write failure and clock boundaries';
    }""")
    print(report)
    assert not errors,errors
    browser.close()
server.shutdown()
print('PASS: v4.1 migration backup, farm, clock, UI, pause, reload, last-good recovery and legacy compatibility')
