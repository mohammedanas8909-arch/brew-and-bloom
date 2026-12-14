"""Generate the café illustrations in static/images.

Run from the project folder:  python scripts/make_images.py
Replace any generated .svg with your own photo (same file name, or change the
template path) to use real photography.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "static" / "images"
PLATE = "#d9ccb6"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def scene(kind, liquid, foam):
    if kind == "hot":
        return f'''<ellipse cx="200" cy="250" rx="118" ry="16" fill="{PLATE}"/>
<path d="M124 128 L276 128 L264 232 Q262 244 248 244 L152 244 Q138 244 136 232 Z" fill="#fbf8f3" stroke="#3b2a1e" stroke-width="3"/>
<path d="M276 160 Q314 160 310 196 Q306 226 266 218" fill="none" stroke="#3b2a1e" stroke-width="10" stroke-linecap="round"/>
<ellipse cx="200" cy="128" rx="76" ry="13" fill="{liquid}"/>
<ellipse cx="200" cy="128" rx="54" ry="8" fill="{foam}"/>
<path d="M178 96 Q166 76 180 56 T176 18" fill="none" stroke="#b9a88f" stroke-width="6" stroke-linecap="round" opacity=".8"/>
<path d="M214 96 Q202 76 216 56 T212 18" fill="none" stroke="#b9a88f" stroke-width="6" stroke-linecap="round" opacity=".8"/>'''
    if kind == "cold":
        return f'''<ellipse cx="200" cy="262" rx="100" ry="12" fill="{PLATE}"/>
<path d="M136 80 L264 80 L252 250 Q250 258 240 258 L160 258 Q150 258 148 250 Z" fill="#f7fbfd" stroke="#8a7f74" stroke-width="3"/>
<path d="M141 120 L259 120 L250 248 Q249 252 240 252 L160 252 Q151 252 150 248 Z" fill="{liquid}"/>
<rect x="160" y="132" width="34" height="34" rx="6" fill="#fff" opacity=".55" transform="rotate(-8 177 149)"/>
<rect x="206" y="168" width="30" height="30" rx="6" fill="#fff" opacity=".45" transform="rotate(10 221 183)"/>
<path d="M250 76 L292 24" stroke="{foam}" stroke-width="9" stroke-linecap="round"/>'''
    if kind == "pastry":
        return f'''<ellipse cx="200" cy="240" rx="150" ry="22" fill="{PLATE}"/>
<ellipse cx="200" cy="180" rx="100" ry="46" fill="{liquid}"/>
<ellipse cx="120" cy="190" rx="44" ry="26" transform="rotate(-18 120 190)" fill="{liquid}"/>
<ellipse cx="280" cy="190" rx="44" ry="26" transform="rotate(18 280 190)" fill="{liquid}"/>
<path d="M150 170 Q200 140 250 170" fill="none" stroke="{foam}" stroke-width="6" stroke-linecap="round"/>
<path d="M170 200 Q200 180 230 200" fill="none" stroke="{foam}" stroke-width="5" stroke-linecap="round"/>'''
    if kind == "dessert":
        return f'''<ellipse cx="200" cy="250" rx="110" ry="14" fill="{PLATE}"/>
<path d="M120 120 L280 120 L262 240 Q258 250 246 250 L154 250 Q142 250 138 240 Z" fill="#fbf8f3" stroke="#8a7f74" stroke-width="3"/>
<path d="M134 190 L266 190 L258 240 Q255 246 246 246 L154 246 Q145 246 142 240 Z" fill="{liquid}"/>
<path d="M124 150 L276 150 L266 190 L134 190 Z" fill="{foam}"/>
<ellipse cx="200" cy="120" rx="80" ry="12" fill="{foam}"/>
<circle cx="200" cy="104" r="10" fill="#b03a3a"/>'''
    # toast
    return f'''<ellipse cx="200" cy="240" rx="150" ry="22" fill="{PLATE}"/>
<path d="M120 240 L120 120 Q120 70 170 70 L230 70 Q280 70 280 120 L280 240 Z" fill="{liquid}"/>
<path d="M136 240 L136 124 Q136 86 174 86 L226 86 Q264 86 264 124 L264 240 Z" fill="{foam}"/>'''


def write(path, inner, bg, viewbox="0 0 400 300"):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" role="img">'
           f'<rect width="100%" height="100%" fill="{bg}"/>{inner}</svg>')
    path.write_text(svg, encoding="utf-8")


MENU = [
    ("Classic Espresso", "hot", "#3b2a1e", "#8a5a36", "#f5ecdc"),
    ("Ristretto", "hot", "#2a1a10", "#6b4a2e", "#efe3cf"),
    ("Brew & Bloom Latte", "hot", "#c28a4b", "#fbf8f3", "#e8d9bf"),
    ("Cardamom Cortado", "hot", "#9a6a3c", "#e9dcc6", "#f0e4d0"),
    ("Nitro Cold Brew", "cold", "#3b2a1e", "#e8dccb", "#e9e1d3"),
    ("Coconut Cold Brew", "cold", "#b38b5a", "#f4efe4", "#f1e9dc"),
    ("Jasmine Pearl", "hot", "#b7c98a", "#e7efd0", "#eef0e0"),
    ("Masala Chai", "hot", "#b5773f", "#e9cba3", "#f3e6d2"),
    ("Dark Chocolate Mousse", "dessert", "#3b2a1e", "#6b4a2e", "#f5ecdc"),
    ("Almond Croissant", "pastry", "#c9873f", "#e4b56b", "#f5ecdc"),
    ("Sourdough Toast", "toast", "#c28a4b", "#e8c9a0", "#f2e6d4"),
]

GALLERY = [("hot", "#c28a4b", "#fbf8f3", "#e8d9bf"), ("pastry", "#c9873f", "#e4b56b", "#6b7150"),
           ("cold", "#3b2a1e", "#e8dccb", "#a9b08a"), ("dessert", "#3b2a1e", "#6b4a2e", "#c9a27a"),
           ("toast", "#c28a4b", "#e8c9a0", "#8a5a36"), ("hot", "#9a6a3c", "#e9dcc6", "#3b2a1e"),
           ("cold", "#b38b5a", "#f4efe4", "#6b7150"), ("pastry", "#b5773f", "#e9cba3", "#c9a27a")]


def main():
    for name, kind, liquid, foam, bg in MENU:
        write(IMG / "menu" / f"{slug(name)}.svg", scene(kind, liquid, foam), bg)
    write(IMG / "menu" / "placeholder.svg", scene("hot", "#8a7f74", "#d9ccb6"), "#efe6d6")

    hero = (f'<g transform="translate(-30 0)">{scene("hot", "#c28a4b", "#fbf8f3")}</g>'
            f'<g transform="translate(228 168) scale(.4)">{scene("pastry", "#c9873f", "#e4b56b")}</g>')
    write(IMG / "hero.svg", hero, "#e8d9bf")
    write(IMG / "about.svg", scene("hot", "#3b2a1e", "#8a5a36"), "#f0e4d0", "0 0 400 300")

    for i, (kind, liquid, foam, bg) in enumerate(GALLERY, 1):
        write(IMG / "gallery" / f"gallery-{i}.svg", scene(kind, liquid, foam), bg)
    print("Generated images in", IMG)


if __name__ == "__main__":
    main()
