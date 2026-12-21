"""Orgánico lun 21/12: historias y reel distintos de los anuncios de baja de tasa."""
import base64, pathlib, subprocess
from playwright.sync_api import sync_playwright

D = pathlib.Path(__file__).parent
ROOT = D.parents[1]
LOGO = base64.b64encode((ROOT / "reels/seguridad_v3/logo.png").read_bytes()).decode()
AZUL, ROJO = "#30435E", "#ED3054"
LEGAL = "Sujeto a aprobación crediticia y condiciones de cada entidad."

CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Montserrat';color:#fff}}
.c{{width:1080px;height:1920px;position:relative;overflow:hidden;background:{AZUL}}}
.logo{{position:absolute;top:90px;left:90px;width:110px;border-radius:18px}}
.k{{font-weight:700;letter-spacing:.18em;font-size:32px;color:#fff;opacity:.85}}
h1{{font-weight:900;font-size:118px;line-height:1.0;letter-spacing:-.02em;margin-top:30px}}
h1 .r{{color:{ROJO}}}
.s{{font-weight:500;font-size:46px;line-height:1.3;margin-top:44px;opacity:.95}}
.s b{{color:{ROJO};font-weight:800}}
.box{{position:absolute;left:90px;right:90px}}
.legal{{position:absolute;left:90px;right:90px;bottom:110px;font-size:26px;opacity:.75}}
.step{{display:flex;gap:34px;align-items:flex-start;margin-top:54px}}
.n{{flex:none;width:96px;height:96px;border-radius:50%;background:{ROJO};font-weight:900;font-size:54px;
  display:flex;align-items:center;justify-content:center}}
.st{{font-weight:700;font-size:50px;line-height:1.2}}
.st small{{display:block;font-weight:500;font-size:36px;opacity:.85;margin-top:8px}}
.sticker{{margin-top:70px;border:4px dashed rgba(255,255,255,.45);border-radius:30px;height:330px;
  display:flex;align-items:center;justify-content:center;font-size:30px;opacity:.6}}
.pill{{display:inline-block;margin-top:60px;background:{ROJO};border-radius:60px;padding:30px 54px;font-weight:800;font-size:44px}}
"""

def page(body, legal=True):
    return f'<div class="c"><img class="logo" src="data:image/png;base64,{LOGO}">{body}' + \
           (f'<div class="legal">{LEGAL}</div>' if legal else "") + "</div>"

PIEZAS = {
 # Historia 09:30
 "h1_noviembre": page(f'''<div class="box" style="top:560px"><div class="k">BAJARON LAS TASAS</div>
  <h1>¿Cuántos clientes <span class="r">no cerraron</span> en noviembre?</h1>
  <div class="s">Con la tasa nueva, <b>volvé a cotizarlos.</b><br>Algunos hoy pueden entrar.</div></div>'''),
 # Historia 13:00 (lugar para la encuesta)
 "h2_encuesta": page(f'''<div class="box" style="top:520px"><div class="k">ENCUESTA</div>
  <h1>¿Tenés un cliente que <span class="r">no cerró</span> por la cuota?</h1>
  <div style="height:330px"></div></div>''', legal=False),
 # Historia 18:30
 "h3_pasos": page(f'''<div class="box" style="top:400px"><div class="k">RECOTIZÁ EN 3 PASOS</div>
  <div class="step"><div class="n">1</div><div class="st">Cargá el DNI en el prefiltro<small>No afecta Veraz.</small></div></div>
  <div class="step"><div class="n">2</div><div class="st">Simulá la cuota<small>Con la tasa vigente.</small></div></div>
  <div class="step"><div class="n">3</div><div class="st">Mandásela al cliente hoy<small>Antes de que compre en otro lado.</small></div></div>
  <div class="pill">¿Dudas? Escribinos →</div></div>'''),
}

# Reel: 4 placas, la primera con el hook desde el cuadro 1
REEL = [
 page(f'''<div class="box" style="top:620px"><h1>¿Cuántos clientes <span class="r">no cerraron</span> en noviembre?</h1></div>''', legal=False),
 page(f'''<div class="box" style="top:700px"><h1>Bajaron <span class="r">las tasas.</span></h1>
  <div class="s">Algunos hoy pueden entrar.</div></div>''', legal=False),
 PIEZAS["h3_pasos"],
 page(f'''<div class="box" style="top:640px"><h1>Volvé a <span class="r">cotizarlos.</span></h1>
  <div class="s">Escribinos por DM y te contamos.<br><b>Mandáselo al que vende con vos.</b></div></div>'''),
]

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for name, html in PIEZAS.items():
        pg.set_content(f"<style>{CSS}</style>{html}"); pg.wait_for_timeout(200)
        pg.screenshot(path=str(D / f"{name}.jpg"), type="jpeg", quality=92)
    for i, html in enumerate(REEL):
        pg.set_content(f"<style>{CSS}</style>{html}"); pg.wait_for_timeout(200)
        pg.screenshot(path=str(D / f"_reel_{i}.png"))
    b.close()

# Duraciones: hook 2,5 s, dato 2,5 s, pasos 4,5 s, cierre 3 s; transiciones de 0,4 s
dur = [2.5, 2.5, 4.5, 3.0]; T = 0.4
inp = sum([["-loop", "1", "-framerate", "30", "-t", str(d + T), "-i", str(D / f"_reel_{i}.png")] for i, d in enumerate(dur)], [])
f, last, off = [], "[0:v]", 0.0
for i in range(1, len(dur)):
    off += dur[i - 1]
    out = f"[x{i}]"
    f.append(f"{last}[{i}:v]xfade=transition=fade:duration={T}:offset={off:.2f}{out}")
    last = out
reel_dir = ROOT / "reels/2026-12-21"; reel_dir.mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", ";".join(f) + f";{last}format=yuv420p[v]",
                "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
                str(reel_dir / "reel_recotiza.mp4")], check=True)
for i in range(len(REEL)):
    (D / f"_reel_{i}.png").unlink()
