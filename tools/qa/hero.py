from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w,h in [(1440,1500),(768,1300),(390,1100)]:
        c=b.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600);pg=c.new_page();pg.goto('http://localhost:8765/',wait_until='networkidle');pg.wait_for_timeout(2200)
        pg.screenshot(path=f'hero_{w}.png');c.close()
