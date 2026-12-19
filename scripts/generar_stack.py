#!/usr/bin/env python3
"""Genera la sección Stack del README como un 'dock' de íconos (claro y oscuro).
Uso: python3 scripts/generar_stack.py   ->  assets/sec-stack-{dark,light}-v3.svg
Íconos: simple-icons (CC0). Las herramientas sin logo oficial usan un monograma."""
import re, pathlib, html, sys
RAIZ = pathlib.Path(__file__).resolve().parent.parent
ICONOS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/usr/local/lib/python3.13/dist-packages/material/templates/.icons/simple")

# (etiqueta, slug de simple-icons | None, monograma)
FILAS = [
  ("Lenguajes", [("Python","python",""),("JavaScript","javascript",""),("HTML","html5",""),("CSS","css",""),("Bash","gnubash",""),("Java","openjdk","")]),
  ("Frontend, 3D y backend", [("three.js","threedotjs",""),("GSAP","greensock",""),("WebGL","webgl",""),("Node.js","nodedotjs",""),("discord.js","discorddotjs",""),("Gradio","gradio","")]),
  ("IA y ML", [("PyTorch","pytorch",""),("Diffusers","huggingface",""),("FLUX",None,"FLUX"),("Wan 2.2",None,"Wan"),("Whisper",None,"Wh"),("Chatterbox",None,"CB"),("MCP","modelcontextprotocol","")]),
  ("DevOps e infraestructura", [("Docker","docker",""),("nginx","nginx",""),("Linux","linux",""),("Cloudflare","cloudflare",""),("GitHub Actions","githubactions",""),("Git","git",""),("Coolify","coolify","")]),
  ("Automatización", [("n8n","n8n",""),("Discord","discord",""),("Webhooks",None,"{ }"),("CLI y hooks",None,">_")]),
]
CAPTION = "Distribución: instaladores NSIS (Windows) · paquetes .deb · apps de macOS · PyPI/pipx"
TEMAS = {
  "dark":  dict(bg="#0d0d11", borde="#26262e", tile="#060608", tborde="#24242b", ic="#ece8e1", txt="#ece8e1", mute="#a09fa8", cuad="#17171e", v1="#1d3729", v4="#5ee08a"),
  "light": dict(bg="#ffffff", borde="#d0d7de", tile="#f6f8fa", tborde="#d0d7de", ic="#1f2328", txt="#1f2328", mute="#59636e", cuad="#eaeef2", v1="#aceebb", v4="#2da44e"),
}
W, PAD, PASO, T = 1012, 16, 118, 64

def trazo(slug):
    s = (ICONOS / f"{slug}.svg").read_text()
    return " ".join(re.findall(r'<path[^>]* d="([^"]+)"', s))

def svg(tema):
    c = TEMAS[tema]; o = []
    alto = 104 + len(FILAS)*152 + 56
    alt = "Stack. " + " ".join(f"{n}: {', '.join(i[0] for i in its)}." for n, its in FILAS) + " " + CAPTION
    o.append(f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{alto}" viewBox="0 0 {W} {alto}" role="img" aria-label="{html.escape(alt)}"><title>{html.escape(alt)}</title>')
    o.append(f'<style>text{{font-family:\'Segoe UI\',-apple-system,Helvetica,Arial,sans-serif}}.tx{{fill:{c["txt"]}}}.mu{{fill:{c["mute"]}}}.ic{{fill:{c["ic"]}}}.t{{fill:{c["tile"]};stroke:{c["tborde"]};stroke-width:1.5}}.up{{opacity:0}}@media (prefers-reduced-motion:reduce){{.up{{opacity:1!important}}animateTransform,animate{{display:none}}}}</style>')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{alto-2}" rx="16" fill="{c["bg"]}" stroke="{c["borde"]}" stroke-width="2"/>')
    o.append(f'<defs><pattern id="g" x="{PAD}" y="{PAD}" width="20" height="20" patternUnits="userSpaceOnUse"><rect width="16" height="16" rx="3" fill="{c["cuad"]}"/></pattern></defs><rect x="{PAD}" y="{PAD}" width="{W-2*PAD}" height="16" fill="url(#g)"/>')
    # tira de cuadritos que se enciende de izquierda a derecha, como el encabezado de las otras secciones
    for k in range(8):
        col = c["v4"] if k < 3 else c["v1"]
        o.append(f'<rect x="{PAD+20*k}" y="{PAD}" width="16" height="16" rx="3" fill="{col}" class="up"><animate attributeName="opacity" begin="{k*0.06:.2f}s" dur="0.4s" values="0;1" fill="freeze"/></rect>')
    o.append(f'<text x="{PAD}" y="72" font-size="30" font-weight="700" class="tx">Stack</text>')
    n = 0
    for r, (nombre, items) in enumerate(FILAS):
        y0 = 104 + r*152
        o.append(f'<text x="{W/2}" y="{y0+14}" text-anchor="middle" font-size="12" font-weight="700" letter-spacing="2" class="mu">{html.escape(nombre.upper())}</text>')
        x0 = (W - (len(items)-1)*PASO - T)/2
        for i, (et, slug, mono) in enumerate(items):
            x = x0 + i*PASO; y = y0 + 32; ini = n*0.045; n += 1
            ola = 2.4 + r*0.5 + i*0.16
            g = [f'<g class="up" transform="translate({x:.1f} {y})">',
                 f'<animate attributeName="opacity" begin="{ini+0.2:.2f}s" dur="0.5s" values="0;1" fill="freeze"/>',
                 f'<animateTransform attributeName="transform" type="translate" additive="sum" begin="{ola:.2f}s" dur="7s" repeatCount="indefinite" values="0 0;0 -5;0 0;0 0" keyTimes="0;0.07;0.14;1" calcMode="spline" keySplines=".3 0 .3 1;.3 0 .3 1;0 0 1 1"/>',
                 f'<rect class="t" width="{T}" height="{T}" rx="16"/>']
            if slug:
                g.append(f'<path class="ic" transform="translate({(T-30)/2} {(T-30)/2}) scale({30/24})" d="{trazo(slug)}"/>')
            else:
                fs = 22 if len(mono) <= 2 else 17
                g.append(f'<text x="{T/2}" y="{T/2+fs*0.36:.1f}" text-anchor="middle" font-size="{fs}" font-weight="800" class="ic">{html.escape(mono)}</text>')
            g.append(f'<text x="{T/2}" y="{T+22}" text-anchor="middle" font-size="13" font-weight="600" class="mu">{html.escape(et)}</text></g>')
            o.append("".join(p for p in g if p))
    o.append(f'<text x="{W/2}" y="{alto-26}" text-anchor="middle" font-size="13" class="mu">{html.escape(CAPTION)}</text>')
    o.append('</svg>')
    return "\n".join(o)

for t in TEMAS:
    (RAIZ / "assets" / f"sec-stack-{t}-v3.svg").write_text(svg(t))
    print("ok", t)
