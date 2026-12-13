#!/usr/bin/env python3
"""Generate light and dark Baymax terminal telemetry, Bento cards, and dividers."""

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
        "panel": "#11161d",
        "titlebar": "#161b22",
        "border": "#30363d",
        "grid_dot": "#30363d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "key": "#00bf63",
        "accent": "#00bf63",
        "glow_opacity": "0.18",
        "badge_bg": "#10281c",
        "badge_border": "#1f5137",
        "blue_bg": "#111f33",
        "blue_border": "#1f4068",
        "blue_text": "#58a6ff",
        # Tactile matte porcelain Baymax shading (dark mode)
        "bm_hi": "#ffffff",
        "bm_mid": "#e6edf3",
        "bm_lo": "#b1bac4",
        "bm_stroke": "#8b949e",
        "bm_eye": "#0d1117",
        "bm_port": "#c9d1d9",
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
        "badge_bg": "#dafbe1",
        "badge_border": "#82e596",
        "blue_bg": "#ddf4ff",
        "blue_border": "#80ccff",
        "blue_text": "#0969da",
        # Tactile matte porcelain Baymax shading (light mode)
        "bm_hi": "#ffffff",
        "bm_mid": "#f3f6f9",
        "bm_lo": "#cfd7df",
        "bm_stroke": "#afb8c1",
        "bm_eye": "#1f2328",
        "bm_port": "#b8c2cc",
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
        delay = f"{0.10 + i * 0.07:.2f}s"
        row_lines.append(
            f'    <g class="fade" style="animation-delay:{delay}">'
            f'<text x="276" y="{y}" class="mono key">{label:<9}</text>'
            f'<text x="354" y="{y}" class="mono sep">:</text>'
            f'<text x="370" y="{y}" class="mono val" fill="{val_color}">{value}</text>'
            f"</g>"
        )

    swatches = ["#00bf63", "#3776AB", "#00599C", "#C2A227", "#E34F26", "#8b949e"]
    swatch_rects = "\n".join(
        f'    <rect x="{276 + idx * 28}" y="282" width="22" height="9" rx="3" fill="{color}"/>'
        for idx, color in enumerate(swatches)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 318" width="840" height="318" role="img" aria-label="baymaxdev system telemetry">
  <defs>
    <!-- Subtle micro dot-matrix pattern -->
    <pattern id="dotGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{t["grid_dot"]}" opacity="0.55"/>
    </pattern>

    <!-- Soft ambient emerald glow behind Baymax -->
    <radialGradient id="hudGlow" cx="50%" cy="46%" r="52%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>

    <!-- Tactile 3D matte porcelain shading for Baymax head & shoulders -->
    <radialGradient id="baymaxHead" cx="38%" cy="30%" r="68%">
      <stop offset="0%" stop-color="{t["bm_hi"]}"/>
      <stop offset="58%" stop-color="{t["bm_mid"]}"/>
      <stop offset="100%" stop-color="{t["bm_lo"]}"/>
    </radialGradient>
    <radialGradient id="baymaxBody" cx="50%" cy="22%" r="75%">
      <stop offset="0%" stop-color="{t["bm_hi"]}"/>
      <stop offset="65%" stop-color="{t["bm_mid"]}"/>
      <stop offset="100%" stop-color="{t["bm_lo"]}"/>
    </radialGradient>

    <!-- Circular avatar clip for Baymax bust -->
    <clipPath id="avatarClip">
      <circle cx="126" cy="144" r="64"/>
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
      95.5% {{ transform: scaleY(0.12); }}
    }}
    @keyframes hudSpin {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .fade {{ opacity: 0; animation: fadeIn 0.45s ease forwards; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .eyes {{ transform-origin: 126px 132px; animation: eyeBlink 5.6s ease-in-out infinite; }}
    .hudRing {{ transform-origin: 126px 144px; animation: hudSpin 36s linear infinite; }}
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
  <!-- Subtle HUD corner ticks -->
  <path d="M32 70 V64 H38 M216 64 H222 V70 M32 282 V288 H38 M216 288 H222 V282" fill="none" stroke="{t["accent"]}" stroke-width="1.2" opacity="0.55" stroke-linecap="round"/>

  <!-- Ambient Glow + Rotating Dashed HUD Ring -->
  <circle cx="126" cy="144" r="76" fill="url(#hudGlow)"/>
  <circle cx="126" cy="144" r="69" fill="none" stroke="{t["accent"]}" stroke-width="1.2" stroke-dasharray="10 8 3 8" opacity="0.45" class="hudRing"/>
  <circle cx="126" cy="144" r="64" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>

  <!-- Sculpted Baymax Bust inside Circular HUD -->
  <g clip-path="url(#avatarClip)">
    <!-- Rounded Torso / Shoulders -->
    <path d="M62 214 C64 176, 88 158, 126 158 C164 158, 188 176, 190 214 Z" fill="url(#baymaxBody)" stroke="{t["bm_stroke"]}" stroke-width="1" stroke-opacity="0.55"/>
    <!-- Subtle Chest Access Port -->
    <circle cx="151" cy="184" r="6.5" fill="none" stroke="{t["bm_port"]}" stroke-width="1.4"/>
    <circle cx="151" cy="184" r="2.2" fill="{t["bm_port"]}"/>
    <!-- Soft Neck Shadow -->
    <ellipse cx="126" cy="161" rx="28" ry="6" fill="{t["bm_lo"]}" opacity="0.55"/>
    <!-- Organic Baymax Head Silhouette (slightly wider lower cheeks) -->
    <path d="M126 98 C153 98, 171 112, 171 132 C171 151, 152 162, 126 162 C100 162, 81 151, 81 132 C81 112, 99 98, 126 98 Z" fill="url(#baymaxHead)" stroke="{t["bm_stroke"]}" stroke-width="1" stroke-opacity="0.5"/>
    <!-- Subtle Specular Highlight on Forehead -->
    <ellipse cx="111" cy="112" rx="16" ry="6" transform="rotate(-14 111 112)" fill="#ffffff" opacity="0.45"/>
    <!-- Iconic Baymax Eyes + Connecting Line -->
    <g class="eyes">
      <circle cx="105" cy="132" r="5.6" fill="{t["bm_eye"]}"/>
      <circle cx="147" cy="132" r="5.6" fill="{t["bm_eye"]}"/>
      <line x1="110.5" y1="132" x2="141.5" y2="132" stroke="{t["bm_eye"]}" stroke-width="2.1" stroke-linecap="round"/>
      <!-- Tiny eye glint -->
      <circle cx="103.5" cy="130.5" r="1.1" fill="#ffffff" opacity="0.55"/>
      <circle cx="145.5" cy="130.5" r="1.1" fill="#ffffff" opacity="0.55"/>
    </g>
  </g>

  <text x="126" y="236" text-anchor="middle" class="mono tag">BAYMAX // v0.3.0</text>
  <rect x="74" y="250" width="104" height="24" rx="12" fill="{t["badge_bg"]}" stroke="{t["badge_border"]}" stroke-width="1"/>
  <text x="126" y="266" text-anchor="middle" class="mono online">STREAK: {stats["streak"]}D</text>

  <!-- Right Terminal Telemetry -->
  <text x="276" y="74" class="mono prompt">
    <tspan fill="{t["key"]}">$</tspan> ./status --live
  </text>
  <rect x="414" y="62" width="8" height="14" rx="1.5" fill="{t["accent"]}" class="cursor"/>
  <line x1="276" y1="84" x2="810" y2="84" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="3 3"/>

{chr(10).join(row_lines)}

  <!-- Palette Bar -->
{swatch_rects}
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
  <!-- Top hairline accent -->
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
        (ASSETS_DIR / f"divider-{theme_name}.svg").write_text(
            render_divider_svg(theme_name), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
