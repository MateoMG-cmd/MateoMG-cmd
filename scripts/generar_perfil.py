#!/usr/bin/env python3
"""Genera las secciones limpias del perfil (título, enfoque, trabajo, encabezados y rachas), claro y oscuro.
Uso: python3 scripts/generar_perfil.py  ->  assets/*-v2.svg   (sin pixeles: solo texto, líneas y círculos)"""
import json, html, pathlib
RAIZ = pathlib.Path(__file__).resolve().parent.parent
T = json.loads((RAIZ/"scripts/textos_perfil.json").read_text(encoding="utf-8"))
E_ = html.escape
TEMAS = {
 "dark":  dict(bg="#0d0d11", borde="#26262e", txt="#ece8e1", mute="#a09fa8", ac="#5ee08a", caja="#14141a", cb="#26262e"),
 "light": dict(bg="#ffffff", borde="#d0d7de", txt="#1f2328", mute="#59636e", ac="#1a7f37", caja="#f6f8fa", cb="#d0d7de"),
}
W = 1012
def cab(c, alto, titulo, desc):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{alto}" viewBox="0 0 {W} {alto}" role="img" aria-label="{E_(desc)}"><title>{E_(desc)}</title>'
      f'<style>text{{font-family:\'Segoe UI\',-apple-system,Helvetica,Arial,sans-serif}}.tx{{fill:{c["txt"]}}}.mu{{fill:{c["mute"]}}}.ac{{fill:{c["ac"]}}}.up{{opacity:0}}'
      '@media (prefers-reduced-motion:reduce){.up{opacity:1!important}animate,animateTransform{display:none}}</style>'
      f'<rect x="1" y="1" width="{W-2}" height="{alto-2}" rx="16" fill="{c["bg"]}" stroke="{c["borde"]}" stroke-width="2"/>')
def fade(ini, dur=.6): return f'<animate attributeName="opacity" begin="{ini:.2f}s" dur="{dur}s" values="0;1" fill="freeze"/>'
def titulo(c, txt, y=62):
    return (f'<text x="32" y="{y}" font-size="30" font-weight="700" class="tx up">{E_(txt)}{fade(0)}</text>'
            f'<rect x="32" y="{y+16}" width="0" height="3" rx="1.5" fill="{c["ac"]}"><animate attributeName="width" begin="0.15s" dur="0.7s" values="0;56" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".3 0 .2 1"/></rect>')

def lista(c, nombre, items, desc):
    y = 118; o = []
    for k, (b, ls) in enumerate(items):
        ini = .25 + k*.15
        o.append(f'<circle cx="38" cy="{y-7}" r="4.5" fill="{c["ac"]}" class="up">{fade(ini)}</circle>')
        for j, l in enumerate(ls):
            if j == 0: o.append(f'<text x="56" y="{y}" font-size="19" class="tx up"><tspan font-weight="700" class="ac">{E_(b)}</tspan> {E_(l)}{fade(ini)}</text>')
            else: o.append(f'<text x="56" y="{y}" font-size="19" class="tx up">{E_(l)}{fade(ini)}</text>')
            y += 29
        y += 16
    alto = y + 12
    return cab(c, alto, nombre, desc) + titulo(c, nombre) + "".join(o) + "</svg>"

def encabezado(c, nombre):
    return cab(c, 96, nombre, nombre) + titulo(c, nombre) + "</svg>"

def portada(c):
    desc = "MateoMG · Software Engineer y fundador de Weddell. IA local, automatización, web e infraestructura."
    return (cab(c, 300, "", desc) +
      f'<text x="{W/2}" y="136" text-anchor="middle" font-size="88" font-weight="800" letter-spacing="-1" class="tx up">Mateo<tspan class="ac">MG</tspan>{fade(0,.8)}</text>'
      f'<rect x="{W/2-40}" y="160" width="0" height="4" rx="2" fill="{c["ac"]}"><animate attributeName="x" begin="0.3s" dur="0.8s" values="{W/2-40};{W/2-120}" fill="freeze"/><animate attributeName="width" begin="0.3s" dur="0.8s" values="0;240" fill="freeze"/></rect>'
      f'<text x="{W/2}" y="222" text-anchor="middle" font-size="30" font-weight="600" class="tx up">Software Engineer · Fundador de Weddell{fade(.5)}</text>'
      f'<text x="{W/2}" y="262" text-anchor="middle" font-size="20" font-weight="500" class="ac up">IA local · Automatización · Web · Infraestructura{fade(.8)}</text></svg>')

def rachas(c):
    cards = [("Contribuciones","161","","contribuciones en el último año"),
             ("Racha actual","1","día","racha actual · hasta el 16 dic 2026"),
             ("Racha más larga","5","días","13 nov 2026 – 17 nov 2026")]
    desc = "Rachas. 161 contribuciones en el último año. Racha actual: 1 día, hasta el 16 dic 2026. Racha más larga: 5 días, del 13 nov 2026 al 17 nov 2026."
    o = [cab(c, 250, "Rachas", desc), titulo(c, "Rachas")]
    cw = (W-64-2*16)/3
    for i, (t, n, u, s) in enumerate(cards):
        x = 32 + i*(cw+16); ini = .2 + i*.15
        o.append(f'<g class="up" transform="translate({x:.1f} 100)">{fade(ini)}<rect width="{cw:.1f}" height="130" rx="14" fill="{c["caja"]}" stroke="{c["cb"]}" stroke-width="1.5"/>'
                 f'<text x="22" y="34" font-size="16" font-weight="600" class="mu">{E_(t)}</text>'
                 f'<text x="22" y="92" font-size="60" font-weight="800" class="tx">{n}<tspan font-size="22" font-weight="700" class="ac" dx="8">{E_(u)}</tspan></text>'
                 f'<text x="22" y="118" font-size="13" font-weight="500" class="mu">{E_(s)}</text></g>')
    return "".join(o) + "</svg>"

SALIDAS = {
  "title": portada, "sec-rachas": rachas,
  "sec-enfoque": lambda c: lista(c, "En qué me enfoco", T["enfoque"], "En qué me enfoco: " + " ".join(b+" "+" ".join(l) for b,l in T["enfoque"])),
  "sec-trabajo": lambda c: lista(c, "Cómo trabajo", T["trabajo"], "Cómo trabajo: " + " ".join(b+" "+" ".join(l) for b,l in T["trabajo"])),
  "sec-proyectos": lambda c: encabezado(c, "Proyectos"),
  "sec-contacto": lambda c: encabezado(c, "Contacto"),
}
for nombre, f in SALIDAS.items():
    for t, c in TEMAS.items():
        (RAIZ/"assets"/f"{nombre}-{t}-v2.svg").write_text(f(c), encoding="utf-8")
print("ok", len(SALIDAS)*2, "archivos")
