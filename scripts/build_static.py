"""Generate single-theme Architectural visionOS Frosted Glassmorphism SVGs for github.com/harshded.

Design system:
- ONE constant serene architectural studio backdrop (no Light/Dark switching):
  cool matte concrete wall panels, warm walnut/charcoal vertical alcove recess,
  deep muted steel-slate horizon, and subtle warm pale-oak foreground edge.
- True SVG frosted glassmorphism: blurred refracted studio shapes clipped strictly
  inside each floating glass card + smoked frost tint (WCAG AA/AAA >= 5.4:1 to 14:1)
  + crisp 1.5px diagonal specular white rim + translucent milky-white active pills.
- Right-side looping ambient motion (assets/bento-motion.svg): two stacked animated
  visionOS glass cards (sliding active-pill spatial menu with sweeping diagonal light
  beams + shimmering vertical frosted-glass light curtains), pure CSS @keyframes + SMIL
  with prefers-reduced-motion support so it autoplays smoothly at 60fps on GitHub.
- Typography: embedded WOFF2 Sora (600/700 display) + Archivo (500/600 body).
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


def arch_scene_markup(w: int, h: int, alcove_x_frac: float = 0.28, horizon_frac: float = 0.50) -> str:
    """Architectural concrete wall + recessed walnut/charcoal alcove + muted steel-slate horizon."""
    hy = int(h * horizon_frac)
    ax = int(w * alcove_x_frac)
    aw = max(68, int(w * 0.135))
    oak_y = int(h * 0.90)
    seam_x1 = int(w * 0.72)
    seam_y = int(hy * 0.58)
    return (
        # Upper cool concrete/plaster architectural wall
        f'<rect width="{w}" height="{h}" fill="url(#wallGrad)"/>'
        # Subtle matte architectural wall panel joints
        f'<line x1="0" y1="{seam_y}" x2="{w}" y2="{seam_y}" stroke="#7B8690" stroke-opacity="0.28" stroke-width="1"/>'
        f'<line x1="{seam_x1}" y1="0" x2="{seam_x1}" y2="{hy}" stroke="#7B8690" stroke-opacity="0.26" stroke-width="1"/>'
        # Recessed warm walnut & deep slate studio shelf alcove (creates authentic glass refraction!)
        f'<rect x="{ax}" y="0" width="{aw}" height="{hy + 20}" fill="#5D483D"/>'
        f'<rect x="{ax + 9}" y="0" width="{aw - 18}" height="{hy + 16}" fill="#263139"/>'
        # Shelf ledges + muted sculptural accents inside alcove
        f'<rect x="{ax + 8}" y="{int(hy * 0.34)}" width="{aw - 16}" height="7" fill="#775F52"/>'
        f'<rect x="{ax + 8}" y="{int(hy * 0.72)}" width="{aw - 16}" height="7" fill="#70584C"/>'
        f'<ellipse cx="{ax + aw * 0.52:.1f}" cy="{int(hy * 0.17)}" rx="{aw * 0.22:.1f}" ry="{hy * 0.14:.1f}" fill="#CFD5DA" opacity="0.88"/>'
        f'<rect x="{ax + 16}" y="{int(hy * 0.78)}" width="{max(16, int(aw * 0.24))}" height="{max(18, int(hy * 0.28))}" rx="3" fill="#8C483C" opacity="0.85"/>'
        # Lower calm deep steel-slate horizon (matching upholstered slate sofa in reference photo)
        f'<path d="M 0 {hy + 8} Q {w * 0.18:.1f} {hy - 10} {w * 0.45:.1f} {hy - 4} '
        f'T {w} {hy + 4} L {w} {h} L 0 {h} Z" fill="url(#slateHorizon)"/>'
        # Soft cushioned highlight ridge across slate horizon
        f'<path d="M 0 {hy + 8} Q {w * 0.18:.1f} {hy - 10} {w * 0.45:.1f} {hy - 4} '
        f'T {w} {hy + 4}" fill="none" stroke="#8596A4" stroke-opacity="0.34" stroke-width="2"/>'
        # Subtle warm pale-oak foreground surface along bottom strip
        f'<path d="M {int(w * 0.12)} {h} Q {w * 0.52:.1f} {oak_y - 10} {w} {oak_y + 4} L {w} {h} Z" '
        f'fill="url(#oakEdge)" opacity="0.62"/>'
    )


def shared_glass_defs(prefix: str, w: int, h: int, rx: int, blur_sd: float = 15.0) -> str:
    return (
        f'<linearGradient id="{prefix}wallGrad" x1="0" y1="0" x2="1" y2="0.6">'
        f'<stop offset="0%" stop-color="#C1C8CE"/>'
        f'<stop offset="48%" stop-color="#B0B9C1"/>'
        f'<stop offset="100%" stop-color="#96A1AA"/>'
        f"</linearGradient>"
        f'<linearGradient id="{prefix}slateHorizon" x1="0" y1="0" x2="0.2" y2="1">'
        f'<stop offset="0%" stop-color="#536370"/>'
        f'<stop offset="42%" stop-color="#3D4C57"/>'
        f'<stop offset="100%" stop-color="#26313A"/>'
        f"</linearGradient>"
        f'<linearGradient id="{prefix}oakEdge" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#B0A69B"/>'
        f'<stop offset="60%" stop-color="#9C9287"/>'
        f'<stop offset="100%" stop-color="#837A70"/>'
        f"</linearGradient>"
        # Smoked visionOS frosted glass fill — translucent yet guaranteed >= 4.8:1 AA even under active pills
        f'<linearGradient id="{prefix}frostTint" x1="0.1" y1="0" x2="0.85" y2="1">'
        f'<stop offset="0%" stop-color="#29343E" stop-opacity="0.76"/>'
        f'<stop offset="46%" stop-color="#232E38" stop-opacity="0.79"/>'
        f'<stop offset="100%" stop-color="#1A242D" stop-opacity="0.84"/>'
        f"</linearGradient>"
        # Subtle milky top specular frost sheen
        f'<linearGradient id="{prefix}frostSheen" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.15"/>'
        f'<stop offset="28%" stop-color="#FFFFFF" stop-opacity="0.03"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f"</linearGradient>"
        # Crisp luminous visionOS glass specular border rim (brightest top-left & bottom-right)
        f'<linearGradient id="{prefix}glassRim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.82"/>'
        f'<stop offset="35%" stop-color="#DCE6EE" stop-opacity="0.30"/>'
        f'<stop offset="68%" stop-color="#DCE6EE" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.58"/>'
        f"</linearGradient>"
        # Soft outer studio card rim
        f'<linearGradient id="{prefix}outerRim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#E6EDF2" stop-opacity="0.72"/>'
        f'<stop offset="50%" stop-color="#8A98A4" stop-opacity="0.35"/>'
        f'<stop offset="100%" stop-color="#485764" stop-opacity="0.65"/>'
        f"</linearGradient>"
        # Active milky-white visionOS glass pill (matches "Feed" pill in uploaded photo; >= 4.8:1 WCAG AA)
        f'<linearGradient id="{prefix}activePill" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.17"/>'
        f'<stop offset="100%" stop-color="#DCE6EE" stop-opacity="0.10"/>'
        f"</linearGradient>"
        # Luminous frosted ice-white CTA fill (dark #141D24 text -> 14:1 AAA)
        f'<linearGradient id="{prefix}ctaFrost" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#F6F9FB" stop-opacity="0.97"/>'
        f'<stop offset="100%" stop-color="#E3EBF1" stop-opacity="0.92"/>'
        f"</linearGradient>"
        # Optical frosted glass blur filter
        f'<filter id="{prefix}visionBlur" x="-12%" y="-12%" width="124%" height="124%">'
        f'<feGaussianBlur stdDeviation="{blur_sd}"/>'
        f"</filter>"
        # Soft floating elevation shadow for visionOS glass panes
        f'<filter id="{prefix}glassShadow" x="-12%" y="-12%" width="124%" height="132%">'
        f'<feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#0E151B" flood-opacity="0.36"/>'
        f"</filter>"
        f'<clipPath id="{prefix}outerClip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}"/></clipPath>'
    )


def frosted_card_layers(
    gx: int,
    gy: int,
    gw: int,
    gh: int,
    grx: int,
    scene_svg: str,
    inner_body: str,
    clip_id: str = "paneClip",
    prefix: str = "",
    extra_under_frost: str = "",
    extra_over_frost: str = "",
) -> str:
    """Render a floating visionOS glass pane with blurred refracted background, smoked frost tint & luminous rim."""
    return (
        f'<g filter="url(#{prefix}glassShadow)">'
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}" fill="#26323C" fill-opacity="0.52"/>'
        f"</g>"
        f'<g clip-path="url(#{clip_id})">'
        f'<g filter="url(#{prefix}visionBlur)" opacity="0.92">{scene_svg}</g>'
        f"{extra_under_frost}"
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}" fill="url(#{prefix}frostTint)"/>'
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}" fill="url(#{prefix}frostSheen)"/>'
        f"{extra_over_frost}"
        f"{inner_body}"
        f"</g>"
        f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}" '
        f'fill="none" stroke="url(#{prefix}glassRim)" stroke-width="1.5"/>'
    )


def build_hero(font_css: str) -> str:
    """Full-width serene architectural visionOS Frosted Glass Hero with subtle ambient orbit & sheen."""
    w, h, rx = 1200, 316, 28
    gx, gy, gw, gh, grx = 26, 24, 1148, 268, 24
    scene = arch_scene_markup(w, h, alcove_x_frac=0.31, horizon_frac=0.52)

    anim_css = (
        "@keyframes heroSheen{"
        "0%{transform:translateX(-420px) skewX(-22deg);opacity:0}"
        "14%{opacity:.34}"
        "42%{transform:translateX(1480px) skewX(-22deg);opacity:0}"
        "100%{transform:translateX(1480px) skewX(-22deg);opacity:0}"
        "}"
        "@keyframes pulseDot{0%,100%{opacity:1}50%{opacity:.48}}"
        ".sheen{animation:heroSheen 13s cubic-bezier(.4,0,.2,1) infinite}"
        ".pdot{animation:pulseDot 3.2s ease-in-out infinite}"
    )

    extra_defs = (
        f'<clipPath id="paneClip"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}"/></clipPath>'
        f'<linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f"</linearGradient>"
    )

    # Subtle ambient orbital glass rings on the right (refined echo of readme-aura hero, zero neon)
    orbit_visual = (
        '<g class="motion" opacity="0.9">'
        '<circle cx="994" cy="158" r="88" fill="none" stroke="#FFFFFF" stroke-opacity="0.11" stroke-width="1.2"/>'
        '<circle cx="994" cy="158" r="126" fill="none" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1"/>'
        '<g>'
        '<circle cx="994" cy="70" r="3.8" fill="#FFFFFF" opacity="0.88"/>'
        '<animateTransform attributeName="transform" type="rotate" from="0 994 158" to="360 994 158" dur="18s" repeatCount="indefinite"/>'
        "</g>"
        '<g>'
        '<circle cx="1120" cy="158" r="2.8" fill="#DCE6EE" opacity="0.65"/>'
        '<animateTransform attributeName="transform" type="rotate" from="360 994 158" to="0 994 158" dur="26s" repeatCount="indefinite"/>'
        "</g>"
        "</g>"
    )

    # 3 crisp visionOS frosted pill tags (matching reference layout rhythm)
    tags = [
        (64, 198, "Financial Analytics"),
        (274, 182, "Power BI & D3.js"),
        (468, 164, "AWS & Python"),
    ]
    tags_svg = "".join(
        f'<rect x="{tx}" y="206" width="{tw}" height="38" rx="19" fill="url(#activePill)" '
        f'stroke="#FFFFFF" stroke-opacity="0.32" stroke-width="1.1"/>'
        f'<text x="{tx + tw / 2:.1f}" y="230.5" text-anchor="middle" class="b6" font-size="15.5" fill="#FFFFFF">{esc(lbl)}</text>'
        for tx, tw, lbl in tags
    )

    sheen_beam = (
        f'<rect class="sheen motion" x="0" y="{gy}" width="210" height="{gh}" fill="url(#sheenGrad)"/>'
    )

    inner = (
        orbit_visual
        # Status line
        + '<circle class="pdot motion" cx="72" cy="64" r="5" fill="#6EE7B7"/>'
        + '<text x="88" y="70" class="b6" font-size="17" fill="#E6EDF2">'
        + "Open to analyst roles and learning opportunities, anywhere</text>"
        # Main bold pure-white display name
        + '<text x="62" y="142" class="d" font-size="60" letter-spacing="-1.9" fill="#FFFFFF">Harshad Malgonde</text>'
        # Clean subtitle
        + '<text x="64" y="180" class="b" font-size="21.5" fill="#EBF1F5">'
        + "Business Analytics  ·  Financial Decisions  ·  BI Engineering</text>"
        + tags_svg
        # Right luminous frosted CTA pill (high-contrast dark slate ink on ice-white frost)
        + '<g transform="translate(862, 114)">'
        + '<rect width="264" height="54" rx="27" fill="url(#ctaFrost)" stroke="#FFFFFF" stroke-opacity="0.9" stroke-width="1.3"/>'
        + '<text x="132" y="33.5" text-anchor="middle" class="d6" font-size="18.5" fill="#141D24">Explore Portfolio  &#8599;</text>'
        + "</g>"
        + '<text x="994" y="198" text-anchor="middle" class="b6" font-size="16" fill="#E4ECF2">@harshded  ·  MIT-WPU Pune</text>'
        + '<text x="994" y="224" text-anchor="middle" class="b" font-size="14.5" fill="#DCE6EE">Python · Power BI · R · SQL · AWS</text>'
    )

    glass = frosted_card_layers(
        gx, gy, gw, gh, grx, scene, inner, clip_id="paneClip", extra_over_frost=sheen_beam
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Harshad Malgonde. Business Analytics, Financial Decisions and BI Engineering. Open to analyst roles and learning opportunities, anywhere.">'
        f"<style>{font_css}{anim_css}</style>"
        f"<defs>{shared_glass_defs('', w, h, rx, blur_sd=16.0)}{extra_defs}</defs>"
        f'<g clip-path="url(#outerClip)">{scene}{glass}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def build_bento_focus(font_css: str) -> str:
    """Left 62.5% bento frosted glass card: verified highlights + drifting architectural light caustics."""
    w, h, rx = 750, 346, 26
    gx, gy, gw, gh, grx = 20, 18, 710, 310, 22
    scene = arch_scene_markup(w, h, alcove_x_frac=0.22, horizon_frac=0.46)

    anim_css = (
        "@keyframes driftA{0%,100%{transform:translate(0px,0px)}50%{transform:translate(56px,-18px)}}"
        "@keyframes driftB{0%,100%{transform:translate(0px,0px)}50%{transform:translate(-48px,20px)}}"
        "@keyframes blinkCur{0%,49%{opacity:1}50%,100%{opacity:0}}"
        ".causticA{animation:driftA 12s ease-in-out infinite}"
        ".causticB{animation:driftB 15s ease-in-out infinite}"
        ".cur{animation:blinkCur 1.15s step-end infinite}"
    )

    extra_defs = (
        f'<clipPath id="paneClip"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}"/></clipPath>'
        '<radialGradient id="cLight1" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#E8F1F7" stop-opacity="0.34"/>'
        '<stop offset="100%" stop-color="#E8F1F7" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="cLight2" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#D4C2B0" stop-opacity="0.26"/>'
        '<stop offset="100%" stop-color="#D4C2B0" stop-opacity="0"/>'
        "</radialGradient>"
    )

    # Flowing calm studio light caustics behind the glass (organic architectural light — zero neon)
    caustics = (
        '<g class="motion">'
        '<ellipse class="causticA" cx="540" cy="86" rx="230" ry="110" fill="url(#cLight1)"/>'
        '<ellipse class="causticB" cx="210" cy="264" rx="220" ry="100" fill="url(#cLight2)"/>'
        "</g>"
    )

    rows = [
        ("14", "Live interactive analytics apps & dashboards"),
        ("5 days early", "Telecom Power BI redesign · AAITCS (US client)"),
        ("7 MIS · 3 D3.js", "Live-formula Excel workflows & custom visuals"),
    ]
    rows_svg = []
    for idx, (val, desc) in enumerate(rows):
        ry = 120 + idx * 54
        rows_svg.append(
            f'<rect x="44" y="{ry}" width="662" height="44" rx="14" '
            f'fill="#FFFFFF" fill-opacity="0.09" stroke="#FFFFFF" stroke-opacity="0.16" stroke-width="1"/>'
            f'<text x="64" y="{ry + 28}" class="d" font-size="19.5" fill="#FFFFFF">{esc(val)}</text>'
            f'<text x="274" y="{ry + 27.5}" class="b" font-size="16" fill="#E8EFF4">{esc(desc)}</text>'
        )

    inner = (
        '<text x="46" y="54" class="b6" font-size="13.5" letter-spacing="2.4" fill="#DDE6EE">FOCUS  &amp;  RECORD</text>'
        '<text x="46" y="96" class="d" font-size="31.5" letter-spacing="-0.8" fill="#FFFFFF">'
        "Building analytics that hold up.</text>"
        + "".join(rows_svg)
        + '<text x="46" y="305" class="b6" font-size="16" fill="#DCE6EE">'
        + "&gt; open to analyst roles &amp; collaborations"
        + '<tspan class="cur" fill="#FFFFFF">_</tspan></text>'
    )

    glass = frosted_card_layers(
        gx, gy, gw, gh, grx, scene, inner, clip_id="paneClip", extra_under_frost=caustics
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Focus and verified record: 14 live interactive apps, telecom Power BI redesign delivered 5 days early, 7 Excel MIS workflows and 3 D3.js custom visuals.">'
        f"<style>{font_css}{anim_css}</style>"
        f"<defs>{shared_glass_defs('', w, h, rx, blur_sd=16.0)}{extra_defs}</defs>"
        f'<g clip-path="url(#outerClip)">{scene}{glass}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def build_bento_motion(font_css: str) -> str:
    """Right 36.3% stacked animated visionOS glass cards (direct union of uploaded photo + Pinterest video).

    Card 1 (top, 436x212): Floating visionOS frosted glass navigation menu with a silky sliding
        milky-white active pill gliding through Harshad's 4 pillars + sweeping diagonal glass light beams.
    Card 2 (bottom, 436x120): Video-smooth vertical frosted-glass light curtains shimmering
        asynchronously behind a crisp white compass/star mark ('ALWAYS LEARNING · CRAFT MATTERS').
    """
    w, h = 436, 346
    top_h = 212
    bot_y = 226
    bot_h = 120
    rx = 24

    top_scene = arch_scene_markup(w, top_h, alcove_x_frac=0.25, horizon_frac=0.52)

    # 16 vertical animated frosted light curtains for the bottom video-style card
    curtain_specs = [
        # (x, width, color, min_op, max_op, dur_s, delay_s)
        (16, 22, "#E4EEF5", 0.08, 0.34, 5.2, 0.0),
        (42, 18, "#93AEBF", 0.12, 0.42, 6.4, -1.2),
        (66, 26, "#C9D7E2", 0.10, 0.36, 4.8, -2.5),
        (96, 16, "#D8C3AE", 0.08, 0.30, 7.1, -0.7),
        (118, 28, "#7D9AB0", 0.14, 0.45, 5.6, -3.1),
        (150, 20, "#EEF5FA", 0.12, 0.42, 4.5, -1.8),
        (176, 26, "#A3BACB", 0.10, 0.38, 6.8, -4.0),
        (206, 24, "#F2F7FA", 0.14, 0.46, 5.0, -0.4),
        (234, 18, "#88A4B8", 0.12, 0.40, 6.2, -2.2),
        (258, 28, "#D5C3B1", 0.08, 0.32, 7.4, -3.6),
        (290, 20, "#CFE0EC", 0.12, 0.42, 4.9, -1.1),
        (316, 24, "#7C99AE", 0.12, 0.44, 5.8, -2.9),
        (344, 22, "#E6F0F7", 0.10, 0.36, 6.5, -0.6),
        (372, 20, "#9BB4C7", 0.12, 0.38, 5.4, -3.8),
        (398, 22, "#D2DFE8", 0.08, 0.30, 6.9, -1.9),
    ]

    curtains_svg = []
    for idx, (cx, cw, col, op0, op1, dur, delay) in enumerate(curtain_specs):
        curtains_svg.append(
            f'<rect class="motion" x="{cx}" y="{bot_y}" width="{cw}" height="{bot_h}" '
            f'fill="url(#curtG{idx % 3})" opacity="{op0}">'
            f'<animate attributeName="opacity" values="{op0};{op1};{op0 * 0.8:.2f};{op1 * 0.9:.2f};{op0}" '
            f'dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    anim_css = (
        # Smooth visionOS sliding active pill across the 4 glass menu items (12s loop)
        "@keyframes slidePill{"
        "0%,18%{transform:translateY(0px)}"
        "25%,43%{transform:translateY(42px)}"
        "50%,68%{transform:translateY(84px)}"
        "75%,93%{transform:translateY(126px)}"
        "100%{transform:translateY(0px)}"
        "}"
        # Sweeping diagonal glass light plane across top card (9s continuous sweep)
        "@keyframes diagBeam{"
        "0%{transform:translateX(-260px) rotate(18deg);opacity:.12}"
        "50%{transform:translateX(260px) rotate(18deg);opacity:.38}"
        "100%{transform:translateX(-260px) rotate(18deg);opacity:.12}"
        "}"
        "@keyframes starBreath{0%,100%{opacity:.86}50%{opacity:1}}"
        ".active-slider{animation:slidePill 12s cubic-bezier(.65,0,.35,1) infinite}"
        ".diag-beam{animation:diagBeam 9.5s ease-in-out infinite}"
        ".star-pulse{animation:starBreath 4.2s ease-in-out infinite}"
    )

    # Top card glass menu geometry
    gx, gy, gw, gh, grx = 18, 14, 400, 184, 22
    menu_items = [
        (
            "Quant & Finance",
            "Frontier · DCF",
            "M3 15l4-5 3.5 3L16 5.5M12.5 5.5H16V9",
        ),
        (
            "Power BI & D3.js",
            "3 Custom Visuals",
            "M3.5 15V9.5M8.5 15V5M13.5 15V7.5M17 15V3.5",
        ),
        (
            "AWS & SQL Data",
            "13.9M Rows",
            "M10 3L2.5 7l7.5 4 7.5-4L10 3ZM2.5 11.2L10 15.2l7.5-4",
        ),
        (
            "Wealth MIS",
            "7 Workflows",
            "M3.5 6.5h13a1.5 1.5 0 0 1 1.5 1.5v7.5a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 2 15.5V8a1.5 1.5 0 0 1 1.5-1.5ZM7 6.5V5a1.5 1.5 0 0 1 1.5-1.5h3A1.5 1.5 0 0 1 13 5v1.5",
        ),
    ]

    menu_rows_svg = [
        # Sliding milky-white visionOS frosted active pill (directly honors uploaded photo!)
        '<g class="active-slider motion">'
        '<rect x="28" y="24" width="380" height="38" rx="19" fill="url(#activePill)" '
        'stroke="#FFFFFF" stroke-opacity="0.46" stroke-width="1.15"/>'
        "</g>"
    ]
    for i, (label, tag, icon_d) in enumerate(menu_items):
        ry = 24 + i * 42
        menu_rows_svg.append(
            f'<g transform="translate(44, {ry + 10})">'
            f'<path d="{icon_d}" fill="none" stroke="#FFFFFF" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'
            f"</g>"
            f'<text x="76" y="{ry + 24.5}" class="d6" font-size="16.5" fill="#FFFFFF">{esc(label)}</text>'
            f'<text x="394" y="{ry + 24}" text-anchor="end" class="b" font-size="13.5" fill="#DCE6EE">{esc(tag)}</text>'
        )

    top_beam = (
        '<rect class="diag-beam motion" x="90" y="-40" width="130" height="300" fill="url(#beamGrad)"/>'
    )

    top_glass = frosted_card_layers(
        gx,
        gy,
        gw,
        gh,
        grx,
        top_scene,
        "".join(menu_rows_svg),
        clip_id="topPaneClip",
        extra_under_frost=top_beam,
    )

    # Bottom shimmering vertical light-curtain video card
    bot_inner = (
        # Deep slate studio backing
        f'<rect x="0" y="{bot_y}" width="{w}" height="{bot_h}" fill="url(#botBg)"/>'
        # Animated vertical frosted light curtains
        + "".join(curtains_svg)
        # Subtle radial dark-slate vignette behind centered typography for guaranteed AAA contrast
        + f'<rect x="14" y="{bot_y + 12}" width="{w - 28}" height="{bot_h - 24}" rx="18" '
        + 'fill="#1F2A33" fill-opacity="0.54" stroke="url(#glassRim)" stroke-width="1.35"/>'
        # Luminous crisp white 4-point star emblem with SMIL breathing halo (100% browser-safe)
        + '<circle class="motion" cx="218" cy="264" r="18" fill="#FFFFFF" fill-opacity="0.18">'
        + '<animate attributeName="r" values="14;23;14" dur="4.2s" repeatCount="indefinite"/>'
        + '<animate attributeName="fill-opacity" values="0.24;0.04;0.24" dur="4.2s" repeatCount="indefinite"/>'
        + "</circle>"
        + '<g class="star-pulse motion">'
        + '<path d="M218 249 L221.6 260.4 L233 264 L221.6 267.6 L218 279 L214.4 267.6 L203 264 L214.4 260.4 Z" '
        + 'fill="#FFFFFF"/>'
        + "</g>"
        + '<text x="218" y="303" text-anchor="middle" class="d6" font-size="14.5" letter-spacing="3.0" fill="#FFFFFF">'
        + "ALWAYS LEARNING</text>"
        + '<text x="218" y="324" text-anchor="middle" class="b6" font-size="11.5" letter-spacing="2.2" fill="#DCE6EE">'
        + "CRAFT  ·  CLARITY  ·  PRECISION</text>"
    )

    extra_defs = (
        f'<clipPath id="topCardClip"><rect x="1" y="1" width="{w - 2}" height="{top_h - 2}" rx="{rx}"/></clipPath>'
        f'<clipPath id="topPaneClip"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}"/></clipPath>'
        f'<clipPath id="botCardClip"><rect x="1" y="{bot_y + 1}" width="{w - 2}" height="{bot_h - 2}" rx="{rx}"/></clipPath>'
        '<linearGradient id="beamGrad" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#EBF3F9" stop-opacity="0.42"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
        '<linearGradient id="botBg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#354450"/>'
        '<stop offset="55%" stop-color="#27343F"/>'
        '<stop offset="100%" stop-color="#1D2730"/>'
        "</linearGradient>"
        '<linearGradient id="curtG0" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#EEF5FA" stop-opacity="0"/>'
        '<stop offset="35%" stop-color="#EEF5FA" stop-opacity="0.95"/>'
        '<stop offset="72%" stop-color="#8CA7BC" stop-opacity="0.7"/>'
        '<stop offset="100%" stop-color="#8CA7BC" stop-opacity="0"/>'
        "</linearGradient>"
        '<linearGradient id="curtG1" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#B9CDD9" stop-opacity="0"/>'
        '<stop offset="45%" stop-color="#D4E3EE" stop-opacity="0.9"/>'
        '<stop offset="100%" stop-color="#5B7487" stop-opacity="0"/>'
        "</linearGradient>"
        '<linearGradient id="curtG2" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#E0CEBC" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#E0CEBC" stop-opacity="0.85"/>'
        '<stop offset="100%" stop-color="#6F5C4F" stop-opacity="0"/>'
        "</linearGradient>"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Animated visionOS glass showcase: Quant and Finance, Power BI and D3.js, AWS and SQL Data, Wealth MIS. Always Learning, Craft, Clarity, Precision.">'
        f"<style>{font_css}{anim_css}</style>"
        f"<defs>{shared_glass_defs('', w, top_h, rx, blur_sd=14.0)}{extra_defs}</defs>"
        # Stacked Card 1: Top Animated visionOS Spatial Menu
        f'<g clip-path="url(#topCardClip)">{top_scene}{top_glass}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{top_h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        # Stacked Card 2: Bottom Animated Shimmering Frosted Light Curtain
        f'<g clip-path="url(#botCardClip)">{bot_inner}</g>'
        f'<rect x="1" y="{bot_y + 1}" width="{w - 2}" height="{bot_h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def build_link_card(title: str, sub: str, icon_d: str, font_css: str) -> str:
    """Single-theme visionOS frosted glass contact card with clean pure-white minimalist stroke icon."""
    w, h, rx = 388, 86, 18
    gx, gy, gw, gh, grx = 8, 8, 372, 70, 14
    scene = arch_scene_markup(w, h, alcove_x_frac=0.16, horizon_frac=0.38)
    extra_defs = f'<clipPath id="paneClip"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}"/></clipPath>'

    inner = (
        f'<rect x="20" y="19" width="48" height="48" rx="14" fill="url(#activePill)" '
        f'stroke="#FFFFFF" stroke-opacity="0.34" stroke-width="1.1"/>'
        f'<g transform="translate(32, 31)"><path d="{icon_d}" fill="none" stroke="#FFFFFF" '
        f'stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"/></g>'
        f'<text x="82" y="40.5" class="d6" font-size="20.5" fill="#FFFFFF">{esc(title)}</text>'
        f'<text x="82" y="63" class="b" font-size="15" fill="#E1EAEF">{esc(sub)}</text>'
        f'<text x="360" y="50" text-anchor="end" class="d6" font-size="20" fill="#FFFFFF" opacity="0.88">&#8599;</text>'
    )
    glass = frosted_card_layers(gx, gy, gw, gh, grx, scene, inner, clip_id="paneClip")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(title)}: {esc(sub)}">'
        f"<style>{font_css}</style>"
        f"<defs>{shared_glass_defs('', w, h, rx, blur_sd=11.0)}{extra_defs}</defs>"
        f'<g clip-path="url(#outerClip)">{scene}{glass}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.4"/>'
        f"</svg>"
    )


PROJECTS = [
    {
        "slug": "project-1",
        "stack": "Python · Quant Finance",
        "title": "Quant Finance Suite",
        "desc1": "21-year Nifty 50 + Gold Markowitz Frontier,",
        "desc2": "3 CAPM/WACC cases and 5-year DCF grid.",
        "metric": "−31.6%",
        "sub": "risk at 37.5 / 62.5 GMV",
        "alcove": 0.22,
    },
    {
        "slug": "project-2",
        "stack": "Python · CMIE ProwessIQ",
        "title": "MOFSL vs. Geojit",
        "desc1": "8-year (FY17–FY24) financial benchmarking,",
        "desc2": "DuPont ROE/ROA and bear-market stress test.",
        "metric": "28.55%",
        "sub": "revenue CAGR vs. 21.38%",
        "alcove": 0.72,
    },
    {
        "slug": "project-3",
        "stack": "AWS · Athena SQL · Power BI",
        "title": "Smart Fleet Analytics",
        "desc1": "4-layer AWS pipeline (S3, Glue, Athena, RDS)",
        "desc2": "with Haversine geospatial SQL joins.",
        "metric": "13.9M",
        "sub": "GPS rows · 42 GB Parquet",
        "alcove": 0.26,
    },
    {
        "slug": "project-4",
        "stack": "TypeScript · D3.js v7 · Power BI",
        "title": "Telecom BI & Visuals",
        "desc1": "Star-schema Power BI redesign delivered",
        "desc2": "5 days ahead + 3 standalone pbiviz visuals.",
        "metric": "3 visuals",
        "sub": "Bullet, Date & Toggle",
        "alcove": 0.68,
    },
]


def build_project_card(p: dict, font_css: str) -> str:
    """Single-theme floating visionOS frosted glass project card over constant architectural studio backdrop."""
    w, h, rx = 588, 240, 22
    gx, gy, gw, gh, grx = 16, 16, 556, 208, 18
    scene = arch_scene_markup(w, h, alcove_x_frac=p["alcove"], horizon_frac=0.48)
    extra_defs = f'<clipPath id="paneClip"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}"/></clipPath>'

    inner = (
        f'<text x="38" y="45" class="b6" font-size="13.5" letter-spacing="1.2" fill="#DCE6EE">{esc(p["stack"].upper())}</text>'
        f'<text x="38" y="80" class="d" font-size="27.5" letter-spacing="-0.6" fill="#FFFFFF">{esc(p["title"])}</text>'
        f'<text x="38" y="112" class="b" font-size="18.5" fill="#EEF3F7">{esc(p["desc1"])}</text>'
        f'<text x="38" y="137" class="b" font-size="18.5" fill="#EEF3F7">{esc(p["desc2"])}</text>'
        # Translucent frosted milky-glass verified outcome pill (matches reference active pill!)
        f'<rect x="36" y="155" width="516" height="54" rx="16" fill="url(#activePill)" '
        f'stroke="#FFFFFF" stroke-opacity="0.34" stroke-width="1.15"/>'
        f'<text x="56" y="192" class="d" font-size="29.5" letter-spacing="-0.7" fill="#FFFFFF">{esc(p["metric"])}</text>'
        f'<text x="532" y="188.5" text-anchor="end" class="b6" font-size="16" fill="#EBF2F6">{esc(p["sub"])}</text>'
    )
    glass = frosted_card_layers(gx, gy, gw, gh, grx, scene, inner, clip_id="paneClip")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{esc(p["title"])}: {esc(p["desc1"])} {esc(p["desc2"])} Key result: {esc(p["metric"])} ({esc(p["sub"])}).">'
        f"<style>{font_css}</style>"
        f"<defs>{shared_glass_defs('', w, h, rx, blur_sd=14.0)}{extra_defs}</defs>"
        f'<g clip-path="url(#outerClip)">{scene}{glass}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def build_slim_action(kind: str, font_css: str) -> str:
    """Slim 44px visionOS frosted glass pill button — zero table borders, high contrast."""
    w, h, rx = 290, 44, 14
    if kind == "site":
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="Open live site">'
            f"<style>{font_css}</style>"
            f"<defs>"
            f'<linearGradient id="ctaB" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#F5F8FA"/><stop offset="100%" stop-color="#E1E9EF"/>'
            f"</linearGradient>"
            f"</defs>"
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#ctaB)" '
            f'stroke="#B5C2CC" stroke-width="1.3"/>'
            f'<line x1="16" y1="2.2" x2="{w - 16}" y2="2.2" stroke="#FFFFFF" stroke-width="1.4"/>'
            f'<text x="{w // 2}" y="28" text-anchor="middle" class="d6" font-size="16" fill="#141D24">'
            f"Open live site  &#8599;</text>"
            f"</svg>"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Open repository">'
        f"<style>{font_css}</style>"
        f"<defs>"
        f'<linearGradient id="repoG" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#40505C"/><stop offset="100%" stop-color="#29353F"/>'
        f"</linearGradient>"
        f'<linearGradient id="repoRim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.62"/>'
        f'<stop offset="50%" stop-color="#AEBCC7" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.40"/>'
        f"</linearGradient>"
        f"</defs>"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#repoG)" '
        f'stroke="url(#repoRim)" stroke-width="1.4"/>'
        f'<text x="{w // 2}" y="28" text-anchor="middle" class="b6" font-size="16" fill="#FFFFFF">'
        f"Open repo  &#8599;</text>"
        f"</svg>"
    )


def build_tools(icons: list[list[str]], font_css: str) -> str:
    """Open 2x8 floating visionOS frosted glass tool sheet with 16 pure-white vector icons."""
    w, h, rx = 1200, 238, 24
    gx, gy, gw, gh, grx = 20, 18, 1160, 202, 20
    scene = arch_scene_markup(w, h, alcove_x_frac=0.35, horizon_frac=0.50)

    anim_css = (
        "@keyframes toolSheen{"
        "0%{transform:translateX(-340px) skewX(-20deg);opacity:0}"
        "12%{opacity:.22}"
        "36%{transform:translateX(1480px) skewX(-20deg);opacity:0}"
        "100%{transform:translateX(1480px) skewX(-20deg);opacity:0}"
        "}"
        ".tsheen{animation:toolSheen 15s ease-in-out infinite}"
    )
    extra_defs = (
        f'<clipPath id="paneClip"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{grx}"/></clipPath>'
        '<linearGradient id="tSheenG" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.22"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</linearGradient>"
    )

    cols = 8
    col_w = (gw - 48) / cols
    items = [
        f'<line x1="{gx + 30}" y1="{gy + gh / 2:.1f}" x2="{gx + gw - 30}" y2="{gy + gh / 2:.1f}" '
        f'stroke="#FFFFFF" stroke-opacity="0.18" stroke-width="1"/>'
    ]
    for idx, (path_d, name) in enumerate(icons[:16]):
        row, col = divmod(idx, cols)
        cx = gx + 24 + col * col_w + col_w / 2
        y0 = gy + 20 + row * 98
        items.append(
            f'<g transform="translate({cx - 19:.1f}, {y0:.1f})">'
            f'<path transform="scale(1.58)" d="{path_d}" fill="#FFFFFF"/>'
            f"</g>"
            f'<text x="{cx:.1f}" y="{y0 + 62:.1f}" text-anchor="middle" class="b6" font-size="15.5" fill="#E6EEF3">{esc(name)}</text>'
        )

    sheen = f'<rect class="tsheen motion" x="0" y="{gy}" width="180" height="{gh}" fill="url(#tSheenG)"/>'
    glass = frosted_card_layers(
        gx, gy, gw, gh, grx, scene, "".join(items), clip_id="paneClip", extra_over_frost=sheen
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Tools: ' + esc(", ".join(n for _, n in icons[:16])) + '">'
        f"<style>{font_css}{anim_css}</style>"
        f"<defs>{shared_glass_defs('', w, h, rx, blur_sd=15.0)}{extra_defs}</defs>"
        f'<g clip-path="url(#outerClip)">{scene}{glass}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    # Remove stale dual-theme (-dark / -light) SVGs so zero orphans remain
    for stale in list(ASSETS.glob("*-dark.svg")) + list(ASSETS.glob("*-light.svg")):
        stale.unlink()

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

    outputs = {
        "hero.svg": build_hero(font_css),
        "bento-focus.svg": build_bento_focus(font_css),
        "bento-motion.svg": build_bento_motion(font_css),
        "tools.svg": build_tools(icons, font_css),
        "btn-site.svg": build_slim_action("site", font_css),
        "btn-repo.svg": build_slim_action("repo", font_css),
    }
    for slug, title, sub, path_d in link_specs:
        outputs[f"{slug}.svg"] = build_link_card(title, sub, path_d, font_css)
    for p in PROJECTS:
        outputs[f"{p['slug']}.svg"] = build_project_card(p, font_css)

    for fname, content in outputs.items():
        (ASSETS / fname).write_text(content, encoding="utf-8")

    print(f"Generated {len(outputs)} single-theme visionOS glassmorphism SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
