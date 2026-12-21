"""Renderiza stories 1080x1920 a partir de stories/<arquivo>.json.

Uso: python3 tools/render_story.py stories/2026-12-22-semana.json
Gera stories/AAAA-MM-DD.jpg para cada item.
"""
import html
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

P = {"dark": "#1B4553", "cream": "#F6F1E7", "muted": "#CFC6B8", "coral": "#B5707A",
     "amber": "#C9A24D", "ink": "#17323C", "inkm": "#5A6B70"}
CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;font-family:'Inter',sans-serif}
.s{width:1080px;height:1920px;padding:150px 90px 190px;display:flex;flex-direction:column;position:relative;overflow:hidden}
.dark{background:%(dark)s;color:%(cream)s}.light{background:%(cream)s;color:%(ink)s}
.top{display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:600}
.pill{font-size:24px;font-weight:700;text-transform:uppercase;letter-spacing:2px;padding:12px 26px;border-radius:999px;background:%(coral)s;color:#fff}
.main{flex:1;display:flex;flex-direction:column;justify-content:center}
h1{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:100px;line-height:1.08}
h1 em{font-style:normal;color:%(coral)s}
.dark h1 em{color:%(amber)s}
.bar{width:110px;height:9px;background:%(amber)s;border-radius:5px;margin:52px 0 48px}
p{font-size:44px;line-height:1.45;white-space:pre-line}
.dark p{color:%(muted)s}.light p{color:%(inkm)s}
.sign{font-size:28px;font-weight:600;letter-spacing:.5px;line-height:1.5}
.ring{position:absolute;right:-200px;bottom:-200px;width:640px;height:640px;border-radius:50%%;border:3px solid %(coral)s;opacity:.2}
""" % P


import base64, os
_F = os.environ.get("PLAYFAIR_WOFF2")
if _F and os.path.exists(_F):
    CSS = "@font-face{font-family:'Playfair Display';font-weight:700;src:url(data:font/woff2;base64,%s) format('woff2')}" % base64.b64encode(open(_F,"rb").read()).decode() + CSS


def e(x):
    return html.escape(x or "")


def page(s):
    t = e(s["titulo"])
    for w in s.get("destaque", []):
        t = t.replace(e(w), f"<em>{e(w)}</em>", 1)
    pill = f'<span class="pill">{e(s["etiqueta"])}</span>' if s.get("etiqueta") else "<span></span>"
    body = f"<p>{e(s['texto'])}</p>" if s.get("texto") else ""
    tone = s.get("fundo", "dark")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="s {tone}"><div class="ring"></div><div class="top"><span>@raquelboffano_adv</span>{pill}</div>'
            f'<div class="main"><h1>{t}</h1><div class="bar"></div>{body}</div>'
            f'<div class="sign">Raquel Boffano Cunha<br>Advogada · OAB/SP 557.269</div></div></body></html>')


def main(path):
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    out = Path(path).parent
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for s in items:
            pg.set_content(page(s), wait_until="load")
            pg.screenshot(path=str(out / f"{s['data']}.jpg"), type="jpeg", quality=92)
        b.close()
    print(f"{len(items)} stories em {out}")


if __name__ == "__main__":
    main(sys.argv[1])
