"""Build framer/PhonePeSonicCaseStudy.tsx (a Framer code component) from index.html.

- The page's own nav and reading-progress bar are removed: the Framer site's Navigation Bar and footer take over.
- CSS is scoped to .pps-in, width media queries become container queries on the component, vw becomes cqw.
- data.js and the page script run inside init(root, onCanvas) with shimmed globals,
  so listeners, observers, timers and audio are cleaned up on unmount.
- img/ and media/ paths point at the GitHub repo through jsDelivr, pinned to a commit.

Usage: python3 tools/build_framer.py <commit-sha>
"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SHA = sys.argv[1] if len(sys.argv) > 1 else "main"
BASE = f"https://cdn.jsdelivr.net/gh/BbsvgFace/Phonepe-sonic@{SHA}/"

src = (REPO / "index.html").read_text()

def swap_assets(s):
    return re.sub(r"""(["'`(])((?:img|media)/)""", lambda m: m.group(1) + BASE + m.group(2), s)

def vw(s):
    return re.sub(r"(\d*\.?\d+)vw", r"\1cqw", s)

# ---------------- CSS ----------------
css = src.split("<style>", 1)[1].split("</style>", 1)[0]
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

def parse(s):
    out, i, n = [], 0, len(s)
    while i < n:
        while i < n and s[i] in " \n\t\r":
            i += 1
        if i >= n:
            break
        j = i
        while j < n and s[j] not in "{;":
            j += 1
        head = s[i:j].strip()
        if j < n and s[j] == ";":
            out.append(("at", head, None)); i = j + 1; continue
        depth, k = 0, j
        while k < n:
            if s[k] == "{": depth += 1
            elif s[k] == "}":
                depth -= 1
                if depth == 0: break
            k += 1
        out.append(("at" if head.startswith("@") else "rule", head, s[j + 1:k]))
        i = k + 1
    return out

def split_sel(sel):
    parts, depth, cur = [], 0, ""
    for ch in sel:
        if ch in "([": depth += 1
        if ch in ")]": depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur); cur = ""
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]

P = ".pps-in"
DROP = re.compile(r"^(nav\b|\.prog\b|html\.lock|footer\b)")

def scope_one(sel):
    if sel in (":root", "html", "body"):
        return P
    if sel.startswith("html ") or sel.startswith("body "):
        return P + " " + sel.split(" ", 1)[1]
    return P + " " + sel

def scope(sel):
    parts = [s for s in split_sel(sel) if not DROP.match(s)]
    return ",".join(dict.fromkeys(scope_one(s) for s in parts))

def rules(items):
    o = []
    for k, h, b in items:
        if k != "rule":
            continue
        s = scope(h)
        if s:
            o.append(s + "{" + vw(b) + "}")
    return "".join(o)

out = []
for kind, head, body in parse(css):
    if kind == "rule":
        r = rules([(kind, head, body)])
        if r: out.append(r)
    elif head.startswith("@media") and re.search(r"(min|max)-width", head):
        r = rules(parse(body))
        if r: out.append("@container pps " + head[len("@media"):].strip() + "{" + r + "}")
    elif head.startswith("@media"):
        r = rules(parse(body))
        if r: out.append(head + "{" + r + "}")
    elif head.startswith("@keyframes"):
        out.append(head + "{" + vw(body) + "}")
    else:
        out.append(head + ("{" + body + "}" if body is not None else ";"))

extra = (
    ".pps-in{position:relative;width:100%;overflow-x:clip;text-align:left;font-family:var(--F);background:var(--bg);color:var(--ink);"
    "-webkit-font-smoothing:antialiased;font-size:16px;line-height:1.68}"
)
# the Framer Navigation Bar sits above the component, so the hero no longer needs room for a floating nav
extra_end = ".pps-in .htop.htop{padding-top:clamp(44px,5cqw,64px)}"
CSS = swap_assets(extra + "".join(out) + extra_end)
CSS = re.sub(r"\s*\n\s*", "", CSS)

# ---------------- HTML ----------------
body = src.split("<body>", 1)[1].split("<script>", 1)[0]
body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
n0 = len(body)
body = re.sub(r'<div class="prog" id="prog"[^>]*></div>', "", body, count=1)
body = re.sub(r'<nav id="nav">.*?</nav>', "", body, count=1, flags=re.S)
assert len(body) < n0 and "<nav" not in body, "nav/prog not removed"
body = re.sub(r">\s+<", "> <", body).strip()
HTML = swap_assets(vw(body))

# ---------------- JS ----------------
data = (REPO / "data.js").read_text().strip().replace("window.", "__W.")
js = src.split("<script>", 1)[1].split("</script>", 1)[0].strip()

def rep(old, new):
    global js
    assert old in js, "missing: " + old[:70]
    js = js.replace(old, new, 1)

rep("const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];", "")
js = re.sub(r"/\* nav highlight \*/\s*const navObs=.*?navObs\.observe\(document\.getElementById\(id\)\)\);", "", js, count=1, flags=re.S)
assert "navObs" not in js, "nav highlight not removed"
js = re.sub(r"// reading progress\s*const pg=document\.getElementById\('prog'\).*?upd\(\);", "", js, count=1, flags=re.S)
assert "'prog'" not in js, "progress bar not removed"
rep("new (window.AudioContext||window.webkitAudioContext)()", "new AudioContext()")
js = js.replace("window.", "__W.")
js = swap_assets(js)

PRE = r"""
    const ac = new AbortController()
    const dead = { v: false }
    const obs: any[] = []
    const ivs: any[] = []
    const media: any[] = []
    const W: any = window
    const __W: any = window
    const D: any = window.document
    const sig = (o?: any) => (typeof o === "object" && o ? { ...o, signal: ac.signal } : { capture: !!o, signal: ac.signal })
    const addEventListener = (t: string, f: any, o?: any) => W.addEventListener(t, f, sig(o))
    const requestAnimationFrame = (f: any) => (dead.v ? 0 : W.requestAnimationFrame((t: number) => { if (!dead.v) f(t) }))
    const setTimeout = (f: any, ms?: number) => W.setTimeout(() => { if (!dead.v) f() }, ms)
    const clearTimeout = (id: any) => W.clearTimeout(id)
    const setInterval = (f: any, ms?: number) => { const id = W.setInterval(() => { if (!dead.v) f() }, ms); ivs.push(id); return id }
    const clearInterval = (id: any) => W.clearInterval(id)
    class IntersectionObserver extends W.IntersectionObserver { constructor(cb: any, o?: any) { super(cb, o); obs.push(this) } }
    class ResizeObserver extends W.ResizeObserver { constructor(cb: any) { super(cb); obs.push(this) } }
    class Audio extends W.Audio { constructor(s?: string) { super(s); media.push(this) } }
    let actx: any = null
    class AudioContext extends (W.AudioContext || W.webkitAudioContext) { constructor(o?: any) { super(o); actx = this } }
    const document: any = {
        documentElement: { get scrollHeight() { return root.getBoundingClientRect().bottom + W.scrollY }, classList: root.classList, style: root.style },
        body: root,
        createElement: (t: string) => D.createElement(t),
        querySelector: (s: string) => root.querySelector(s),
        querySelectorAll: (s: string) => root.querySelectorAll(s),
        getElementById: (id: string) => root.querySelector("#" + id),
        addEventListener: (t: string, f: any, o?: any) => D.addEventListener(t, f, sig(o)),
        dispatchEvent: (e: any) => D.dispatchEvent(e),
        exitFullscreen: () => D.exitFullscreen(),
        get fullscreenElement() { return D.fullscreenElement },
        get hidden() { return D.hidden },
        get activeElement() { return D.activeElement },
    }
    const $ = (s: string) => root.querySelector(s)
    const $$ = (s: string) => [...root.querySelectorAll(s)]
    // in-page anchors (jump links): smooth scroll without touching Framer's router
    root.addEventListener("click", (e: any) => {
        const a = e.target.closest && e.target.closest('a[href^="#"]')
        if (!a) return
        const t = root.querySelector(a.getAttribute("href"))
        if (!t) return
        e.preventDefault()
        W.scrollTo({ top: t.getBoundingClientRect().top + W.scrollY - 24, behavior: "smooth" })
    }, { signal: ac.signal })
"""

POST = r"""
    if (onCanvas) root.querySelectorAll(".rv,.stg").forEach((el: any) => el.classList.add("in"))
    return () => {
        dead.v = true
        ac.abort()
        obs.forEach((o) => o.disconnect())
        ivs.forEach((id) => W.clearInterval(id))
        media.forEach((a) => { try { a.pause() } catch (e) {} })
        root.querySelectorAll("video,audio").forEach((v: any) => { try { v.pause() } catch (e) {} })
        if (actx) { try { actx.close() } catch (e) {} }
        if (D.fullscreenElement && root.contains(D.fullscreenElement)) D.exitFullscreen().catch(() => {})
    }
"""

DISPLAY_FONT_URL = re.search(r'<link href="(https://api\.fontshare\.com/[^"]+)"', src).group(1).replace("&amp;", "&")
FONT_URL = re.search(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)"', src).group(1).replace("&amp;", "&")

tsx = f"""// @ts-nocheck
// The Sound of PhonePe: sonic branding case study (Music Technology, IIT Kanpur).
// Generated by tools/build_framer.py from index.html in github.com/BbsvgFace/Phonepe-sonic.
// Edit the site and rebuild, or edit the strings below directly in Framer.
import {{ useEffect, useRef }} from "react"
import {{ RenderTarget }} from "framer"

const FONT_URL: string = {json.dumps(FONT_URL)}
const DISPLAY_FONT_URL: string = {json.dumps(DISPLAY_FONT_URL)}
const CSS: string = {json.dumps(CSS, ensure_ascii=False)}
const HTML: string = {json.dumps(HTML, ensure_ascii=False)}

function init(root: HTMLElement, onCanvas: boolean): () => void {{
{PRE}
    try {{
{data}
{js}
    }} catch (err) {{
        console.error("[PhonePeSonic]", err)
    }}
{POST}
}}

/**
 * @framerIntrinsicWidth 1200
 * @framerSupportedLayoutWidth any-prefer-fixed
 * @framerSupportedLayoutHeight auto
 */
export default function PhonePeSonicCaseStudy(props: {{ style?: React.CSSProperties }}) {{
    const ref = useRef<HTMLDivElement>(null)

    useEffect(() => {{
        const root = ref.current
        if (!root) return
        return init(root, RenderTarget.current() === RenderTarget.canvas)
    }}, [])

    return (
        <div style={{{{ ...props.style, width: "100%", containerType: "inline-size", containerName: "pps" }} as React.CSSProperties}}>
            <link rel="preconnect" href="https://fonts.googleapis.com" />
            <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
            <link rel="stylesheet" href={{FONT_URL}} />
            <link rel="stylesheet" href={{DISPLAY_FONT_URL}} />
            <style dangerouslySetInnerHTML={{{{ __html: CSS }}}} />
            <div ref={{ref}} className="pps-in" dangerouslySetInnerHTML={{{{ __html: HTML }}}} />
        </div>
    )
}}
"""
dst = REPO / "framer/PhonePeSonicCaseStudy.tsx"
dst.parent.mkdir(exist_ok=True)
dst.write_text(tsx)
print("tsx bytes", len(tsx.encode()), "css", len(CSS), "html", len(HTML), "js", len(js), "base", BASE)
