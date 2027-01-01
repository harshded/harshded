"""Generate decluttered Light + Dark Neumorphic Liquid Glass SVGs for github.com/harshded.

Typography: Switzer (Helvetica Neue / Swiss Neo-Grotesque family) + Geist Mono, embedded as WOFF2.
3D Animations: True mathematically projected 3D rotating Liquid-Glass Prism (hero) and
3D Animated Undulating Quant Surface Mesh (footer showcase) using pure GitHub-safe SVG SMIL.
"""
from __future__ import annotations

import base64
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS_DIR = Path(
    r"C:\Users\harsh\.gemini\antigravity\brain\b5921960-ba4c-4058-9c83-7f6ce1a42ae7\scratch\fonts"
)
ICONS_JSON = Path(
    r"C:\Users\harsh\.gemini\antigravity\brain\b5921960-ba4c-4058-9c83-7f6ce1a42ae7\scratch\tool_icons.json"
)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def load_font_css() -> str:
    specs = [
        ("Switzer", 700, "switzer-700.woff2"),
        ("Switzer", 500, "switzer-500.woff2"),
        ("GeistMono", 500, "geist-mono-500.woff2"),
    ]
    parts = []
    for fam, wt, fname in specs:
        b64 = base64.b64encode((FONTS_DIR / fname).read_bytes()).decode("ascii")
        parts.append(
            f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:normal;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    parts.append(
        ".h{font-family:'Switzer','Helvetica Neue',Helvetica,-apple-system,sans-serif;font-weight:700}"
        ".b{font-family:'Switzer','Helvetica Neue',Helvetica,-apple-system,sans-serif;font-weight:500}"
        ".m{font-family:'GeistMono',ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:500}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.smil-only{display:none}}"
    )
    return "".join(parts)


THEMES = {
    "light": {
        # Apple Frost-Blue Neumorphic Liquid Glass
        "bg0": "#F4F9FF",
        "bg1": "#E7F1FC",
        "bg2": "#DCE9F8",
        "orb_a": "#60A5FA",
        "orb_a_op": "0.24",
        "orb_b": "#38BDF8",
        "orb_b_op": "0.18",
        "orb_c": "#818CF8",
        "orb_c_op": "0.12",
        "border": "#BDD4EE",
        "border_op": "0.95",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.98",
        "glass_sheen_top": "#FFFFFF",
        "glass_sheen_op": "0.52",
        "neu_hi": "#FFFFFF",
        "neu_hi_op": "0.92",
        "neu_lo": "#97B5D8",
        "neu_lo_op": "0.42",
        "tile_bg0": "#F9FCFF",
        "tile_bg1": "#EAF2FC",
        "tile_stroke": "#FFFFFF",
        "tile_stroke_op": "0.9",
        "title": "#141821",
        "body": "#3D4859",
        "muted": "#5E6D82",
        "primary": "#0071E3",
        "primary_fg": "#FFFFFF",
        "pill2_bg": "#FFFFFF",
        "pill2_op": "0.85",
        "pill2_fg": "#141821",
        "pill2_stroke": "#BFD4EC",
        "status_dot": "#10B981",
        "icon_fg": "#162032",
        "accents": ["#0071E3", "#0D9488", "#4F46E5", "#D97706"],
        "prism_faces": [
            ("#38BDF8", "0.28"),
            ("#2563EB", "0.24"),
            ("#6366F1", "0.22"),
            ("#0EA5E9", "0.26"),
            ("#0071E3", "0.30"),
            ("#14B8A6", "0.22"),
        ],
        "prism_edge": "#0071E3",
        "mesh_cols": ["#0071E3", "#0EA5E9", "#0D9488", "#4F46E5", "#2563EB"],
    },
    "dark": {
        # Multicolour Midnight Neumorphic Liquid Glass (Avinash-inspired vibrancy, original liquid-glass depth)
        "bg0": "#151A3E",
        "bg1": "#0B0F26",
        "bg2": "#050712",
        "orb_a": "#38BDF8",
        "orb_a_op": "0.22",
        "orb_b": "#8B5CF6",
        "orb_b_op": "0.24",
        "orb_c": "#34D399",
        "orb_c_op": "0.14",
        "border": "#FFFFFF",
        "border_op": "0.15",
        "top_rim": "#E0F2FE",
        "top_rim_op": "0.38",
        "glass_sheen_top": "#FFFFFF",
        "glass_sheen_op": "0.09",
        "neu_hi": "#7DD3FC",
        "neu_hi_op": "0.16",
        "neu_lo": "#02030A",
        "neu_lo_op": "0.78",
        "tile_bg0": "#1A224B",
        "tile_bg1": "#0F1430",
        "tile_stroke": "#FFFFFF",
        "tile_stroke_op": "0.16",
        "title": "#F8FAFC",
        "body": "#C7D2E6",
        "muted": "#8FA0BF",
        "primary": "#38BDF8",
        "primary_fg": "#050B16",
        "pill2_bg": "#FFFFFF",
        "pill2_op": "0.08",
        "pill2_fg": "#F1F5F9",
        "pill2_stroke": "#FFFFFF",
        "status_dot": "#34D399",
        "icon_fg": "#F1F5F9",
        "accents": ["#38BDF8", "#34D399", "#A78BFA", "#FB923C"],
        "prism_faces": [
            ("#38BDF8", "0.28"),
            ("#8B5CF6", "0.28"),
            ("#34D399", "0.24"),
            ("#F472B6", "0.22"),
            ("#60A5FA", "0.26"),
            ("#FB923C", "0.22"),
        ],
        "prism_edge": "#E0F2FE",
        "mesh_cols": ["#38BDF8", "#34D399", "#8B5CF6", "#F472B6", "#FB923C"],
    },
}


def base_defs(w: int, h: int, rx: int, t: dict) -> str:
    return (
        f'<linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="52%" stop-color="{t["bg1"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="tileBg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["tile_bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["tile_bg1"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="glassSheen" x1="0" y1="0" x2="0.4" y2="1">'
        f'<stop offset="0%" stop-color="{t["glass_sheen_top"]}" stop-opacity="{t["glass_sheen_op"]}"/>'
        f'<stop offset="45%" stop-color="{t["glass_sheen_top"]}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{t["glass_sheen_top"]}" stop-opacity="0.03"/>'
        f"</linearGradient>"
        f'<linearGradient id="topRim" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["top_rim"]}" stop-opacity="0"/>'
        f'<stop offset="20%" stop-color="{t["top_rim"]}" stop-opacity="{t["top_rim_op"]}"/>'
        f'<stop offset="80%" stop-color="{t["top_rim"]}" stop-opacity="{t["top_rim_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["top_rim"]}" stop-opacity="0"/>'
        f"</linearGradient>"
        f'<radialGradient id="orbA" cx="12%" cy="10%" r="54%">'
        f'<stop offset="0%" stop-color="{t["orb_a"]}" stop-opacity="{t["orb_a_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb_a"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="orbB" cx="88%" cy="22%" r="52%">'
        f'<stop offset="0%" stop-color="{t["orb_b"]}" stop-opacity="{t["orb_b_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb_b"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="orbC" cx="72%" cy="92%" r="48%">'
        f'<stop offset="0%" stop-color="{t["orb_c"]}" stop-opacity="{t["orb_c_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb_c"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        # Neumorphic soft dual-bevel shadow filter
        f'<filter id="neu" x="-15%" y="-15%" width="130%" height="135%">'
        f'<feDropShadow dx="4" dy="6" stdDeviation="6" flood-color="{t["neu_lo"]}" flood-opacity="{t["neu_lo_op"]}"/>'
        f'<feDropShadow dx="-2" dy="-2" stdDeviation="3" flood-color="{t["neu_hi"]}" flood-opacity="{t["neu_hi_op"]}"/>'
        f"</filter>"
        f'<clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}"/></clipPath>'
    )


def wrap_svg(
    w: int,
    h: int,
    label: str,
    extra_defs: str,
    body: str,
    font_css: str,
    t: dict,
    rx: int = 24,
) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(label)}">'
        f"<style>{font_css}</style>"
        f"<defs>{base_defs(w, h, rx, t)}{extra_defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#cardBg)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#orbA)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#orbB)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#orbC)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glassSheen)"/>'
        f"{body}"
        f"</g>"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" '
        f'fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.6"/>'
        f'<line x1="{rx}" y1="1.8" x2="{w - rx}" y2="1.8" stroke="url(#topRim)" stroke-width="1.8"/>'
        f"</svg>"
    )


def build_3d_rotating_prism(cx: float, cy: float, size: float, t: dict) -> str:
    """Mathematically projected 3D rotating Liquid-Glass Cube + inner glowing Octahedron in SMIL."""
    n_frames = 36
    # Cube vertices (-1..1) and 6 faces
    cube_v = [
        (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
        (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
    ]
    cube_faces = [
        (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4),
        (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4),
    ]
    # Inner octahedron vertices
    oct_v = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    oct_edges = [
        (0, 2), (0, 3), (0, 4), (0, 5),
        (1, 2), (1, 3), (1, 4), (1, 5),
        (2, 4), (4, 3), (3, 5), (5, 2),
    ]

    def project(pt: tuple[float, float, float], ay: float, ax: float, scale: float) -> tuple[float, float, float]:
        x, y, z = pt
        # Rotate Y
        cy_, sy_ = math.cos(ay), math.sin(ay)
        x1 = x * cy_ + z * sy_
        z1 = -x * sy_ + z * cy_
        # Rotate X
        cx_, sx_ = math.cos(ax), math.sin(ax)
        y2 = y * cx_ - z1 * sx_
        z2 = y * sx_ + z1 * cx_
        # Perspective projection
        dist = 4.6
        p = dist / (dist - z2)
        return cx + x1 * scale * p, cy + y2 * scale * p, z2

    face_anim_pts: list[list[str]] = [[] for _ in cube_faces]
    oct_anim_d: list[str] = []
    vertex_coords: list[list[tuple[float, float]]] = [[] for _ in range(len(cube_v))]

    for k in range(n_frames + 1):
        frac = k / n_frames
        ay = frac * 2 * math.pi
        ax = 0.56 + 0.24 * math.sin(frac * 2 * math.pi)
        proj = [project(v, ay, ax, size) for v in cube_v]
        for vi, (px, py, _) in enumerate(proj):
            vertex_coords[vi].append((px, py))
        for fi, face in enumerate(cube_faces):
            pts = " ".join(f"{proj[idx][0]:.1f},{proj[idx][1]:.1f}" for idx in face)
            face_anim_pts[fi].append(pts)

        # Inner counter-rotating octahedron
        op = [project(v, -ay * 1.0, ax + 0.4, size * 0.62) for v in oct_v]
        segs = " ".join(
            f"M{op[a][0]:.1f},{op[a][1]:.1f}L{op[b][0]:.1f},{op[b][1]:.1f}"
            for a, b in oct_edges
        )
        oct_anim_d.append(segs)

    dur = "14s"
    out = [
        # Soft floating ambient floor shadow beneath 3D cube
        f'<ellipse cx="{cx}" cy="{cy + size * 1.65:.1f}" rx="{size * 1.05:.1f}" ry="14" '
        f'fill="{t["neu_lo"]}" fill-opacity="{0.36 if t["neu_lo"] == "#02030A" else 0.22}">'
        f'<animate attributeName="rx" values="{size * 1.05:.1f};{size * 0.90:.1f};{size * 1.05:.1f}" dur="4.5s" repeatCount="indefinite"/>'
        f"</ellipse>",
        # Subtle outer orbital ring around the 3D prism
        f'<ellipse cx="{cx}" cy="{cy}" rx="{size * 1.72:.1f}" ry="{size * 0.56:.1f}" '
        f'fill="none" stroke="{t["prism_edge"]}" stroke-opacity="0.22" stroke-width="1.3" '
        f'transform="rotate(-22 {cx} {cy})"/>',
    ]

    # Floating levitation wrapper
    out.append('<g>')
    out.append(
        '<animateTransform attributeName="transform" type="translate" '
        'values="0,-6;0,7;0,-6" dur="4.5s" repeatCount="indefinite" '
        'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>'
    )

    # Inner glowing octahedron wireframe
    out.append(
        f'<path d="{oct_anim_d[0]}" fill="none" stroke="{t["accents"][1]}" stroke-opacity="0.85" '
        f'stroke-width="2" stroke-linecap="round">'
        f'<animate attributeName="d" values="{";".join(oct_anim_d)}" dur="{dur}" repeatCount="indefinite"/>'
        f"</path>"
    )

    # 6 translucent multicolor liquid-glass cube faces
    for fi, pts_list in enumerate(face_anim_pts):
        fcol, fop = t["prism_faces"][fi % len(t["prism_faces"])]
        out.append(
            f'<polygon points="{pts_list[0]}" fill="{fcol}" fill-opacity="{fop}" '
            f'stroke="{t["prism_edge"]}" stroke-opacity="0.58" stroke-width="1.4" stroke-linejoin="round">'
            f'<animate attributeName="points" values="{";".join(pts_list)}" dur="{dur}" repeatCount="indefinite"/>'
            f"</polygon>"
        )

    # Luminous corner nodes on 4 alternating cube vertices
    for idx_v, col in zip((0, 2, 5, 7), t["accents"]):
        xs = ";".join(f"{x:.1f}" for x, _ in vertex_coords[idx_v])
        ys = ";".join(f"{y:.1f}" for _, y in vertex_coords[idx_v])
        out.append(
            f'<circle cx="{vertex_coords[idx_v][0][0]:.1f}" cy="{vertex_coords[idx_v][0][1]:.1f}" r="4.2" fill="{col}">'
            f'<animate attributeName="cx" values="{xs}" dur="{dur}" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{ys}" dur="{dur}" repeatCount="indefinite"/>'
            f"</circle>"
        )

    out.append("</g>")
    return "".join(out)


def build_hero(t: dict, mode: str, font_css: str) -> str:
    w, h = 1200, 396
    extra_defs = (
        f'<linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["title"]}"/>'
        f'<stop offset="48%" stop-color="{t["title"]}"/>'
        f'<stop offset="68%" stop-color="{t["accents"][0]}"/>'
        f'<stop offset="100%" stop-color="{t["accents"][2]}"/>'
        f"</linearGradient>"
    )
    pill2_op = "0.18" if mode == "dark" else "0.95"
    body = (
        # Drifting subtle liquid glass glow
        f'<ellipse cx="260" cy="40" rx="340" ry="150" fill="{t["orb_a"]}" fill-opacity="{t["orb_a_op"]}">'
        f'<animate attributeName="cx" values="220;420;220" dur="12s" repeatCount="indefinite"/>'
        f"</ellipse>"
        # Clean Status Pill (BIG readable 16.5px text!)
        f'<g transform="translate(56, 44)" filter="url(#neu)">'
        f'<rect width="582" height="44" rx="22" fill="url(#tileBg)" '
        f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.3"/>'
        f'<circle cx="24" cy="22" r="5.5" fill="{t["status_dot"]}">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<circle cx="24" cy="22" r="5.5" fill="none" stroke="{t["status_dot"]}" stroke-width="1.6" class="smil-only">'
        f'<animate attributeName="r" values="5.5;13" dur="2.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.75;0" dur="2.2s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<text x="42" y="28" class="b" font-size="16.5" fill="{t["title"]}">'
        f"Open to analyst roles and learning opportunities · Anywhere</text>"
        f"</g>"
        # Large Bold Swiss Display Name (76px!)
        f'<text x="54" y="176" class="h" font-size="76" letter-spacing="-2.6" fill="url(#nameGrad)">Harshad Malgonde</text>'
        # Large Clean Role Subtitle (26px, 2 airy lines)
        f'<text x="56" y="228" class="b" font-size="26" fill="{t["body"]}" letter-spacing="-0.4">'
        f'Business Analytics <tspan fill="{t["accents"][0]}">/</tspan> Financial &amp; Quant Analytics'
        f"</text>"
        f'<text x="56" y="264" class="b" font-size="26" fill="{t["body"]}" letter-spacing="-0.4">'
        f'Power BI Engineering <tspan fill="{t["accents"][1]}">/</tspan> Applied ML'
        f"</text>"
        # Clean Minimal Bottom Pills (only 2 pills — zero clutter!)
        f'<g transform="translate(56, 306)">'
        f'<rect width="152" height="46" rx="23" fill="{t["primary"]}"/>'
        f'<text x="76" y="29" text-anchor="middle" class="m" font-size="17" fill="{t["primary_fg"]}">@harshded</text>'
        f'<rect x="168" width="248" height="46" rx="23" fill="{t["pill2_bg"]}" fill-opacity="{t["pill2_op"]}" '
        f'stroke="{t["pill2_stroke"]}" stroke-opacity="{pill2_op}" stroke-width="1.3"/>'
        f'<text x="292" y="29" text-anchor="middle" class="b" font-size="17" fill="{t["pill2_fg"]}">14 Live Interactive Apps</text>'
        f"</g>"
        # True 3D Animated Rotating Liquid-Glass Prism on right
        + build_3d_rotating_prism(995, 194, 78, t)
    )
    return wrap_svg(
        w,
        h,
        "Harshad Malgonde. Business Analytics, Financial and Quantitative Analytics, Power BI Engineering. Open to analyst roles and learning opportunities, anywhere.",
        extra_defs,
        body,
        font_css,
        t,
        rx=24,
    )


def build_about(t: dict, font_css: str) -> str:
    w, h = 1200, 316
    stats = [
        ("5 days early", "Telecom BI redesign · AAITCS", t["accents"][0]),
        ("7 MIS suites", "Excel + Streamlit · 3 RMs", t["accents"][1]),
        ("3 D3 visuals", "Custom Power BI · TypeScript", t["accents"][2]),
    ]
    tiles = []
    for idx, (num, sub, col) in enumerate(stats):
        x = 48 + idx * 374
        tiles.append(
            f'<g transform="translate({x}, 158)" filter="url(#neu)">'
            f'<rect width="356" height="114" rx="18" fill="url(#tileBg)" '
            f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.3"/>'
            f'<rect x="22" y="18" width="34" height="4.5" rx="2.25" fill="{col}"/>'
            f'<text x="22" y="64" class="h" font-size="38" letter-spacing="-1.1" fill="{col}">{esc(num)}</text>'
            f'<text x="22" y="94" class="b" font-size="17.5" fill="{t["body"]}">{esc(sub)}</text>'
            f"</g>"
        )

    body = (
        f'<text x="48" y="68" class="h" font-size="38" letter-spacing="-1.1" fill="{t["title"]}">'
        f"I turn complex data into decisions people can act on.</text>"
        f'<text x="48" y="114" class="b" font-size="21" fill="{t["body"]}">'
        f"MBA in Business Analytics (MIT-WPU) · Reproducible Python, Power BI, SQL, R &amp; AWS workflows."
        f"</text>"
        + "".join(tiles)
    )
    return wrap_svg(
        w,
        h,
        "I turn complex data into decisions people can act on. 5 days early telecom Power BI redesign, 7 MIS workflows, 3 custom TypeScript D3.js v7 Power BI visuals.",
        "",
        body,
        font_css,
        t,
        rx=24,
    )


def build_link_card(title: str, sub: str, icon_d: str, accent: str, t: dict, font_css: str) -> str:
    w, h = 388, 92
    body = (
        f'<g filter="url(#neu)">'
        f'<rect x="18" y="18" width="56" height="56" rx="16" fill="url(#tileBg)" '
        f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.2"/>'
        f"</g>"
        f'<g transform="translate(34, 34)"><path d="{icon_d}" fill="none" stroke="{accent}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>'
        f'<text x="90" y="44" class="h" font-size="22" letter-spacing="-0.5" fill="{t["title"]}">{esc(title)}</text>'
        f'<text x="90" y="68" class="m" font-size="14" fill="{t["muted"]}">{esc(sub)}</text>'
        f'<text x="360" y="54" text-anchor="end" class="h" font-size="22" fill="{accent}">&#8599;</text>'
    )
    return wrap_svg(w, h, f"{title}: {sub}", "", body, font_css, t, rx=20)


PROJECTS = [
    {
        "slug": "project-1",
        "tag": "Python · Quant",
        "title": "Quant Finance Suite",
        "desc1": "21-year Nifty 50 + Gold Markowitz Frontier,",
        "desc2": "3 CAPM/WACC valuations & 5-year DCF grid.",
        "metric": "−31.6%",
        "sub": "risk at 37.5 / 62.5 GMV",
        "accent_idx": 0,
        "delay": "0s",
    },
    {
        "slug": "project-2",
        "tag": "Python · CMIE",
        "title": "MOFSL vs. Geojit",
        "desc1": "8-year (FY17–FY24) equity benchmarking,",
        "desc2": "DuPont ROE/ROA & bear-market stress test.",
        "metric": "28.55%",
        "sub": "CAGR vs. 21.38% peer",
        "accent_idx": 1,
        "delay": "1.2s",
    },
    {
        "slug": "project-3",
        "tag": "AWS · Power BI",
        "title": "Smart Fleet Analytics",
        "desc1": "4-layer AWS pipeline (S3, Glue, Athena, RDS)",
        "desc2": "with Haversine geospatial SQL joins.",
        "metric": "13.9M",
        "sub": "GPS rows · 42 GB Parquet",
        "accent_idx": 2,
        "delay": "2.4s",
    },
    {
        "slug": "project-4",
        "tag": "TypeScript · D3.js",
        "title": "Telecom BI & Visuals",
        "desc1": "Star-schema Power BI redesign delivered",
        "desc2": "5 days early + 3 custom pbiviz visuals.",
        "metric": "3 visuals",
        "sub": "Bullet, Date & Toggle",
        "accent_idx": 3,
        "delay": "3.6s",
    },
]


def build_project_card(p: dict, t: dict, font_css: str) -> str:
    w, h = 588, 250
    col = t["accents"][p["accent_idx"]]
    extra_defs = (
        f'<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{col}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{col}" stop-opacity="0.85"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
        f"</linearGradient>"
    )
    body = (
        # Subtle top-edge multicolor light sweep
        f'<rect x="-220" y="0" width="220" height="3" fill="url(#sweep)" class="smil-only">'
        f'<animate attributeName="x" values="-220;760" dur="5.2s" begin="{p["delay"]}" repeatCount="indefinite"/>'
        f"</rect>"
        # Title + Clean Pill Tag
        f'<text x="32" y="56" class="h" font-size="30" letter-spacing="-0.8" fill="{t["title"]}">{esc(p["title"])}</text>'
        f'<rect x="418" y="30" width="140" height="32" rx="16" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>'
        f'<text x="488" y="51" text-anchor="middle" class="m" font-size="13" fill="{col}">{esc(p["tag"])}</text>'
        # Large legible 2-line description (18.5px!)
        f'<text x="32" y="98" class="b" font-size="18.5" fill="{t["body"]}">{esc(p["desc1"])}</text>'
        f'<text x="32" y="124" class="b" font-size="18.5" fill="{t["body"]}">{esc(p["desc2"])}</text>'
        # Neumorphic Liquid-Glass Bottom Stat Bar
        f'<g filter="url(#neu)">'
        f'<rect x="28" y="150" width="532" height="72" rx="16" fill="url(#tileBg)" '
        f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.2"/>'
        f"</g>"
        f'<text x="48" y="198" class="h" font-size="36" letter-spacing="-1.0" fill="{col}">{esc(p["metric"])}</text>'
        f'<text x="540" y="194" text-anchor="end" class="b" font-size="17" fill="{t["muted"]}">{esc(p["sub"])}</text>'
    )
    return wrap_svg(
        w,
        h,
        f"{p['title']}: {p['desc1']} {p['desc2']} {p['metric']} {p['sub']}.",
        extra_defs,
        body,
        font_css,
        t,
        rx=22,
    )


def build_action_btn(kind: str, t: dict, font_css: str) -> str:
    w, h = 290, 62
    if kind == "site":
        extra_defs = (
            f'<linearGradient id="btnG" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{t["accents"][0]}"/>'
            f'<stop offset="100%" stop-color="{t["accents"][2] if t["primary"] == "#38BDF8" else "#005BB5"}"/>'
            f"</linearGradient>"
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="Open live site">'
            f"<style>{font_css}</style>"
            f"<defs>{extra_defs}</defs>"
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17" fill="url(#btnG)"/>'
            f'<line x1="20" y1="2.2" x2="{w - 20}" y2="2.2" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1.5"/>'
            f'<text x="{w // 2}" y="38" text-anchor="middle" class="h" font-size="19" letter-spacing="-0.2" fill="#FFFFFF">Open site  &#8599;</text>'
            f"</svg>"
        )
    body = f'<text x="{w // 2}" y="38" text-anchor="middle" class="h" font-size="19" letter-spacing="-0.2" fill="{t["title"]}">Open repo  &#8599;</text>'
    return wrap_svg(w, h, "Open repository", "", body, font_css, t, rx=17)


def build_tools(icons: list[list[str]], t: dict, font_css: str) -> str:
    w, h = 1200, 294
    cells = []
    cols = 8
    col_w = (w - 56) / cols
    for idx, (path_d, name) in enumerate(icons[:16]):
        row, col = divmod(idx, cols)
        cx = 28 + col * col_w + col_w / 2
        cy = 28 + row * 126
        tx = cx - 62
        accent = t["accents"][(col // 2) % len(t["accents"])]
        cells.append(
            f'<g transform="translate({tx:.1f}, {cy:.1f})" filter="url(#neu)">'
            f'<rect width="124" height="108" rx="20" fill="url(#tileBg)" '
            f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.2"/>'
            f'<rect x="44" y="6" width="36" height="3" rx="1.5" fill="{accent}" fill-opacity="0.75"/>'
            f'<path transform="translate(41, 22) scale(1.75)" d="{path_d}" fill="{t["icon_fg"]}"/>'
            f'<text x="62" y="92" text-anchor="middle" class="b" font-size="15.5" fill="{t["body"]}">{esc(name)}</text>'
            f"</g>"
        )
    return wrap_svg(
        w,
        h,
        "Tools: " + ", ".join(n for _, n in icons[:16]),
        "",
        "".join(cells),
        font_css,
        t,
        rx=24,
    )


def build_3d_quant_wave_footer(t: dict, font_css: str) -> str:
    """Brand-new 3D Animated Perspective Quant Wave Surface + Clean Closing CTA."""
    w, h = 1200, 276
    # Generate 18-frame true 3D perspective undulating ribbon surface (7 ribbons x 24 pts)
    n_frames = 20
    rows = 6
    cols = 22
    ribbon_paths: list[list[str]] = [[] for _ in range(rows)]

    for f in range(n_frames + 1):
        phase = (f / n_frames) * 2 * math.pi
        for r in range(rows):
            z_norm = r / (rows - 1)  # 0=back, 1=front
            pts = []
            for c in range(cols):
                x_norm = c / (cols - 1)
                # 3D wave height function (finance / signal harmonic)
                yv = (
                    math.sin(x_norm * 5.2 - phase + z_norm * 1.4) * 16.0
                    + math.cos(x_norm * 2.6 + phase - z_norm * 2.1) * 9.0
                )
                # Perspective projection across full card width
                persp = 0.72 + 0.34 * z_norm
                sx = 600 + (x_norm - 0.5) * 1180 * persp
                sy = 148 + z_norm * 78 + yv * persp
                pts.append((sx, sy))
            d_str = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(
                f"L{px:.1f},{py:.1f}" for px, py in pts[1:]
            )
            ribbon_paths[r].append(d_str)

    ribbons_svg = []
    for r, paths in enumerate(ribbon_paths):
        col = t["mesh_cols"][r % len(t["mesh_cols"])]
        op = 0.28 + 0.12 * r
        sw = 1.6 + 0.28 * r
        ribbons_svg.append(
            f'<path d="{paths[0]}" fill="none" stroke="{col}" stroke-opacity="{op:.2f}" '
            f'stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round">'
            f'<animate attributeName="d" values="{";".join(paths)}" dur="7.5s" repeatCount="indefinite"/>'
            f"</path>"
        )

    body = (
        "".join(ribbons_svg)
        + f'<text x="600" y="76" text-anchor="middle" class="h" font-size="34" letter-spacing="-0.9" fill="{t["title"]}">'
        + "Have a data problem worth solving?</text>"
        + f'<text x="600" y="114" text-anchor="middle" class="b" font-size="20" fill="{t["body"]}">'
        + "Open to Business Analyst, Data Analyst, BI &amp; Financial Analytics roles — anywhere.</text>"
    )
    return wrap_svg(
        w,
        h,
        "Have a data problem worth solving? Open to Business Analyst, Data Analyst, BI and Financial Analytics roles anywhere.",
        "",
        body,
        font_css,
        t,
        rx=24,
    )


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    font_css = load_font_css()
    icons = json.loads(ICONS_JSON.read_text(encoding="utf-8"))

    link_specs = [
        (
            "link-portfolio",
            "Portfolio",
            "harshded.github.io",
            "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20ZM2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10Z",
            0,
        ),
        (
            "link-linkedin",
            "LinkedIn",
            "in/harshad-malgonde",
            "M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6ZM2 9h4v12H2ZM4 4a2 2 0 1 1 0 4 2 2 0 0 1 0-4Z",
            1,
        ),
        (
            "link-email",
            "Email",
            "harshad.malgonde@gmail.com",
            "M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Zm18 2-10 7L2 6",
            2,
        ),
    ]

    written = 0
    for mode, t in THEMES.items():
        outputs = {
            f"hero-{mode}.svg": build_hero(t, mode, font_css),
            f"about-{mode}.svg": build_about(t, font_css),
            f"btn-repo-{mode}.svg": build_action_btn("repo", t, font_css),
            f"btn-site-{mode}.svg": build_action_btn("site", t, font_css),
            f"tools-{mode}.svg": build_tools(icons, t, font_css),
            f"footer-3d-{mode}.svg": build_3d_quant_wave_footer(t, font_css),
        }
        for slug, title, sub, path_d, ai in link_specs:
            outputs[f"{slug}-{mode}.svg"] = build_link_card(
                title, sub, path_d, t["accents"][ai], t, font_css
            )
        for p in PROJECTS:
            outputs[f"{p['slug']}-{mode}.svg"] = build_project_card(p, t, font_css)
        for fname, content in outputs.items():
            (ASSETS / fname).write_text(content, encoding="utf-8")
            written += 1

    print(f"Generated {written} decluttered Neumorphic Liquid-Glass SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
