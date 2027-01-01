"""Generate Light (Drafting Ledger Cobalt) & Dark (Brushed Gunmetal Metallic) static SVGs.

Follows tactile-glass-ui strictly:
- Approved non-banned typography: Sora (600/700 display) + Archivo (500/600 body), embedded WOFF2.
- Two distinct material layers (never mixed on one element):
  * Base layer = top-left-lit Neumorphism (same base color, light top-left + base-tinted bottom-right shadow).
  * Floating layer = Liquid Glass (ONLY 1 floating proof ledger over engraved ledger lines in Hero).
- Zero purple-blue gradients, zero gradient headline text, zero glowing blobs, zero neon-on-near-black,
  zero banned badges/fake 3D hero shapes, and WCAG AA/AAA (>= 6.5:1) contrast on every text & CTA.
"""
from __future__ import annotations

import base64
import html
import json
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
        ("Sora", 700, "sora-700.woff2"),
        ("Sora", 600, "sora-600.woff2"),
        ("Archivo", 600, "archivo-600.woff2"),
        ("Archivo", 500, "archivo-500.woff2"),
    ]
    rules = []
    for fam, wt, fn in specs:
        b64 = base64.b64encode((FONTS_DIR / fn).read_bytes()).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:normal;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    rules.append(
        ".d{font-family:'Sora',sans-serif;font-weight:700;font-variant-numeric:tabular-nums}"
        ".d6{font-family:'Sora',sans-serif;font-weight:600;font-variant-numeric:tabular-nums}"
        ".b6{font-family:'Archivo',sans-serif;font-weight:600;font-variant-numeric:tabular-nums}"
        ".b{font-family:'Archivo',sans-serif;font-weight:500;font-variant-numeric:tabular-nums}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.motion{display:none}}"
    )
    return "".join(rules)


THEMES = {
    "light": {
        # 5-Hex Financial Ledger & Prussian Cobalt
        "base": "#EBF0F6",
        "raised0": "#EEF3F9",
        "raised1": "#E6ECF4",
        "recessed": "#E1E8F1",
        "hi": "#FFFFFF",
        "hi_op": "0.94",
        "lo": "#BAC8DA",
        "lo_op": "0.78",
        "edge": "#D0DCEB",
        "edge_op": "0.95",
        "top_bevel": "#FFFFFF",
        "top_bevel_op": "0.95",
        "ink": "#0F172A",
        "muted": "#475467",
        "accent": "#0F4C81",
        "accent_ink": "#FFFFFF",
        "status": "#0F766E",
        "rule": "#0F4C81",
        "rule_op": "0.09",
        # Floating Liquid Glass sheet (ONLY used for Hero floating ledger)
        "glass_fill0": "#FFFFFF",
        "glass_fill1": "#F4F8FD",
        "glass_op0": "0.74",
        "glass_op1": "0.58",
        "glass_rim": "#FFFFFF",
        "glass_rim_op": "0.98",
        "glass_border": "#B8CAE0",
        "icon_fg": "#0F172A",
        "metallic_sheen": False,
    },
    "dark": {
        # 5-Hex Brushed Gunmetal Titanium & Metallic Champagne-Gold
        "base": "#16181D",
        "raised0": "#20232B",
        "raised1": "#14161B",
        "recessed": "#111317",
        "hi": "#343946",
        "hi_op": "0.82",
        "lo": "#07080B",
        "lo_op": "0.88",
        "edge": "#2B303B",
        "edge_op": "0.95",
        "top_bevel": "#525A6D",
        "top_bevel_op": "0.55",
        "ink": "#F4F5F7",
        "muted": "#A0A7B4",
        "accent": "#D8C29D",
        "accent_ink": "#12110E",
        "status": "#34D399",
        "rule": "#D8C29D",
        "rule_op": "0.10",
        # Floating Smoked Crystal Liquid Glass sheet (Hero floating ledger)
        "glass_fill0": "#272B35",
        "glass_fill1": "#191C23",
        "glass_op0": "0.78",
        "glass_op1": "0.62",
        "glass_rim": "#E6EAF2",
        "glass_rim_op": "0.34",
        "glass_border": "#464D5E",
        "icon_fg": "#E6E9EF",
        "metallic_sheen": True,
    },
}


def neu_defs(w: int, h: int, rx: int, t: dict) -> str:
    # Subtle brushed diagonal metal sheen ONLY in Dark Metallic theme (no purple/blue, no glowing blobs)
    brushed = ""
    if t["metallic_sheen"]:
        brushed = (
            '<linearGradient id="metalGrain" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.065"/>'
            '<stop offset="32%" stop-color="#FFFFFF" stop-opacity="0.01"/>'
            '<stop offset="54%" stop-color="#D8C29D" stop-opacity="0.045"/>'
            '<stop offset="78%" stop-color="#000000" stop-opacity="0.04"/>'
            '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.035"/>'
            "</linearGradient>"
            '<pattern id="brushLines" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">'
            '<line x1="0" y1="0" x2="0" y2="8" stroke="#FFFFFF" stroke-opacity="0.025" stroke-width="1"/>'
            "</pattern>"
        )
    return (
        f'<linearGradient id="surf" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["raised0"]}"/>'
        f'<stop offset="100%" stop-color="{t["raised1"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="topBevel" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["top_bevel"]}" stop-opacity="0"/>'
        f'<stop offset="12%" stop-color="{t["top_bevel"]}" stop-opacity="{t["top_bevel_op"]}"/>'
        f'<stop offset="88%" stop-color="{t["top_bevel"]}" stop-opacity="{t["top_bevel_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["top_bevel"]}" stop-opacity="0"/>'
        f"</linearGradient>"
        # True top-left key light neumorphic raised shadow
        f'<filter id="raised" x="-12%" y="-12%" width="128%" height="130%">'
        f'<feDropShadow dx="5" dy="6" stdDeviation="6" flood-color="{t["lo"]}" flood-opacity="{t["lo_op"]}"/>'
        f'<feDropShadow dx="-4" dy="-4" stdDeviation="5" flood-color="{t["hi"]}" flood-opacity="{t["hi_op"]}"/>'
        f"</filter>"
        # Subtle recessed groove shadow for tabular metric wells
        f'<linearGradient id="wellG" x1="0" y1="0" x2="0.2" y2="1">'
        f'<stop offset="0%" stop-color="{t["lo"]}" stop-opacity="0.26"/>'
        f'<stop offset="100%" stop-color="{t["hi"]}" stop-opacity="0.06"/>'
        f"</linearGradient>"
        f'<clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}"/></clipPath>'
        f"{brushed}"
    )


def wrap_neu(
    w: int,
    h: int,
    label: str,
    extra_defs: str,
    body: str,
    font_css: str,
    t: dict,
    rx: int = 22,
) -> str:
    metal_overlay = (
        f'<rect width="{w}" height="{h}" fill="url(#metalGrain)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#brushLines)"/>'
        if t["metallic_sheen"]
        else ""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(label)}">'
        f"<style>{font_css}</style>"
        f"<defs>{neu_defs(w, h, rx, t)}{extra_defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#surf)"/>'
        f"{metal_overlay}"
        f"{body}"
        f"</g>"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" '
        f'fill="none" stroke="{t["edge"]}" stroke-opacity="{t["edge_op"]}" stroke-width="1.5"/>'
        f'<line x1="{rx}" y1="1.8" x2="{w - rx}" y2="1.8" stroke="url(#topBevel)" stroke-width="1.6"/>'
        f"</svg>"
    )


def build_hero(t: dict, font_css: str) -> str:
    """Asymmetric Financial-Ledger Hero: Base Neumorphism + 1 Floating Liquid-Glass Proof Sheet."""
    w, h = 1200, 386
    # Engraved architectural drafting lines & subtle calibration curve strictly clipped INSIDE the glass pane
    ledger_lines = []
    for y_pos in range(62, 340, 28):
        ledger_lines.append(
            f'<line x1="756" y1="{y_pos}" x2="1136" y2="{y_pos}" '
            f'stroke="{t["rule"]}" stroke-opacity="{t["rule_op"]}" stroke-width="1"/>'
        )
    for x_pos in range(790, 1136, 48):
        ledger_lines.append(
            f'<line x1="{x_pos}" y1="42" x2="{x_pos}" y2="344" '
            f'stroke="{t["rule"]}" stroke-opacity="{float(t["rule_op"]) * 0.7:.3f}" stroke-width="1"/>'
        )
    curve_inside_glass = (
        f'<path d="M 756 322 C 836 306, 902 250, 974 218 C 1038 190, 1088 156, 1136 96" '
        f'fill="none" stroke="{t["accent"]}" stroke-opacity="0.26" stroke-width="2"/>'
    )

    glass_defs = (
        f'<clipPath id="glassClip"><rect x="756" y="42" width="380" height="302" rx="18"/></clipPath>'
        f'<linearGradient id="glassPane" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["glass_fill0"]}" stop-opacity="{t["glass_op0"]}"/>'
        f'<stop offset="100%" stop-color="{t["glass_fill1"]}" stop-opacity="{t["glass_op1"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="glassEdge" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["glass_rim"]}" stop-opacity="{t["glass_rim_op"]}"/>'
        f'<stop offset="45%" stop-color="{t["glass_border"]}" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="{t["glass_border"]}" stop-opacity="0.25"/>'
        f"</linearGradient>"
        f'<filter id="glassDrop" x="-10%" y="-10%" width="124%" height="128%">'
        f'<feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="{t["lo"]}" flood-opacity="0.48"/>'
        f"</filter>"
        # Subtle machined metallic shimmer across accent CTA border only
        f'<linearGradient id="ctaG" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["accent"]}"/>'
        f'<stop offset="100%" stop-color="{t["accent"]}"/>'
        f"</linearGradient>"
    )

    proof_rows = [
        ("14", "Live interactive analytics apps"),
        ("5 days early", "Telecom Power BI redesign · AAITCS"),
        ("7 MIS · 3 D3.js", "Excel workflows & custom visuals"),
    ]
    rows_svg = []
    for idx, (val, desc) in enumerate(proof_rows):
        ry = 112 + idx * 78
        sep = (
            f'<line x1="786" y1="{ry - 24}" x2="1104" y2="{ry - 24}" '
            f'stroke="{t["edge"]}" stroke-opacity="0.7" stroke-width="1"/>'
            if idx > 0
            else ""
        )
        rows_svg.append(
            sep
            + f'<text x="786" y="{ry}" class="d" font-size="27" fill="{t["accent"]}">{esc(val)}</text>'
            + f'<text x="786" y="{ry + 25}" class="b" font-size="16.5" fill="{t["muted"]}">{esc(desc)}</text>'
        )

    body = (
        # Left editorial column (NO pill badge, NO gradient headline text, solid high-contrast ink)
        f'<circle cx="62" cy="58" r="5.5" fill="{t["status"]}"/>'
        f'<text x="78" y="64" class="b6" font-size="18" fill="{t["muted"]}">'
        f"Open to analyst roles and learning opportunities, anywhere</text>"
        f'<text x="54" y="156" class="d" font-size="66" letter-spacing="-2.0" fill="{t["ink"]}">Harshad Malgonde</text>'
        f'<text x="56" y="206" class="b" font-size="24" fill="{t["ink"]}" opacity="0.90">'
        f"Business Analytics, Financial Decisions &amp; BI Engineering</text>"
        f'<text x="56" y="242" class="b" font-size="19.5" fill="{t["muted"]}">'
        f"MBA in Business Analytics — MIT World Peace University, Pune</text>"
        # ONE solid primary accent CTA (strict tactile-glass-ui: solid accent fill, >= 8.7:1 contrast)
        f'<g transform="translate(56, 286)" filter="url(#raised)">'
        f'<rect width="268" height="54" rx="14" fill="url(#ctaG)"/>'
        f'<text x="134" y="34" text-anchor="middle" class="d6" font-size="19" fill="{t["accent_ink"]}">'
        f"Explore Portfolio  &#8599;</text>"
        f"</g>"
        f'<text x="348" y="320" class="b6" font-size="18" fill="{t["muted"]}">@harshded  ·  Python · Power BI · R · SQL</text>'
        # Floating Liquid-Glass Sheet (drafting grid + curve strictly clipped inside its rounded frame)
        + f'<g filter="url(#glassDrop)">'
        f'<rect x="756" y="42" width="380" height="302" rx="18" fill="url(#glassPane)" '
        f'stroke="url(#glassEdge)" stroke-width="1.6"/>'
        f"</g>"
        f'<g clip-path="url(#glassClip)">'
        + "".join(ledger_lines)
        + curve_inside_glass
        + f"</g>"
        f'<line x1="774" y1="43.5" x2="1118" y2="43.5" stroke="{t["glass_rim"]}" stroke-opacity="{t["glass_rim_op"]}" stroke-width="1.5"/>'
        f'<text x="786" y="76" class="b6" font-size="15.5" fill="{t["muted"]}">Verified Record</text>'
        + "".join(rows_svg)
    )
    return wrap_neu(
        w,
        h,
        "Harshad Malgonde. Business Analytics, Financial Decisions and BI Engineering. Open to analyst roles and learning opportunities, anywhere.",
        glass_defs,
        body,
        font_css,
        t,
        rx=26,
    )


def build_link_card(title: str, sub: str, icon_d: str, t: dict, font_css: str) -> str:
    """Crisp base-layer neumorphic link card — distinct radius (14px), high contrast."""
    w, h = 388, 86
    body = (
        f'<rect x="18" y="18" width="50" height="50" rx="12" fill="{t["recessed"]}" '
        f'stroke="{t["edge"]}" stroke-width="1.2"/>'
        f'<g transform="translate(31, 31)"><path d="{icon_d}" fill="none" stroke="{t["accent"]}" '
        f'stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></g>'
        f'<text x="84" y="41" class="d6" font-size="21" fill="{t["ink"]}">{esc(title)}</text>'
        f'<text x="84" y="64" class="b" font-size="15.5" fill="{t["muted"]}">{esc(sub)}</text>'
        f'<text x="362" y="51" text-anchor="end" class="d6" font-size="21" fill="{t["accent"]}">&#8599;</text>'
    )
    return wrap_neu(w, h, f"{title}: {sub}", "", body, font_css, t, rx=14)


PROJECTS = [
    {
        "slug": "project-1",
        "stack": "Python · Quant Finance",
        "title": "Quant Finance Suite",
        "desc1": "21-year Nifty 50 + Gold Markowitz Frontier,",
        "desc2": "3 CAPM/WACC cases and 5-year DCF grid.",
        "metric": "−31.6%",
        "sub": "risk at 37.5 / 62.5 GMV",
    },
    {
        "slug": "project-2",
        "stack": "Python · CMIE ProwessIQ",
        "title": "MOFSL vs. Geojit",
        "desc1": "8-year (FY17–FY24) financial benchmarking,",
        "desc2": "DuPont ROE/ROA and bear-market stress test.",
        "metric": "28.55%",
        "sub": "revenue CAGR vs. 21.38%",
    },
    {
        "slug": "project-3",
        "stack": "AWS · Athena SQL · Power BI",
        "title": "Smart Fleet Analytics",
        "desc1": "4-layer AWS pipeline (S3, Glue, Athena, RDS)",
        "desc2": "with Haversine geospatial SQL joins.",
        "metric": "13.9M",
        "sub": "GPS rows · 42 GB Parquet",
    },
    {
        "slug": "project-4",
        "stack": "TypeScript · D3.js v7 · Power BI",
        "title": "Telecom BI & Visuals",
        "desc1": "Star-schema Power BI redesign delivered",
        "desc2": "5 days ahead + 3 standalone pbiviz visuals.",
        "metric": "3 visuals",
        "sub": "Bullet, Date & Toggle",
    },
]


def build_project_card(p: dict, t: dict, font_css: str) -> str:
    """Clean base-layer neumorphic project card (recessed metric well, big readable copy)."""
    w, h = 588, 232
    body = (
        f'<text x="30" y="50" class="d" font-size="29" letter-spacing="-0.7" fill="{t["ink"]}">{esc(p["title"])}</text>'
        f'<text x="558" y="48" text-anchor="end" class="b6" font-size="15.5" fill="{t["muted"]}">{esc(p["stack"])}</text>'
        f'<text x="30" y="92" class="b" font-size="20.5" fill="{t["ink"]}" opacity="0.88">{esc(p["desc1"])}</text>'
        f'<text x="30" y="120" class="b" font-size="20.5" fill="{t["ink"]}" opacity="0.88">{esc(p["desc2"])}</text>'
        # Recessed neumorphic ledger well for verified outcome
        f'<rect x="28" y="144" width="532" height="64" rx="12" fill="{t["recessed"]}" '
        f'stroke="{t["edge"]}" stroke-width="1.2"/>'
        f'<rect x="28" y="144" width="532" height="64" rx="12" fill="url(#wellG)"/>'
        f'<text x="46" y="188" class="d" font-size="34" letter-spacing="-0.8" fill="{t["accent"]}">{esc(p["metric"])}</text>'
        f'<text x="542" y="184" text-anchor="end" class="b6" font-size="17.5" fill="{t["muted"]}">{esc(p["sub"])}</text>'
    )
    return wrap_neu(
        w,
        h,
        f"{p['title']}: {p['desc1']} {p['desc2']} Key result: {p['metric']} ({p['sub']}).",
        "",
        body,
        font_css,
        t,
        rx=18,
    )


def build_tools(icons: list[list[str]], t: dict, font_css: str) -> str:
    """Open, airy 2x8 tool icon strip directly on the raised neumorphic surface (zero 16 cramped boxes)."""
    w, h = 1200, 224
    cols = 8
    col_w = (w - 72) / cols
    items = [
        # Subtle single hairline divider between Row 1 (BI & Data) and Row 2 (ML, Cloud & Visuals)
        f'<line x1="42" y1="112" x2="1158" y2="112" stroke="{t["edge"]}" stroke-opacity="0.7" stroke-width="1"/>'
    ]
    for idx, (path_d, name) in enumerate(icons[:16]):
        row, col = divmod(idx, cols)
        cx = 36 + col * col_w + col_w / 2
        y0 = 26 + row * 108
        items.append(
            f'<g transform="translate({cx - 20:.1f}, {y0:.1f})">'
            f'<path transform="scale(1.65)" d="{path_d}" fill="{t["icon_fg"]}"/>'
            f"</g>"
            f'<text x="{cx:.1f}" y="{y0 + 64:.1f}" text-anchor="middle" class="b6" font-size="16" fill="{t["muted"]}">{esc(name)}</text>'
        )
    return wrap_neu(
        w,
        h,
        "Tools: " + ", ".join(n for _, n in icons[:16]),
        "",
        "".join(items),
        font_css,
        t,
        rx=20,
    )


def build_slim_action(kind: str, t: dict, font_css: str) -> str:
    """Slim 42px tactile action pill — eliminates GitHub <table> borders & Windows emoji arrow bugs."""
    w, h = 290, 42
    if kind == "site":
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="Open live site">'
            f"<style>{font_css}</style>"
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="{t["accent"]}"/>'
            f'<text x="{w // 2}" y="27" text-anchor="middle" class="d6" font-size="16" fill="{t["accent_ink"]}">'
            f"Open live site  &#8599;</text>"
            f"</svg>"
        )
    body = (
        f'<text x="{w // 2}" y="27" text-anchor="middle" class="b6" font-size="16" fill="{t["ink"]}">'
        f"Open repo  &#8599;</text>"
    )
    return wrap_neu(w, h, "Open repository", "", body, font_css, t, rx=11)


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
        ),
        (
            "link-linkedin",
            "LinkedIn",
            "in/harshad-malgonde",
            "M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6ZM2 9h4v12H2ZM4 4a2 2 0 1 1 0 4 2 2 0 0 1 0-4Z",
        ),
        (
            "link-email",
            "Email",
            "harshad.malgonde@gmail.com",
            "M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Zm18 2-10 7L2 6",
        ),
    ]

    written = 0
    for mode, t in THEMES.items():
        outputs = {
            f"hero-{mode}.svg": build_hero(t, font_css),
            f"tools-{mode}.svg": build_tools(icons, t, font_css),
            f"btn-site-{mode}.svg": build_slim_action("site", t, font_css),
            f"btn-repo-{mode}.svg": build_slim_action("repo", t, font_css),
        }
        for slug, title, sub, path_d in link_specs:
            outputs[f"{slug}-{mode}.svg"] = build_link_card(title, sub, path_d, t, font_css)
        for p in PROJECTS:
            outputs[f"{p['slug']}-{mode}.svg"] = build_project_card(p, t, font_css)
        for fname, content in outputs.items():
            (ASSETS / fname).write_text(content, encoding="utf-8")
            written += 1

    print(f"Generated {written} tactile-glass-ui SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
