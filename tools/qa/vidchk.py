from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required'])
    for w in (1440,390):
        c=b.new_context(viewport={'width':w,'height':900},is_mobile=w<600);pg=c.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8765/',wait_until='networkidle')
        el=pg.locator('#film');el.scroll_into_view_if_needed();pg.wait_for_timeout(2500)
        st=pg.evaluate("(()=>{const v=document.querySelector('.chapbg');return {paused:v.paused,t:v.currentTime,muted:v.muted,ready:v.readyState}})()")
        el.screenshot(path=f'film_{w}.png');print(w,st,errs);c.close()
