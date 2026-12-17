#!/usr/bin/env python3
"""Generate light and dark Baymax terminal telemetry, stack pills, Bento cards, and section bars."""

from __future__ import annotations

import datetime
import json
import os
import re
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "baymaxdev")
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
# Avatar inside the terminal HUD circle: "pfp" (symmetric 64x64 from assets/pfp.svg) or "legacy" (original 40x40)
AVATAR_SOURCE = os.environ.get("BAYMAX_AVATAR", "pfp").strip().lower()

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "panel": "#11161d",
        "titlebar": "#161b22",
        "border": "#30363d",
        "grid_dot": "#30363d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "key": "#00bf63",
        "accent": "#00bf63",
        "glow_opacity": "0.18",
        "avatar_glow_opacity": "0.18",
        "badge_bg": "#10281c",
        "badge_border": "#1f5137",
        "blue_bg": "#111f33",
        "blue_border": "#1f4068",
        "blue_text": "#58a6ff",
        "outline": "#7d8590",
        "pill_bg": "#11161d",
        "snake_cells": ["#161b22", "#114d30", "#007538", "#26a641", "#39d353"],
        "snake_cell_border": "#21262d",
        "snake_head": "#ffffff",
        "snake_head_stroke": "#00bf63",
        "snake_eye": "#0d1117",
        "snake_body": ["#e6edf3", "#b8f2d4", "#6ee7a8", "#00cf68", "#00a854", "#008040", "#005a2d"],
        "snake_flash": "#ffffff",
    },
    "light": {
        "bg": "#ffffff",
        "panel": "#f6f8fa",
        "titlebar": "#f6f8fa",
        "border": "#d0d7de",
        "grid_dot": "#d0d7de",
        "text": "#1f2328",
        "muted": "#656d76",
        "key": "#0a8748",
        "accent": "#00bf63",
        "glow_opacity": "0.14",
        "avatar_glow_opacity": "0.09",
        "badge_bg": "#dafbe1",
        "badge_border": "#82e596",
        "blue_bg": "#ddf4ff",
        "blue_border": "#80ccff",
        "blue_text": "#0969da",
        "outline": "#8c959f",
        "pill_bg": "#f6f8fa",
        "snake_cells": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "snake_cell_border": "#d8dee4",
        "snake_head": "#1f2328",
        "snake_head_stroke": "#0a8748",
        "snake_eye": "#ffffff",
        "snake_body": ["#2f3740", "#1c5439", "#0a8748", "#16a34a", "#34d37f", "#6ee7b7", "#a7f3d0"],
        "snake_flash": "#1f2328",
    },
}

# 40x40 pixel-art Baymax wearing Monkey D. Luffy's iconic Straw Hat (hat only)
# Fuller, rounder 20x14 head (1.42:1 ratio) with arched straw-hat brim sitting naturally on top.
# Legend:
#   . = transparent
#   O = hat dark outline (#5c3d10)
#   S = straw main gold (#e8b948)
#   H = straw bright highlight (#f7dc7e)
#   D = straw weave shadow (#c79128)
#   R = iconic red ribbon (#d62828)
#   r = red ribbon shadow (#9e1b1b)
#   W = Baymax bright white (#ffffff)
#   L = Baymax soft porcelain (#eaf0f6)
#   G = Baymax cool shadow (#c3cedb)
#   M = Baymax contour outline (theme outline)
#   B = Baymax eyes & connecting line (#14181f)  [animated blink group]
#   P = Baymax chest port (#97a5b5)
BAYMAX_PIXELS = [
    "........................................",  # 00
    "........................................",  # 01
    "................OOOOOOOO................",  # 02
    ".............OOOHHHSSSSSOOO.............",  # 03
    "............OHHHSSSHSSSDSSSO............",  # 04
    "...........OHHSSSDSSSHSSSDSSO...........",  # 05
    "...........OSSHSSSDSSSSDSDSDO...........",  # 06
    "...........OrrrrrrrrrrrrrrrrO...........",  # 07
    "...........ORRRRRRRRRRRRRRRRO...........",  # 08
    "......OOOOOOrrrrrrrrrrrrrrrrOOOOOO......",  # 09
    "....OOHHHSSSSSSSDSSSDSSSSSSSDDSSSSOO....",  # 10
    "...OODDDDDDDDDDDSSSSSSSSDDDDDDDDDDDOO...",  # 11
    "....OOOOOOODDDDDMMMMMMMMDDDDDOOOOOOO....",  # 12
    "..........OOMMMMWWWWWWLLMMMMOO..........",  # 13
    "..........MMWWWWWWWWLLLLLLGGMM..........",  # 14
    ".........MWWWWWWWWWLLLLLLLLGGGM.........",  # 15
    "........MWWWWWWWWWLLLLLLLLLLGGGM........",  # 16
    "........MWWWWWWWWLLLLLLLLLLLLGGM........",  # 17
    "........MWWWWWBBLLLLLLLLBBLLLGGM........",  # 18
    "........MWWWWWBBBBBBBBBBBBLLLGGM........",  # 19
    "........MWWWWWBBLLLLLLLLBBLLLGGM........",  # 20
    "........MWWWWWWWLLLLLLLLLLLLGGGM........",  # 21
    ".........MWWWWWLLLLLLLLLLLLGGGM.........",  # 22
    ".........MWWWWLLLLLLLLLLLLGGGGM.........",  # 23
    "..........MMWLLLLLLLLLLLLGGGMM..........",  # 24
    "...........MMLLLLLLLLLLLGGGMM...........",  # 25
    "............MMGGGGGGGGGGGGMM............",  # 26
    "..........MMWWLLLLLLLLLLLLGGMM..........",  # 27
    "........MMWWWWLLLLLLLLLLLLLLGGMM........",  # 28
    "......MMWWWWWWLLLLLLLLLLLLLLLLGGMM......",  # 29
    ".....MWWWWWWWWLLLLLLLLLLLLLLLLLLGGM.....",  # 30
    "....MWWWWWWWWWLLLLLLLLLLLLLLLLLLLGGM....",  # 31
    "....MWWWWWWWWWLLLLLLLLLLPPPLLLLLLGGM....",  # 32
    "...MWWWWWWWWWWLLLLLLLLLPGLPLLLLLLLGGM...",  # 33
    "...MWWWWWWWWWWLLLLLLLLLLPPPLLLLLLLGGM...",  # 34
    "...MWWWWWWWWWWLLLLLLLLLLLLLLLLLLLLGGM...",  # 35
    "..MWWWWWWWWWWWLLLLLLLLLLLLLLLLLLLLLGGM..",  # 36
    "..MWWWWWWWWWWWLLLLLLLLLLLLLLLLLLLLLGGM..",  # 37
    "..MWWWWWWWWWWWLLLLLLLLLLLLLLLLLLLLLGGM..",  # 38
    "..MWWWWWWWWWWWLLLLLLLLLLLLLLLLLLLLLGGM..",  # 39
]


def build_baymax_pixel_svg(theme_name: str, origin_x: int, origin_y: int, px: int) -> str:
    """Render the 40x40 pixel-art Straw Hat Baymax as merged crisp SVG rects."""
    t = THEMES[theme_name]
    palette = {
        "O": "#5c3d10",
        "S": "#e8b948",
        "H": "#f7dc7e",
        "D": "#c79128",
        "R": "#d62828",
        "r": "#9e1b1b",
        "W": "#ffffff",
        "L": "#eaf0f6",
        "G": "#c3cedb",
        "M": t["outline"],
        "B": "#14181f",
        "P": "#97a5b5",
    }

    body_rects: list[str] = []
    eye_rects: list[str] = []

    for row_idx, row in enumerate(BAYMAX_PIXELS):
        assert len(row) == 40, f"Row {row_idx} length is {len(row)}, expected 40"
        col = 0
        while col < 40:
            ch = row[col]
            if ch == ".":
                col += 1
                continue
            end = col + 1
            while end < 40 and row[end] == ch:
                end += 1
            x = origin_x + col * px
            y = origin_y + row_idx * px
            w = (end - col) * px
            rect = f'      <rect x="{x}" y="{y}" width="{w}" height="{px}" fill="{palette[ch]}"/>'
            if ch == "B":
                eye_rects.append(rect)
            else:
                body_rects.append(rect)
            col = end

    # Eye blink transform origin centered on row 19 (middle of rows 18..20)
    eye_center_x = origin_x + 20 * px
    eye_center_y = origin_y + 19 * px + px / 2

    return (
        '    <g shape-rendering="crispEdges">\n'
        + "\n".join(body_rects)
        + f'\n      <g class="eyes" style="transform-origin:{eye_center_x}px {eye_center_y:.1f}px">\n'
        + "\n".join(eye_rects)
        + "\n      </g>\n"
        + "    </g>"
    )


# Symmetric 64x64 pixel-art Straw Hat Baymax matching assets/pfp.svg (fallback if pfp.svg is absent in CI)
PFP_BAYMAX_PALETTE = {
    "O": "#4a2b07",
    "H": "#fbe492",
    "S": "#eab949",
    "D": "#c48a20",
    "r": "#f25454",
    "R": "#d62828",
    "k": "#8f1515",
    "M": "#768390",
    "W": "#ffffff",
    "L": "#eef3f8",
    "l": "#dfe7f0",
    "G": "#d2dce7",
    "g": "#a7b6c7",
    "P": "#8c9bad",
    "B": "#11151c",
}

PFP_BAYMAX_PIXELS = [
    "................................................................",  # 00
    "................................................................",  # 01
    "................................................................",  # 02
    "................................................................",  # 03
    "................................................................",  # 04
    "................................................................",  # 05
    "............................OOOOOOOO............................",  # 06
    ".........................OOOHHHHHHHHOOO.........................",  # 07
    ".......................OOHHHHHHHHHHHHSSOO.......................",  # 08
    "......................OHSSSHSSSHSSSHSDDSDO......................",  # 09
    ".....................OHHHHHHHHHHHHHHHSSSHSO.....................",  # 10
    "....................OHHHHHHHHHHHHHHHHSSSSSDO....................",  # 11
    "...................OHSSSHSSSHSSSHSSSSDDDSDDDO...................",  # 12
    "...................OHHHHHHHHHHHHHHHHSHSSSSDDO...................",  # 13
    "..................OHHHHHHHHHHHHHHHHSSSSSSDDDDO..................",  # 14
    "..................OSSHSSSHSSSHSSSHDDDSDDDDDDDO..................",  # 15
    "..................OrrrrrrrrrRRRRRRRRRRkkkkkkkO..................",  # 16
    "..................OrrrrrrrrrRRRRRRRRRRkkkkkkkO..................",  # 17
    "..................OrrrrrrrrrRRRRRRRRRRkkkkkkkO..................",  # 18
    ".................OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.................",  # 19
    "...........OOOOOOHHHSHHHHHDSSSSSDSSSSSDSSSSDDDDOOOOOO...........",  # 20
    "........OOOHSHHHHHSHHHHHSHSSSSDSSSSSDSSSSSDDDDDDDDDDDOOO........",  # 21
    "......OOHHSHHHHOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOODDDDDDDOO......",  # 22
    ".......OOOOOOOO......MMGGGGGGGGGGGGGGGGGGMM......OOOOOOOO.......",  # 23
    "....................MGGWWWWWWWWWWWWWWWLLLGGM....................",  # 24
    "...................MWWWWWWWWWWWWWWWWWWLLLLGGM...................",  # 25
    "...................MWWWWWWWWWWWWWWWWWWLLLLLGM...................",  # 26
    "..................MWWWWWWWWWWWWWWWWWWWLLLLLGGM..................",  # 27
    "..................MWWWWWWWWWWWWWWWWWWWLLLLLGGM..................",  # 28
    ".................MWWWWWWWWWWWWWWWWWWWWLLLLLGGgM.................",  # 29
    ".................MWWWWBBBWWWWWWWWWWWWLLBBBGGGgM.................",  # 30
    ".................MWWWBBBBBWWWWWWWWWWLLBBBBBGGgM.................",  # 31
    ".................MLWWBBBBBBBBBBBBBBBBBBBBBBGggM.................",  # 32
    ".................MLLWBBBBBWWWWWWWWLLLLBBBBBGggM.................",  # 33
    "..................MLLWBBBWWWWWWWLLLLLLLBBBGggM..................",  # 34
    "..................MLLLLLWWWWWLLLLLLLLLLGGGGggM..................",  # 35
    "...................MLLLLLLLLLLLLLLLLLGGGGGggM...................",  # 36
    "...................MGLLLLLLLLLLLLLLGGGGGggggM...................",  # 37
    "....................MGLLLLLLLLLLLGGGGGGggggM....................",  # 38
    ".....................MMGGGGGGGGGGGGGGggggMM.....................",  # 39
    ".......................MgGGGGGGGGGGgggggM.......................",  # 40
    ".....................MMGggggggggggggggggGMM.....................",  # 41
    "..................MMMWWWGggggggggggggggGWWLMMM..................",  # 42
    "................MMWWWWWWWGGGggggggggGGGWWWWLLLMM................",  # 43
    "..............MMWWWWWWWWWWWWGGGGGGGGWWWWWWWLLLLLMM..............",  # 44
    ".............MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLM.............",  # 45
    "............MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLM............",  # 46
    "...........MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLM...........",  # 47
    "..........MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWPPPPLLLLLLLLGM..........",  # 48
    ".........MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWPWllLPLLLLLLLLGM.........",  # 49
    "........MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWPWlllPLLLLLLLLGGM........",  # 50
    ".......MWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWPlGGlPLLLLLLLLGGGM.......",  # 51
    ".......MWWWWWLWWWWWWWWWWWWWWWWWWWWWWWWWPLGGGPLLLLLGLGGGGM.......",  # 52
    "......MWWWWWWLWWWWWWWWWWWWWWWWWWWWWWWWWWPPPPLLLLLLGLGGGGGM......",  # 53
    "......MWWWWWWGWWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLgLGGGGGM......",  # 54
    "......MWWWWWWGWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLgLGGGGGM......",  # 55
    ".....MLWWWWWWGWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLgGGGGGGgM.....",  # 56
    ".....MLWWWWWGWWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLLLgGGGGGgM.....",  # 57
    ".....MLWWWWWGWWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLLLGgGGGGGgM.....",  # 58
    ".....MLLWWWWGWWWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLLLLGgGGGGggM.....",  # 59
    ".....MLLLWWWGWWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLLLLLGGgGGGGggM.....",  # 60
    ".....MLLLLWWGWWWWWWWWWWWWWWWWWWWWWWLLLLLLLLLLLLLGGGgGGGgggM.....",  # 61
    ".....MLLLLLWGWWWWWWWWWWWWWWWWWWWWLLLLLLLLLLLLLLGGGGgGGGgggM.....",  # 62
    ".....MLLLLLGLWWWWWWWWWWWWWWWWWWLLLLLLLLLLLLLLLGGGGGGgGggggM.....",  # 63
]


def build_pfp_baymax_svg(origin_x: int, origin_y: int, px: int = 2) -> str:
    """Render the symmetric 64x64 Straw Hat Baymax from assets/pfp.svg (transparent bg, crisp integer rects)."""
    body_rects: list[str] = []
    eye_rects: list[str] = []
    eye_color = "#11151c"

    pfp_path = ASSETS_DIR / "pfp.svg"
    parsed = False
    if pfp_path.is_file():
        svg_text = pfp_path.read_text(encoding="utf-8")
        group_match = re.search(
            r'<g\s+shape-rendering="crispEdges">(.*?)</g>', svg_text, re.DOTALL
        )
        if group_match:
            raw_rects = re.findall(
                r'<rect\s+x="(\d+)"\s+y="(\d+)"\s+width="(\d+)"\s+height="(\d+)"\s+fill="([^"]+)"/>',
                group_match.group(1),
            )
            if raw_rects:
                parsed = True
                for rx, ry, rw, rh, fill in raw_rects:
                    # pfp.svg is 512x512 (64x64 grid at 8px/cell); map to exact px/cell integer rects
                    x = origin_x + (int(rx) * px) // 8
                    y = origin_y + (int(ry) * px) // 8
                    w = (int(rw) * px) // 8
                    h = (int(rh) * px) // 8
                    rect = f'      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
                    if fill.lower() == eye_color:
                        eye_rects.append(rect)
                    else:
                        body_rects.append(rect)

    if not parsed:
        for row_idx, row in enumerate(PFP_BAYMAX_PIXELS):
            assert len(row) == 64, f"PFP row {row_idx} length is {len(row)}, expected 64"
            col = 0
            while col < 64:
                ch = row[col]
                if ch == ".":
                    col += 1
                    continue
                end = col + 1
                while end < 64 and row[end] == ch:
                    end += 1
                x = origin_x + col * px
                y = origin_y + row_idx * px
                w = (end - col) * px
                fill = PFP_BAYMAX_PALETTE[ch]
                rect = f'      <rect x="{x}" y="{y}" width="{w}" height="{px}" fill="{fill}"/>'
                if ch == "B":
                    eye_rects.append(rect)
                else:
                    body_rects.append(rect)
                col = end

    # Eye blink transform origin centered on row 32 (middle of rows 30..34)
    eye_center_x = origin_x + 32 * px
    eye_center_y = origin_y + 32 * px + px / 2

    return (
        '    <g shape-rendering="crispEdges">\n'
        + "\n".join(body_rects)
        + f'\n      <g class="eyes" style="transform-origin:{eye_center_x}px {eye_center_y:.1f}px">\n'
        + "\n".join(eye_rects)
        + "\n      </g>\n"
        + "    </g>"
    )


FALLBACK_START_DATE = "2025-12-14"
FALLBACK_LEVELS = (
    "0" * 225
    + "13112124212341114111111212111121111111111111111111111111111111111111111111111111111111111111111111111111131222121121111211121222112421111234"
)


def _fallback_days() -> list[tuple[str, int]]:
    start = datetime.date.fromisoformat(FALLBACK_START_DATE)
    return [
        ((start + datetime.timedelta(days=i)).isoformat(), int(ch))
        for i, ch in enumerate(FALLBACK_LEVELS)
    ]


def fetch_live_stats() -> tuple[dict[str, int], list[tuple[str, int]]]:
    """Fetch live GitHub stats & daily calendar, falling back cleanly offline."""
    stats = {
        "contributions": 543,
        "streak": 140,
        "public_repos": 8,
    }
    calendar_days = _fallback_days()

    token = os.environ.get("GITHUB_TOKEN")
    headers = {"User-Agent": "baymaxdev-profile-generator"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{USERNAME}", headers=headers
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            user = json.loads(resp.read().decode("utf-8"))
            if isinstance(user.get("public_repos"), int):
                stats["public_repos"] = user["public_repos"]
    except Exception:
        pass

    try:
        req = urllib.request.Request(
            f"https://github.com/users/{USERNAME}/contributions",
            headers={"User-Agent": "baymaxdev-profile-generator"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
        if m:
            stats["contributions"] = int(m.group(1).replace(",", ""))

        days = re.findall(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html
        )
        if days:
            days.sort(key=lambda item: item[0])
            calendar_days = [(d, int(lvl)) for d, lvl in days]
            streak = 0
            idx = len(calendar_days) - 1
            if idx >= 0 and calendar_days[idx][1] == 0:
                idx -= 1
            while idx >= 0 and calendar_days[idx][1] > 0:
                streak += 1
                idx -= 1
            if streak > 0:
                stats["streak"] = streak
    except Exception:
        pass

    return stats, calendar_days


def render_terminal_svg(theme_name: str, stats: dict[str, int]) -> str:
    t = THEMES[theme_name]
    rows = [
        ("user", "Muhammad Ammar Awan (@baymaxdev)", t["text"]),
        ("host", "FAST NUCES · Islamabad, PK (UTC+5)", t["text"]),
        ("os", "Ubuntu Linux · VS Code", t["text"]),
        ("focus", "C++ · Python · JavaScript · DSA", t["text"]),
        ("streak", f"{stats['streak']} days unbroken", t["key"]),
        ("activity", f"{stats['contributions']:,} contributions (last 12m)", t["text"]),
        ("repos", f"{stats['public_repos']} public repositories", t["text"]),
        ("status", "building daily, shipping in public", t["muted"]),
    ]

    row_lines = []
    start_y = 104
    step_y = 22
    for i, (label, value, val_color) in enumerate(rows):
        y = start_y + i * step_y
        delay = f"{0.10 + i * 0.07:.2f}s"
        row_lines.append(
            f'    <g class="fade" style="animation-delay:{delay}">'
            f'<text x="278" y="{y}" class="mono key">{label:<9}</text>'
            f'<text x="356" y="{y}" class="mono sep">:</text>'
            f'<text x="372" y="{y}" class="mono val" fill="{val_color}">{value}</text>'
            f"</g>"
        )

    swatches = ["#00bf63", "#3776AB", "#00599C", "#C2A227", "#E34F26", "#8b949e"]
    swatch_rects = "\n".join(
        f'    <rect x="{278 + idx * 28}" y="282" width="22" height="9" rx="3" fill="{color}"/>'
        for idx, color in enumerate(swatches)
    )

    use_pfp = AVATAR_SOURCE != "legacy"
    if use_pfp:
        # 64x64 pixels * 2px = 128x128 (exact diameter of r=64 circle centered at (127, 144)) -> origin (63, 80)
        baymax_pixels = build_pfp_baymax_svg(origin_x=63, origin_y=80, px=2)
        avatar_inner_glow = '    <circle cx="127" cy="144" r="64" fill="url(#avatarGlow)"/>\n'
    else:
        # Legacy 40x40 pixels * 3px = 120x120 centered at (127, 144) -> origin (67, 84)
        baymax_pixels = build_baymax_pixel_svg(theme_name, origin_x=67, origin_y=84, px=3)
        avatar_inner_glow = ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 318" width="840" height="318" role="img" aria-label="baymaxdev system telemetry">
  <defs>
    <pattern id="dotGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{t["grid_dot"]}" opacity="0.55"/>
    </pattern>

    <radialGradient id="hudGlow" cx="50%" cy="46%" r="52%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="avatarGlow" cx="50%" cy="48%" r="52%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{t["avatar_glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>

    <clipPath id="avatarClip">
      <circle cx="127" cy="144" r="64"/>
    </clipPath>
  </defs>

  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .title {{ font-size: 12px; fill: {t["muted"]}; font-weight: 600; }}
    .prompt {{ font-size: 13px; fill: {t["text"]}; font-weight: 600; }}
    .key {{ font-size: 13px; fill: {t["key"]}; font-weight: 700; }}
    .sep {{ font-size: 13px; fill: {t["muted"]}; }}
    .val {{ font-size: 13px; }}
    .tag {{ font-size: 11px; fill: {t["muted"]}; letter-spacing: 1.5px; font-weight: 600; }}
    .online {{ font-size: 11px; fill: {t["key"]}; font-weight: 700; letter-spacing: 0.8px; }}
    @keyframes fadeIn {{
      from {{ opacity: 0; transform: translateY(4px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes eyeBlink {{
      0%, 91%, 100% {{ transform: scaleY(1); }}
      95.5% {{ transform: scaleY(0.15); }}
    }}
    @keyframes hudSpin {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .fade {{ opacity: 0; animation: fadeIn 0.45s ease forwards; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .eyes {{ animation: eyeBlink 5.6s ease-in-out infinite; }}
    .hudRing {{ transform-origin: 127px 144px; animation: hudSpin 36s linear infinite; }}
  </style>

  <!-- Outer Terminal Window -->
  <rect x="1" y="1" width="838" height="316" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="2" y="39" width="836" height="277" rx="11" fill="url(#dotGrid)"/>

  <!-- Titlebar -->
  <path d="M13 1.75 H827 A11.25 11.25 0 0 1 838.25 13 V38 H1.75 V13 A11.25 11.25 0 0 1 13 1.75 Z" fill="{t["titlebar"]}"/>
  <line x1="1" y1="38" x2="839" y2="38" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="22" cy="20" r="5.5" fill="#ff5f56"/>
  <circle cx="40" cy="20" r="5.5" fill="#ffbd2e"/>
  <circle cx="58" cy="20" r="5.5" fill="#27c93f"/>
  <text x="420" y="24" text-anchor="middle" class="mono title">baymax@fast-nuces: ~ — telemetry</text>

  <!-- Online Pill -->
  <circle cx="754" cy="20" r="4" fill="{t["accent"]}" class="pulse"/>
  <text x="765" y="24" class="mono online">ONLINE</text>

  <!-- Left Baymax HUD Panel -->
  <rect x="24" y="56" width="206" height="240" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
  <path d="M32 70 V64 H38 M216 64 H222 V70 M32 282 V288 H38 M216 288 H222 V282" fill="none" stroke="{t["accent"]}" stroke-width="1.2" opacity="0.55" stroke-linecap="round"/>

  <!-- Ambient Glow + Rotating Dashed HUD Ring -->
  <circle cx="127" cy="144" r="76" fill="url(#hudGlow)"/>
  <circle cx="127" cy="144" r="69" fill="none" stroke="{t["accent"]}" stroke-width="1.2" stroke-dasharray="10 8 3 8" opacity="0.45" class="hudRing"/>
  <circle cx="127" cy="144" r="64" fill="{t["bg"]}"/>

  <!-- Pixel-Art Straw Hat Baymax -->
  <g clip-path="url(#avatarClip)">
{avatar_inner_glow}{baymax_pixels}
  </g>
  <circle cx="127" cy="144" r="64" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>

  <text x="127" y="236" text-anchor="middle" class="mono tag">BAYMAX // v0.3.0</text>
  <rect x="75" y="250" width="104" height="24" rx="12" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
  <text x="127" y="266" text-anchor="middle" class="mono online">STREAK: {stats["streak"]}D</text>

  <!-- Right Terminal Telemetry -->
  <text x="278" y="74" class="mono prompt">
    <tspan fill="{t["key"]}">$</tspan> ./status --live
  </text>
  <rect x="416" y="62" width="8" height="14" rx="1.5" fill="{t["accent"]}" class="cursor"/>
  <line x1="278" y1="84" x2="812" y2="84" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="3 3"/>

{chr(10).join(row_lines)}

  <!-- Palette Bar -->
{swatch_rects}
</svg>
'''


# Clean 24x24 Simple-Icons-style SVG paths for stack & footer pills
ICON_PATHS = {
    "C++": (
        "0 0 24 24",
        '<path d="M22.394 6c-.167-.29-.398-.543-.652-.69L12.926.22c-.509-.294-1.34-.294-1.848 0L2.26 5.31c-.508.293-.923 1.013-.923 1.6v10.18c0 .294.104.62.271.91.167.29.398.543.652.69l8.816 5.09c.508.293 1.34.293 1.848 0l8.816-5.09c.254-.147.485-.4.652-.69.167-.29.27-.616.27-.91V6.91c.003-.294-.1-.62-.268-.91zM12 19.11c-3.92 0-7.109-3.19-7.109-7.11 0-3.92 3.19-7.11 7.11-7.11a7.133 7.133 0 016.156 3.553l-3.076 1.78a3.567 3.567 0 00-3.08-1.78A3.56 3.56 0 008.444 12 3.56 3.56 0 0012 15.555a3.57 3.57 0 003.08-1.778l3.078 1.78A7.135 7.135 0 0112 19.11zm7.11-6.715h-.79v.79h-.79v-.79h-.79v-.79h.79v-.79h.79v.79h.79zm2.962 0h-.79v.79h-.79v-.79h-.79v-.79h.79v-.79h.79v.79h.79z"/>',
    ),
    "Python": (
        "0 0 24 24",
        '<path d="M11.914 0C5.82 0 6.2 2.656 6.2 2.656l.007 2.752h5.814v.826H3.9S0 5.789 0 11.969c0 6.18 3.403 5.96 3.403 5.96h2.03v-2.867s-.109-3.42 3.35-3.42h5.766s3.24.052 3.24-3.148V3.202S18.28 0 11.913 0ZM8.708 1.85c.578 0 1.046.47 1.046 1.052 0 .581-.468 1.051-1.046 1.051-.579 0-1.046-.47-1.046-1.051 0-.582.467-1.052 1.046-1.052Z"/><path d="M12.087 24c6.093 0 5.713-2.656 5.713-2.656l-.007-2.752h-5.814v-.826h8.121s3.9.445 3.9-5.735c0-6.18-3.403-5.96-3.403-5.96h-2.03v2.867s.109 3.42-3.35 3.42H9.451s-3.24-.052-3.24 3.148v5.292S5.72 24 12.087 24Zm3.206-1.85c-.579 0-1.046-.47-1.046-1.052 0-.581.467-1.051 1.046-1.051.578 0 1.046.47 1.046 1.051 0 .582-.468 1.052-1.046 1.052Z"/>',
    ),
    "JavaScript": (
        "0 0 24 24",
        '<path d="M0 0h24v24H0V0zm22.034 18.276c-.175-1.095-.888-2.015-3.003-2.873-.736-.345-1.554-.585-1.797-1.14-.091-.33-.105-.51-.046-.705.15-.646.915-.84 1.515-.66.39.12.75.42.976.9 1.034-.676 1.034-.676 1.755-1.125-.27-.42-.404-.601-.586-.78-.63-.705-1.469-1.065-2.834-1.034l-.705.089c-.676.165-1.32.525-1.71 1.005-1.14 1.291-.811 3.541.569 4.471 1.365 1.02 3.361 1.244 3.616 2.205.24 1.17-.87 1.545-1.966 1.41-.811-.18-1.26-.586-1.755-1.336l-1.83 1.051c.21.48.45.689.81 1.109 1.74 1.756 6.09 1.666 6.871-1.004.029-.09.24-.705.074-1.65l.046.067zm-8.983-7.245h-2.248c0 1.938-.009 3.864-.009 5.805 0 1.232.063 2.363-.138 2.711-.33.689-1.18.601-1.566.48-.396-.196-.597-.466-.83-.855-.063-.105-.11-.196-.127-.196l-1.825 1.125c.305.63.75 1.172 1.324 1.517.855.51 2.004.675 3.207.405.783-.226 1.458-.691 1.811-1.411.51-.93.402-2.07.397-3.346.012-2.054 0-4.109 0-6.179l.004-.056z"/>',
    ),
    "HTML5": (
        "0 0 24 24",
        '<path d="M1.5 0h21l-1.91 21.563L11.977 24l-8.564-2.438L1.5 0zm7.031 9.75l-.232-2.718 10.059.003.23-2.622L5.412 4.41l.698 8.01h9.126l-.326 3.426-2.91.804-2.955-.81-.188-2.11H6.248l.33 4.171L12 19.351l5.379-1.443.744-8.157H8.531z"/>',
    ),
    "Git": (
        "0 0 24 24",
        '<path d="M23.546 10.93L13.067.452c-.604-.603-1.582-.603-2.188 0L8.708 2.627l2.76 2.76c.645-.215 1.379-.07 1.889.441.516.515.658 1.258.438 1.9l2.658 2.66c.645-.223 1.387-.078 1.9.435.721.72.721 1.884 0 2.604-.719.719-1.881.719-2.6 0-.539-.541-.674-1.337-.404-1.996L12.86 8.955v6.525c.176.086.342.203.488.348.713.721.713 1.883 0 2.6-.719.721-1.889.721-2.609 0-.719-.719-.719-1.879 0-2.598.182-.18.387-.316.605-.406V8.835c-.217-.091-.424-.222-.6-.401-.545-.545-.676-1.342-.396-2.009L7.636 3.7.45 10.881c-.6.605-.6 1.584 0 2.189l10.48 10.477c.604.604 1.582.604 2.186 0l10.43-10.43c.605-.603.605-1.582 0-2.187"/>',
    ),
    "Ubuntu": (
        "0 0 24 24",
        '<path d="M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm3.838 3.638a1.693 1.693 0 110 3.386 1.693 1.693 0 010-3.386zM5.62 10.307a1.693 1.693 0 110 3.386 1.693 1.693 0 010-3.386zm6.38-4.784c.845 0 1.652.164 2.393.459a2.52 2.52 0 00-.247 1.093c0 .445.115.864.318 1.227a4.544 4.544 0 00-2.464-.728 4.58 4.58 0 00-4.38 3.246 2.52 2.52 0 00-1.693-.939A6.477 6.477 0 0112 5.523zm4.835 2.092A6.463 6.463 0 0118.477 12a6.463 6.463 0 01-1.642 4.385 2.526 2.526 0 00-1.674-.635c-.242 0-.476.035-.697.098a4.576 4.576 0 002.113-3.848 4.576 4.576 0 00-2.113-3.848c.221.063.455.098.697.098.658 0 1.258-.252 1.674-.635zM7.62 13.18a4.58 4.58 0 004.38 3.246c.905 0 1.748-.266 2.464-.728a2.526 2.526 0 00-.318 1.227c0 .39.09.76.247 1.093a6.447 6.447 0 01-2.393.459 6.477 6.477 0 01-6.073-4.358 2.52 2.52 0 001.693-.939zm8.218 3.796a1.693 1.693 0 110 3.386 1.693 1.693 0 010-3.386z"/>',
    ),
    "VS Code": (
        "0 0 24 24",
        '<path fill-rule="evenodd" clip-rule="evenodd" d="m21.292 4.103-4.118-1.98a1.232 1.232 0 0 0-.489-.121L16.643 2h-.036a1.248 1.248 0 0 0-.862.364L7.869 9.55 4.437 6.947a.83.83 0 0 0-1.064.047L2.272 7.995A.83.83 0 0 0 2 8.607v.004c0 .225.09.451.272.616l2.976 2.715-2.976 2.715a.834.834 0 0 0 .001 1.232l1.101 1.001a.828.828 0 0 0 1.065.047l3.432-2.603 7.876 7.186a1.24 1.24 0 0 0 .764.358l.012.001c.018.002.037.002.055.003.025.001.05.002.075.001l.027-.001c.169-.006.337-.045.496-.122l4.118-1.98c.431-.207.706-.645.706-1.125V5.229c0-.481-.275-.918-.708-1.126zm-4.298 12.369-5.972-4.531 5.972-4.531v9.062z"/>',
    ),
    "LinkedIn": (
        "0 0 50 50",
        '<path d="M41,4H9C6.24,4,4,6.24,4,9v32c0,2.76,2.24,5,5,5h32c2.76,0,5-2.24,5-5V9C46,6.24,43.76,4,41,4z M17,20v19h-6V20H17z M11,14.47c0-1.4,1.2-2.47,3-2.47s2.93,1.07,3,2.47c0,1.4-1.12,2.53-3,2.53C12.2,17,11,15.87,11,14.47z M39,39h-6c0,0,0-9.26,0-10c0-2-1-4-3.5-4.04h-0.08C27,24.96,26,27.02,26,29c0,0.91,0,10,0,10h-6V20h6v2.56c0,0,1.93-2.56,5.81-2.56c3.97,0,7.19,2.73,7.19,8.26V39z"/>',
    ),
    "Repositories": (
        "0 0 24 24",
        '<path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>',
    ),
    "LeetCode": (
        "0 0 24 24",
        '<path d="M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 5.527 5.527 0 0 0 .062 2.362 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818l4.277 4.193.039.038c2.248 2.165 5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 1-4.205.038l-.02-.019-4.276-4.193c-.652-.64-.972-1.469-.948-2.263a2.68 2.68 0 0 1 .066-.523 2.545 2.545 0 0 1 .619-1.164L9.13 8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831c-.8-.647-1.766-1.045-2.774-1.202l2.015-2.158A1.384 1.384 0 0 0 13.483 0zm-2.866 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0-1.38-1.382z"/>',
    ),
    "Email": (
        "0 0 24 24",
        '<path d="M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z"/>',
    ),
}


def render_stack_strip(theme_name: str) -> str:
    """Render a unified, theme-matched tech stack pill strip with brand logos & colored borders."""
    t = THEMES[theme_name]
    items = [
        ("C++", "#00599C"),
        ("Python", "#3776AB"),
        ("JavaScript", "#C2A227"),
        ("HTML5", "#E34F26"),
        ("Git", "#F05032"),
        ("Ubuntu", "#E95420"),
        ("VS Code", "#007ACC"),
    ]

    gap = 11
    widths = [max(78, len(label) * 7.6 + 46) for label, _ in items]
    total_w = sum(widths) + gap * (len(items) - 1)
    start_x = (840 - total_w) / 2

    pills = []
    cur_x = start_x
    for (label, color), w in zip(items, widths):
        vb, path_svg = ICON_PATHS[label]
        pills.append(
            f'  <g>\n'
            f'    <rect x="{cur_x:.1f}" y="5" width="{w:.1f}" height="32" rx="16" fill="{t["pill_bg"]}" stroke="{color}" stroke-width="1.35" stroke-opacity="0.85"/>\n'
            f'    <svg x="{cur_x + 12:.1f}" y="13.5" width="15" height="15" viewBox="{vb}" fill="{color}">{path_svg}</svg>\n'
            f'    <text x="{cur_x + 33:.1f}" y="25" class="mono lbl">{label}</text>\n'
            f'  </g>'
        )
        cur_x += w + gap

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 42" width="840" height="42" role="img" aria-label="Tech stack: C++, Python, JavaScript, HTML5, Git, Ubuntu, VS Code">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .lbl {{ font-size: 12px; font-weight: 600; fill: {t["text"]}; letter-spacing: 0.3px; }}
  </style>
{chr(10).join(pills)}
</svg>
'''


def render_link_pill(theme_name: str, label: str, border_color: str, icon_color: str) -> str:
    """Render an individual clickable theme-matched footer pill with brand logo."""
    t = THEMES[theme_name]
    vb, path_svg = ICON_PATHS[label]
    w = max(84, int(len(label) * 7.8 + 48))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 36" width="{w}" height="36" role="img" aria-label="{label}">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .lbl {{ font-size: 12px; font-weight: 600; fill: {t["text"]}; letter-spacing: 0.3px; }}
  </style>
  <rect x="1" y="2" width="{w - 2}" height="32" rx="16" fill="{t["pill_bg"]}" stroke="{border_color}" stroke-width="1.35" stroke-opacity="0.88"/>
  <svg x="14" y="10.5" width="15" height="15" viewBox="{vb}" fill="{icon_color}">{path_svg}</svg>
  <text x="35" y="22" class="mono lbl">{label}</text>
</svg>
'''


def render_project_card(
    theme_name: str,
    card_id: str,
    title: str,
    badge_text: str,
    badge_kind: str,
    line1: str,
    line2: str,
    stack: list[tuple[str, str]],
) -> str:
    t = THEMES[theme_name]
    if badge_kind == "green":
        b_bg, b_border, b_text, accent = t["badge_bg"], t["badge_border"], t["key"], t["accent"]
    else:
        b_bg, b_border, b_text, accent = t["blue_bg"], t["blue_border"], t["blue_text"], t["blue_text"]

    stack_svg = []
    cur_x = 24
    for label, color in stack:
        stack_svg.append(f'  <circle cx="{cur_x + 5}" cy="120" r="4.5" fill="{color}"/>')
        stack_svg.append(
            f'  <text x="{cur_x + 15}" y="124" class="mono meta">{label}</text>'
        )
        cur_x += 24 + len(label) * 7 + 14

    badge_w = max(72, len(badge_text) * 7 + 20)
    badge_x = 386 - badge_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 410 152" width="410" height="152" role="img" aria-label="{title}">
  <defs>
    <pattern id="cardGrid-{card_id}" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{t["grid_dot"]}" opacity="0.5"/>
    </pattern>
    <linearGradient id="topBar-{card_id}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.9"/>
      <stop offset="65%" stop-color="{accent}" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .h1 {{ font-size: 16px; font-weight: 700; fill: {t["text"]}; }}
    .desc {{ font-size: 12.5px; fill: {t["muted"]}; }}
    .pill {{ font-size: 10.5px; font-weight: 700; fill: {b_text}; letter-spacing: 0.6px; }}
    .meta {{ font-size: 11.5px; fill: {t["muted"]}; }}
    .arrow {{ font-size: 14px; fill: {t["muted"]}; font-weight: 600; }}
  </style>
  <rect x="1" y="1" width="408" height="150" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="2" y="2" width="406" height="148" rx="11" fill="url(#cardGrid-{card_id})"/>
  <rect x="20" y="1.5" width="180" height="2.5" rx="1.25" fill="url(#topBar-{card_id})"/>

  <text x="24" y="40" class="mono h1">{title}</text>
  <rect x="{badge_x}" y="22" width="{badge_w}" height="24" rx="12" fill="{b_bg}" stroke="{b_border}" stroke-width="1"/>
  <text x="{badge_x + badge_w / 2:.1f}" y="37.5" text-anchor="middle" class="mono pill">{badge_text}</text>

  <text x="24" y="70" class="sans desc">{line1}</text>
  <text x="24" y="90" class="sans desc">{line2}</text>

  <line x1="24" y1="104" x2="386" y2="104" stroke="{t["border"]}" stroke-width="1"/>
{chr(10).join(stack_svg)}
  <text x="386" y="125" text-anchor="end" class="mono arrow">↗</text>
</svg>
'''


def render_section_bar(theme_name: str, label: str, tag: str) -> str:
    t = THEMES[theme_name]
    tag_w = max(78, len(tag) * 7 + 22)
    tag_x = 840 - tag_w
    line_start = 26 + len(label) * 8 + 16
    line_end = tag_x - 14
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 32" width="840" height="32" role="img" aria-label="{label}">
  <defs>
    <linearGradient id="secLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.7"/>
      <stop offset="35%" stop-color="{t["border"]}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t["border"]}" stop-opacity="0.25"/>
    </linearGradient>
  </defs>
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .lbl {{ font-size: 12.5px; font-weight: 700; fill: {t["text"]}; letter-spacing: 1.4px; }}
    .tag {{ font-size: 10.5px; font-weight: 700; fill: {t["muted"]}; letter-spacing: 0.9px; }}
  </style>
  <rect x="4" y="12" width="8" height="8" rx="1.5" transform="rotate(45 8 16)" fill="{t["accent"]}"/>
  <text x="24" y="20.5" class="mono lbl">{label}</text>
  <line x1="{line_start}" y1="16" x2="{line_end}" y2="16" stroke="url(#secLine)" stroke-width="1.2"/>
  <rect x="{tag_x}" y="5" width="{tag_w}" height="22" rx="11" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="{tag_x + tag_w / 2:.1f}" y="19.5" text-anchor="middle" class="mono tag">{tag}</text>
</svg>
'''


def render_divider_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 16" width="840" height="16" role="presentation">
  <defs>
    <linearGradient id="divGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["border"]}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t["border"]}" stop-opacity="0.9"/>
      <stop offset="50%" stop-color="{t["accent"]}" stop-opacity="0.85"/>
      <stop offset="78%" stop-color="{t["border"]}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t["border"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="0" y1="8" x2="840" y2="8" stroke="url(#divGrad)" stroke-width="1.2"/>
  <rect x="416" y="4" width="8" height="8" rx="1.5" transform="rotate(45 420 8)" fill="{t["accent"]}"/>
</svg>
'''


def _build_snake_path(
    grid: dict[tuple[int, int], int], num_cols: int
) -> tuple[list[tuple[int, int]], dict[tuple[int, int], int]]:
    """Build a smooth orthogonal 1-step-per-tick snake path eating every active cell."""
    active_by_col: dict[int, list[int]] = {}
    for (col, row), lvl in grid.items():
        if lvl > 0:
            active_by_col.setdefault(col, []).append(row)

    if not active_by_col:
        path = [(c, 3) for c in range(num_cols)]
        return path, {}

    cols_sorted = sorted(active_by_col)
    first_col = cols_sorted[0]
    start_col = max(0, first_col - 10)
    cx, cy = start_col, 3
    path: list[tuple[int, int]] = [(cx, cy)]
    eaten_at: dict[tuple[int, int], int] = {}

    def walk_to(tx: int, ty: int) -> None:
        nonlocal cx, cy
        while cx != tx or cy != ty:
            if cx != tx:
                cx += 1 if tx > cx else -1
            else:
                cy += 1 if ty > cy else -1
            path.append((cx, cy))
            if grid.get((cx, cy), 0) > 0 and (cx, cy) not in eaten_at:
                eaten_at[(cx, cy)] = len(path) - 1

    # Sweep column-by-column in alternating vertical directions (clean boustrophedon)
    going_down = True
    for col in cols_sorted:
        rows = sorted(active_by_col[col], reverse=not going_down)
        for row in rows:
            if (col, row) not in eaten_at:
                walk_to(col, row)
        going_down = not going_down

    # Clean exit glide a few cells past the right edge
    end_x = min(num_cols + 4, cx + 6)
    while cx < end_x:
        cx += 1
        path.append((cx, cy))

    return path, eaten_at


def render_snake_svg(
    theme_name: str, stats: dict[str, int], calendar_days: list[tuple[str, int]]
) -> str:
    """Render a theme-native, HUD-framed animated Contribution Snake SVG."""
    t = THEMES[theme_name]
    cells_palette = t["snake_cells"]

    # Map calendar dates onto (col, row) where row 0 = Sunday .. 6 = Saturday
    first_dt = datetime.date.fromisoformat(calendar_days[0][0])
    # Python weekday(): Mon=0..Sun=6 -> convert to Sun=0..Sat=6
    first_sun_offset = (first_dt.weekday() + 1) % 7

    grid: dict[tuple[int, int], int] = {}
    month_cols: list[tuple[int, str]] = []
    seen_months: set[tuple[int, int]] = set()
    max_col = 0
    for idx, (date_str, lvl) in enumerate(calendar_days):
        dt = datetime.date.fromisoformat(date_str)
        pos = first_sun_offset + idx
        col = pos // 7
        row = pos % 7
        max_col = max(max_col, col)
        grid[(col, row)] = lvl
        ym = (dt.year, dt.month)
        if ym not in seen_months and (dt.day <= 7 or idx == 0):
            seen_months.add(ym)
            month_cols.append((col, dt.strftime("%b")))

    num_cols = max_col + 1
    pitch = 15
    cell_size = 12
    grid_w = num_cols * pitch - (pitch - cell_size)
    x0 = (840 - grid_w) / 2
    y0 = 68

    path, eaten_at = _build_snake_path(grid, num_cols)
    total_steps = max(1, len(path) - 1)
    duration_ms = max(14000, min(26000, total_steps * 115))
    active_count = len(eaten_at)

    # CSS keyframes for eaten active cells
    cell_css_lines: list[str] = []
    cell_rects: list[str] = []
    for col in range(num_cols):
        for row in range(7):
            if (col, row) not in grid:
                continue
            lvl = grid[(col, row)]
            cx = x0 + col * pitch
            cy = y0 + row * pitch
            if lvl > 0 and (col, row) in eaten_at:
                step = eaten_at[(col, row)]
                p = (step / total_steps) * 100.0
                p_pre = max(0.0, p - 0.25)
                p_flash = min(99.4, p + 0.10)
                p_off = min(99.7, p + 0.65)
                cls = f"e{col}_{row}"
                cell_css_lines.append(
                    f"@keyframes k{col}_{row}{{0%,{p_pre:.2f}%{{fill:var(--c{lvl})}}"
                    f"{p_flash:.2f}%{{fill:var(--cf)}}"
                    f"{p_off:.2f}%,98.8%{{fill:var(--c0)}}100%{{fill:var(--c{lvl})}}}}"
                    f".{cls}{{fill:var(--c{lvl});animation:k{col}_{row} {duration_ms}ms linear infinite}}"
                )
                cell_rects.append(
                    f'    <rect x="{cx:.1f}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="2.5" class="cell {cls}"/>'
                )
            else:
                cell_rects.append(
                    f'    <rect x="{cx:.1f}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="2.5" class="cell c0"/>'
                )

    # Build snake segments (1 head + 7 tapered body segments)
    seg_count = 8
    snake_css_lines: list[str] = []
    snake_elements: list[str] = []
    # Sample keyframes cleanly at every step (keeping SVG compact ~35KB)
    for seg_idx in range(seg_count):
        kf_parts: list[str] = []
        last_pos = None
        for step_idx in range(len(path)):
            pos_idx = max(0, step_idx - seg_idx)
            gx, gy = path[pos_idx]
            pct = (step_idx / total_steps) * 100.0
            tx = x0 + gx * pitch
            ty = y0 + gy * pitch
            # Fade out smoothly as segment glides past right grid edge
            op = 0.0 if gx >= num_cols else 1.0
            cur_state = (round(tx, 1), round(ty, 1), op)
            if cur_state != last_pos or step_idx == len(path) - 1:
                kf_parts.append(
                    f"{pct:.2f}%{{transform:translate({tx:.1f}px,{ty:.1f}px);opacity:{op:g}}}"
                )
                last_pos = cur_state

        snake_css_lines.append(
            f"@keyframes s{seg_idx}{{{''.join(kf_parts)}}}"
            f".s{seg_idx}{{animation:s{seg_idx} {duration_ms}ms linear infinite}}"
        )

    # Render tail-to-head so head sits cleanly on top (larger fluid segments so body connects cohesively)
    seg_sizes = [14.4, 13.4, 12.6, 11.8, 10.8, 9.6, 8.4, 7.2]
    for seg_idx in range(seg_count - 1, -1, -1):
        sz = seg_sizes[seg_idx]
        off = (cell_size - sz) / 2.0
        if seg_idx == 0:
            # High-contrast Baymax-themed head with emerald rim & crisp ●─● eyes
            snake_elements.append(
                f'    <g class="s0" filter="url(#snakeGlow)">\n'
                f'      <rect x="{off:.2f}" y="{off:.2f}" width="{sz:.1f}" height="{sz:.1f}" rx="4.8" fill="{t["snake_head"]}" stroke="{t["snake_head_stroke"]}" stroke-width="1.2"/>\n'
                f'      <circle cx="3.6" cy="6.0" r="1.5" fill="{t["snake_eye"]}"/>\n'
                f'      <circle cx="8.4" cy="6.0" r="1.5" fill="{t["snake_eye"]}"/>\n'
                f'      <line x1="4.7" y1="6.0" x2="7.3" y2="6.0" stroke="{t["snake_eye"]}" stroke-width="0.95" stroke-linecap="round"/>\n'
                f'    </g>'
            )
        else:
            body_col = t["snake_body"][seg_idx - 1]
            rx = max(2.4, sz * 0.36)
            snake_elements.append(
                f'    <g class="s{seg_idx}">'
                f'<rect x="{off:.2f}" y="{off:.2f}" width="{sz:.1f}" height="{sz:.1f}" rx="{rx:.1f}" fill="{body_col}"/>'
                f"</g>"
            )

    # Month labels: show all 12 clean months without awkward Jan gap
    month_svg = []
    filtered_months = [
        (col, label)
        for col, label in month_cols
        if not (col == 0 and len(month_cols) > 1 and month_cols[1][0] <= 3)
    ]
    last_m_col = -5
    for col, label in filtered_months:
        if col - last_m_col >= 3 and col <= num_cols - 2:
            mx = x0 + col * pitch
            month_svg.append(f'  <text x="{mx:.1f}" y="58" class="mono mth">{label}</text>')
            last_m_col = col

    # Bottom legend swatches & balanced progress bar width
    legend_x = 840 - 24 - 38 - 5 * 14
    prog_w = legend_x - 34 - 24 - 96
    legend_rects = "\n".join(
        f'  <rect x="{legend_x + i * 14}" y="186" width="10" height="10" rx="2" fill="{c}" stroke="{t["snake_cell_border"]}" stroke-width="0.8"/>'
        for i, c in enumerate(cells_palette)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 214" width="840" height="214" role="img" aria-label="baymaxdev animated contribution snake">
  <defs>
    <pattern id="snkGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{t["grid_dot"]}" opacity="0.5"/>
    </pattern>
    <filter id="snakeGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feDropShadow dx="0" dy="0" stdDeviation="2.2" flood-color="{t["accent"]}" flood-opacity="0.65"/>
    </filter>
    <clipPath id="gridClip">
      <rect x="{x0 - 4:.1f}" y="{y0 - 4}" width="{grid_w + 8:.1f}" height="110" rx="4"/>
    </clipPath>
  </defs>
  <style>
    :root {{
      --c0: {cells_palette[0]};
      --c1: {cells_palette[1]};
      --c2: {cells_palette[2]};
      --c3: {cells_palette[3]};
      --c4: {cells_palette[4]};
      --cf: {t["snake_flash"]};
    }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .title {{ font-size: 11.5px; fill: {t["muted"]}; font-weight: 600; }}
    .online {{ font-size: 10.5px; fill: {t["key"]}; font-weight: 700; letter-spacing: 0.7px; }}
    .mth {{ font-size: 10px; fill: {t["muted"]}; font-weight: 500; }}
    .leg {{ font-size: 10px; fill: {t["muted"]}; letter-spacing: 0.5px; }}
    .cell {{ stroke: {t["snake_cell_border"]}; stroke-width: 0.85; shape-rendering: geometricPrecision; }}
    .c0 {{ fill: var(--c0); }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes prog {{ 0% {{ transform: scaleX(0); }} 96% {{ transform: scaleX(1); }} 100% {{ transform: scaleX(0); }} }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .progBar {{ transform-origin: 96px 191px; animation: prog {duration_ms}ms linear infinite; }}
    {"".join(cell_css_lines)}
    {"".join(snake_css_lines)}
  </style>

  <!-- Outer Terminal Card -->
  <rect x="1" y="1" width="838" height="212" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="2" y="37" width="836" height="175" rx="11" fill="url(#snkGrid)"/>

  <!-- Titlebar -->
  <path d="M13 1.75 H827 A11.25 11.25 0 0 1 838.25 13 V36 H1.75 V13 A11.25 11.25 0 0 1 13 1.75 Z" fill="{t["titlebar"]}"/>
  <line x1="1" y1="36" x2="839" y2="36" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="18" y="14" width="8" height="8" rx="1.5" transform="rotate(45 22 18)" fill="{t["accent"]}"/>
  <text x="36" y="22" class="mono title">baymax@grid: ~ — contribution-snake</text>

  <!-- Right Live Telemetry Pill -->
  <circle cx="702" cy="18" r="3.8" fill="{t["accent"]}" class="pulse"/>
  <text x="816" y="22" text-anchor="end" class="mono online">{active_count} ACTIVE DAYS</text>

  <!-- Month Axis -->
{chr(10).join(month_svg)}

  <!-- Contribution Grid + Animated Snake -->
  <g>
{chr(10).join(cell_rects)}
  </g>
  <g clip-path="url(#gridClip)">
{chr(10).join(snake_elements)}
  </g>

  <!-- Bottom HUD Footer -->
  <line x1="24" y1="178" x2="816" y2="178" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="3 3"/>
  <text x="24" y="195" class="mono leg">PROGRESS</text>
  <rect x="96" y="188.5" width="{prog_w}" height="5" rx="2.5" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="0.8"/>
  <rect x="96" y="188.5" width="{prog_w}" height="5" rx="2.5" fill="{t["accent"]}" class="progBar"/>

  <text x="{legend_x - 34}" y="195" class="mono leg">LESS</text>
{legend_rects}
  <text x="{legend_x + 5 * 14 + 6}" y="195" class="mono leg">MORE</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    stats, calendar_days = fetch_live_stats()
    print(f"Generating cards with stats: {stats} ({len(calendar_days)} days)")

    for theme_name in ("dark", "light"):
        (ASSETS_DIR / f"terminal-{theme_name}.svg").write_text(
            render_terminal_svg(theme_name, stats), encoding="utf-8"
        )
        (ASSETS_DIR / f"snake-{theme_name}.svg").write_text(
            render_snake_svg(theme_name, stats, calendar_days), encoding="utf-8"
        )
        (ASSETS_DIR / f"stack-{theme_name}.svg").write_text(
            render_stack_strip(theme_name), encoding="utf-8"
        )
        (ASSETS_DIR / f"card-static-{theme_name}.svg").write_text(
            render_project_card(
                theme_name=theme_name,
                card_id=f"static-{theme_name}",
                title="Static Websites",
                badge_text="LIVE · PAGES",
                badge_kind="green",
                line1="Browser-based static web archive (incl. KIROKU),",
                line2="zero backend, deployed via GitHub Pages.",
                stack=[("HTML", "#E34F26"), ("CSS", "#264DE4"), ("JS", "#C2A227")],
            ),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"card-python-{theme_name}.svg").write_text(
            render_project_card(
                theme_name=theme_name,
                card_id=f"python-{theme_name}",
                title="Learning Python",
                badge_text="ACTIVE · REPO",
                badge_kind="blue",
                line1="Structured Python practice covering core syntax,",
                line2="problem-solving patterns, and fundamentals.",
                stack=[("Python", "#3776AB")],
            ),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"section-work-{theme_name}.svg").write_text(
            render_section_bar(theme_name, "SELECTED WORK", "02 PROJECTS"),
            encoding="utf-8",
        )
        (ASSETS_DIR / f"divider-{theme_name}.svg").write_text(
            render_divider_svg(theme_name), encoding="utf-8"
        )
        repo_color = "#8b949e" if theme_name == "dark" else "#24292f"
        footer_links = [
            ("linkedin", "LinkedIn", "#0A66C2", "#0A66C2"),
            ("repos", "Repositories", repo_color, THEMES[theme_name]["text"]),
            ("leetcode", "LeetCode", "#FFA116", "#FFA116"),
            ("email", "Email", "#EA4335", "#EA4335"),
        ]
        for slug, label, b_col, i_col in footer_links:
            (ASSETS_DIR / f"pill-{slug}-{theme_name}.svg").write_text(
                render_link_pill(theme_name, label, b_col, i_col), encoding="utf-8"
            )


if __name__ == "__main__":
    main()
