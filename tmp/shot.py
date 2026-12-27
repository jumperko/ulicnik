from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    def ctx(lat,lon,z=2):
        c=b.new_context(viewport=dict(width=390,height=760),device_scale_factor=2,permissions=['geolocation'],geolocation=dict(latitude=lat,longitude=lon,accuracy=10),locale='sk-SK')
        pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('CON',m.text) if m.type in('error','warning') else None)
        pg.goto('http://localhost:8000/nova/');pg.click('#go');pg.wait_for_timeout(9000);return c,pg
    c,pg=ctx(48.1192,17.1074);pg.screenshot(path='tmp/a.png')
    for i in range(9):
        if pg.is_visible('#check'):pg.click('#check');pg.wait_for_timeout(300)
        o=pg.query_selector('#others button')
        c.set_geolocation(dict(latitude=48.1192-.00012*i,longitude=17.1074-.00012*i,accuracy=10));pg.wait_for_timeout(1500)
    pg.wait_for_timeout(2500);pg.screenshot(path='tmp/b.png')
    for _ in range(3):pg.mouse.move(195,300);pg.mouse.wheel(0,350);pg.wait_for_timeout(1200)
    pg.wait_for_timeout(5000);pg.screenshot(path='tmp/c.png')
    c,pg=ctx(48.1449,17.1068)
    if pg.is_visible('#check'):pg.click('#check')
    pg.wait_for_timeout(2500);pg.screenshot(path='tmp/d.png')
    print(pg.inner_text('body')[:600])
