#!/usr/bin/env python3
"""Generate light and dark Baymax terminal telemetry and project SVG cards."""

from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "baymaxdev")
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "panel": "#161b22",
        "titlebar": "#161b22",
        "border": "#30363d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "key": "#00bf63",
        "accent": "#00bf63",
        "badge_bg": "#11281d",
        "badge_border": "#1f5137",
        "blue_bg": "#111f33",
        "blue_border": "#1f4068",
        "blue_text": "#58a6ff",
        "baymax_face": "#e6edf3",
        "baymax_eye": "#0d1117",
    },
    "light": {
        "bg": "#ffffff",
        "panel": "#f6f8fa",
        "titlebar": "#f6f8fa",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#656d76",
        "key": "#0a8748",
        "accent": "#00bf63",
        "badge_bg": "#dafbe1",
        "badge_border": "#82e596",
        "blue_bg": "#ddf4ff",
        "blue_border": "#80ccff",
        "blue_text": "#0969da",
        "baymax_face": "#1f2328",
        "baymax_eye": "#ffffff",
    },
}


def fetch_live_stats() -> dict[str, int]:
    """Fetch live GitHub stats, falling back to latest known values offline."""
    stats = {
        "contributions": 543,
        "streak": 140,
        "public_repos": 8,
    }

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
            # Count unbroken streak ending at the latest active day (allow today to be 0)
            streak = 0
            idx = len(days) - 1
            if idx >= 0 and int(days[idx][1]) == 0:
                idx -= 1
            while idx >= 0 and int(days[idx][1]) > 0:
                streak += 1
                idx -= 1
            if streak > 0:
                stats["streak"] = streak
    except Exception:
        pass

    return stats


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
        delay = f"{0.12 + i * 0.08:.2f}s"
        row_lines.append(
            f'    <g class="fade" style="animation-delay:{delay}">'
            f'<text x="274" y="{y}" class="mono key">{label:<9}</text>'
            f'<text x="352" y="{y}" class="mono sep">:</text>'
            f'<text x="368" y="{y}" class="mono val" fill="{val_color}">{value}</text>'
            f"</g>"
        )

    swatches = ["#00bf63", "#3776AB", "#00599C", "#C2A227", "#E34F26", "#8b949e"]
    swatch_rects = "\n".join(
        f'    <rect x="{274 + idx * 28}" y="282" width="22" height="10" rx="3" fill="{color}"/>'
        for idx, color in enumerate(swatches)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 318" width="840" height="318" role="img" aria-label="baymaxdev system telemetry">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .title {{ font-size: 12px; fill: {t["muted"]}; font-weight: 600; }}
    .prompt {{ font-size: 13px; fill: {t["text"]}; font-weight: 600; }}
    .key {{ font-size: 13px; fill: {t["key"]}; font-weight: 700; }}
    .sep {{ font-size: 13px; fill: {t["muted"]}; }}
    .val {{ font-size: 13px; }}
    .tag {{ font-size: 11px; fill: {t["muted"]}; letter-spacing: 1.4px; font-weight: 600; }}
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
      0%, 92%, 100% {{ transform: scaleY(1); }}
      96% {{ transform: scaleY(0.15); }}
    }}
    .fade {{ opacity: 0; animation: fadeIn 0.45s ease forwards; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .eyes {{ transform-origin: 126px 146px; animation: eyeBlink 5.5s ease-in-out infinite; }}
  </style>

  <!-- Outer Terminal Window -->
  <rect x="1" y="1" width="838" height="316" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>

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

  <!-- Left Baymax Emblem Panel -->
  <rect x="24" y="58" width="204" height="236" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
  <!-- Baymax Head Silhouette -->
  <rect x="64" y="106" width="124" height="80" rx="40" fill="{t["baymax_face"]}"/>
  <g class="eyes">
    <circle cx="96" cy="146" r="8.5" fill="{t["baymax_eye"]}"/>
    <circle cx="156" cy="146" r="8.5" fill="{t["baymax_eye"]}"/>
    <line x1="104" y1="146" x2="148" y2="146" stroke="{t["baymax_eye"]}" stroke-width="3.5" stroke-linecap="round"/>
  </g>
  <text x="126" y="220" text-anchor="middle" class="mono tag">BAYMAX // v0.3.0</text>
  <rect x="74" y="236" width="104" height="24" rx="12" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
  <text x="126" y="252" text-anchor="middle" class="mono online">STREAK: {stats["streak"]}D</text>

  <!-- Right Terminal Telemetry -->
  <text x="274" y="74" class="mono prompt">
    <tspan fill="{t["key"]}">$</tspan> ./status --live
  </text>
  <rect x="412" y="62" width="8" height="14" rx="1.5" fill="{t["accent"]}" class="cursor"/>
  <line x1="274" y1="84" x2="808" y2="84" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="3 3"/>

{chr(10).join(row_lines)}

  <!-- Palette Bar -->
{swatch_rects}
</svg>
'''


def render_project_card(
    theme_name: str,
    title: str,
    badge_text: str,
    badge_kind: str,
    line1: str,
    line2: str,
    stack: list[tuple[str, str]],
) -> str:
    t = THEMES[theme_name]
    if badge_kind == "green":
        b_bg, b_border, b_text = t["badge_bg"], t["badge_border"], t["key"]
    else:
        b_bg, b_border, b_text = t["blue_bg"], t["blue_border"], t["blue_text"]

    stack_svg = []
    cur_x = 24
    for label, color in stack:
        stack_svg.append(f'  <circle cx="{cur_x + 5}" cy="118" r="4.5" fill="{color}"/>')
        stack_svg.append(
            f'  <text x="{cur_x + 15}" y="122" class="mono meta">{label}</text>'
        )
        cur_x += 24 + len(label) * 7 + 14

    badge_w = max(72, len(badge_text) * 7 + 20)
    badge_x = 386 - badge_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 410 148" width="410" height="148" role="img" aria-label="{title}">
  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
    .h1 {{ font-size: 16px; font-weight: 700; fill: {t["text"]}; }}
    .desc {{ font-size: 12.5px; fill: {t["muted"]}; }}
    .pill {{ font-size: 10.5px; font-weight: 700; fill: {b_text}; letter-spacing: 0.6px; }}
    .meta {{ font-size: 11.5px; fill: {t["muted"]}; }}
  </style>
  <rect x="1" y="1" width="408" height="146" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="24" y="38" class="mono h1">{title}</text>
  <rect x="{badge_x}" y="20" width="{badge_w}" height="24" rx="12" fill="{b_bg}" stroke="{b_border}" stroke-width="1"/>
  <text x="{badge_x + badge_w / 2:.1f}" y="35.5" text-anchor="middle" class="mono pill">{badge_text}</text>
  <text x="24" y="68" class="sans desc">{line1}</text>
  <text x="24" y="88" class="sans desc">{line2}</text>
  <line x1="24" y1="102" x2="386" y2="102" stroke="{t["border"]}" stroke-width="1"/>
{chr(10).join(stack_svg)}
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    stats = fetch_live_stats()
    print(f"Generating cards with stats: {stats}")

    for theme_name in ("dark", "light"):
        (ASSETS_DIR / f"terminal-{theme_name}.svg").write_text(
            render_terminal_svg(theme_name, stats), encoding="utf-8"
        )
        (ASSETS_DIR / f"card-static-{theme_name}.svg").write_text(
            render_project_card(
                theme_name=theme_name,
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
                title="Learning Python",
                badge_text="ACTIVE · REPO",
                badge_kind="blue",
                line1="Structured Python practice covering core syntax,",
                line2="problem-solving patterns, and fundamentals.",
                stack=[("Python", "#3776AB")],
            ),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
