"""Schematic maps of the tropical Pacific: normal conditions, El Niño and La Niña.

The maps are a sketch, not measured data. They show the trade winds, warm and
cold surface water, the Niño 3.4 region and the Atacama.

Usage:
    python -I enso_schema.py <ne_110m_land.geojson> <output_dir> <light|dark> <de|en|es> [suffix]

The land outlines are Natural Earth 1:110m land (public domain):
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson

Output: enso-normal<suffix>.svg, enso-elnino<suffix>.svg, enso-lanina<suffix>.svg
"""

import json
import sys
from pathlib import Path

LAND, OUT, THEME, LANG = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
SUFFIX = sys.argv[5] if len(sys.argv) > 5 else ""

W = 1500
LON0, LON1 = 110.0, 305.0  # 110° E to 55° W, across the date line
LAT0, LAT1 = -36.0, 24.0
S = W / (LON1 - LON0)
H = round((LAT1 - LAT0) * S)

THEMES = {
    "dark": {
        "ocean": "#1b232c",
        "land": "#3b4048",
        "coast": "#59606a",
        "text": "#f4f1ea",
        "muted": "#a9adb3",
        "warm": "#e0583a",
        "cold": "#4a90c2",
        "accent": "#e8a33d",
    },
    "light": {
        "ocean": "#dfe9f2",
        "land": "#f3f1ec",
        "coast": "#8a8a8a",
        "text": "#191919",
        "muted": "#5f6369",
        "warm": "#e0583a",
        "cold": "#3a86c8",
        "accent": "#a8660f",
    },
}
C = THEMES[THEME]

LABELS = {
    "de": {
        "box": "Niño-3.4-Region: hier wird der ONI gemessen",
        "normal": ("kräftige Passatwinde", "warmes Wasser", "kaltes Auftriebswasser"),
        "elnino": (
            "Passate lassen nach",
            "kühler als sonst",
            "warmes Wasser bis vor Ecuador und Peru",
        ),
        "lanina": (
            "noch kräftigere Passatwinde",
            "wärmer als sonst",
            "kälter als sonst, bis weit nach Westen",
        ),
        "australia": "Australien",
        "south_america": "Südamerika",
        "ocean": "Pazifischer Ozean",
        "equator": "Äquator",
        "credit": "Schema · Kartengrundlage: Natural Earth",
    },
    "en": {
        "box": "Niño 3.4 region: where the ONI is measured",
        "normal": ("strong trade winds", "warm water", "cold upwelling water"),
        "elnino": (
            "trade winds weaken",
            "cooler than usual",
            "warm water reaches Ecuador and Peru",
        ),
        "lanina": (
            "even stronger trade winds",
            "warmer than usual",
            "colder than usual, far to the west",
        ),
        "australia": "Australia",
        "south_america": "South America",
        "ocean": "Pacific Ocean",
        "equator": "Equator",
        "credit": "Schematic · Base map: Natural Earth",
    },
    "es": {
        "box": "Región Niño 3.4: aquí se mide el ONI",
        "normal": ("alisios intensos", "agua cálida", "afloramiento de agua fría"),
        "elnino": (
            "los alisios se debilitan",
            "más fría de lo normal",
            "agua cálida hasta Ecuador y Perú",
        ),
        "lanina": (
            "alisios aún más intensos",
            "más cálida de lo normal",
            "más fría de lo normal, hasta muy al oeste",
        ),
        "australia": "Australia",
        "south_america": "Sudamérica",
        "ocean": "Océano Pacífico",
        "equator": "Línea ecuatorial",
        "credit": "Esquema · Mapa base: Natural Earth",
    },
}
L = LABELS[LANG]


def x(lon):
    if lon < 0:
        lon += 360
    return (lon - LON0) * S


def y(lat):
    return (LAT1 - lat) * S


def land_paths():
    data = json.loads(LAND.read_text(encoding="utf-8"))
    paths = []
    for f in data["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            for ring in poly:
                # Americas sit at negative longitudes: shift them east of the date line
                shift = 360 if sum(p[0] for p in ring) / len(ring) < 0 else 0
                lats = [p[1] for p in ring]
                if max(lats) < LAT0 - 5 or min(lats) > LAT1 + 5:
                    continue
                paths.append(
                    "M"
                    + "L".join(
                        f"{(p[0] + shift - LON0) * S:.1f},{(LAT1 - p[1]) * S:.1f}"
                        for p in ring
                    )
                    + "Z"
                )
    return paths


def arrow(x1, y1, x2, y2, width=5):
    return (
        f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{C["text"]}" '
        f'stroke-width="{width}" stroke-linecap="round" marker-end="url(#head)"/>'
    )


def text(xp, yp, s, size=24, colour=None, anchor="start", weight=400, extra=""):
    return (
        f'<text x="{xp:.0f}" y="{yp:.0f}" font-size="{size}" fill="{colour or C["text"]}" '
        f'text-anchor="{anchor}" font-weight="{weight}"{extra}>{s}</text>'
    )


def ellipse(lon, lat, rx, ry, fill, opacity=1, rotate=None):
    cx, cy = x(lon), y(lat)
    rot = f' transform="rotate({rotate} {cx:.0f} {cy:.0f})"' if rotate else ""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx * S:.1f}" ry="{ry * S:.1f}" '
        f'fill="url(#{fill})"{op}{rot}/>'
    )


def gradient(name, colour):
    return (
        f'<radialGradient id="{name}"><stop offset="0" stop-color="{colour}" stop-opacity="0.85"/>'
        f'<stop offset="0.55" stop-color="{colour}" stop-opacity="0.45"/>'
        f'<stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>'
    )


def schema(state):
    t = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            'font-family="system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif">'
        ),
        "<defs>",
        f'<clipPath id="frame"><rect width="{W}" height="{H}"/></clipPath>',
        gradient("warm", C["warm"]),
        gradient("cold", C["cold"]),
        (
            '<marker id="head" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" '
            f'orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{C["text"]}"/></marker>'
        ),
        "</defs>",
        f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{C["ocean"]}"/>',
    ]

    # Water bodies first, so that the coastlines cut them off
    if state == "normal":
        t.append(ellipse(150, 0, 40, 17, "warm"))
        t.append(ellipse(-92, -4, 30, 10, "cold"))
    elif state == "elnino":
        t.append(ellipse(145, 2, 30, 13, "cold", opacity=0.55))
        t.append(ellipse(-128, -2, 55, 7.5, "warm"))
        t.append(ellipse(-80, -8, 13, 4.5, "warm", rotate=50))
    else:
        t.append(ellipse(140, 0, 30, 14, "warm"))
        t.append(ellipse(-135, -1, 62, 8, "cold"))
        t.append(ellipse(-80, -8, 13, 4.5, "cold", rotate=50))

    t.append(
        f'<line x1="0" y1="{y(0):.0f}" x2="{W}" y2="{y(0):.0f}" stroke="{C["muted"]}" '
        'stroke-width="1.5" stroke-dasharray="4 8" opacity="0.7"/>'
    )
    t += [
        f'<path d="{d}" fill="{C["land"]}" stroke="{C["coast"]}" stroke-width="1"/>'
        for d in land_paths()
    ]
    t.append("</g>")

    # Niño 3.4 region: 5° N to 5° S, 170° W to 120° W
    bx0, bx1, by0, by1 = x(-170), x(-120), y(5), y(-5)
    t.append(
        f'<rect x="{bx0:.0f}" y="{by0:.0f}" width="{bx1 - bx0:.0f}" height="{by1 - by0:.0f}" '
        f'fill="none" stroke="{C["accent"]}" stroke-width="3" stroke-dasharray="10 6"/>'
    )
    t.append(text((bx0 + bx1) / 2, by0 - 12, L["box"], 21, C["accent"], "middle", 700))

    # Trade winds along the equator, blowing from east to west
    winds, west, east = L[state]
    rows = [y(13), y(-10)]
    if state == "normal":
        for r in rows:
            t += [arrow(x(-95), r, x(-145), r), arrow(x(-155), r, x(175), r)]
        t.append(text(x(-150), y(13) - 20, winds, 24, anchor="middle", weight=700))
        t.append(text(x(150), y(0) + 6, west, 26, anchor="middle", weight=700))
        t.append(text(x(-100), y(-15), east, 24, anchor="middle", weight=700))
    elif state == "elnino":
        for r in rows:
            t.append(arrow(x(-110), r, x(-130), r, width=4))
        t.append(text(x(-120), y(13) - 20, winds, 24, anchor="middle", weight=700))
        t.append(text(x(152), y(2) + 8, west, 26, anchor="middle", weight=700))
        t.append(text(x(-115), y(-16), east, 24, anchor="middle", weight=700))
    else:
        for r in rows:
            t += [
                arrow(x(-85), r, x(-145), r, width=8),
                arrow(x(-155), r, x(165), r, width=8),
            ]
        t.append(text(x(-150), y(13) - 20, winds, 24, anchor="middle", weight=700))
        t.append(text(x(152), y(0) + 8, west, 26, anchor="middle", weight=700))
        t.append(text(x(-115), y(-16), east, 24, anchor="middle", weight=700))

    # Atacama on the coast of northern Chile
    t.append(
        f'<line x1="{x(-69.6):.0f}" y1="{y(-20):.0f}" x2="{x(-69.6):.0f}" y2="{y(-27.5):.0f}" '
        f'stroke="{C["accent"]}" stroke-width="7" stroke-linecap="round"/>'
    )
    t.append(text(x(-68.4), y(-23) + 8, "Atacama", 22, C["accent"], weight=700))

    t.append(text(x(134), y(-25), L["australia"], 22, C["muted"], "middle"))
    t.append(text(W - 14, y(-8), L["south_america"], 22, C["muted"], "end"))
    t.append(
        text(
            x(-150),
            y(-28),
            L["ocean"],
            26,
            C["muted"],
            "middle",
            extra=' font-style="italic"',
        )
    )
    t.append(text(12, y(0) - 8, L["equator"], 18, C["muted"]))
    t.append(text(x(-120), H - 12, L["credit"], 16, C["muted"], "middle"))
    t.append("</svg>")
    return "\n".join(t) + "\n"


for state in ("normal", "elnino", "lanina"):
    (OUT / f"enso-{state}{SUFFIX}.svg").write_text(
        schema(state), encoding="utf-8", newline="\n"
    )
