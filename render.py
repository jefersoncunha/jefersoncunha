#!/usr/bin/env python3
"""Gera um perfil animado do GitHub feito de quadradinhos (SVG animado).

Uso: python3 render.py   (lê config.json e escreve README.md + profile/cards/*.svg)
Edite config.json para mudar nome, foto, stack, projetos e links.
"""
import json, os
from PIL import Image, ImageOps

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(BASE, "config.json")))
OUT = os.path.join(BASE, "profile", "cards")
os.makedirs(OUT, exist_ok=True)

# Fonte pixel 5x7 (apenas letras maiúsculas e espaço)
FONT = {
"A":["01110","10001","10001","11111","10001","10001","10001"],
"B":["11110","10001","10001","11110","10001","10001","11110"],
"C":["01110","10001","10000","10000","10000","10001","01110"],
"D":["11100","10010","10001","10001","10001","10010","11100"],
"E":["11111","10000","10000","11110","10000","10000","11111"],
"F":["11111","10000","10000","11110","10000","10000","10000"],
"G":["01110","10001","10000","10111","10001","10001","01111"],
"H":["10001","10001","10001","11111","10001","10001","10001"],
"I":["01110","00100","00100","00100","00100","00100","01110"],
"J":["00111","00010","00010","00010","00010","10010","01100"],
"K":["10001","10010","10100","11000","10100","10010","10001"],
"L":["10000","10000","10000","10000","10000","10000","11111"],
"M":["10001","11011","10101","10101","10001","10001","10001"],
"N":["10001","11001","10101","10011","10001","10001","10001"],
"O":["01110","10001","10001","10001","10001","10001","01110"],
"P":["11110","10001","10001","11110","10000","10000","10000"],
"Q":["01110","10001","10001","10001","10101","10010","01101"],
"R":["11110","10001","10001","11110","10100","10010","10001"],
"S":["01111","10000","10000","01110","00001","00001","11110"],
"T":["11111","00100","00100","00100","00100","00100","00100"],
"U":["10001","10001","10001","10001","10001","10001","01110"],
"V":["10001","10001","10001","10001","10001","01010","00100"],
"W":["10001","10001","10001","10101","10101","11011","10001"],
"X":["10001","01010","00100","00100","00100","01010","10001"],
"Y":["10001","01010","00100","00100","00100","00100","00100"],
"Z":["11111","00001","00010","00100","01000","10000","11111"],
" ":["00000"]*7,
}

THEMES = {
 "dark":  dict(bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3",
               muted="#8b949e", empty="#161b22",
               ramp=["#0e4429", "#006d32", "#26a641", "#39d353"]),
 "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328",
               muted="#59636e", empty="#ebedf0",
               ramp=["#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}
ACCENT = CFG.get("accent", "#2ea043")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def rect(x, y, s, fill, delay=None, rx=2):
    anim = ""
    if delay is not None:
        anim = (f'<animate attributeName="opacity" from="0" to="1" '
                f'begin="{delay:.2f}s" dur="0.25s" fill="freeze"/>')
        return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{rx}" fill="{fill}" opacity="0">{anim}</rect>'
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{rx}" fill="{fill}"/>'

def fade(el, delay):
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" '
            f'begin="{delay:.2f}s" dur="0.5s" fill="freeze"/>{el}</g>')

def text(x, y, s, size, fill, weight="400", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>')

def card(w, h, t, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<rect width="{w}" height="{h}" rx="12" fill="{t["bg"]}" '
            f'stroke="{t["border"]}"/>{"".join(body)}</svg>')

def portrait_grid(cols=26):
    img = Image.open(os.path.join(BASE, CFG["avatar"])).convert("L")
    img = ImageOps.autocontrast(img)
    rows = int(cols * img.height / img.width)
    img = img.resize((cols, rows))
    px = list(img.getdata())
    return [[px[r * cols + c] for c in range(cols)] for r in range(rows)]

def header(t):
    W, H = 880, 300
    body, delay = [], 0.1
    # retrato pixelado à esquerda
    grid = portrait_grid(26)
    cell, gap = 8, 2
    ox, oy = 36, 36
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            level = min(3, v * 4 // 256)
            fill = t["empty"] if v < 40 else t["ramp"][level]
            d = delay + (r + c) * 0.012
            body.append(rect(ox + c * (cell + gap), oy + r * (cell + gap), cell, fill, d))
    # nome em letras de quadradinhos
    name = CFG["name"].upper()
    s, g = 11, 3
    nx, ny = 330, 52
    for i, ch in enumerate(name):
        glyph = FONT.get(ch, FONT[" "])
        for r in range(7):
            for c in range(5):
                if glyph[r][c] == "1":
                    d = 0.5 + i * 0.12 + (r + c) * 0.02
                    body.append(rect(nx + i * 6 * (s + g) + c * (s + g),
                                     ny + r * (s + g), s, ACCENT, d, rx=2))
    body.append(fade(text(nx, ny + 7 * (s + g) + 42, CFG["role"], 19, t["text"], "600"), 1.6))
    body.append(fade(text(nx, ny + 7 * (s + g) + 72, CFG["location"], 16, t["muted"]), 1.8))
    body.append(fade(text(nx, ny + 7 * (s + g) + 108,
                          "$ git log --oneline -1  →  construindo, sempre.", 15, ACCENT), 2.0))
    return card(W, H, t, body)

def section_title(t, label, y=44):
    return fade(text(36, y, label, 17, ACCENT, "700"), 0.2)

def about(t):
    W, H = 880, 196
    body = [section_title(t, "$ git log --graph --about")]
    y = 84
    for i, (tag, desc) in enumerate(CFG["about"]):
        line = (f'<circle cx="44" cy="{y - 5}" r="5" fill="{ACCENT}"/>'
                + text(62, y, tag + ":", 16, t["text"], "700")
                + text(62 + (len(tag) + 2) * 9.6, y, desc, 16, t["muted"]))
        body.append(fade(line, 0.4 + i * 0.25))
        y += 30
    return card(W, H, t, body)

def stack(t):
    W = 880
    per_row, bw, bh, gap = 6, 128, 40, 12
    rows = (len(CFG["stack"]) + per_row - 1) // per_row
    H = 84 + rows * (bh + gap)
    body = [section_title(t, "$ ls ./stack")]
    for i, item in enumerate(CFG["stack"]):
        x = 36 + (i % per_row) * (bw + gap)
        y = 66 + (i // per_row) * (bh + gap)
        chip = (f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" '
                f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
                + rect(x + 12, y + 14, 12, ACCENT)
                + text(x + 34, y + 26, item, 15, t["text"], "600"))
        body.append(fade(chip, 0.3 + i * 0.08))
    return card(W, H, t, body)

def languages(t):
    W, H = 880, 176
    body = [section_title(t, "$ git shortlog --languages")]
    x, y, total_w = 36, 72, 808
    colors = [ACCENT, "#f1e05a", "#3178c6", "#8b949e", "#e34c26"]
    cx = x
    for i, (lang, pct) in enumerate(CFG["languages"]):
        w = total_w * pct / 100
        seg = (f'<rect x="{cx}" y="{y}" width="{max(w - 3, 4)}" height="16" rx="4" fill="{colors[i % len(colors)]}">'
               f'<animate attributeName="width" from="0" to="{max(w - 3, 4)}" begin="{0.3 + i * 0.2:.2f}s" dur="0.6s" fill="freeze"/></rect>')
        body.append(seg)
        body.append(fade(text(cx, y + 46, f"{lang} {pct}%", 15, t["muted"]), 0.6 + i * 0.2))
        cx += w
    body.append(fade(text(36, y + 84, "percentuais editáveis em config.json", 13, t["muted"]), 1.4))
    return card(W, H, t, body)

def projects(t):
    W = 880
    bw, bh, gap = 396, 92, 16
    rows = (len(CFG["projects"]) + 1) // 2
    H = 84 + rows * (bh + gap)
    body = [section_title(t, "$ ls ./projects")]
    for i, (name, desc) in enumerate(CFG["projects"]):
        x = 36 + (i % 2) * (bw + gap)
        y = 66 + (i // 2) * (bh + gap)
        # quebra a descrição em até 2 linhas
        words, lines, cur = desc.split(), [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 46:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        inner = (f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" '
                 f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
                 + rect(x + 16, y + 16, 12, ACCENT)
                 + text(x + 38, y + 28, name, 16, t["text"], "700"))
        for j, ln in enumerate(lines[:2]):
            inner += text(x + 16, y + 54 + j * 20, ln, 14, t["muted"])
        body.append(fade(inner, 0.3 + i * 0.15))
    return card(W, H, t, body)

def links(t):
    W, H = 880, 120
    body = [section_title(t, "$ cat ./connect")]
    bw, gap = 196, 12
    for i, (label, handle, _url) in enumerate(CFG["links"]):
        x = 36 + i * (bw + gap)
        chip = (f'<rect x="{x}" y="60" width="{bw}" height="42" rx="8" '
                f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
                + text(x + bw / 2, 80, label, 14, ACCENT, "700", "middle")
                + text(x + bw / 2, 97, handle, 12, t["muted"], "400", "middle"))
        body.append(fade(chip, 0.3 + i * 0.12))
    return card(W, H, t, body)

def footer(t):
    W, H = 880, 84
    body = [fade(text(W / 2, 38, "$ git push origin main", 16, t["text"], "600", "middle"), 0.3),
            fade(text(W / 2, 62, "Everything up-to-date ✓", 14, ACCENT, "400", "middle"), 0.8)]
    return card(W, H, t, body)

CARDS = [("header", header), ("about", about), ("stack", stack),
         ("languages", languages), ("projects", projects),
         ("links", links), ("footer", footer)]

def picture(name, alt, width="100%"):
    return (f'<p align="center"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="profile/cards/{name}-dark.svg">'
            f'<img src="profile/cards/{name}-light.svg" width="{width}" alt="{esc(alt)}">'
            f'</picture></p>')

def main():
    for name, fn in CARDS:
        for theme, t in THEMES.items():
            svg = fn(t)
            path = os.path.join(OUT, f"{name}-{theme}.svg")
            open(path, "w").write(svg)
            print(path, len(svg), "bytes")
    alt = f'{CFG["fullName"]} — {CFG["role"]}, {CFG["location"]}'
    readme = ["<!-- Gerado por render.py. Edite config.json, não este arquivo. -->", ""]
    readme.append(picture("header", alt))
    readme.append(picture("about", "Sobre: " + "; ".join(f"{a}: {b}" for a, b in CFG["about"])))
    readme.append(picture("stack", "Stack: " + ", ".join(CFG["stack"])))
    readme.append(picture("languages", "Linguagens: " + ", ".join(f"{l} {p}%" for l, p in CFG["languages"])))
    readme.append(picture("projects", "Projetos: " + ", ".join(p[0] for p in CFG["projects"])))
    readme.append(picture("links", "Links: " + ", ".join(f"{l} {h}" for l, h, _ in CFG["links"])))
    readme.append(picture("footer", "git push origin main — Everything up-to-date"))
    open(os.path.join(BASE, "README.md"), "w").write("\n\n".join(readme) + "\n")
    # prévia local: abra preview.html no navegador
    imgs = "\n".join(
        f'<img src="profile/cards/{n}-dark.svg" style="width:100%;display:block;margin:12px 0">'
        for n, _ in CARDS)
    open(os.path.join(BASE, "preview.html"), "w").write(
        f'<!doctype html><meta charset="utf-8"><title>Prévia — perfil GitHub</title>'
        f'<body style="background:#010409;margin:0;padding:24px">'
        f'<div style="max-width:880px;margin:auto">{imgs}</div></body>')
    print("README.md e preview.html gerados.")

if __name__ == "__main__":
    main()
