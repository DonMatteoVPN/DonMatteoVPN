import os
import re
import html
import textwrap
import urllib.parse
import urllib.request
import json
import yaml

OWNER = os.getenv("GITHUB_REPOSITORY_OWNER", "DonMatteoVPN")
TOKEN = os.getenv("GITHUB_TOKEN", "")

THEMES = {
    "cyber": {
        "primary": "#38bdf8",
        "secondary": "#818cf8",
        "accent": "#c084fc",
        "bg1": "#060913",
        "bg2": "#0f172a",
        "card_bg": "#0b1120",
        "border": "#1e293b",
        "badge_hex": "0284c7",
        "badge_alt": "4f46e5",
        "cube_top": "#38bdf8",
        "cube_left": "#0284c7",
        "cube_right": "#1e3a8a",
    },
    "emerald": {
        "primary": "#34d399",
        "secondary": "#10b981",
        "accent": "#a3e635",
        "bg1": "#050d0a",
        "bg2": "#0b1f17",
        "card_bg": "#081510",
        "border": "#143326",
        "badge_hex": "059669",
        "badge_alt": "15803d",
        "cube_top": "#4ade80",
        "cube_left": "#16a34a",
        "cube_right": "#14532d",
    },
    "crimson": {
        "primary": "#fb7185",
        "secondary": "#f97316",
        "accent": "#facc15",
        "bg1": "#11070a",
        "bg2": "#240d14",
        "card_bg": "#160a0e",
        "border": "#3b1722",
        "badge_hex": "e11d48",
        "badge_alt": "ea580c",
        "cube_top": "#fb7185",
        "cube_left": "#e11d48",
        "cube_right": "#881337",
    },
}

LANG_COLORS = {
    "Python": "#3572A5",
    "Shell": "#89e051",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Go": "#00ADD8",
    "Dockerfile": "#384d54",
    "YAML": "#cb171e",
}


def api_get(url: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DonMatteo-HUD-Portal"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def fetch_user_profile():
    return api_get(f"https://api.github.com/users/{OWNER}")


def fetch_repos():
    repos = {}
    page = 1
    while True:
        data = api_get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}")
        if not data:
            break
        for r in data:
            repos[r["name"].lower()] = r
        page += 1
    return repos


def encode_badge_part(text: str) -> str:
    return urllib.parse.quote(text.replace(" ", "_").replace("-", "--"), safe="_")


def voxel_cube(x: int, y: int, s: int, t: dict, anim_class: str) -> str:
    dx = int(s * 0.866)
    dy = int(s * 0.5)
    top = f"{x},{y - s} {x + dx},{y - dy} {x},{y} {x - dx},{y - dy}"
    left = f"{x - dx},{y - dy} {x},{y} {x},{y + s} {x - dx},{y + dy}"
    right = f"{x + dx},{y - dy} {x},{y} {x},{y + s} {x + dx},{y + dy}"
    return (
        f'<g class="{anim_class}">'
        f'<polygon points="{top}" fill="{t["cube_top"]}" fill-opacity="0.92"/>'
        f'<polygon points="{left}" fill="{t["cube_left"]}" fill-opacity="0.86"/>'
        f'<polygon points="{right}" fill="{t["cube_right"]}" fill-opacity="0.96"/>'
        f'<polyline points="{x - dx},{y - dy} {x},{y} {x + dx},{y - dy}" fill="none" stroke="#ffffff" stroke-opacity="0.4" stroke-width="1"/>'
        f"</g>"
    )


def generate_divider_svg(t: dict, out_path="assets/divider.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="14" viewBox="0 0 1200 14" fill="none">
  <style>
    @keyframes pulseBeam {{
      0% {{ transform: translateX(-220px); opacity: 0; }}
      20% {{ opacity: 1; }}
      80% {{ opacity: 1; }}
      100% {{ transform: translateX(1200px); opacity: 0; }}
    }}
    .beam {{ animation: pulseBeam 4s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="divBase" x1="0" y1="7" x2="1200" y2="7" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['border']}" stop-opacity="0"/>
      <stop offset="25%" stop-color="{t['border']}" stop-opacity="1"/>
      <stop offset="75%" stop-color="{t['border']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="divBeam" x1="0" y1="7" x2="220" y2="7" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="6" width="1200" height="2" fill="url(#divBase)"/>
  <rect class="beam" x="0" y="5.5" width="220" height="3" rx="1.5" fill="url(#divBeam)"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_hero_svg(hero_cfg: dict, counts: dict, t: dict, out_path="assets/hero.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    title = html.escape(hero_cfg.get("title", "DonMatteo Eco System"))
    subtitle = html.escape(hero_cfg.get("subtitle", "Go & Python Core  •  VPN-инфраструктура  •  Remnawave"))
    status = html.escape(hero_cfg.get("status", "ECOSYSTEM ONLINE"))
    counters_line = (
        f"OWN: {counts['own']}  //  PRIVATE CORE: {counts['private']}  //  "
        f"FORKS: {counts['forks']}  //  STARS: {counts['stars']} ★"
    )

    cubes = (
        voxel_cube(115, 110, 26, t, "float1")
        + voxel_cube(175, 190, 16, t, "float2")
        + voxel_cube(72, 205, 14, t, "float3")
        + voxel_cube(1085, 115, 26, t, "float2")
        + voxel_cube(1025, 195, 16, t, "float1")
        + voxel_cube(1128, 208, 14, t, "float3")
    )

    particles = (
        f'<circle class="twinkle1" cx="270" cy="65" r="2.2" fill="{t["primary"]}"/>'
        f'<circle class="twinkle2" cx="320" cy="235" r="1.8" fill="{t["accent"]}"/>'
        f'<circle class="twinkle3" cx="910" cy="58" r="2.2" fill="{t["secondary"]}"/>'
        f'<circle class="twinkle1" cx="885" cy="240" r="1.8" fill="{t["primary"]}"/>'
        f'<circle class="twinkle2" cx="235" cy="145" r="1.5" fill="#ffffff"/>'
        f'<circle class="twinkle3" cx="965" cy="148" r="1.5" fill="#ffffff"/>'
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="285" viewBox="0 0 1200 285" fill="none">
  <style>
    @keyframes floatY {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-11px); }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.3; }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 0.9; }}
      50% {{ opacity: 0.15; }}
    }}
    @keyframes scanMove {{
      0% {{ transform: translateX(-280px); opacity: 0; }}
      15% {{ opacity: 0.95; }}
      85% {{ opacity: 0.95; }}
      100% {{ transform: translateX(1200px); opacity: 0; }}
    }}
    .float1 {{ animation: floatY 4.0s ease-in-out infinite; }}
    .float2 {{ animation: floatY 5.2s ease-in-out infinite 0.7s; }}
    .float3 {{ animation: floatY 3.6s ease-in-out infinite 1.2s; }}
    .pulse {{ animation: pulseDot 1.6s ease-in-out infinite; }}
    .twinkle1 {{ animation: twinkle 2.4s ease-in-out infinite; }}
    .twinkle2 {{ animation: twinkle 3.1s ease-in-out infinite 0.8s; }}
    .twinkle3 {{ animation: twinkle 2.7s ease-in-out infinite 1.5s; }}
    .scanner {{ animation: scanMove 4.2s linear infinite; }}
  </style>

  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1200" y2="285" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg1']}"/>
      <stop offset="50%" stop-color="{t['bg2']}"/>
      <stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <radialGradient id="glowL" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(200 60) rotate(25) scale(460 220)">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1000 225) rotate(-25) scale(460 220)">
      <stop offset="0%" stop-color="{t['secondary']}" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="{t['secondary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="neonBar" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/>
      <stop offset="50%" stop-color="{t['secondary']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="280" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 0 0 0 36" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="0.65"/>
    </pattern>
    <clipPath id="heroClip">
      <rect width="1200" height="285" rx="20"/>
    </clipPath>
  </defs>

  <g clip-path="url(#heroClip)">
    <rect width="1200" height="285" fill="url(#bg)"/>
    <rect width="1200" height="285" fill="url(#grid)"/>
    <rect width="1200" height="285" fill="url(#glowL)"/>
    <rect width="1200" height="285" fill="url(#glowR)"/>

    <rect class="scanner" x="0" y="0" width="280" height="3" fill="url(#scanGrad)"/>
    <rect class="scanner" x="0" y="282" width="280" height="3" fill="url(#scanGrad)"/>

    {particles}
    {cubes}

    <path d="M 22 46 L 22 22 L 46 22" stroke="{t['primary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 1154 22 L 1178 22 L 1178 46" stroke="{t['secondary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 22 239 L 22 263 L 46 263" stroke="{t['secondary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 1154 263 L 1178 263 L 1178 239" stroke="{t['accent']}" stroke-width="2" stroke-linecap="round"/>

    <rect x="490" y="34" width="220" height="30" rx="15" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <circle class="pulse" cx="513" cy="49" r="4.5" fill="#10b981"/>
    <text x="608" y="53.5" text-anchor="middle" fill="#e2e8f0" font-family="Consolas, JetBrains Mono, monospace" font-size="12" font-weight="700" letter-spacing="1.6">{status}</text>

    <text x="600" y="138" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="56" font-weight="900" letter-spacing="-1">{title}</text>
    <text x="600" y="178" text-anchor="middle" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="17" font-weight="500">{subtitle}</text>

    <rect x="300" y="208" width="600" height="34" rx="17" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <rect x="300" y="208" width="600" height="2" rx="1" fill="url(#neonBar)" fill-opacity="0.65"/>
    <text x="600" y="230" text-anchor="middle" fill="{t['primary']}" font-family="Consolas, JetBrains Mono, monospace" font-size="13" font-weight="700" letter-spacing="1">{html.escape(counters_line)}</text>
  </g>

  <rect x="0.75" y="0.75" width="1198.5" height="283.5" rx="19.25" stroke="{t['border']}" stroke-width="1.5"/>
</svg>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_bento_card(filename, tag, title, line1, line2, cta, accent_color, t):
    out_path = os.path.join("assets", filename)
    os.makedirs("assets", exist_ok=True)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="172" viewBox="0 0 560 172" fill="none">
  <style>
    @keyframes dotBlink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.3; }}
    }}
    @keyframes cardScan {{
      0% {{ transform: translateX(-160px); opacity: 0; }}
      20% {{ opacity: 0.9; }}
      80% {{ opacity: 0.9; }}
      100% {{ transform: translateX(560px); opacity: 0; }}
    }}
    .dot {{ animation: dotBlink 2.0s ease-in-out infinite; }}
    .cscan {{ animation: cardScan 4.8s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="cg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(515 20) rotate(135) scale(260 170)">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cs" x1="0" y1="0" x2="160" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent_color}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="bClip"><rect width="560" height="172" rx="16"/></clipPath>
  </defs>

  <g clip-path="url(#bClip)">
    <rect width="560" height="172" fill="{t['card_bg']}"/>
    <rect width="560" height="172" fill="url(#cg)"/>
    <rect class="cscan" x="0" y="0" width="160" height="2.5" fill="url(#cs)"/>
  </g>

  <rect x="0.75" y="0.75" width="558.5" height="170.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <path d="M 16 28 L 16 16 L 28 16" stroke="{accent_color}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
  <path d="M 532 156 L 544 156 L 544 144" stroke="{accent_color}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>

  <rect x="28" y="22" width="185" height="22" rx="11" fill="{accent_color}" fill-opacity="0.14" stroke="{accent_color}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="dot" cx="42" cy="33" r="3.5" fill="{accent_color}"/>
  <text x="124" y="36.5" text-anchor="middle" fill="{accent_color}" font-family="Consolas, monospace" font-size="11" font-weight="700" letter-spacing="0.8">{html.escape(tag)}</text>

  <text x="28" y="75" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="20" font-weight="800">{html.escape(title)}</text>
  <text x="28" y="103" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(line1)}</text>
  <text x="28" y="123" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(line2)}</text>

  <text x="28" y="151" fill="{accent_color}" font-family="Consolas, monospace" font-size="12.5" font-weight="700">{html.escape(cta)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_private_card(idx: int, item: dict, t: dict) -> str:
    filename = f"private_{idx}.svg"
    out_path = os.path.join("assets", filename)
    os.makedirs("assets", exist_ok=True)

    palette = [t["primary"], t["secondary"], t["accent"], "#10b981"]
    col = palette[idx % len(palette)]
    delay = round((idx % 4) * 0.6, 1)

    name = html.escape(item.get("name", "Module"))
    scope = html.escape(item.get("scope", "Core"))
    access = html.escape(item.get("access", "PRIVATE"))
    desc_lines = textwrap.wrap(item.get("desc", ""), width=54)[:2]
    l1 = html.escape(desc_lines[0]) if len(desc_lines) > 0 else ""
    l2 = html.escape(desc_lines[1]) if len(desc_lines) > 1 else ""

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="146" viewBox="0 0 560 146" fill="none">
  <style>
    @keyframes glowPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes pScan {{
      0% {{ transform: translateX(-140px); opacity: 0; }}
      20% {{ opacity: 0.85; }}
      80% {{ opacity: 0.85; }}
      100% {{ transform: translateX(560px); opacity: 0; }}
    }}
    .pdot {{ animation: glowPulse 2.2s ease-in-out infinite {delay}s; }}
    .pscan {{ animation: pScan 5.2s linear infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="pg{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(520 15) rotate(135) scale(230 145)">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="psg{idx}" x1="0" y1="0" x2="140" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{col}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="pClip{idx}"><rect width="560" height="146" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#pClip{idx})">
    <rect width="560" height="146" fill="{t['card_bg']}"/>
    <rect width="560" height="146" fill="url(#pg{idx})"/>
    <rect class="pscan" x="0" y="0" width="140" height="2" fill="url(#psg{idx})"/>
  </g>

  <rect x="0.75" y="0.75" width="558.5" height="144.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="24" width="3.5" height="98" rx="1.75" fill="{col}"/>

  <rect x="422" y="18" width="116" height="22" rx="11" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="pdot" cx="434" cy="29" r="3" fill="{col}"/>
  <text x="485" y="32.5" text-anchor="middle" fill="{col}" font-family="Consolas, monospace" font-size="10" font-weight="700">{access}</text>

  <text x="22" y="38" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800">{name}</text>
  <text x="22" y="60" fill="{col}" font-family="Consolas, monospace" font-size="12" font-weight="600">{scope}</text>

  <text x="22" y="94" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{l1}</text>
  <text x="22" y="114" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{l2}</text>
  <text x="538" y="130" text-anchor="end" fill="{col}" font-family="Consolas, monospace" font-size="11" font-weight="700" opacity="0.85">ОТКРЫТЬ ↗</text>
</svg>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return filename


def generate_footer_svg(t: dict, out_path="assets/footer.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="74" viewBox="0 0 1200 74" fill="none">
  <defs>
    <linearGradient id="fGrad" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/>
      <stop offset="50%" stop-color="{t['secondary']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="74" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="1198.5" height="72.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="350" y="0" width="500" height="2.5" rx="1.25" fill="url(#fGrad)"/>
  <text x="600" y="34" text-anchor="middle" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="700">DonMatteo Eco System  •  Centralized GitHub Hub</text>
  <text x="600" y="54" text-anchor="middle" fill="#64748b" font-family="Consolas, monospace" font-size="11.5">AUTO-SYNCED FROM catalog.yml  //  POWERED BY GITHUB ACTIONS</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def build_top_buttons(links: dict, t: dict) -> str:
    items = [
        ("🌐_CABINET", links.get("cabinet_label", "Личный кабинет"), links.get("cabinet_url", "#"), t["badge_hex"]),
        ("🤖_SHOP_BOT", links.get("bot_label", "Telegram-Shop"), links.get("bot_url", "#"), "0ea5e9"),
        ("🛡️_VPN_WEB", links.get("web_label", "Веб-кабинет VPN"), links.get("web_url", "#"), "2563eb"),
        ("👥_GROUP", links.get("group_label", "Группа Telegram"), links.get("group_url", "#"), t["badge_alt"]),
        ("📦_REPOS", links.get("repos_label", "Все репозитории"), links.get("repos_url", "#"), "7c3aed"),
    ]
    badges = [
        f"[![{label}](https://img.shields.io/badge/{prefix}-{encode_badge_part(label)}-{color}?style=for-the-badge&labelColor=0f172a)]({url})"
        for prefix, label, url, color in items
    ]
    return '<div align="center">\n\n' + "\n".join(badges) + "\n\n</div>"


def build_nav(display: dict) -> str:
    nav_items = []
    if display.get("showcase_cards", True):
        nav_items.append("[**`🧩 Направления`**](#-направления-экосистемы)")
    if display.get("own_projects", True):
        nav_items.append("[**`🚀 Свои проекты`**](#-свои-публичные-проекты)")
    if display.get("shop_private", True):
        nav_items.append("[**`⚡ Приватное ядро`**](#-приватное-ядро-экосистемы)")
    if display.get("forks", True):
        nav_items.append("[**`🍴 Форки`**](#-доработанные-форки)")
    if display.get("archive", True):
        nav_items.append("[**`📦 Архив`**](#-архив-и-неподдерживаемые-проекты)")
    if display.get("telemetry", True):
        nav_items.append("[**`📊 Телеметрия`**](#-телеметрия-и-стек)")

    if not nav_items:
        return ""
    return '<br>\n\n<div align="center">\n\n' + " &nbsp;｜&nbsp;\n".join(nav_items) + "\n\n</div>"


def divider_block() -> str:
    return '<br>\n<div align="center"><img src="./assets/divider.svg" width="100%" alt="" /></div>\n'


def build_showcase_cards(links: dict, counts: dict, t: dict) -> str:
    generate_bento_card(
        "card_shop.svg",
        "SHOP & CABINET",
        "Магазин, Telegram-бот и Веб-VPN",
        "Автовыдача подписок, управление устройствами и тарифами",
        "в единой экосистеме DonMatteo (Telegram-Shop + Web Portal).",
        "ОТКРЫТЬ ЛИЧНЫЙ КАБИНЕТ ↗",
        t["primary"],
        t,
    )
    generate_bento_card(
        "card_own.svg",
        f"PRIVATE CORE • {counts['private']} MODULES",
        "Закрытое ядро (Go / Python / Shell)",
        "Собственный бот, панель управления, движок VPN-нод,",
        "система лицензий и шлюзы — без битых ссылок 404.",
        "СМОТРЕТЬ МОДУЛИ ↓",
        "#10b981",
        t,
    )
    generate_bento_card(
        "card_forks.svg",
        f"EDITED FORKS • {counts['forks']} REPOS",
        "Доработанные форки (Remnawave / VPN)",
        "Только те форки, в которые вносились реальные правки —",
        "все нетронутые копии убраны с главной витрины.",
        "ОТКРЫТЬ ФОРКИ ↓",
        t["secondary"],
        t,
    )
    generate_bento_card(
        "card_archive.svg",
        "COMMUNITY & ARCHIVE",
        "Сообщество Telegram и Архив",
        "Архивные проекты аккуратно сгруппированы внизу страницы,",
        "а все свежие релизы и обсуждения — в группе Telegram.",
        "ОТКРЫТЬ ГРУППУ TELEGRAM ↗",
        t["accent"],
        t,
    )

    cabinet_url = html.escape(links.get("cabinet_url", "#"))
    group_url = html.escape(links.get("group_url", "#"))

    return f"""{divider_block()}
### 🧩 Направления экосистемы

<div align="center">
  <a href="{cabinet_url}"><img src="./assets/card_shop.svg" width="49%" alt="Магазин и кабинет" /></a>
  <a href="#-приватное-ядро-экосистемы"><img src="./assets/card_own.svg" width="49%" alt="Приватное ядро" /></a>
  <br>
  <a href="#-доработанные-форки"><img src="./assets/card_forks.svg" width="49%" alt="Форки" /></a>
  <a href="{group_url}"><img src="./assets/card_archive.svg" width="49%" alt="Сообщество и архив" /></a>
</div>"""


def format_tags(tags):
    if not tags:
        return "`Eco System`"
    return " ".join(f"`{tg}`" for tg in tags)


def sort_repo_items(items, repos):
    def sort_key(item):
        meta = repos.get(item["repo"].lower(), {})
        is_archived = 1 if meta.get("archived") else 0
        stars = meta.get("stargazers_count", 0)
        forks = meta.get("forks_count", 0)
        return (is_archived, -stars, -forks, item["repo"].lower())

    return sorted(items, key=sort_key)


def build_repo_section(title, emoji, subtitle, items, repos, auto_archive_bucket, is_fork=False, keep_archived=False):
    rows = [
        "| Проект | Направление | Описание | Стек | ★ / 🍴 | Обновлено | Статус |",
        "| :--- | :---: | :--- | :---: | :---: | :---: | :---: |",
    ]
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        meta = repos.get(slug.lower(), {})
        tags_str = format_tags(item.get("tags"))
        is_archived = bool(meta.get("archived"))

        if is_archived and not keep_archived:
            auto_archive_bucket.append(
                {
                    "repo": slug,
                    "scope": " • ".join(item.get("tags", [])) or "Eco System",
                    "note": item.get("desc") or meta.get("description") or "Архивирован на GitHub",
                }
            )
            continue

        desc = item.get("desc") or meta.get("description") or "—"
        lang = item.get("stack") or meta.get("language") or "Shell"
        stars = meta.get("stargazers_count", 0)
        forks_cnt = meta.get("forks_count", 0)
        metrics = f"`★ {stars}` `🍴 {forks_cnt}`"
        commit_badge = f"![Commit](https://img.shields.io/github/last-commit/{OWNER}/{slug}?style=flat-square&label=&color=1e293b)"

        if is_archived:
            badge = "![Archived](https://img.shields.io/badge/Archived-475569?style=flat-square)"
        elif is_fork:
            badge = "![Fork](https://img.shields.io/badge/Fork-3b82f6?style=flat-square)"
        else:
            badge = "![Active](https://img.shields.io/badge/Active-059669?style=flat-square)"

        rows.append(
            f"| **[{slug}](https://github.com/{OWNER}/{slug})** | {tags_str} | {desc} | `{lang}` | {metrics} | {commit_badge} | {badge} |"
        )

    return f"""{divider_block()}
### {emoji} {title}

> {subtitle}

{chr(10).join(rows)}"""


def build_shop_private_section(items, links: dict, t: dict):
    default_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    cards_html = []
    for idx, item in enumerate(items):
        fname = generate_private_card(idx, item, t)
        target_url = html.escape(item.get("url") or default_url)
        cards_html.append(
            f'  <a href="{target_url}"><img src="./assets/{fname}" width="49%" alt="{html.escape(item["name"])}" /></a>'
        )
        if idx % 2 == 1 and idx != len(items) - 1:
            cards_html.append("  <br>")

    return f"""{divider_block()}
### ⚡ Приватное ядро экосистемы

> Закрытые и коммерческие модули, работающие внутри магазина, бота, панели и серверов:

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_archive_section(items, repos):
    rows = [
        "| Проект | Направление | Примечание | ★ / 🍴 | Статус |",
        "| :--- | :---: | :--- | :---: | :---: |",
    ]
    seen = set()
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        if slug.lower() in seen:
            continue
        seen.add(slug.lower())
        meta = repos.get(slug.lower(), {})
        scope = item.get("scope", "Legacy")
        note = item.get("note") or meta.get("description") or "Поддержка прекращена"
        stars = meta.get("stargazers_count", 0)
        forks_cnt = meta.get("forks_count", 0)
        metrics = f"`★ {stars}` `🍴 {forks_cnt}`"
        rows.append(
            f"| **[{slug}](https://github.com/{OWNER}/{slug})** | `{scope}` | {note} | {metrics} | ![Archive](https://img.shields.io/badge/Archive-475569?style=flat-square) |"
        )

    return f"""{divider_block()}
### 📦 Архив и неподдерживаемые проекты

<details>
<summary><b>🗂️ Развернуть список архивных и неподдерживаемых репозиториев</b></summary>
<br>

{chr(10).join(rows)}

</details>"""


def build_telemetry_section(tech_stack: str):
    return f"""{divider_block()}
### 📊 Телеметрия и стек

<div align="center">

<img src="./assets/stats.svg" width="49%" alt="GitHub Stats" />
<img src="./assets/langs.svg" width="49%" alt="Top Languages" />

<br><br>

<img src="./assets/snake.svg" width="98%" alt="Contribution Snake" />

<br><br>

<img src="https://skillicons.dev/icons?i={tech_stack}&theme=dark" alt="Tech Stack" />

</div>"""


def generate_stats_svg(profile, repos, t: dict, out_path="assets/stats.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    total_forks = sum(r.get("forks_count", 0) for r in repos.values())
    public_repos = profile.get("public_repos", len(repos))
    followers = profile.get("followers", 0)

    metrics = [
        ("Всего звёзд (Stars)", str(total_stars), "#facc15"),
        ("Всего форков (Forks)", str(total_forks), t["primary"]),
        ("Публичных репозиториев", str(public_repos), "#10b981"),
        ("Подписчиков", str(followers), t["accent"]),
    ]

    rows = []
    for i, (label, val, col) in enumerate(metrics):
        y = 82 + i * 30
        rows.append(
            f'<rect x="24" y="{y - 11}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="42" y="{y}" fill="#cbd5e1" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(label)}</text>'
            f'<text x="426" y="{y}" text-anchor="end" fill="#f8fafc" font-family="Consolas, monospace" font-size="14.5" font-weight="700">{html.escape(val)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="205" viewBox="0 0 450 205" fill="none">
  <defs>
    <linearGradient id="topLineS" x1="0" y1="0" x2="450" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/>
      <stop offset="100%" stop-color="{t['secondary']}"/>
    </linearGradient>
  </defs>
  <rect width="450" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="448.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="24" y="0" width="130" height="3" rx="1.5" fill="url(#topLineS)"/>
  <text x="24" y="38" fill="{t['primary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15.5" font-weight="800">TELEMETRY // STATS</text>
  <line x1="24" y1="52" x2="426" y2="52" stroke="{t['border']}" stroke-width="1"/>
  {"".join(rows)}
</svg>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_langs_svg(repos, t: dict, out_path="assets/langs.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    counts = {}
    for r in repos.values():
        if r.get("fork") and r.get("stargazers_count", 0) == 0:
            continue
        lang = r.get("language")
        if lang:
            counts[lang] = counts.get(lang, 0) + 1

    if not counts:
        counts = {"Go": 3, "Python": 3, "Shell": 2, "TypeScript": 1}

    total = sum(counts.values())
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:6]

    bar_x = 24
    bar_w = 402
    bar_segments = []
    cur_x = bar_x
    for idx, (lang, cnt) in enumerate(top):
        seg_w = (bar_w - (cur_x - bar_x)) if idx == len(top) - 1 else round(bar_w * (cnt / total))
        color = LANG_COLORS.get(lang, t["primary"])
        bar_segments.append(
            f'<rect x="{cur_x}" y="64" width="{max(seg_w, 2)}" height="11" fill="{color}"/>'
        )
        cur_x += seg_w

    rows_svg = []
    for i, (lang, cnt) in enumerate(top):
        pct = round((cnt / total) * 100, 1)
        color = LANG_COLORS.get(lang, t["primary"])
        col = i % 2
        row = i // 2
        lx = 24 + col * 205
        ly = 106 + row * 28
        safe_lang = html.escape(lang)
        rows_svg.append(
            f'<rect x="{lx}" y="{ly - 10}" width="8" height="8" rx="2" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{safe_lang} <tspan fill="#94a3b8" font-family="Consolas, monospace">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="205" viewBox="0 0 450 205" fill="none">
  <style>
    @keyframes growBar {{
      0% {{ transform: scaleX(0); }}
      100% {{ transform: scaleX(1); }}
    }}
    .barAnim {{
      transform-origin: 24px 64px;
      animation: growBar 1.2s ease-out forwards;
    }}
  </style>
  <defs>
    <linearGradient id="topLineL" x1="0" y1="0" x2="450" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['secondary']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="64" width="{bar_w}" height="11" rx="5.5"/>
    </clipPath>
  </defs>
  <rect width="450" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="448.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="24" y="0" width="130" height="3" rx="1.5" fill="url(#topLineL)"/>
  <text x="24" y="38" fill="{t['secondary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15.5" font-weight="800">CORE // LANGUAGES</text>
  <rect x="{bar_x}" y="64" width="{bar_w}" height="11" rx="5.5" fill="{t['border']}"/>
  <g clip-path="url(#barClip)"><g class="barAnim">{"".join(bar_segments)}</g></g>
  {"".join(rows_svg)}
</svg>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def replace_block(text, tag, content):
    pattern = rf"(<!-- AUTO:{tag}:START -->)(.*?)(<!-- AUTO:{tag}:END -->)"
    body = f"\n{content}\n" if content else "\n"
    return re.sub(pattern, rf"\1{body}\3", text, flags=re.S)


def main():
    with open("catalog.yml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()

    theme_name = cfg.get("theme", "cyber")
    t = THEMES.get(theme_name, THEMES["cyber"])
    display = cfg.get("display", {})
    links = cfg.get("links", {})
    hero_cfg = cfg.get("hero", {})
    tech_stack = cfg.get("tech_stack", "go,python,ts,js,bash,linux,docker,nginx,html,css,git,github")

    profile = fetch_user_profile()
    repos = fetch_repos()

    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    counts = {
        "own": len(cfg.get("own_projects", [])),
        "private": len(cfg.get("shop_private", [])),
        "forks": len(cfg.get("forks", [])),
        "stars": total_stars,
    }

    generate_divider_svg(t, "assets/divider.svg")
    generate_hero_svg(hero_cfg, counts, t, "assets/hero.svg")
    generate_stats_svg(profile, repos, t, "assets/stats.svg")
    generate_langs_svg(repos, t, "assets/langs.svg")
    generate_footer_svg(t, "assets/footer.svg")

    auto_archived = []

    top_btn_html = build_top_buttons(links, t) if display.get("top_buttons", True) else ""
    nav_html = build_nav(display)
    showcase_html = build_showcase_cards(links, counts, t) if display.get("showcase_cards", True) else ""
    own_html = (
        build_repo_section(
            "Свои публичные проекты",
            "🚀",
            "Авторские открытые репозитории (архивные помечаются автоматически, сортировка по активности и ★):",
            cfg.get("own_projects", []),
            repos,
            auto_archived,
            is_fork=False,
            keep_archived=True,
        )
        if display.get("own_projects", True) and cfg.get("own_projects")
        else ""
    )
    private_html = (
        build_shop_private_section(cfg.get("shop_private", []), links, t)
        if display.get("shop_private", True)
        else ""
    )
    forks_html = (
        build_repo_section(
            "Доработанные форки",
            "🍴",
            "Только те форки, в которые вносились изменения (сортировка по активности и ★):",
            cfg.get("forks", []),
            repos,
            auto_archived,
            is_fork=True,
            keep_archived=False,
        )
        if display.get("forks", True)
        else ""
    )

    archive_items = list(cfg.get("archive", [])) + auto_archived
    archive_html = build_archive_section(archive_items, repos) if display.get("archive", True) else ""
    telemetry_html = build_telemetry_section(tech_stack) if display.get("telemetry", True) else ""

    readme = replace_block(readme, "TOP_BUTTONS", top_btn_html)
    readme = replace_block(readme, "NAV", nav_html)
    readme = replace_block(readme, "SHOWCASE_CARDS", showcase_html)
    readme = replace_block(readme, "OWN_PROJECTS", own_html)
    readme = replace_block(readme, "SHOP_PRIVATE", private_html)
    readme = replace_block(readme, "FORKS", forks_html)
    readme = replace_block(readme, "ARCHIVE", archive_html)
    readme = replace_block(readme, "TELEMETRY", telemetry_html)

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)


if __name__ == "__main__":
    main()
