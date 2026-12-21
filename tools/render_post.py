"""Renderiza um post de imagem unica 1080x1350. Uso: python3 tools/render_post.py posts/<arquivo>.json"""
import html, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:'Inter',sans-serif}
.s{width:1080px;height:1350px;background:#1B4553;color:#F6F1E7;padding:84px 88px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.frame{position:absolute;inset:36px;border:3px solid #C9A24D;opacity:.55}
.top{display:flex;justify-content:space-between;font-size:28px;font-weight:600;position:relative}
.main{flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;position:relative}
.kick{font-size:26px;font-weight:700;letter-spacing:6px;text-transform:uppercase;color:#C9A24D}
h1{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:150px;line-height:1.02;margin:36px 0}
h1 em{font-style:normal;color:#B5707A}
.bar{width:110px;height:8px;background:#C9A24D;border-radius:4px;margin:10px 0 44px}
p{font-size:40px;line-height:1.5;color:#CFC6B8;max-width:820px}
.sign{text-align:center;font-size:28px;font-weight:600;line-height:1.5;position:relative}
.ring{position:absolute;width:760px;height:760px;border-radius:50%;border:3px solid #B5707A;opacity:.18;left:160px;top:230px}
"""
import base64, os
_FONT = os.environ.get("PLAYFAIR_WOFF2")
if _FONT and os.path.exists(_FONT):
    CSS = "@font-face{font-family:'Playfair Display';font-weight:700;src:url(data:font/woff2;base64,%s) format('woff2')}" % base64.b64encode(open(_FONT,"rb").read()).decode() + CSS
def e(x): return html.escape(x or "")
def page(s):
    t = e(s["titulo"])
    for w in s.get("destaque", []): t = t.replace(e(w), f"<em>{e(w)}</em>", 1)
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="s"><div class="frame"></div><div class="ring"></div>'
            f'<div class="top"><span>@{e(s["perfil"])}</span><span></span></div>'
            f'<div class="main"><div class="kick">{e(s["etiqueta"])}</div><h1>{t}</h1><div class="bar"></div><p>{e(s["texto"])}</p></div>'
            f'<div class="sign">{e(s["assinatura"])}</div></div></body></html>')
def main(path):
    s = json.loads(Path(path).read_text(encoding="utf-8"))
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":1350})
        pg.set_content(page(s), wait_until="load")
        pg.screenshot(path=str(Path(path).with_suffix(".jpg")), type="jpeg", quality=92); b.close()
if __name__ == "__main__": main(sys.argv[1])
