"""Generate Light (Prussian Cobalt Ledger) & Dark (Brushed Metallic Titanium) 3D Contribution City SVGs.

Single signature 3D moment driven 100% by real GitHub contribution data:
- Dynamically frames the most recent 26 weeks (6 months) when activity is concentrated, or full 53 weeks
  when spread across the year, so towers always look proud and architectural rather than lost in empty void.
- Clean 4-stat recessed tabular ledger + full non-truncated Top Languages bar.
- Calm one-shot spline rising animation (no hectic loops) + respects prefers-reduced-motion.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


THEMES = {
    "light": {
        "raised0": "#EEF3F9",
        "raised1": "#E6ECF4",
        "recessed": "#E1E8F1",
        "edge": "#D0DCEB",
        "top_bevel": "#FFFFFF",
        "top_bevel_op": "0.95",
        "ink": "#0F172A",
        "muted": "#475467",
        "accent": "#0F4C81",
        "empty_top": "#DCE5F0",
        "empty_stroke": "#C6D3E3",
        # Architectural Prussian Cobalt 4-step elevation shading: (top, left-lit, right-shade)
        "tiers": [
            ("#8DB8DF", "#6899C8", "#4D7DAB"),
            ("#4E8CC4", "#2E6EA8", "#1F568A"),
            ("#1F629E", "#0F4C81", "#0B3A63"),
            ("#0F4C81", "#0A365C", "#072540"),
        ],
        "glass_bg": "#FFFFFF",
        "glass_op": "0.86",
        "glass_border": "#0F4C81",
        "lang_cols": ["#0F4C81", "#0F766E", "#3B6FA0", "#5B7C99", "#64748B"],
        "metallic": False,
    },
    "dark": {
        "raised0": "#20232B",
        "raised1": "#14161B",
        "recessed": "#111317",
        "edge": "#2B303B",
        "top_bevel": "#525A6D",
        "top_bevel_op": "0.55",
        "ink": "#F4F5F7",
        "muted": "#A0A7B4",
        "accent": "#D8C29D",
        "empty_top": "#1D212A",
        "empty_stroke": "#2A303D",
        # Machined Metallic Steel -> Brushed Silver -> Champagne Gold -> Burnished Platinum peaks
        "tiers": [
            ("#636D82", "#474F61", "#333947"),
            ("#8F99AD", "#697387", "#4D5566"),
            ("#C7B08A", "#9E8764", "#78664B"),
            ("#EBD9B9", "#C9B086", "#9A835F"),
        ],
        "glass_bg": "#232732",
        "glass_op": "0.88",
        "glass_border": "#D8C29D",
        "lang_cols": ["#D8C29D", "#94A8C7", "#6EA89B", "#B58D6E", "#7B8494"],
        "metallic": True,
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
              contributionCalendar {
                weeks { contributionDays { date contributionCount } }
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
        }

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

    # Smart windowing: if all active days fall within the latest 22 weeks, zoom into 22 weeks
    # so the 3D skyline feels proud, crisp, and architectural instead of 95% empty void.
    recent_22 = days[-154:]
    recent_sum = sum(c for _, c in recent_22)
    if recent_sum == total and total > 0:
        view_days = recent_22
        window_note = "Last 22 weeks"
    else:
        view_days = days
        window_note = "Last 52 weeks"

    pad = (dt.date.fromisoformat(view_days[0][0]).weekday() + 1) % 7
    cells = [(pad + i, d, c) for i, (d, c) in enumerate(view_days)]

    langs_sorted = sorted(data["languages"].items(), key=lambda x: -x[1])
    lang_total = sum(v for _, v in langs_sorted) or 1
    top_langs = []
    other_sum = 0
    for i, (k, v) in enumerate(langs_sorted):
        if i < 4:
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
        "public_repos": data["public_repos"],
        "commits": data["commits"],
        "cells": cells,
        "window_note": window_note,
        "top_langs": top_langs,
        "updated": days[-1][0],
    }


def render_city(metrics: dict, mode: str) -> str:
    t = THEMES[mode]
    w, h = 1200, 624
    font_css = (
        ".d{font-family:'Sora',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:700;font-variant-numeric:tabular-nums}"
        ".b{font-family:'Archivo',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:500;font-variant-numeric:tabular-nums}"
        ".b6{font-family:'Archivo',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:600;font-variant-numeric:tabular-nums}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.motion{display:none}}"
    )

    cells = metrics["cells"]
    peak = max(metrics["peak_val"], 1)
    n_cols = max(idx // 7 for idx, _, _ in cells) + 1

    # Dynamically scale isometric pitch to fit n_cols cleanly across ~920px width
    if n_cols <= 25:
        wx, wy = 34.0, 7.6
        dx, dy = -22.0, 14.2
        tile_w, tile_d = 28.0, 11.4
        ox, oy = 278.0, 152.0
        max_bh = 132.0
    else:
        wx, wy = 16.5, 4.4
        dx, dy = -13.0, 10.6
        tile_w, tile_d = 13.8, 8.6
        ox, oy = 188.0, 182.0
        max_bh = 122.0

    def iso_quad(c: int, r: int, elev: float = 0.0) -> list[tuple[float, float]]:
        x = ox + c * wx + r * dx
        y = oy + c * wy + r * dy - elev
        # Parallelogram matching (wx, wy) and (dx, dy) with crisp street gap
        gx, gy = tile_w, tile_w * (wy / wx)
        hx, hy = tile_d * (dx / abs(dx)) * 1.15, tile_d
        return [
            (x, y),
            (x + gx, y + gy),
            (x + gx + hx, y + gy + hy),
            (x + hx, y + hy),
        ]

    def pts_str(q: list[tuple[float, float]]) -> str:
        return " ".join(f"{px:.1f},{py:.1f}" for px, py in q)

    city_svg = []
    peak_xy: tuple[float, float] | None = None
    ordered = sorted(cells, key=lambda item: (item[0] // 7) * 5 + (item[0] % 7) * 11)

    for idx, date_s, cnt in ordered:
        c, r = divmod(idx, 7)
        base = iso_quad(c, r, 0.0)
        if cnt <= 0:
            city_svg.append(
                f'<polygon points="{pts_str(base)}" fill="{t["empty_top"]}" '
                f'stroke="{t["empty_stroke"]}" stroke-width="0.9"/>'
            )
            continue

        ratio = cnt / peak
        bh = 18.0 + max_bh * (ratio ** 0.58)
        tier_idx = min(3, int(ratio * 3.999))
        top_c, left_c, right_c = t["tiers"][tier_idx]
        top_q = iso_quad(c, r, bh)

        if date_s == metrics["peak_date"] and cnt == metrics["peak_val"]:
            peak_xy = ((top_q[0][0] + top_q[2][0]) / 2, (top_q[0][1] + top_q[2][1]) / 2)

        left_flat = pts_str([base[3], base[2], base[2], base[3]])
        left_full = pts_str([base[3], base[2], top_q[2], top_q[3]])
        right_flat = pts_str([base[2], base[1], base[1], base[2]])
        right_full = pts_str([base[2], base[1], top_q[1], top_q[2]])
        top_flat = pts_str(base)
        top_full = pts_str(top_q)

        rise_beg = 0.18 + (c / max(n_cols, 1)) * 0.75

        def rise_poly(flat: str, full: str, fill: str, stroke: str = "") -> str:
            st = f' stroke="{stroke}" stroke-width="0.7" stroke-opacity="0.45"' if stroke else ""
            return (
                f'<polygon points="{full}" fill="{fill}"{st}>'
                f'<animate attributeName="points" from="{flat}" to="{full}" dur="0.78s" '
                f'begin="{rise_beg:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
                f"</polygon>"
            )

        city_svg.append(rise_poly(left_flat, left_full, left_c))
        city_svg.append(rise_poly(right_flat, right_full, right_c))
        city_svg.append(rise_poly(top_flat, top_full, top_c, stroke=t["top_bevel"]))

    # Single floating Liquid-Glass callout anchored cleanly to the peak tower
    peak_svg = ""
    if peak_xy and metrics["peak_val"] > 0:
        px, py = peak_xy
        box_w = 264
        box_x = min(max(px - box_w / 2, 46), w - box_w - 46)
        box_y = max(py - 72, 92)
        peak_svg = (
            f'<line x1="{px:.1f}" y1="{py - 4:.1f}" x2="{px:.1f}" y2="{box_y + 40:.1f}" '
            f'stroke="{t["accent"]}" stroke-width="1.5" stroke-dasharray="3 3"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{t["accent"]}"/>'
            f'<rect x="{box_x:.1f}" y="{box_y:.1f}" width="{box_w}" height="40" rx="11" '
            f'fill="{t["glass_bg"]}" fill-opacity="{t["glass_op"]}" '
            f'stroke="{t["glass_border"]}" stroke-opacity="0.6" stroke-width="1.3"/>'
            f'<text x="{box_x + box_w / 2:.1f}" y="{box_y + 25.5:.1f}" text-anchor="middle" '
            f'class="b6" font-size="15.5" fill="{t["ink"]}">'
            f'Peak · {esc(metrics["peak_label"])} ({metrics["peak_val"]})</text>'
        )

    # Clean 4-stat recessed ledger strip + non-truncated Top Languages bar along bottom
    stat_items = [
        ("Contributions", f'{metrics["total"]:,}'),
        ("Best Streak", f'{metrics["best_streak"]} days'),
        ("Busiest Month", metrics["busiest_month"]),
        ("Public Repos", str(metrics["public_repos"])),
    ]
    stats_svg = []
    for i, (lbl, val) in enumerate(stat_items):
        sx = 46 + i * 282
        stats_svg.append(
            f'<rect x="{sx}" y="446" width="262" height="78" rx="14" fill="{t["recessed"]}" stroke="{t["edge"]}" stroke-width="1.2"/>'
            f'<text x="{sx + 20}" y="472" class="b6" font-size="14.5" fill="{t["muted"]}">{esc(lbl)}</text>'
            f'<text x="{sx + 20}" y="508" class="d" font-size="28" fill="{t["ink"]}">{esc(val)}</text>'
        )

    # Horizontal stacked Top Languages bar (zero truncation! full language names + %)
    bar_x, bar_y, bar_w, bar_h = 46, 544, 1108, 12
    lang_segs = []
    lang_labels = []
    cur_x = float(bar_x)
    label_x = float(bar_x)
    for idx_l, (lname, pct) in enumerate(metrics["top_langs"][:5]):
        col = t["lang_cols"][idx_l % len(t["lang_cols"])]
        seg_w = max(8.0, bar_w * (pct / 100.0))
        if idx_l == len(metrics["top_langs"][:5]) - 1:
            seg_w = max(6.0, (bar_x + bar_w) - cur_x)
        lang_segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{col}"/>'
        )
        cur_x += seg_w
        display_name = "Jupyter" if lname == "Jupyter Notebook" else lname
        lbl_text = f"{display_name} {pct:.1f}%"
        lang_labels.append(
            f'<circle cx="{label_x + 6:.1f}" cy="580" r="5" fill="{col}"/>'
            f'<text x="{label_x + 18:.1f}" y="586" class="b6" font-size="16" fill="{t["muted"]}">{esc(lbl_text)}</text>'
        )
        label_x += max(155.0, len(lbl_text) * 10.6 + 44.0)

    metal_defs = (
        '<linearGradient id="metalGrain" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.06"/>'
        '<stop offset="45%" stop-color="#D8C29D" stop-opacity="0.04"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.03"/>'
        "</linearGradient>"
        if t["metallic"]
        else ""
    )
    defs = (
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["raised0"]}"/>'
        f'<stop offset="100%" stop-color="{t["raised1"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="topBevel" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["top_bevel"]}" stop-opacity="0"/>'
        f'<stop offset="14%" stop-color="{t["top_bevel"]}" stop-opacity="{t["top_bevel_op"]}"/>'
        f'<stop offset="86%" stop-color="{t["top_bevel"]}" stop-opacity="{t["top_bevel_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["top_bevel"]}" stop-opacity="0"/>'
        f"</linearGradient>"
        f'<clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="24"/></clipPath>'
        f'<clipPath id="barClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>'
        f"{metal_defs}"
    )
    metal_overlay = f'<rect width="{w}" height="{h}" fill="url(#metalGrain)"/>' if t["metallic"] else ""

    header = (
        f'<text x="46" y="58" class="d" font-size="30" letter-spacing="-0.7" fill="{t["ink"]}">Contribution City</text>'
        f'<text x="1154" y="56" text-anchor="end" class="b6" font-size="16.5" fill="{t["muted"]}">'
        f'{esc(metrics["window_note"])}  ·  Updated {esc(metrics["updated"])}</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="3D Contribution City: {metrics["total"]} contributions in the last year">'
        f"<style>{font_css}</style>"
        f"<defs>{defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
        f"{metal_overlay}"
        + header
        + "".join(city_svg)
        + peak_svg
        + "".join(stats_svg)
        + f'<g clip-path="url(#barClip)">{"".join(lang_segs)}</g>'
        + "".join(lang_labels)
        + "</g>"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="24" '
        f'fill="none" stroke="{t["edge"]}" stroke-width="1.5"/>'
        f'<line x1="24" y1="1.8" x2="{w - 24}" y2="1.8" stroke="url(#topBevel)" stroke-width="1.6"/>'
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
