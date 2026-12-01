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
    assert not errors,errors
    browser.close()
server.shutdown()
print('PASS: v4.1 migration backup, farm, clock, UI, pause, reload, last-good recovery and legacy compatibility')
