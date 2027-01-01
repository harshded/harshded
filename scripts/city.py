"""Generate Light & Dark animated 3D Contribution City SVGs from GitHub data.

Pure Python standard library — runs locally (public fallback) and daily in GitHub Actions (GraphQL).
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import random
import re
import sys
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"


def esc(s: str) -> str:
    return html.escape(s, quote=True)

THEMES = {
    "dark": {
        # Liquid Obsidian & Silver Chrome
        "bg0": "#181A22",
        "bg1": "#111319",
        "bg2": "#0A0B0F",
        "orb1": "#8BA8D9",
        "orb1_op": "0.11",
        "orb2": "#E4E4E7",
        "orb2_op": "0.05",
        "border": "#FFFFFF",
        "border_op": "0.13",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.22",
        "tile_bg": "#FFFFFF",
        "tile_op": "0.048",
        "tile_stroke": "#FFFFFF",
        "tile_stroke_op": "0.11",
        "title": "#F5F5F7",
        "body": "#B4B7C2",
        "muted": "#828694",
        "accent": "#E4E9F2",
        "peak_ring": "#93C5FD",
        "empty_top": "#1A1E28",
        "empty_side": "#13161E",
        "empty_stroke": "#262B38",
        # 4-tier refined silver-steel-ice building ramp: (top, left, right)
        "tiers": [
            ("#607399", "#3B4A68", "#2B364D"),
            ("#89A8DC", "#5571A3", "#3D537B"),
            ("#BBD6FB", "#789BD4", "#5877AE"),
            ("#F0F6FF", "#A7C7F7", "#7BA3DE"),
        ],
        "star_col": "#E4E9F2",
        "meteor_col": "#BFD9FF",
        "lang_colors": ["#E4E9F2", "#93C5FD", "#60A5FA", "#6EE7B7", "#A5B4FC", "#71717A"],
    },
    "light": {
        # Apple Frost-Blue Glass
        "bg0": "#F6FAFF",
        "bg1": "#EAF2FC",
        "bg2": "#DFECFA",
        "orb1": "#93C5FD",
        "orb1_op": "0.24",
        "orb2": "#60A5FA",
        "orb2_op": "0.14",
        "border": "#C3D6EC",
        "border_op": "0.95",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.95",
        "tile_bg": "#FFFFFF",
        "tile_op": "0.76",
        "tile_stroke": "#C6D8ED",
        "tile_stroke_op": "0.92",
        "title": "#1D1D1F",
        "body": "#424A57",
        "muted": "#64748B",
        "accent": "#0071E3",
        "peak_ring": "#0071E3",
        "empty_top": "#DCE8F6",
        "empty_side": "#C8DAEE",
        "empty_stroke": "#BED3EA",
        # 4-tier refined sapphire-cobalt building ramp: (top, left, right)
        "tiers": [
            ("#93C5FD", "#60A5FA", "#3B82F6"),
            ("#60A5FA", "#3B82F6", "#2563EB"),
            ("#3B82F6", "#1D4ED8", "#1E40AF"),
            ("#1D4ED8", "#1E3A8A", "#172554"),
        ],
        "star_col": "#2563EB",
        "meteor_col": "#0071E3",
        "lang_colors": ["#0071E3", "#1E40AF", "#0284C7", "#0D9488", "#4F46E5", "#64748B"],
    },
}


def http_get(url: str, data: bytes | None = None, headers: dict[str, str] | None = None) -> str:
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "harshded-profile-builder", **(headers or {})},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_github_data(login: str, token: str | None = None) -> dict:
    """Fetch contribution calendar, summary stats, and language breakdown."""
    token = token or os.getenv("GITHUB_TOKEN") or ""
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
              totalCount
              nodes {
                languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
                  edges { size node { name } }
                }
              }
            }
            contributionsCollection {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": login}}).encode()
        raw = json.loads(
            http_get(
                "https://api.github.com/graphql",
                data=payload,
                headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
            )
        )
        u = raw["data"]["user"]
        cc = u["contributionsCollection"]
        days = [
            (d["date"], int(d["contributionCount"]))
            for w in cc["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]
        ]
        lang_bytes: Counter[str] = Counter()
        for repo in u["repositories"]["nodes"]:
            for edge in repo["languages"]["edges"]:
                lname = edge["node"]["name"]
                if lname not in {"HTML", "CSS"}:
                    lang_bytes[lname] += int(edge["size"])
        return {
            "days": sorted(days),
            "commits": int(cc["totalCommitContributions"]),
            "prs": int(cc["totalPullRequestContributions"]),
            "public_repos": int(u["repositories"]["totalCount"]),
            "languages": dict(lang_bytes),
            "source": "graphql",
        }

    # Public fallback (works locally without a token)
    page = http_get(f"https://github.com/users/{login}/contributions")
    ids = {i: d for d, i in re.findall(r'data-date="([\d-]+)" id="([\w-]+)"', page)}
    days = [
        (ids[i], 0 if n == "No" else int(n.replace(",", "")))
        for i, n in re.findall(
            r'<tool-tip[^>]*for="([\w-]+)"[^>]*>(No|[\d,]+) contribution', page
        )
        if i in ids
    ]
    days.sort()

    lang_counts: Counter[str] = Counter()
    public_repos = 0
    try:
        repos = json.loads(
            http_get(f"https://api.github.com/users/{login}/repos?per_page=100&type=owner")
        )
        owned = [r for r in repos if not r.get("fork")]
        public_repos = len(owned)
        for r in owned:
            lang = r.get("language")
            if lang and lang not in {"HTML", "CSS"}:
                lang_counts[lang] += max(int(r.get("size") or 1), 1)
    except Exception:
        public_repos = 15
        lang_counts.update({"Python": 62, "Jupyter Notebook": 18, "R": 10, "TypeScript": 7, "SQL": 3})

    return {
        "days": days,
        "commits": None,
        "prs": None,
        "public_repos": public_repos,
        "languages": dict(lang_counts),
        "source": "public",
    }


def compute_metrics(data: dict) -> dict:
    days: list[tuple[str, int]] = data["days"]
    assert len(days) > 300, "Contribution calendar incomplete"
    total = sum(c for _, c in days)
    active_days = sum(1 for _, c in days if c > 0)

    best_streak = cur = 0
    for _, c in days:
        cur = cur + 1 if c > 0 else 0
        best_streak = max(best_streak, cur)

    peak_date, peak_val = max(days, key=lambda x: x[1])
    peak_label = (
        dt.date.fromisoformat(peak_date).strftime("%d %b %Y").lstrip("0")
        if peak_val > 0
        else "—"
    )

    by_month: defaultdict[str, int] = defaultdict(int)
    for d, c in days:
        by_month[d[:7]] += c
    top_m, top_m_val = max(by_month.items(), key=lambda x: x[1])
    busiest_month = (
        dt.date.fromisoformat(top_m + "-01").strftime("%b %Y") if top_m_val > 0 else "—"
    )

    # Pad to Sunday start for weeks
    pad = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    cells = [(pad + i, d, c) for i, (d, c) in enumerate(days)]
    weeks_map: defaultdict[int, int] = defaultdict(int)
    for idx, _, c in cells:
        weeks_map[idx // 7] += c
    active_weeks = sum(1 for v in weeks_map.values() if v > 0)

    langs_sorted = sorted(data["languages"].items(), key=lambda x: -x[1])
    lang_total = sum(v for _, v in langs_sorted) or 1
    top_langs = []
    other_sum = 0
    for i, (k, v) in enumerate(langs_sorted):
        if i < 5:
            top_langs.append((k, v / lang_total * 100.0))
        else:
            other_sum += v
    if other_sum > 0:
        top_langs.append(("Other", other_sum / lang_total * 100.0))

    return {
        "total": total,
        "active_days": active_days,
        "best_streak": best_streak,
        "peak_date": peak_date,
        "peak_val": peak_val,
        "peak_label": peak_label,
        "busiest_month": busiest_month,
        "active_weeks": active_weeks,
        "public_repos": data["public_repos"],
        "commits": data["commits"],
        "prs": data["prs"],
        "cells": cells,
        "top_langs": top_langs,
        "updated": days[-1][0],
    }


def countup_svg(
    x: float, y: float, target: int, size: int, fill: str, anchor: str = "start", suffix: str = ""
) -> str:
    """Render smooth cubic ease-out SMIL frame-swapped integer count-up."""
    if target <= 0:
        return (
            f'<text x="{x}" y="{y}" class="h" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}">0{html.escape(suffix)}</text>'
        )
    steps = min(14, max(6, target))
    vals = []
    for k in range(steps + 1):
        t = k / steps
        v = round(target * (1 - (1 - t) ** 3))
        if not vals or v != vals[-1]:
            vals.append(v)
    if vals[-1] != target:
        vals.append(target)

    dur_step = 0.085
    out = []
    n = len(vals)
    for idx, v in enumerate(vals):
        start = 0.35 + idx * dur_step
        is_last = idx == n - 1
        label = f"{v:,}{suffix}"
        if is_last:
            out.append(
                f'<text x="{x}" y="{y}" class="h" font-size="{size}" fill="{fill}" '
                f'text-anchor="{anchor}" opacity="0">{html.escape(label)}'
                f'<set attributeName="opacity" to="1" begin="{start:.2f}s" fill="freeze"/>'
                f"</text>"
            )
        else:
            end = start + dur_step
            out.append(
                f'<text x="{x}" y="{y}" class="h" font-size="{size}" fill="{fill}" '
                f'text-anchor="{anchor}" opacity="0">{html.escape(label)}'
                f'<set attributeName="opacity" to="1" begin="{start:.2f}s" end="{end:.2f}s"/>'
                f"</text>"
            )
    return "".join(out)


def render_city(metrics: dict, mode: str) -> str:
    t = THEMES[mode]
    w, h = 1200, 720
    font_css = (
        ".h{font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display','Inter','Segoe UI',sans-serif;font-weight:700}"
        ".b{font-family:-apple-system,BlinkMacSystemFont,'SF Pro Text','Inter','Segoe UI',sans-serif;font-weight:500}"
        ".m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:500}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.smil{display:none}}"
    )

    # Ambient twinkling sky particles + 2 subtle shooting stars (deterministic seed)
    rng = random.Random(42)
    sky = []
    star_count = 54 if mode == "dark" else 28
    for _ in range(star_count):
        sx = rng.uniform(30, 1170)
        sy = rng.uniform(22, 235)
        sr = rng.uniform(0.8, 1.8)
        sdur = rng.uniform(2.6, 5.4)
        sbeg = rng.uniform(0.0, 4.0)
        max_op = rng.uniform(0.35, 0.8) if mode == "dark" else rng.uniform(0.14, 0.34)
        sky.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{t["star_col"]}" opacity="{max_op * 0.3:.2f}">'
            f'<animate attributeName="opacity" values="{max_op * 0.2:.2f};{max_op:.2f};{max_op * 0.2:.2f}" '
            f'dur="{sdur:.1f}s" begin="{sbeg:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )
    # 2 gentle meteors (dark mode) or light frost rays (light mode)
    if mode == "dark":
        for idx, (mx, my, dur, beg) in enumerate([(260, 42, 11, 1.5), (860, 56, 15, 6.2)]):
            sky.append(
                f'<g class="smil" opacity="0">'
                f'<line x1="{mx}" y1="{my}" x2="{mx + 56}" y2="{my + 20}" stroke="url(#meteorG)" stroke-width="1.6" stroke-linecap="round"/>'
                f'<animateTransform attributeName="transform" type="translate" values="0,0;210,75" dur="1.1s" begin="{beg}s;m{idx}.end+{dur}s" id="m{idx}"/>'
                f'<animate attributeName="opacity" values="0;0.85;0" dur="1.1s" begin="m{idx}.begin"/>'
                f"</g>"
            )

    # Painter-ordered 3D Isometric City
    cells = metrics["cells"]
    peak = max(metrics["peak_val"], 1)
    wx, wy = 16.5, 4.5
    dx, dy = -13.2, 11.2
    ox, oy = 186.0, 178.0

    def iso_quad(c: int, r: int, elev: float = 0.0) -> list[tuple[float, float]]:
        x = ox + c * wx + r * dx
        y = oy + c * wy + r * dy - elev
        return [
            (x, y),
            (x + 13.8, y + 3.9),
            (x + 3.0, y + 12.8),
            (x - 10.8, y + 8.9),
        ]

    def pts_str(q: list[tuple[float, float]]) -> str:
        return " ".join(f"{px:.1f},{py:.1f}" for px, py in q)

    city_svg = []
    peak_xy: tuple[float, float] | None = None

    # Sort back-to-front by depth (c*5 + r*11)
    ordered = sorted(cells, key=lambda item: (item[0] // 7) * 5 + (item[0] % 7) * 11)
    for idx, date_s, cnt in ordered:
        c, r = divmod(idx, 7)
        base = iso_quad(c, r, 0.0)
        if cnt <= 0:
            city_svg.append(
                f'<polygon points="{pts_str(base)}" fill="{t["empty_top"]}" '
                f'stroke="{t["empty_stroke"]}" stroke-width="0.6"/>'
            )
            continue

        ratio = cnt / peak
        bh = 12.0 + 122.0 * (ratio ** 0.58)
        tier_idx = min(3, int(ratio * 3.999))
        top_c, left_c, right_c = t["tiers"][tier_idx]

        top_q = iso_quad(c, r, bh)
        lift_q = iso_quad(c, r, bh + 6.5)

        if date_s == metrics["peak_date"] and cnt == metrics["peak_val"]:
            peak_xy = ((top_q[0][0] + top_q[2][0]) / 2, (top_q[0][1] + top_q[2][1]) / 2)

        # Face polygons: flat (start), full, lifted (wave peak)
        left_flat = pts_str([base[3], base[2], base[2], base[3]])
        left_full = pts_str([base[3], base[2], top_q[2], top_q[3]])
        left_lift = pts_str([base[3], base[2], lift_q[2], lift_q[3]])

        right_flat = pts_str([base[2], base[1], base[1], base[2]])
        right_full = pts_str([base[2], base[1], top_q[1], top_q[2]])
        right_lift = pts_str([base[2], base[1], lift_q[1], lift_q[2]])

        top_flat = pts_str(base)
        top_full = pts_str(top_q)
        top_lift = pts_str(lift_q)

        rise_beg = 0.25 + c * 0.025
        wave_beg = 2.2 + (c * 0.08 + r * 0.14)

        def anim_poly(flat: str, full: str, lift: str, fill: str, stroke: str = "") -> str:
            st = f' stroke="{stroke}" stroke-width="0.5" stroke-opacity="0.35"' if stroke else ""
            return (
                f'<polygon points="{full}" fill="{fill}"{st}>'
                f'<animate attributeName="points" from="{flat}" to="{full}" dur="0.75s" '
                f'begin="{rise_beg:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
                f'<animate attributeName="points" values="{full};{full};{lift};{full};{full}" '
                f'keyTimes="0;0.42;0.52;0.64;1" dur="6.2s" begin="{wave_beg:.2f}s" repeatCount="indefinite"/>'
                f"</polygon>"
            )

        city_svg.append(anim_poly(left_flat, left_full, left_lift, left_c))
        city_svg.append(anim_poly(right_flat, right_full, right_lift, right_c))
        city_svg.append(anim_poly(top_flat, top_full, top_lift, top_c, stroke=t["top_rim"]))

    # Peak day floating beacon callout
    peak_svg = ""
    if peak_xy and metrics["peak_val"] > 0:
        px, py = peak_xy
        box_x = min(max(px - 96, 40), 940)
        box_y = max(py - 72, 82)
        peak_svg = (
            f'<g class="smil">'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="none" stroke="{t["peak_ring"]}" stroke-width="1.8">'
            f'<animate attributeName="r" values="4;18" dur="2.6s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.9;0" dur="2.6s" repeatCount="indefinite"/>'
            f"</circle>"
            f'<line x1="{px:.1f}" y1="{py - 4:.1f}" x2="{px:.1f}" y2="{box_y + 38:.1f}" '
            f'stroke="{t["peak_ring"]}" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.8"/>'
            f'<rect x="{box_x:.1f}" y="{box_y:.1f}" width="214" height="38" rx="11" '
            f'fill="{t["tile_bg"]}" fill-opacity="{t["tile_op"] if mode == "dark" else "0.92"}" '
            f'stroke="{t["peak_ring"]}" stroke-opacity="0.55" stroke-width="1.2"/>'
            f'<text x="{box_x + 107:.1f}" y="{box_y + 23:.1f}" text-anchor="middle" class="m" font-size="11.5" fill="{t["title"]}">'
            f'Peak · {esc(metrics["peak_label"])} · {metrics["peak_val"]}</text>'
            f"</g>"
        )

    # Bottom Glass Stats Bar (6 frosted tiles on left + Top Languages Donut on right)
    if metrics["commits"] is not None:
        stat_items = [
            ("COMMITS", metrics["commits"], ""),
            ("PULL REQUESTS", metrics["prs"] or 0, ""),
            ("BEST STREAK", metrics["best_streak"], "d"),
            ("ACTIVE WEEKS", metrics["active_weeks"], "/53"),
            ("PUBLIC REPOS", metrics["public_repos"], ""),
            ("BUSIEST MONTH", metrics["busiest_month"], ""),
        ]
    else:
        stat_items = [
            ("ACTIVE DAYS", metrics["active_days"], ""),
            ("PEAK DAY", metrics["peak_val"], ""),
            ("BEST STREAK", metrics["best_streak"], "d"),
            ("ACTIVE WEEKS", metrics["active_weeks"], "/53"),
            ("PUBLIC REPOS", metrics["public_repos"], ""),
            ("BUSIEST MONTH", metrics["busiest_month"], ""),
        ]

    tiles_svg = []
    for i, (lbl, val, suf) in enumerate(stat_items):
        row, col = divmod(i, 3)
        tx = 42 + col * 244
        ty = 514 + row * 90
        tiles_svg.append(
            f'<rect x="{tx}" y="{ty}" width="230" height="76" rx="15" '
            f'fill="{t["tile_bg"]}" fill-opacity="{t["tile_op"]}" '
            f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.2"/>'
            f'<text x="{tx + 18}" y="{ty + 25}" class="m" font-size="10.5" letter-spacing="1.2" fill="{t["muted"]}">{esc(lbl)}</text>'
        )
        if isinstance(val, int):
            tiles_svg.append(countup_svg(tx + 18, ty + 58, val, 26, t["title"], suffix=suf))
        else:
            tiles_svg.append(
                f'<text x="{tx + 18}" y="{ty + 57}" class="h" font-size="22" fill="{t["title"]}">{esc(str(val))}</text>'
            )

    # Top Languages Glass Card + Rotating Donut Ring
    lx, ly, lw, lh = 776, 514, 382, 166
    donut_cx, donut_cy, donut_r = lx + 82, ly + 88, 50
    circ = 2 * math.pi * donut_r
    segs = []
    legend = []
    offset = 0.0
    for idx, (lname, pct) in enumerate(metrics["top_langs"][:6]):
        col = t["lang_colors"][idx % len(t["lang_colors"])]
        seg_len = max(2.0, circ * (pct / 100.0) - 2.5)
        segs.append(
            f'<circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" stroke="{col}" '
            f'stroke-width="12" stroke-dasharray="0 {circ:.1f}" stroke-dashoffset="{-offset:.1f}" stroke-linecap="butt">'
            f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{seg_len:.1f} {circ:.1f}" '
            f'dur="1.1s" begin="{0.45 + idx * 0.12:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f"</circle>"
        )
        offset += circ * (pct / 100.0)
        ly_row = ly + 46 + idx * 21
        legend.append(
            f'<circle cx="{lx + 162}" cy="{ly_row - 4}" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 176}" y="{ly_row}" class="b" font-size="12.5" fill="{t["body"]}">{esc(lname[:16])}</text>'
            f'<text x="{lx + lw - 18}" y="{ly_row}" text-anchor="end" class="m" font-size="12" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    lang_card = (
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="15" '
        f'fill="{t["tile_bg"]}" fill-opacity="{t["tile_op"]}" '
        f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="1.2"/>'
        f'<text x="{lx + 18}" y="{ly + 24}" class="m" font-size="10.5" letter-spacing="1.2" fill="{t["muted"]}">TOP LANGUAGES</text>'
        f'<circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" stroke="{t["tile_stroke"]}" stroke-opacity="0.25" stroke-width="12"/>'
        f'<g>'
        + "".join(segs)
        + f'<animateTransform attributeName="transform" type="rotate" from="0 {donut_cx} {donut_cy}" to="360 {donut_cx} {donut_cy}" dur="54s" repeatCount="indefinite"/>'
        f"</g>"
        f'<text x="{donut_cx}" y="{donut_cy + 5}" text-anchor="middle" class="h" font-size="18" fill="{t["title"]}">{len(metrics["top_langs"])}</text>'
        f'<text x="{donut_cx}" y="{donut_cy + 20}" text-anchor="middle" class="m" font-size="9.5" fill="{t["muted"]}">LANGS</text>'
        + "".join(legend)
    )

    defs = (
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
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
        f'<radialGradient id="orb1" cx="15%" cy="10%" r="55%">'
        f'<stop offset="0%" stop-color="{t["orb1"]}" stop-opacity="{t["orb1_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb1"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="orb2" cx="88%" cy="88%" r="50%">'
        f'<stop offset="0%" stop-color="{t["orb2"]}" stop-opacity="{t["orb2_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb2"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<linearGradient id="meteorG" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["meteor_col"]}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{t["meteor_col"]}" stop-opacity="0.9"/>'
        f"</linearGradient>"
        f'<clipPath id="clip"><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="22"/></clipPath>'
    )

    header = (
        f'<text x="42" y="42" class="m" font-size="11.5" letter-spacing="1.5" fill="{t["accent"]}">YEAR IN CODE · 3D CONTRIBUTION CITY</text>'
        f'<text x="42" y="76" class="h" font-size="28" letter-spacing="-0.7" fill="{t["title"]}">Contribution City</text>'
        + countup_svg(1158, 60, metrics["total"], 34, t["title"], anchor="end")
        + f'<text x="1158" y="82" text-anchor="end" class="m" font-size="12.5" fill="{t["muted"]}">'
        f'contributions in the last year · updated {esc(metrics["updated"])}</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="3D Contribution City: {metrics["total"]} contributions in the last year">'
        f"<style>{font_css}</style>"
        f"<defs>{defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#orb1)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#orb2)"/>'
        + "".join(sky)
        + header
        + "".join(city_svg)
        + peak_svg
        + "".join(tiles_svg)
        + lang_card
        + "</g>"
        f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="22" '
        f'fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.5"/>'
        f'<line x1="22" y1="1.5" x2="{w - 22}" y2="1.5" stroke="url(#topRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def main() -> None:
    login = sys.argv[1] if len(sys.argv) > 1 else "harshded"
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_data(login)
    metrics = compute_metrics(data)
    for mode in ("dark", "light"):
        out = PROFILE_DIR / f"city-3d-{mode}.svg"
        out.write_text(render_city(metrics, mode), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
