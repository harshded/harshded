"""Generate all static Light + Dark Apple-Glass SVGs for github.com/harshded."""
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


def load_font_css() -> str:
    specs = [
        ("Inter", 700, "inter-700.woff2"),
        ("Inter", 500, "inter-500.woff2"),
        ("GeistMono", 500, "geist-mono-500.woff2"),
    ]
    parts = []
    for fam, wt, fname in specs:
        raw = (FONTS_DIR / fname).read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        parts.append(
            f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:normal;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    parts.append(
        ".h{font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:700}"
        ".b{font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:500}"
        ".m{font-family:'GeistMono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:500}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.smil-only{display:none}}"
    )
    return "".join(parts)


THEMES = {
    "light": {
        # Apple Frost-Blue Glass (Option 1 iOS Blue + Option 4 cooler blue glass surface)
        "bg0": "#F6FAFF",
        "bg1": "#EAF2FC",
        "bg2": "#DFECFA",
        "sheen": "#FFFFFF",
        "sheen_op": "0.65",
        "orb1": "#93C5FD",
        "orb1_op": "0.26",
        "orb2": "#60A5FA",
        "orb2_op": "0.16",
        "border": "#C3D6EC",
        "border_op": "0.95",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.95",
        "grid": "#1E3A8A",
        "grid_op": "0.035",
        "inner_fill": "#FFFFFF",
        "inner_op": "0.72",
        "inner_stroke": "#C6D8ED",
        "inner_stroke_op": "0.9",
        "title": "#1D1D1F",
        "body": "#424A57",
        "muted": "#64748B",
        "accent": "#0071E3",
        "accent_soft": "#E2EEFD",
        "accent_stroke": "#93C5FD",
        "pill_bg": "#0071E3",
        "pill_fg": "#FFFFFF",
        "pill2_bg": "#FFFFFF",
        "pill2_op": "0.82",
        "pill2_fg": "#1D1D1F",
        "pill2_stroke": "#C2D5EA",
        "status_dot": "#16A34A",
        "ring_stroke": "#0071E3",
        "ring_muted": "#94B3D6",
        "icon_fg": "#1D1D1F",
        "icon_tile": "#FFFFFF",
        "icon_tile_op": "0.82",
        "sweep": "#0071E3",
        "sweep_op": "0.55",
        "btn_primary_bg": "#0071E3",
        "btn_primary_fg": "#FFFFFF",
        "btn_sec_bg": "#FFFFFF",
        "btn_sec_op": "0.78",
        "btn_sec_fg": "#1D1D1F",
    },
    "dark": {
        # Liquid Obsidian & Silver Chrome (Option B monochrome smoked glass + refined deep slate-sapphire gradient sheen)
        "bg0": "#181A22",
        "bg1": "#111319",
        "bg2": "#0A0B0F",
        "sheen": "#DCE8FF",
        "sheen_op": "0.07",
        "orb1": "#8BA8D9",
        "orb1_op": "0.11",
        "orb2": "#E4E4E7",
        "orb2_op": "0.06",
        "border": "#FFFFFF",
        "border_op": "0.13",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.22",
        "grid": "#FFFFFF",
        "grid_op": "0.032",
        "inner_fill": "#FFFFFF",
        "inner_op": "0.045",
        "inner_stroke": "#FFFFFF",
        "inner_stroke_op": "0.11",
        "title": "#F5F5F7",
        "body": "#B4B7C2",
        "muted": "#828694",
        "accent": "#E4E9F2",
        "accent_soft": "#1F2430",
        "accent_stroke": "#3B4254",
        "pill_bg": "#F5F5F7",
        "pill_fg": "#0B0C0F",
        "pill2_bg": "#FFFFFF",
        "pill2_op": "0.06",
        "pill2_fg": "#E4E4E7",
        "pill2_stroke": "#FFFFFF",
        "status_dot": "#34D399",
        "ring_stroke": "#E4E9F2",
        "ring_muted": "#525866",
        "icon_fg": "#ECEEF2",
        "icon_tile": "#FFFFFF",
        "icon_tile_op": "0.055",
        "sweep": "#E4E9F2",
        "sweep_op": "0.45",
        "btn_primary_bg": "#F5F5F7",
        "btn_primary_fg": "#0B0C0F",
        "btn_sec_bg": "#FFFFFF",
        "btn_sec_op": "0.055",
        "btn_sec_fg": "#ECEEF2",
    },
}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def wrap_svg(
    w: int,
    h: int,
    label: str,
    defs: str,
    body: str,
    font_css: str,
    rx: int = 20,
    t: dict[str, str] | None = None,
) -> str:
    assert t is not None
    shell_defs = (
        f'<linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="52%" stop-color="{t["bg1"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="topRim" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["top_rim"]}" stop-opacity="0"/>'
        f'<stop offset="22%" stop-color="{t["top_rim"]}" stop-opacity="{t["top_rim_op"]}"/>'
        f'<stop offset="78%" stop-color="{t["top_rim"]}" stop-opacity="{t["top_rim_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["top_rim"]}" stop-opacity="0"/>'
        f"</linearGradient>"
        f'<radialGradient id="glassOrb1" cx="16%" cy="10%" r="58%">'
        f'<stop offset="0%" stop-color="{t["orb1"]}" stop-opacity="{t["orb1_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb1"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="glassOrb2" cx="88%" cy="88%" r="52%">'
        f'<stop offset="0%" stop-color="{t["orb2"]}" stop-opacity="{t["orb2_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb2"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<clipPath id="clip"><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}"/></clipPath>'
        f"{defs}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(label)}">'
        f"<style>{font_css}</style>"
        f"<defs>{shell_defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#cardBg)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glassOrb1)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glassOrb2)"/>'
        f"{body}"
        f"</g>"
        f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" '
        f'fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.5"/>'
        f'<line x1="{rx}" y1="1.5" x2="{w - rx}" y2="1.5" stroke="url(#topRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def build_hero(t: dict[str, str], mode: str, font_css: str) -> str:
    w, h = 1200, 404
    # Architectural subtle grid + moving glass sheen + Apple Watch / Orbital Precision Rings
    ring_cx, ring_cy = 992, 202
    orb_defs = (
        f'<pattern id="microGrid" width="36" height="36" patternUnits="userSpaceOnUse">'
        f'<path d="M 36 0 L 0 0 0 36" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["grid_op"]}" stroke-width="1"/>'
        f"</pattern>"
        f'<linearGradient id="titleSheen" x1="-1" y1="0" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="{t["title"]}"/>'
        f'<stop offset="45%" stop-color="{t["title"]}"/>'
        f'<stop offset="52%" stop-color="{t["accent"] if mode == "light" else "#FFFFFF"}"/>'
        f'<stop offset="60%" stop-color="{t["title"]}"/>'
        f'<stop offset="100%" stop-color="{t["title"]}"/>'
        f'<animate attributeName="x1" values="-1;2" dur="6.5s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="0;3" dur="6.5s" repeatCount="indefinite"/>'
        f"</linearGradient>"
        f'<linearGradient id="ringGrad1" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["ring_stroke"]}" stop-opacity="0.88"/>'
        f'<stop offset="55%" stop-color="{t["ring_stroke"]}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{t["ring_stroke"]}" stop-opacity="0.02"/>'
        f"</linearGradient>"
        f'<linearGradient id="ringGrad2" x1="1" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{t["ring_stroke"]}" stop-opacity="0.65"/>'
        f'<stop offset="50%" stop-color="{t["ring_muted"]}" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="{t["ring_stroke"]}" stop-opacity="0.0"/>'
        f"</linearGradient>"
        f'<radialGradient id="dialGlow" cx="50%" cy="35%" r="65%">'
        f'<stop offset="0%" stop-color="{t["sheen"]}" stop-opacity="{t["sheen_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["inner_fill"]}" stop-opacity="{t["inner_op"]}"/>'
        f"</radialGradient>"
    )

    # Precision tick marks around outer dial (24 ticks)
    import math

    ticks = []
    for i in range(24):
        ang = math.radians(i * 15)
        r_in = 136 if i % 6 == 0 else 141
        r_out = 148
        x1 = ring_cx + r_in * math.cos(ang)
        y1 = ring_cy + r_in * math.sin(ang)
        x2 = ring_cx + r_out * math.cos(ang)
        y2 = ring_cy + r_out * math.sin(ang)
        op = "0.52" if i % 6 == 0 else "0.22"
        sw = "1.8" if i % 6 == 0 else "1.1"
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{t["ring_stroke"]}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linecap="round"/>'
        )
    ticks_svg = "".join(ticks)

    pill2_stroke_op = "0.14" if mode == "dark" else "0.95"
    body = (
        f'<rect width="{w}" height="{h}" fill="url(#microGrid)"/>'
        # Soft drifting glass light highlight
        f'<ellipse cx="320" cy="40" rx="340" ry="150" fill="{t["orb1"]}" fill-opacity="{t["orb1_op"]}">'
        f'<animate attributeName="cx" values="280;420;280" dur="14s" repeatCount="indefinite"/>'
        f"</ellipse>"
        # Availability Status Pill (top-left)
        f'<g transform="translate(56, 44)">'
        f'<rect width="514" height="36" rx="18" fill="{t["pill2_bg"]}" fill-opacity="{t["pill2_op"]}" '
        f'stroke="{t["pill2_stroke"]}" stroke-opacity="{pill2_stroke_op}" stroke-width="1.2"/>'
        f'<circle cx="20" cy="18" r="5" fill="{t["status_dot"]}">'
        f'<animate attributeName="opacity" values="1;0.38;1" dur="2.4s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<circle cx="20" cy="18" r="5" fill="none" stroke="{t["status_dot"]}" stroke-width="1.5" class="smil-only">'
        f'<animate attributeName="r" values="5;11" dur="2.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.7;0" dur="2.4s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<text x="36" y="23" class="b" font-size="14" fill="{t["pill2_fg"]}">'
        f"Open to analyst roles and learning opportunities · Anywhere</text>"
        f"</g>"
        # Main Name
        f'<text x="54" y="160" class="h" font-size="66" letter-spacing="-2.1" fill="url(#titleSheen)">Harshad Malgonde</text>'
        # Role Subtitle (2 balanced lines, generous whitespace before orbital dial)
        f'<text x="56" y="206" class="b" font-size="22.5" fill="{t["body"]}" letter-spacing="-0.3">'
        f'Business Analyst <tspan fill="{t["muted"]}">·</tspan> Financial &amp; Quantitative Analytics'
        f"</text>"
        f'<text x="56" y="238" class="b" font-size="22.5" fill="{t["body"]}" letter-spacing="-0.3">'
        f'BI Engineering <tspan fill="{t["muted"]}">·</tspan> Applied Machine Learning'
        f"</text>"
        # Education / Focus line
        f'<text x="56" y="274" class="m" font-size="14" fill="{t["muted"]}">'
        f"MBA in Business Analytics — MIT World Peace University, Pune"
        f"</text>"
        # Bottom Pill Row
        f'<g transform="translate(56, 312)">'
        f'<rect width="132" height="40" rx="20" fill="{t["pill_bg"]}"/>'
        f'<text x="66" y="25" text-anchor="middle" class="m" font-size="14.5" fill="{t["pill_fg"]}">@harshded</text>'
        f'<rect x="146" width="212" height="40" rx="20" fill="{t["pill2_bg"]}" fill-opacity="{t["pill2_op"]}" '
        f'stroke="{t["pill2_stroke"]}" stroke-opacity="{pill2_stroke_op}" stroke-width="1.2"/>'
        f'<text x="252" y="25" text-anchor="middle" class="b" font-size="14" fill="{t["pill2_fg"]}">14 Live Interactive Apps</text>'
        f'<rect x="372" width="184" height="40" rx="20" fill="{t["pill2_bg"]}" fill-opacity="{t["pill2_op"]}" '
        f'stroke="{t["pill2_stroke"]}" stroke-opacity="{pill2_stroke_op}" stroke-width="1.2"/>'
        f'<text x="464" y="25" text-anchor="middle" class="b" font-size="14" fill="{t["pill2_fg"]}">Python · Power BI · R</text>'
        f"</g>"
        # RIGHT: Minimalist Apple Watch / Orbital Precision Rings + Live Pulse
        f"<g>"
        f"{ticks_svg}"
        # Static subtle hairline tracks
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="124" fill="none" stroke="{t["ring_muted"]}" stroke-opacity="0.22" stroke-width="1"/>'
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="96" fill="none" stroke="{t["ring_muted"]}" stroke-opacity="0.25" stroke-width="1"/>'
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="68" fill="none" stroke="{t["ring_muted"]}" stroke-opacity="0.28" stroke-width="1"/>'
        # Outer rotating precision arc + orbiting pulse bead
        f'<g transform="rotate(0 {ring_cx} {ring_cy})">'
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="124" fill="none" stroke="url(#ringGrad1)" stroke-width="2.6" stroke-dasharray="230 550" stroke-linecap="round"/>'
        f'<circle cx="{ring_cx + 124}" cy="{ring_cy}" r="4.5" fill="{t["accent"]}"/>'
        f'<circle cx="{ring_cx + 124}" cy="{ring_cy}" r="9" fill="{t["accent"]}" fill-opacity="0.22"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {ring_cx} {ring_cy}" to="360 {ring_cx} {ring_cy}" dur="22s" repeatCount="indefinite"/>'
        f"</g>"
        # Middle counter-rotating dashed glass ring
        f'<g transform="rotate(0 {ring_cx} {ring_cy})">'
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="96" fill="none" stroke="url(#ringGrad2)" stroke-width="2" stroke-dasharray="145 120 45 295" stroke-linecap="round"/>'
        f'<circle cx="{ring_cx - 96}" cy="{ring_cy}" r="3.5" fill="{t["status_dot"]}"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="360 {ring_cx} {ring_cy}" to="0 {ring_cx} {ring_cy}" dur="30s" repeatCount="indefinite"/>'
        f"</g>"
        # Inner rotating arc
        f'<g transform="rotate(0 {ring_cx} {ring_cy})">'
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="68" fill="none" stroke="{t["ring_stroke"]}" stroke-opacity="0.45" stroke-width="1.6" stroke-dasharray="95 335" stroke-linecap="round"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {ring_cx} {ring_cy}" to="360 {ring_cx} {ring_cy}" dur="15s" repeatCount="indefinite"/>'
        f"</g>"
        # Frosted Center Glass Dial
        f'<circle cx="{ring_cx}" cy="{ring_cy}" r="50" fill="url(#dialGlow)" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.4"/>'
        # Minimalist live-signal waveform inside center dial
        f'<path d="M {ring_cx - 26} {ring_cy + 4} L {ring_cx - 14} {ring_cy + 4} L {ring_cx - 7} {ring_cy - 10} L {ring_cx + 1} {ring_cy + 12} L {ring_cx + 9} {ring_cy - 14} L {ring_cx + 16} {ring_cy + 4} L {ring_cx + 26} {ring_cy + 4}" '
        f'fill="none" stroke="{t["accent"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="110" stroke-dashoffset="0">'
        f'<animate attributeName="stroke-dashoffset" values="110;0;0;-110" keyTimes="0;0.35;0.75;1" dur="4.2s" repeatCount="indefinite"/>'
        f"</path>"
        f'<text x="{ring_cx}" y="{ring_cy + 32}" text-anchor="middle" class="m" font-size="10.5" fill="{t["muted"]}" letter-spacing="1.4">HM · BI</text>'
        f"</g>"
    )
    return wrap_svg(
        w,
        h,
        "Harshad Malgonde. Business Analyst, Financial and Quantitative Analytics, BI Engineering. Open to analyst roles and learning opportunities, anywhere.",
        orb_defs,
        body,
        font_css,
        rx=22,
        t=t,
    )


def build_about(t: dict[str, str], mode: str, font_css: str) -> str:
    w, h = 1200, 366
    cards = [
        (
            "5 days early",
            "Enterprise Telecom BI",
            "Power BI redesign at AAITCS Pvt. Ltd.",
            "SQL star schema to mobile UX · US client",
        ),
        (
            "7 MIS workflows",
            "Wealth Operations Suite",
            "Live-formula Excel + BYOD Streamlit app",
            "3 RMs · Mutual Funds, Insurance & FDs",
        ),
        (
            "3 D3.js v7 visuals",
            "Custom Power BI R&D",
            "Standalone TypeScript visuals from scratch",
            "Bullet Chart · Date & Toggle Slicers",
        ),
    ]
    cards_svg = []
    for idx, (stat, head, line1, line2) in enumerate(cards):
        x = 48 + idx * 374
        cards_svg.append(
            f'<g transform="translate({x}, 166)">'
            f'<rect width="356" height="132" rx="16" fill="{t["inner_fill"]}" fill-opacity="{t["inner_op"]}" '
            f'stroke="{t["inner_stroke"]}" stroke-opacity="{t["inner_stroke_op"]}" stroke-width="1.2"/>'
            f'<text x="22" y="42" class="h" font-size="30" letter-spacing="-0.9" fill="{t["accent"]}">{esc(stat)}</text>'
            f'<text x="22" y="69" class="h" font-size="15.5" fill="{t["title"]}">{esc(head)}</text>'
            f'<text x="22" y="93" class="b" font-size="13.5" fill="{t["body"]}">{esc(line1)}</text>'
            f'<text x="22" y="113" class="m" font-size="11.5" fill="{t["muted"]}">{esc(line2)}</text>'
            f"</g>"
        )

    body = (
        f'<text x="48" y="42" class="m" font-size="12.5" letter-spacing="1.6" fill="{t["accent"]}">OVERVIEW</text>'
        f'<text x="48" y="84" class="h" font-size="32" letter-spacing="-0.9" fill="{t["title"]}">'
        f"I turn messy business and financial data into decisions people can act on.</text>"
        f'<text x="48" y="118" class="b" font-size="17" fill="{t["body"]}">'
        f"Working across financial analytics, quantitative modelling, cloud data pipelines, and Power BI engineering—"
        f"</text>"
        f'<text x="48" y="143" class="b" font-size="17" fill="{t["body"]}">'
        f"pairing reproducible Python, R, SQL, and Excel workflows with automated pytest verification and interactive demos."
        f"</text>"
        + "".join(cards_svg)
        + f'<line x1="48" y1="318" x2="1152" y2="318" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>'
        + f'<text x="48" y="344" class="m" font-size="13" fill="{t["accent"]}">WORKING STYLE</text>'
        + f'<text x="174" y="344" class="b" font-size="14" fill="{t["body"]}">'
        + "Clean architecture, honest statistical validation (zero data leakage), and executive-ready storytelling."
        + "</text>"
    )
    return wrap_svg(
        w,
        h,
        "About Harshad Malgonde: 5 days early telecom Power BI redesign at AAITCS Pvt. Ltd., 7 live-formula Excel MIS workflows for 3 RMs, and 3 standalone TypeScript D3.js v7 Power BI custom visuals.",
        "",
        body,
        font_css,
        rx=20,
        t=t,
    )


def build_link_card(
    title: str, subtitle: str, icon_path: str, t: dict[str, str], font_css: str
) -> str:
    w, h = 386, 86
    body = (
        f'<rect x="18" y="18" width="50" height="50" rx="14" fill="{t["icon_tile"]}" fill-opacity="{t["icon_tile_op"]}" '
        f'stroke="{t["inner_stroke"]}" stroke-opacity="{t["inner_stroke_op"]}" stroke-width="1.2"/>'
        f'<g transform="translate(31, 31)"><path d="{icon_path}" fill="none" stroke="{t["accent"]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></g>'
        f'<text x="84" y="40" class="h" font-size="19" letter-spacing="-0.4" fill="{t["title"]}">{esc(title)}</text>'
        f'<text x="84" y="62" class="m" font-size="13" fill="{t["muted"]}">{esc(subtitle)}</text>'
        f'<text x="356" y="50" text-anchor="end" class="b" font-size="20" fill="{t["muted"]}">&#8599;</text>'
    )
    return wrap_svg(w, h, f"{title}: {subtitle}", "", body, font_css, rx=18, t=t)


def build_section_header(
    eyebrow: str, title: str, right_note: str, t: dict[str, str], font_css: str
) -> str:
    w, h = 1200, 68
    body = (
        f'<text x="28" y="25" class="m" font-size="11.5" letter-spacing="1.6" fill="{t["accent"]}">{esc(eyebrow)}</text>'
        f'<text x="28" y="51" class="h" font-size="24" letter-spacing="-0.6" fill="{t["title"]}">{esc(title)}</text>'
        f'<text x="1172" y="46" text-anchor="end" class="m" font-size="13.5" fill="{t["muted"]}">{esc(right_note)}</text>'
    )
    return wrap_svg(w, h, f"{title} — {right_note}", "", body, font_css, rx=16, t=t)


PROJECTS = [
    {
        "slug": "project-1",
        "domain": "QUANT FINANCE · PYTHON",
        "dot": "#2563EB",
        "dot_dark": "#93C5FD",
        "title": "Quantitative Finance Suite",
        "desc1": "21-year Nifty 50 + Gold Markowitz Efficient Frontier optimization,",
        "desc2": "3 corporate CAPM/WACC valuations, and a 5-year DCF sensitivity grid.",
        "metric": "−31.6%",
        "metric_sub": "risk at 37.5/62.5 GMV · 3 WACC & DCF cases",
        "delay": "0s",
    },
    {
        "slug": "project-2",
        "domain": "EQUITY BENCHMARKING · PYTHON",
        "dot": "#0284C7",
        "dot_dark": "#BAE6FD",
        "title": "MOFSL vs. Geojit Benchmarking",
        "desc1": "Eight-year (FY17–FY24) CMIE ProwessIQ financial analysis with",
        "desc2": "DuPont ROE/ROA decomposition, Nifty beta, and bear-market stress test.",
        "metric": "28.55%",
        "metric_sub": "revenue CAGR vs. 21.38% · DuPont & β ≈ 0.60",
        "delay": "1.1s",
    },
    {
        "slug": "project-3",
        "domain": "CLOUD DATA ENG · AWS + POWER BI",
        "dot": "#0D9488",
        "dot_dark": "#6EE7B7",
        "title": "PMPML Smart Fleet Analytics",
        "desc1": "Four-layer AWS pipeline (EC2 → S3 → SQS → Lambda → Glue → Athena → RDS)",
        "desc2": "with Haversine geospatial joins feeding executive fleet telemetry.",
        "metric": "13.9M",
        "metric_sub": "GPS rows · 42 GB Parquet · Athena Haversine",
        "delay": "2.2s",
    },
    {
        "slug": "project-4",
        "domain": "ENTERPRISE BI · TYPESCRIPT + D3.JS V7",
        "dot": "#4F46E5",
        "dot_dark": "#C7D2FE",
        "title": "Telecom BI & Custom Visuals",
        "desc1": "Enterprise telecom penetration dashboard redesigned from SQL Server",
        "desc2": "star schema through mobile UX, plus 3 standalone pbiviz custom visuals.",
        "metric": "3 visuals",
        "metric_sub": "Bullet, Date & Toggle · 5 days ahead",
        "delay": "3.3s",
    },
]


def build_project_card(
    p: dict[str, str], t: dict[str, str], mode: str, font_css: str
) -> str:
    w, h = 588, 244
    dot_col = p["dot_dark"] if mode == "dark" else p["dot"]
    sweep_defs = (
        f'<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["sweep"]}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{t["sweep"]}" stop-opacity="{t["sweep_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["sweep"]}" stop-opacity="0"/>'
        f"</linearGradient>"
    )
    body = (
        # Subtle top edge light sweep (SMIL)
        f'<rect x="-240" y="0" width="220" height="2.5" fill="url(#sweep)" class="smil-only">'
        f'<animate attributeName="x" values="-240;760" dur="5.5s" begin="{p["delay"]}" repeatCount="indefinite"/>'
        f"</rect>"
        # Eyebrow + domain dot
        f'<circle cx="34" cy="36" r="4.5" fill="{dot_col}"/>'
        f'<text x="48" y="40" class="m" font-size="12" letter-spacing="1.1" fill="{t["muted"]}">{esc(p["domain"])}</text>'
        # Title
        f'<text x="28" y="80" class="h" font-size="26" letter-spacing="-0.7" fill="{t["title"]}">{esc(p["title"])}</text>'
        # 2-line rich description
        f'<text x="28" y="112" class="b" font-size="15.2" fill="{t["body"]}">{esc(p["desc1"])}</text>'
        f'<text x="28" y="135" class="b" font-size="15.2" fill="{t["body"]}">{esc(p["desc2"])}</text>'
        # Inner frosted KPI strip
        f'<rect x="24" y="158" width="540" height="64" rx="14" fill="{t["inner_fill"]}" fill-opacity="{t["inner_op"]}" '
        f'stroke="{t["inner_stroke"]}" stroke-opacity="{t["inner_stroke_op"]}" stroke-width="1.2"/>'
        f'<text x="42" y="199" class="h" font-size="28" letter-spacing="-0.8" fill="{t["accent"]}">{esc(p["metric"])}</text>'
        f'<text x="546" y="195" text-anchor="end" class="m" font-size="12.5" fill="{t["muted"]}">{esc(p["metric_sub"])}</text>'
    )
    return wrap_svg(
        w,
        h,
        f"{p['title']}: {p['desc1']} {p['desc2']} Key result: {p['metric']} ({p['metric_sub']}).",
        sweep_defs,
        body,
        font_css,
        rx=20,
        t=t,
    )


def build_action_btn(
    kind: str, t: dict[str, str], mode: str, font_css: str
) -> str:
    w, h = 290, 56
    if kind == "site":
        bg_fill = t["btn_primary_bg"]
        fg_fill = t["btn_primary_fg"]
        text_label = "Open live site  ↗"
        # Solid Apple button inside crisp shell
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="Open live site">'
            f"<style>{font_css}</style>"
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="{bg_fill}"/>'
            f'<text x="{w // 2}" y="35" text-anchor="middle" class="h" font-size="16.5" letter-spacing="-0.2" fill="{fg_fill}">{text_label}</text>'
            f"</svg>"
        )
    # Frosted secondary glass button for Open repo
    body = (
        f'<text x="{w // 2}" y="35" text-anchor="middle" class="b" font-size="16.5" letter-spacing="-0.2" fill="{t["btn_sec_fg"]}">Open repo  ↗</text>'
    )
    return wrap_svg(w, h, "Open repository", "", body, font_css, rx=15, t=t)


def build_tools(
    icons: list[list[str]], t: dict[str, str], font_css: str
) -> str:
    w, h = 1200, 276
    cells = []
    cols = 8
    col_w = (w - 64) / cols
    for idx, (path_d, name) in enumerate(icons[:16]):
        row, col = divmod(idx, cols)
        cx = 32 + col * col_w + col_w / 2
        cy = 34 + row * 116
        tile_x = cx - 58
        cells.append(
            f'<g transform="translate({tile_x:.1f}, {cy:.1f})">'
            f'<rect width="116" height="96" rx="16" fill="{t["icon_tile"]}" fill-opacity="{t["icon_tile_op"]}" '
            f'stroke="{t["inner_stroke"]}" stroke-opacity="{t["inner_stroke_op"]}" stroke-width="1.2"/>'
            f'<path transform="translate(40, 18) scale(1.5)" d="{path_d}" fill="{t["icon_fg"]}"/>'
            f'<text x="58" y="80" text-anchor="middle" class="b" font-size="13.5" fill="{t["body"]}">{esc(name)}</text>'
            f"</g>"
        )
    return wrap_svg(
        w,
        h,
        "Tools and technologies: " + ", ".join(n for _, n in icons[:16]),
        "",
        "".join(cells),
        font_css,
        rx=20,
        t=t,
    )


def build_footer(t: dict[str, str], font_css: str) -> str:
    w, h = 1200, 128
    body = (
        f'<text x="600" y="54" text-anchor="middle" class="h" font-size="26" letter-spacing="-0.6" fill="{t["title"]}">'
        f"Open to analyst roles and learning opportunities, anywhere.</text>"
        f'<text x="600" y="90" text-anchor="middle" class="b" font-size="16" fill="{t["body"]}">'
        f"Business Analyst · Data Analyst · BI Developer · Financial &amp; Quantitative Analytics"
        f"</text>"
    )
    return wrap_svg(
        w,
        h,
        "Open to analyst roles and learning opportunities, anywhere.",
        "",
        body,
        font_css,
        rx=20,
        t=t,
    )


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    font_css = load_font_css()
    icons = json.loads(ICONS_JSON.read_text(encoding="utf-8"))

    # Crisp 24x24 Feather-style paths for CTA links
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
            f"hero-{mode}.svg": build_hero(t, mode, font_css),
            f"about-{mode}.svg": build_about(t, mode, font_css),
            f"header-work-{mode}.svg": build_section_header(
                "SELECTED BUILDS",
                "Featured Work",
                "4 flagship interactive systems · 14 live demos total",
                t,
                font_css,
            ),
            f"header-tools-{mode}.svg": build_section_header(
                "STACK",
                "Tools & Technologies",
                "BI · Quantitative Modelling · Cloud & Custom Visuals",
                t,
                font_css,
            ),
            f"header-activity-{mode}.svg": build_section_header(
                "LIVE TELEMETRY",
                "GitHub Activity",
                "Refreshed daily via GitHub Actions",
                t,
                font_css,
            ),
            f"btn-repo-{mode}.svg": build_action_btn("repo", t, mode, font_css),
            f"btn-site-{mode}.svg": build_action_btn("site", t, mode, font_css),
            f"tools-{mode}.svg": build_tools(icons, t, font_css),
            f"footer-{mode}.svg": build_footer(t, font_css),
        }
        for slug, title, sub, path_d in link_specs:
            outputs[f"{slug}-{mode}.svg"] = build_link_card(
                title, sub, path_d, t, font_css
            )
        for p in PROJECTS:
            outputs[f"{p['slug']}-{mode}.svg"] = build_project_card(
                p, t, mode, font_css
            )
        for fname, content in outputs.items():
            (ASSETS / fname).write_text(content, encoding="utf-8")
            written += 1

    print(f"Generated {written} static Light+Dark Apple-Glass SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
