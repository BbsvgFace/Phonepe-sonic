import sys, json
from playwright.sync_api import sync_playwright
widths=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else [320,360,390,414,600,768,900,1024,1280,1440,1920]
tag=sys.argv[2] if len(sys.argv)>2 else 'a'
JS=r"""
() => {
  // reveal everything
  document.querySelectorAll('.rv,.stg').forEach(e=>e.classList.add('in'));
  const vw=document.documentElement.clientWidth;
  const out=[];
  const sw=document.documentElement.scrollWidth;
  for (const el of document.querySelectorAll('body *')) {
    const cs=getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden') continue;
    const r=el.getBoundingClientRect();
    if (r.width===0||r.height===0) continue;
    // skip if an ancestor clips overflow
    let p=el.parentElement, clipped=false;
    while(p && p!==document.body){const c=getComputedStyle(p); if(/(hidden|clip|auto|scroll)/.test(c.overflowX)){const pr=p.getBoundingClientRect(); if(r.right>pr.right+1||r.left<pr.left-1){clipped=true;} break;} p=p.parentElement;}
    if ((r.right>vw+1||r.left<-1) && !clipped && cs.position!=='fixed') {
      out.push({tag:el.tagName.toLowerCase(), cls:(el.className&&el.className.baseVal!==undefined?el.className.baseVal:el.className)||'', id:el.id, l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width)});
    }
  }
  // text overflowing its own box
  const textOv=[];
  for (const el of document.querySelectorAll('h1,h2,h3,h4,p,a,button,span,li,figcaption,small,b,strong,em,code,label')) {
    if (el.scrollWidth>el.clientWidth+2 && getComputedStyle(el).overflowX==='visible' && el.clientWidth>0 && getComputedStyle(el).display!=='inline') textOv.push({tag:el.tagName.toLowerCase(),cls:String(el.className),txt:el.textContent.trim().slice(0,40),sw:el.scrollWidth,cw:el.clientWidth});
  }
  // tiny tap targets
  const small=[];
  for (const el of document.querySelectorAll('a,button,[role=button],input')) {
    const r=el.getBoundingClientRect(); if(r.width===0) continue;
    if (r.height<32 || r.width<32) small.push({tag:el.tagName.toLowerCase(),cls:String(el.className),txt:(el.textContent||el.getAttribute('aria-label')||'').trim().slice(0,30),w:Math.round(r.width),h:Math.round(r.height)});
  }
  // small text
  const tiny=new Set();
  for (const el of document.querySelectorAll('body *')) { if(!el.childNodes.length) continue; let hasText=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()); if(!hasText) continue; const fs=parseFloat(getComputedStyle(el).fontSize); if(fs<11) tiny.add(el.tagName.toLowerCase()+'.'+String(el.className).split(' ')[0]+':'+fs); }
  return {vw, sw, over: out.slice(0,40), overCount: out.length, textOv: textOv.slice(0,30), small: small.slice(0,40), tiny:[...tiny]};
}
"""
res={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w in widths:
        h=900 if w>=1024 else (1024 if w>=600 else 800)
        ctx=b.new_context(viewport={'width':w,'height':h}, device_scale_factor=1, is_mobile=w<600, has_touch=w<1024)
        pg=ctx.new_page()
        pg.goto('http://localhost:8765/', wait_until='networkidle')
        pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight*0.8){scrollTo(0,y);await new Promise(r=>setTimeout(r,120));} await Promise.all([...document.images].filter(i=>!i.src.includes('ytimg')).map(i=>i.complete?0:new Promise(r=>{i.addEventListener('load',r);i.addEventListener('error',r);setTimeout(r,4000)}))); scrollTo(0,0);}")
        pg.wait_for_timeout(1500)
        r=pg.evaluate(JS)
        pg.wait_for_timeout(800)
        pg.screenshot(path=f'{tag}_{w}.png', full_page=True)
        res[w]=r
        ctx.close()
    b.close()
json.dump(res,open(f'{tag}.json','w'),indent=1)
for w,r in res.items():
    print(f"== {w}: scrollWidth {r['sw']} vw {r['vw']} overflowEls {r['overCount']} textOv {len(r['textOv'])} small {len(r['small'])}")
