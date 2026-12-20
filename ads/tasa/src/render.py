"""Piezas 'Baja de tasa' para agencias de la base ZARO (historia 9:16 y feed 4:5)."""
import base64, pathlib
from playwright.sync_api import sync_playwright

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent
b64 = lambda p: base64.b64encode((SRC / p).read_bytes()).decode()
HERO, LOGO = b64("hero.png"), b64("logo.png")

AZUL, ROJO, BG = "#30435E", "#ED3054", "#FAFAFA"

CSS = f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Montserrat';background:{BG};color:{AZUL}}}
.c{{position:relative;overflow:hidden;background:
  radial-gradient(circle at 85% 8%, rgba(237,48,84,.10) 0 2px, transparent 3px) 0 0/22px 22px, {BG}}}
.logo{{position:absolute;top:70px;left:80px;height:150px}}
.kicker{{display:inline-block;background:{AZUL};color:#fff;font-weight:700;letter-spacing:.14em;
  font-size:30px;padding:12px 22px;border-radius:10px}}
h1{{font-weight:900;line-height:.92;letter-spacing:-.02em}}
h1 .r{{color:{ROJO}}}
.sub{{font-weight:600;font-size:40px;line-height:1.2;margin-top:28px}}
.sub b{{color:{ROJO};font-weight:800}}
.hero{{position:absolute;right:-10px;z-index:0}}
.txt{{position:absolute;z-index:2}}
.cta{{position:absolute;left:80px;right:80px;background:{ROJO};color:#fff;border-radius:26px;
  display:flex;align-items:center;justify-content:space-between;padding:0 48px;font-weight:800}}
.cta .arr{{font-size:1.3em}}
.trust{{position:absolute;left:80px;right:80px;display:flex;justify-content:space-between;
  font-weight:700;font-size:24px;color:{AZUL}}}
.trust div{{display:flex;align-items:center;gap:12px}}
.trust i{{width:34px;height:34px;border-radius:50%;background:{AZUL};color:#fff;font-style:normal;
  display:flex;align-items:center;justify-content:center;font-size:20px}}
.legal{{position:absolute;left:80px;right:80px;font-size:21px;font-weight:500;color:#5b6a80}}
"""

TRUST = """<div class="trust" style="bottom:{b}px">
<div><i>✓</i>Directo con las entidades</div><div><i>✓</i>Operaciones seguras</div><div><i>✓</i>Tu cobro protegido</div></div>"""
LEGAL = '<div class="legal" style="bottom:{b}px">Sujeto a aprobación crediticia y condiciones de cada entidad.</div>'

# (kicker, titular html, bajada html)
VARIANTES = {
    "a": ("NOVEDAD PARA TU AGENCIA",
          'Bajó<br>la <span class="r">tasa.</span>',
          'Y hay <b>más % de<br>financiación</b> para<br>tus ventas.'),
    "b": ("BAJARON LAS TASAS",
          '¿Ese cliente<br>que no cerró?<br><span class="r">Cotizalo<br>de nuevo.</span>',
          'Hoy puede entrar con <b>más financiación.</b>'),
}

def historia(k, t, s, v):
    size = 150 if v == "a" else 108
    return f"""<div class="c" style="width:1080px;height:1920px">
<img class="logo" src="data:image/png;base64,{LOGO}">
<div class="txt" style="top:330px;left:80px;width:{900 if v=='a' else 620}px">
 <span class="kicker">{k}</span>
 <h1 style="font-size:{size}px;margin-top:34px">{t}</h1>
 <div class="sub">{s}</div></div>
<img class="hero" src="data:image/png;base64,{HERO}" style="bottom:400px;width:{620 if v=='a' else 560}px">
<div class="cta" style="bottom:250px;height:110px;font-size:40px">Escribinos y cotizá hoy<span class="arr">→</span></div>
{TRUST.format(b=170)}{LEGAL.format(b=95)}</div>"""

def feed(k, t, s, v):
    size = 118 if v == "a" else 80
    return f"""<div class="c" style="width:1080px;height:1350px">
<img class="logo" src="data:image/png;base64,{LOGO}" style="top:50px;height:120px">
<div class="txt" style="top:230px;left:80px;width:560px">
 <span class="kicker" style="font-size:24px">{k}</span>
 <h1 style="font-size:{size}px;margin-top:26px">{t}</h1>
 <div class="sub" style="font-size:34px">{s}</div></div>
<img class="hero" src="data:image/png;base64,{HERO}" style="bottom:275px;width:500px">
<div class="cta" style="bottom:175px;height:92px;font-size:34px">Escribinos y cotizá hoy<span class="arr">→</span></div>
{TRUST.format(b=92)}{LEGAL.format(b=38)}</div>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for v, (k, t, s) in VARIANTES.items():
        for nombre, fn, (w, h) in (("historia", historia, (1080, 1920)), ("feed", feed, (1080, 1350))):
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.set_content(f"<style>{CSS}</style>{fn(k, t, s, v)}")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(OUT / f"tasa_{v}_{nombre}.jpg"), type="jpeg", quality=92)
            pg.close()
    b.close()
