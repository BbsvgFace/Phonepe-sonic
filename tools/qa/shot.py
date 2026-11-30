import sys
from playwright.sync_api import sync_playwright
# usage: shot.py width height selector outname [scrollIntoView]
w,h,sel,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,is_mobile=w<600,has_touch=w<1024)
    pg=ctx.new_page(); pg.goto('http://localhost:8765/',wait_until='networkidle')
    for s in sel.split('|'):
        el=pg.locator(s).first; el.scroll_into_view_if_needed(); pg.wait_for_timeout(1800)
        el.screenshot(path=out.replace('.png',f'_{sel.split("|").index(s)}.png'))
    b.close()
