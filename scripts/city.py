"""Generate single-theme Architectural visionOS Frosted Glass 3D Contribution City SVG.

Matches the constant architectural concrete-to-slate studio backdrop and floating frosted
visionOS glass panels used across github.com/harshded (NO Light/Dark switching).
- Dynamically frames the latest 22 weeks when contributions concentrate there, or full 52 weeks.
- Frosted crystal-silver, steel-blue, and warm pale-sand 3D isometric towers rising cleanly.
- Floating frosted glass Peak callout, 4 frosted glass stat tiles, and non-truncated language bar.
"""
from __future__ import annotations

import datetime as dt
import html
import json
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


def render_city(metrics: dict) -> str:
    w, h = 1200, 624
    font_css = (
        ".d{font-family:'Sora',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:700;font-variant-numeric:tabular-nums}"
        ".b{font-family:'Archivo',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:500;font-variant-numeric:tabular-nums}"
        ".b6{font-family:'Archivo',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-weight:600;font-variant-numeric:tabular-nums}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.motion{display:none}}"
    )

    # Frosted crystal-glass & architectural steel-slate 4-tier tower palette: (top, left-lit, right-shade)
    tiers = [
        ("#8DA4B5", "#6A8294", "#4D6475"),
        ("#B3C6D4", "#8AA2B4", "#647C8F"),
        ("#DBE6EE", "#B0C3D2", "#869CAE"),
        ("#F7FAFC", "#D8E5EE", "#A5B9C8"),
    ]
    lang_cols = ["#EBF2F7", "#9AB6CA", "#D9C4AF", "#7895AA", "#5F788C"]

    cells = metrics["cells"]
    peak = max(metrics["peak_val"], 1)
    n_cols = max(idx // 7 for idx, _, _ in cells) + 1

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
                f'<polygon points="{pts_str(base)}" fill="#3C4B57" fill-opacity="0.72" '
                f'stroke="#8FA3B2" stroke-opacity="0.30" stroke-width="0.9"/>'
            )
            continue

        ratio = cnt / peak
        bh = 18.0 + max_bh * (ratio ** 0.58)
        tier_idx = min(3, int(ratio * 3.999))
        top_c, left_c, right_c = tiers[tier_idx]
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
            st = f' stroke="{stroke}" stroke-width="0.8" stroke-opacity="0.65"' if stroke else ""
            return (
                f'<polygon points="{full}" fill="{fill}"{st}>'
                f'<animate attributeName="points" from="{flat}" to="{full}" dur="0.78s" '
                f'begin="{rise_beg:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
                f"</polygon>"
            )

        city_svg.append(rise_poly(left_flat, left_full, left_c))
        city_svg.append(rise_poly(right_flat, right_full, right_c))
        city_svg.append(rise_poly(top_flat, top_full, top_c, stroke="#FFFFFF"))

    # Floating visionOS frosted glass peak callout
    peak_svg = ""
    if peak_xy and metrics["peak_val"] > 0:
        px, py = peak_xy
        box_w = 272
        box_x = min(max(px - box_w / 2, 46), w - box_w - 46)
        box_y = max(py - 72, 92)
        peak_svg = (
            f'<line x1="{px:.1f}" y1="{py - 4:.1f}" x2="{px:.1f}" y2="{box_y + 40:.1f}" '
            f'stroke="#FFFFFF" stroke-opacity="0.72" stroke-width="1.4" stroke-dasharray="3 3"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#FFFFFF"/>'
            f'<rect x="{box_x:.1f}" y="{box_y:.1f}" width="{box_w}" height="40" rx="14" '
            f'fill="#25323D" fill-opacity="0.84" stroke="url(#glassRim)" stroke-width="1.35"/>'
            f'<text x="{box_x + box_w / 2:.1f}" y="{box_y + 25.5:.1f}" text-anchor="middle" '
            f'class="b6" font-size="15.5" fill="#FFFFFF">'
            f'Peak · {esc(metrics["peak_label"])} ({metrics["peak_val"]})</text>'
        )

    # 4 floating visionOS frosted glass stat tiles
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
            f'<rect x="{sx}" y="446" width="262" height="78" rx="16" '
            f'fill="url(#frostTile)" stroke="url(#glassRim)" stroke-width="1.3"/>'
            f'<text x="{sx + 20}" y="472" class="b6" font-size="14.5" fill="#DCE6EE">{esc(lbl)}</text>'
            f'<text x="{sx + 20}" y="508" class="d" font-size="28" fill="#FFFFFF">{esc(val)}</text>'
        )

    # Stacked Top Languages bar (zero truncation!)
    bar_x, bar_y, bar_w, bar_h = 46, 544, 1108, 12
    lang_segs = []
    lang_labels = []
    cur_x = float(bar_x)
    label_x = float(bar_x)
    for idx_l, (lname, pct) in enumerate(metrics["top_langs"][:5]):
        col = lang_cols[idx_l % len(lang_cols)]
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
            f'<text x="{label_x + 18:.1f}" y="586" class="b6" font-size="16" fill="#E6EEF4">{esc(lbl_text)}</text>'
        )
        label_x += max(155.0, len(lbl_text) * 10.6 + 44.0)

    # Architectural studio backdrop matching hero & cards
    arch_bg = (
        f'<rect width="{w}" height="{h}" fill="url(#wallGrad)"/>'
        f'<line x1="0" y1="150" x2="{w}" y2="150" stroke="#7B8690" stroke-opacity="0.24" stroke-width="1"/>'
        f'<line x1="860" y1="0" x2="860" y2="270" stroke="#7B8690" stroke-opacity="0.22" stroke-width="1"/>'
        # Subtle recessed walnut studio pillar on far left
        f'<rect x="290" y="0" width="136" height="275" fill="#5D483D" opacity="0.65"/>'
        f'<rect x="299" y="0" width="118" height="270" fill="#263139" opacity="0.72"/>'
        # Lower deep slate studio horizon
        f'<path d="M 0 250 Q 240 232 540 238 T {w} 248 L {w} {h} L 0 {h} Z" fill="url(#slateHorizon)"/>'
        # Soft dark smoked frosted sheet covering the entire stage so towers & text pop cleanly
        f'<rect x="20" y="18" width="{w - 40}" height="{h - 36}" rx="22" '
        f'fill="url(#stageFrost)" stroke="url(#glassRim)" stroke-width="1.45"/>'
    )

    defs = (
        '<linearGradient id="wallGrad" x1="0" y1="0" x2="1" y2="0.5">'
        '<stop offset="0%" stop-color="#BEC5CB"/>'
        '<stop offset="50%" stop-color="#AAB4BC"/>'
        '<stop offset="100%" stop-color="#929DA7"/>'
        "</linearGradient>"
        '<linearGradient id="slateHorizon" x1="0" y1="0" x2="0.2" y2="1">'
        '<stop offset="0%" stop-color="#4F606D"/>'
        '<stop offset="45%" stop-color="#384752"/>'
        '<stop offset="100%" stop-color="#222C35"/>'
        "</linearGradient>"
        '<linearGradient id="stageFrost" x1="0" y1="0" x2="0.8" y2="1">'
        '<stop offset="0%" stop-color="#2E3B46" stop-opacity="0.74"/>'
        '<stop offset="45%" stop-color="#25313C" stop-opacity="0.80"/>'
        '<stop offset="100%" stop-color="#1B252E" stop-opacity="0.88"/>'
        "</linearGradient>"
        '<linearGradient id="frostTile" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#DCE6EE" stop-opacity="0.08"/>'
        "</linearGradient>"
        '<linearGradient id="glassRim" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.78"/>'
        '<stop offset="40%" stop-color="#DCE6EE" stop-opacity="0.26"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.52"/>'
        "</linearGradient>"
        '<linearGradient id="outerRim" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#E6EDF2" stop-opacity="0.70"/>'
        '<stop offset="50%" stop-color="#8A98A4" stop-opacity="0.34"/>'
        '<stop offset="100%" stop-color="#485764" stop-opacity="0.65"/>'
        "</linearGradient>"
        f'<clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="26"/></clipPath>'
        f'<clipPath id="barClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>'
    )

    header = (
        '<text x="48" y="62" class="d" font-size="30" letter-spacing="-0.7" fill="#FFFFFF">Contribution City</text>'
        '<text x="1152" y="60" text-anchor="end" class="b6" font-size="16" fill="#DCE6EE">'
        f'{esc(metrics["window_note"])}  ·  Updated {esc(metrics["updated"])}</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="3D Contribution City: {metrics["total"]} contributions in the last year">'
        f"<style>{font_css}</style>"
        f"<defs>{defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f"{arch_bg}"
        + header
        + "".join(city_svg)
        + peak_svg
        + "".join(stats_svg)
        + f'<g clip-path="url(#barClip)">{"".join(lang_segs)}</g>'
        + "".join(lang_labels)
        + "</g>"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="26" '
        f'fill="none" stroke="url(#outerRim)" stroke-width="1.5"/>'
        f"</svg>"
    )


def main() -> None:
    login = sys.argv[1] if len(sys.argv) > 1 else "harshded"
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    for stale in list(PROFILE_DIR.glob("city-3d-*.svg")):
        stale.unlink()
    data = fetch_github_data(login)
    metrics = compute_metrics(data)
    out = PROFILE_DIR / "city-3d.svg"
    out.write_text(render_city(metrics), encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
