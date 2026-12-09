#!/usr/bin/env python3
"""Genera una tarjeta SVG por cada repositorio público y actualiza la sección de proyectos del README.

Lo corre .github/workflows/perfil.yml cada día. Sin dependencias.
Uso local:  python3 scripts/actualizar.py            (consulta la API de GitHub)
            python3 scripts/actualizar.py repos.json (usa un archivo guardado)
"""
from __future__ import annotations

import json
import os
import re
import sys
import textwrap
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
CFG = json.loads((RAIZ / "proyectos.json").read_text(encoding="utf-8"))
SALIDA = RAIZ / "assets" / "proyectos"
INICIO, FIN = "<!-- PROYECTOS:INICIO -->", "<!-- PROYECTOS:FIN -->"

COLORES = {  # colores de lenguaje de GitHub Linguist
    "Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "HTML": "#e34c26",
    "CSS": "#663399", "Java": "#b07219", "Shell": "#89e051", "Go": "#00ADD8", "Rust": "#dea584",
    "C#": "#178600", "C++": "#f34b7d", "Dockerfile": "#384d54", "Vue": "#41b883", "Svelte": "#ff3e00",
}


def repos_de_api(usuario: str) -> list[dict]:
    url = f"https://api.github.com/users/{usuario}/repos?per_page=100&type=owner&sort=pushed"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "perfil"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def elegir(repos: list[dict]) -> list[dict]:
    ocultar = {x.lower() for x in CFG.get("ocultar", [])}
    vis = [r for r in repos if not r.get("private") and not r.get("fork") and not r.get("archived")
           and r["name"].lower() not in ocultar and r.get("description")]
    orden = {n.lower(): i for i, n in enumerate(CFG.get("destacados", []))}
    vis.sort(key=lambda r: (orden.get(r["name"].lower(), 99), -(r.get("stargazers_count") or 0), r.get("pushed_at") or ""), reverse=False)
    # dentro de los no destacados, primero lo más reciente
    dest = [r for r in vis if r["name"].lower() in orden]
    resto = sorted([r for r in vis if r["name"].lower() not in orden], key=lambda r: r.get("pushed_at") or "", reverse=True)
    return (dest + resto)[: CFG.get("maximo", 12)]


def titulo(nombre: str) -> str:
    especiales = {"n8n": "n8n", "ai": "AI", "api": "API", "cli": "CLI", "mcp": "MCP"}
    partes = re.split(r"[-_]", nombre)
    return " ".join(especiales.get(p.lower(), p[:1].upper() + p[1:]) for p in partes if p)


def tarjeta(r: dict) -> str:
    W, H = 840, 300
    nombre = escape(titulo(r["name"]))
    lineas = textwrap.wrap(r.get("description") or "", 62)[:3]
    if len(textwrap.wrap(r.get("description") or "", 62)) > 3:
        lineas[-1] = lineas[-1].rstrip(" .,;") + "…"
    desc = "".join(f'<text x="40" y="{128 + i * 32}" class="d">{escape(l)}</text>' for i, l in enumerate(lineas))
    lang = r.get("language") or ""
    color = COLORES.get(lang, "#8b949e")
    x = 40
    pie = ""
    if lang:
        pie += f'<circle cx="{x + 8}" cy="256" r="8" fill="{color}"/><text x="{x + 24}" y="262" class="m">{escape(lang)}</text>'
        x += 34 + len(lang) * 11
    estrellas = r.get("stargazers_count") or 0
    if estrellas:
        pie += (f'<path transform="translate({x},245) scale(1.1)" fill="#8b949e" d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 '
            f'.416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 '
            f'.416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/><text x="{x + 26}" y="262" class="m">{estrellas}</text>')
        x += 52 + len(str(estrellas)) * 11
    lic = ((r.get("license") or {}).get("spdx_id") or "")
    if lic and lic != "NOASSERTION":
        pie += f'<text x="{x}" y="262" class="m">{escape(lic)}</text>'
    temas = [t for t in (r.get("topics") or [])][:3]
    tx, chips = W - 40, ""
    for t in reversed(temas):
        w = 22 + len(t) * 10
        tx -= w
        chips = f'<rect x="{tx}" y="238" width="{w}" height="32" rx="16" fill="#5ee08a1f"/><text x="{tx + w / 2}" y="260" class="t" text-anchor="middle">{escape(t)}</text>' + chips
        tx -= 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{nombre}">
<style>.n{{font:700 34px 'Segoe UI',-apple-system,Helvetica,Arial,sans-serif;fill:#ece8e1}}.d{{font:400 22px 'Segoe UI',-apple-system,Helvetica,Arial,sans-serif;fill:#a7a6ae}}.m{{font:500 19px 'Segoe UI',-apple-system,Helvetica,Arial,sans-serif;fill:#8b949e}}.t{{font:600 16px 'Segoe UI',-apple-system,Helvetica,Arial,sans-serif;fill:#5ee08a}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#0d0d11" stroke="#26262e" stroke-width="2"/>
<rect x="0" y="40" width="5" height="{H - 80}" rx="2.5" fill="{color}"/>
<text x="40" y="76" class="n">{nombre}</text>{desc}{pie}{chips}
</svg>
'''


def bloque(sel: list[dict]) -> str:
    celdas = [f'<a href="{r["html_url"]}"><img src="assets/proyectos/{r["name"]}.svg" alt="{escape(titulo(r["name"]))}: {escape(r.get("description") or "")}" width="100%"></a>' for r in sel]
    filas = []
    for i in range(0, len(celdas), 2):
        par = celdas[i:i + 2]
        tds = "".join(f'\n    <td width="50%" valign="top">{c}</td>' for c in par)
        if len(par) == 1:
            tds += '\n    <td width="50%"></td>'
        filas.append(f"  <tr>{tds}\n  </tr>")
    return f"{INICIO}\n<table>\n" + "\n".join(filas) + f"\n</table>\n{FIN}"


def main(argv: list[str]) -> int:
    repos = json.loads(Path(argv[1]).read_text(encoding="utf-8")) if len(argv) > 1 else repos_de_api(CFG["usuario"])
    sel = elegir(repos)
    SALIDA.mkdir(parents=True, exist_ok=True)
    vigentes = set()
    for r in sel:
        p = SALIDA / f"{r['name']}.svg"
        p.write_text(tarjeta(r), encoding="utf-8")
        vigentes.add(p.name)
    for viejo in SALIDA.glob("*.svg"):
        if viejo.name not in vigentes:
            viejo.unlink()
    readme = RAIZ / "README.md"
    texto = readme.read_text(encoding="utf-8")
    if INICIO not in texto or FIN not in texto:
        print("El README no tiene las marcas de proyectos", file=sys.stderr)
        return 1
    nuevo = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIN), lambda _: bloque(sel), texto, flags=re.S)
    readme.write_text(nuevo, encoding="utf-8")
    print(f"{len(sel)} proyectos: " + ", ".join(r["name"] for r in sel))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
