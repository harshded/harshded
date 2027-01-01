"""Generate Light & Dark animated Fish Tank SVGs from GitHub contributions.

Uses BFS pathfinding across empty contribution cells + quadratic Bezier corner smoothing
so the fish navigates naturally around active contribution blocks and eats empty-day dots.
"""
from __future__ import annotations

import datetime as dt
import html
import math
import sys
from collections import deque
from pathlib import Path

from city import PROFILE_DIR, fetch_github_data

THEMES = {
    "dark": {
        "bg0": "#171A22",
        "bg1": "#10131A",
        "bg2": "#0A0C10",
        "orb1": "#8BA8D9",
        "orb1_op": "0.10",
        "border": "#FFFFFF",
        "border_op": "0.13",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.22",
        "title": "#F5F5F7",
        "muted": "#828694",
        "accent": "#E4E9F2",
        "water_line": "#FFFFFF",
        "water_op": "0.045",
        # 4 levels of active coral blocks (dark chrome/sapphire)
        "levels": ["#3B4A68", "#5E7EB5", "#93C5FD", "#E4EEFF"],
        "food": "#94A3B8",
        "food_op": "0.62",
        "fish_body": "#E4E9F2",
        "fish_fin": "#93C5FD",
        "fish_eye": "#0B0C0F",
        "bubble": "#CBD5E1",
    },
    "light": {
        "bg0": "#F6FAFF",
        "bg1": "#EAF2FC",
        "bg2": "#DFECFA",
        "orb1": "#93C5FD",
        "orb1_op": "0.24",
        "border": "#C3D6EC",
        "border_op": "0.95",
        "top_rim": "#FFFFFF",
        "top_rim_op": "0.95",
        "title": "#1D1D1F",
        "muted": "#64748B",
        "accent": "#0071E3",
        "water_line": "#0071E3",
        "water_op": "0.06",
        "levels": ["#93C5FD", "#60A5FA", "#2563EB", "#1E3A8A"],
        "food": "#64748B",
        "food_op": "0.45",
        "fish_body": "#0071E3",
        "fish_fin": "#60A5FA",
        "fish_eye": "#FFFFFF",
        "bubble": "#0071E3",
    },
}


def bfs_path(
    start: tuple[int, int],
    goal: tuple[int, int],
    cols: int,
    rows: int,
    walls: set[tuple[int, int]],
) -> list[tuple[int, int]]:
    q = deque([start])
    prev: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    while q:
        cur = q.popleft()
        if cur == goal:
            break
        cx, cy = cur
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < cols and 0 <= ny < rows and (nx, ny) not in walls and (nx, ny) not in prev:
                prev[(nx, ny)] = cur
                q.append((nx, ny))
    if goal not in prev:
        return [start, goal]
    out = []
    p: tuple[int, int] | None = goal
    while p is not None:
        out.append(p)
        p = prev[p]
    return list(reversed(out))


def build_swim_route(
    empty: set[tuple[int, int]], walls: set[tuple[int, int]], cols: int, rows: int
) -> list[tuple[int, int]]:
    """Serpentine sweep of empty cells using BFS around active contribution walls."""
    targets = []
    for r in range(rows):
        row_cols = range(cols) if r % 2 == 0 else range(cols - 1, -1, -1)
        for c in row_cols:
            if (c, r) in empty:
                targets.append((c, r))
    if not targets:
        return [(0, 0), (cols - 1, 0)]

    route = [targets[0]]
    visited = {targets[0]}
    for nxt in targets[1:]:
        if nxt in visited:
            continue
        seg = bfs_path(route[-1], nxt, cols, rows, walls)
        for pt in seg[1:]:
            route.append(pt)
            visited.add(pt)
    # Close loop smoothly back to start
    back = bfs_path(route[-1], route[0], cols, rows, walls)
    route.extend(back[1:])
    return route


def smooth_svg_path(pts: list[tuple[float, float]]) -> tuple[str, list[float]]:
    """Build rounded quadratic-Bezier path and cumulative arc-length fractions."""
    # Remove consecutive duplicates & collinear midpoints
    cleaned: list[tuple[float, float]] = [pts[0]]
    for pt in pts[1:]:
        if pt != cleaned[-1]:
            cleaned.append(pt)
    if len(cleaned) < 2:
        return f"M {cleaned[0][0]:.1f} {cleaned[0][1]:.1f}", [0.0]

    # Cumulative distances along original route points for accurate dot eat timing
    dists = [0.0]
    for a, b in zip(pts, pts[1:]):
        dists.append(dists[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total_len = dists[-1] or 1.0
    fracs = [d / total_len for d in dists]

    # Smooth path with quadratic corners
    cmds = [f"M {cleaned[0][0]:.1f} {cleaned[0][1]:.1f}"]
    for i in range(1, len(cleaned) - 1):
        p0, p1, p2 = cleaned[i - 1], cleaned[i], cleaned[i + 1]
        v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
        v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
        if v1x * v2y == v1y * v2x:
            continue
        l1 = math.hypot(v1x, v1y) or 1.0
        l2 = math.hypot(v2x, v2y) or 1.0
        rad = min(7.0, l1 * 0.4, l2 * 0.4)
        ax = p1[0] - (v1x / l1) * rad
        ay = p1[1] - (v1y / l1) * rad
        bx = p1[0] + (v2x / l2) * rad
        by = p1[1] + (v2y / l2) * rad
        cmds.append(f"L {ax:.1f} {ay:.1f} Q {p1[0]:.1f} {p1[1]:.1f} {bx:.1f} {by:.1f}")
    cmds.append(f"L {cleaned[-1][0]:.1f} {cleaned[-1][1]:.1f}")
    return " ".join(cmds), fracs


def render_fish(days: list[tuple[str, int]], mode: str) -> str:
    t = THEMES[mode]
    w, h = 1200, 312
    pad = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    cells = [(pad + i, c) for i, (_, c) in enumerate(days)]
    cols = max(i // 7 for i, _ in cells) + 1
    rows = 7
    peak = max((c for _, c in cells), default=1) or 1

    cell_x = lambda c: 54.0 + c * 20.9
    cell_y = lambda r: 108.0 + r * 26.5

    walls: set[tuple[int, int]] = set()
    empty: set[tuple[int, int]] = set()
    counts: dict[tuple[int, int], int] = {}
    for idx, cnt in cells:
        c, r = divmod(idx, 7)
        counts[(c, r)] = cnt
        if cnt > 0:
            walls.add((c, r))
        else:
            empty.add((c, r))

    route_cells = build_swim_route(empty, walls, cols, rows)
    route_xy = [(cell_x(c), cell_y(r)) for c, r in route_cells]
    path_d, fracs = smooth_svg_path(route_xy)

    # First arrival time fraction at each empty cell
    eat_frac: dict[tuple[int, int], float] = {}
    for cell, fr in zip(route_cells, fracs):
        if cell in empty and cell not in eat_frac:
            eat_frac[cell] = min(max(fr, 0.002), 0.985)

    dur = 46.0
    blocks = []
    foods = []
    for (c, r), cnt in sorted(counts.items()):
        x, y = cell_x(c), cell_y(r)
        if cnt > 0:
            lv = min(3, int((cnt / peak) * 3.999))
            blocks.append(
                f'<rect x="{x - 7.5:.1f}" y="{y - 7.5:.1f}" width="15" height="15" rx="4" '
                f'fill="{t["levels"][lv]}"/>'
            )
        else:
            fr = eat_frac.get((c, r), 0.5)
            f0 = max(0.001, fr - 0.004)
            f1 = min(0.996, fr + 0.002)
            foods.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.7" fill="{t["food"]}" opacity="{t["food_op"]}">'
                f'<animate attributeName="opacity" values="{t["food_op"]};{t["food_op"]};0;0;{t["food_op"]}" '
                f'keyTimes="0;{f0:.4f};{f1:.4f};0.997;1" dur="{dur:.1f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )

    # Subtle ambient rising bubbles in background
    bubbles = []
    for bx, by, br, bdur, bbeg in [
        (220, 275, 2.5, 6.5, 0.5),
        (540, 280, 2.0, 8.0, 2.2),
        (860, 278, 2.8, 7.2, 4.1),
        (1060, 270, 2.2, 6.8, 1.4),
    ]:
        bubbles.append(
            f'<circle cx="{bx}" cy="{by}" r="{br}" fill="none" stroke="{t["bubble"]}" stroke-opacity="0.32" stroke-width="1">'
            f'<animate attributeName="cy" values="{by};92" dur="{bdur}s" begin="{bbeg}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.45;0" dur="{bdur}s" begin="{bbeg}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    # Sleek minimalist animated fish with gently wagging tail fin
    fish_svg = (
        f'<g class="smil">'
        f'<g>'
        f'<path d="M-11,0 L-22,-8 L-19,0 L-22,8 Z" fill="{t["fish_fin"]}" opacity="0.9">'
        f'<animateTransform attributeName="transform" type="rotate" values="-11 -11 0;11 -11 0;-11 -11 0" dur="0.55s" repeatCount="indefinite"/>'
        f"</path>"
        f'<path d="M-12,0 C-7,-8 6,-9 14,0 C6,9 -7,8 -12,0 Z" fill="{t["fish_body"]}"/>'
        f'<circle cx="7.5" cy="-2" r="1.9" fill="{t["fish_eye"]}"/>'
        f"</g>"
        f'<animateMotion dur="{dur:.1f}s" repeatCount="indefinite" rotate="auto" path="{path_d}"/>'
        f"</g>"
    )

    font_css = (
        ".h{font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display','Inter','Segoe UI',sans-serif;font-weight:700}"
        ".m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:500}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.smil{display:none}}"
    )
    defs = (
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="55%" stop-color="{t["bg1"]}"/>'
        f'<stop offset="100%" stop-color="{t["bg2"]}"/>'
        f"</linearGradient>"
        f'<linearGradient id="topRim" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{t["top_rim"]}" stop-opacity="0"/>'
        f'<stop offset="22%" stop-color="{t["top_rim"]}" stop-opacity="{t["top_rim_op"]}"/>'
        f'<stop offset="78%" stop-color="{t["top_rim"]}" stop-opacity="{t["top_rim_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["top_rim"]}" stop-opacity="0"/>'
        f"</linearGradient>"
        f'<radialGradient id="orb1" cx="85%" cy="15%" r="55%">'
        f'<stop offset="0%" stop-color="{t["orb1"]}" stop-opacity="{t["orb1_op"]}"/>'
        f'<stop offset="100%" stop-color="{t["orb1"]}" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<clipPath id="clip"><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="22"/></clipPath>'
    )

    water_waves = (
        f'<path d="M0 90 Q300 82 600 90 T1200 90" fill="none" stroke="{t["water_line"]}" stroke-opacity="{t["water_op"]}" stroke-width="1.2"/>'
        f'<path d="M0 286 Q300 278 600 286 T1200 286" fill="none" stroke="{t["water_line"]}" stroke-opacity="{t["water_op"]}" stroke-width="1.2"/>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Animated fish tank built from the contribution graph">'
        f"<style>{font_css}</style>"
        f"<defs>{defs}</defs>"
        f'<g clip-path="url(#clip)">'
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#orb1)"/>'
        + water_waves
        + f'<text x="42" y="40" class="m" font-size="11.5" letter-spacing="1.5" fill="{t["accent"]}">CONTRIBUTION AQUARIUM</text>'
        f'<text x="42" y="72" class="h" font-size="25" letter-spacing="-0.6" fill="{t["title"]}">Fish Tank</text>'
        f'<text x="1158" y="68" text-anchor="end" class="m" font-size="13" fill="{t["muted"]}">Empty days become food · Active days stay lit</text>'
        + "".join(bubbles)
        + "".join(blocks)
        + "".join(foods)
        + fish_svg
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
    for mode in ("dark", "light"):
        out = PROFILE_DIR / f"fish-{mode}.svg"
        out.write_text(render_fish(data["days"], mode), encoding="utf-8")
        print(f"Wrote {out} ({out.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
