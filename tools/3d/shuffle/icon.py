"""The little picture for the chooser (3d/ui/g-shuffle.webp): two stones on the end of the board. Drawn as SVG, saved small with a clear background."""
import asyncio, os
from PIL import Image
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.normpath(os.path.join(HERE,'..','..','..','3d','ui','g-shuffle.webp'))
flake=''.join(f'<path transform="rotate({a})" d="M0 0V-37M0-19l-11-10M0-19l11-10"/>' for a in range(0,360,60))
def stone(x,y,r,c1,c2,mark,rot=0):
    k=.62; h=r*.34
    return f'''<g transform="translate({x} {y})"><ellipse cx="{r*.06}" cy="{h+r*.10}" rx="{r*1.08}" ry="{r*k*1.06}" fill="#2a1206" opacity=".45"/>
    <path d="M{-r} 0V{h}A{r} {r*k} 0 0 0 {r} {h}V0z" fill="url(#side)" stroke="#2b3238" stroke-width="3" stroke-linejoin="round"/><ellipse rx="{r}" ry="{r*k}" fill="url(#rim)" stroke="#2b3238" stroke-width="3"/>
    <ellipse rx="{r*.80}" ry="{r*.80*k}" fill="{c2}"/><ellipse cy="{-r*.02}" rx="{r*.76}" ry="{r*.76*k}" fill="{c1}"/><ellipse cy="{-r*.02}" rx="{r*.68}" ry="{r*.68*k}" fill="none" stroke="#fff" stroke-width="{r*.055}" opacity=".9"/>
    <g transform="scale({r/62} {r/62*k}) rotate({rot})">{mark}</g><path d="M{-r*.62} {-r*k*.30}A{r*.72} {r*k*.72} 0 0 1 {r*.10} {-r*k*.70}A{r*.9} {r*k*.9} 0 0 0 {-r*.62} {-r*k*.30}z" fill="#fff" opacity=".6"/></g>'''
SVG=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 288 240" width="288" height="240"><defs>
<linearGradient id="wood" x1="0" x2="1"><stop offset="0" stop-color="#d79f58"/><stop offset=".5" stop-color="#f1c985"/><stop offset="1" stop-color="#d39a55"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#aab3bb"/><stop offset=".55" stop-color="#eef2f5"/><stop offset="1" stop-color="#7d868f"/></linearGradient>
<linearGradient id="side" x1="0" x2="1"><stop offset="0" stop-color="#6c757d"/><stop offset=".3" stop-color="#eef2f5"/><stop offset=".6" stop-color="#8b949c"/><stop offset="1" stop-color="#5a626a"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fd0ff"/><stop offset="1" stop-color="#1597cb"/></linearGradient><linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7a55"/><stop offset="1" stop-color="#d92f14"/></linearGradient>
<clipPath id="bd"><path d="M88 16H200L262 228H26z"/></clipPath></defs>
<path d="M78 8H210L278 236H10z" fill="#6e2c17" stroke="#3a1408" stroke-width="4" stroke-linejoin="round"/>
<g clip-path="url(#bd)"><rect width="288" height="240" fill="url(#wood)"/><path d="M0 16H288V62H0z" fill="#cf3a2c"/><path d="M0 62H288V116H0z" fill="#2f9150"/><path d="M0 60.500H288M0 116H288" stroke="#4a210f" stroke-width="4"/>
<g fill="#fff6e4" font-family="Oswald,Arial Narrow,sans-serif" font-weight="700" text-anchor="middle"><text transform="translate(116 54) scale(1.25 .82)" font-size="46">3</text></g></g>
<g fill="none" stroke="#fff3cf" stroke-width="8" stroke-linecap="round" opacity=".95"><path d="M66 214L72 196"/><path d="M104 226V206"/><path d="M142 219L139 202"/></g>
{stone(184,78,50,'url(#r)','#a8210c','<path fill="#fff" d="M0-40 10-12 39-12 16 6 25 33 0 16-25 33-16 6-39-12-10-12z"/>',8)}
{stone(108,140,64,'url(#b)','#0f7aa8',f'<g stroke="#fff" stroke-width="8" stroke-linecap="round" fill="none">{flake}</g>',12)}</svg>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); g=await b.new_page(viewport={'width':288,'height':240},device_scale_factor=4); await g.set_content(f'<style>@font-face{{font-family:Oswald;font-weight:700;src:url(file:///home/claude/build/node_modules/@fontsource/oswald/files/oswald-latin-700-normal.woff2)}}html,body{{margin:0;background:transparent}}svg{{display:block}}</style>{SVG}'); await g.wait_for_timeout(300); await g.screenshot(path=os.path.join(HERE,'out','icon.png'),omit_background=True); await b.close()
    im=Image.open(os.path.join(HERE,'out','icon.png')).convert('RGBA').resize((288,240),Image.LANCZOS); im.save(OUT,quality=88,method=6); print(os.path.getsize(OUT))
asyncio.run(main())
