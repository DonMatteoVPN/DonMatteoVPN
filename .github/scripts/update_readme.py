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
        "primary": "#38bdf8", "secondary": "#818cf8", "accent": "#c084fc",
        "bg1": "#060913", "bg2": "#0f172a", "card_bg": "#0b1120", "border": "#1e293b",
        "badge_hex": "0284c7", "badge_alt": "4f46e5",
        "cube_top": "#38bdf8", "cube_left": "#0284c7", "cube_right": "#1e3a8a",
    },
    "emerald": {
        "primary": "#34d399", "secondary": "#10b981", "accent": "#a3e635",
        "bg1": "#050d0a", "bg2": "#0b1f17", "card_bg": "#081510", "border": "#143326",
        "badge_hex": "059669", "badge_alt": "15803d",
        "cube_top": "#4ade80", "cube_left": "#16a34a", "cube_right": "#14532d",
    },
    "crimson": {
        "primary": "#fb7185", "secondary": "#f97316", "accent": "#facc15",
        "bg1": "#11070a", "bg2": "#240d14", "card_bg": "#160a0e", "border": "#3b1722",
        "badge_hex": "e11d48", "badge_alt": "ea580c",
        "cube_top": "#fb7185", "cube_left": "#e11d48", "cube_right": "#881337",
    },
}

LANG_COLORS = {
    "Python": "#3572A5", "Shell": "#89e051", "HTML": "#e34c26", "CSS": "#563d7c",
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Go": "#00ADD8", "Dockerfile": "#384d54",
}

I18N = {
    "ru": {
        "nav_cards": ("🧩 Направления", "#-направления-экосистемы"),
        "nav_own": ("🚀 Свои проекты", "#-свои-публичные-проекты"),
        "nav_private": ("⚡ Приватное ядро", "#-приватное-ядро-экосистемы"),
        "nav_forks": ("🍴 Форки", "#-доработанные-форки"),
        "nav_archive": ("📦 Архив", "#-архив-и-неподдерживаемые-проекты"),
        "nav_telemetry": ("📊 Статистика", "#-статистика-и-стек"),
        "sec_cards": "### 🧩 Направления экосистемы",
        "sec_own": ("Свои публичные проекты", "Авторские открытые репозитории (архивные помечаются автоматически, сортировка по активности и ★):"),
        "sec_private": ("Приватное ядро экосистемы", "Закрытые и коммерческие модули, работающие внутри магазина, бота, панели и серверов:"),
        "sec_forks": ("Доработанные форки", "Только те форки, в которые вносились изменения (сортировка по активности и ★):"),
        "sec_archive": "### 📦 Архив и неподдерживаемые проекты",
        "archive_summary": "🗂️ Развернуть список архивных и неподдерживаемых репозиториев",
        "sec_telemetry": "### 📊 Статистика и стек",
        "th_project": "Проект", "th_scope": "Направление", "th_desc": "Описание",
        "th_stack": "Стек", "th_updated": "Обновлено", "th_status": "Статус", "th_note": "Примечание",
        "badge_active": "Активен", "badge_fork": "Форк", "badge_archived": "Архив",
        "open_cta": "ОТКРЫТЬ ↗",
        "stats_title": "СТАТИСТИКА ПРОФИЛЯ",
        "langs_title": "ОСНОВНЫЕ ЯЗЫКИ",
        "m_stars": "Всего звёзд (Stars)", "m_forks": "Всего форков (Forks)",
        "m_repos": "Публичных репозиториев", "m_followers": "Подписчиков",
        "footer_top": "DonMatteo Eco System  •  Центральный портал GitHub",
        "footer_sub": "АВТООБНОВЛЕНИЕ ИЗ catalog.yml  •  GITHUB ACTIONS",
    },
    "en": {
        "nav_cards": ("🧩 Ecosystem", "#-ecosystem-overview"),
        "nav_own": ("🚀 Own Projects", "#-own-public-projects"),
        "nav_private": ("⚡ Private Core", "#-private-ecosystem-core"),
        "nav_forks": ("🍴 Forks", "#-customized-forks"),
        "nav_archive": ("📦 Archive", "#-archive--deprecated"),
        "nav_telemetry": ("📊 Telemetry", "#-telemetry--tech-stack"),
        "sec_cards": "### 🧩 Ecosystem Overview",
        "sec_own": ("Own Public Projects", "Original public repositories (archived ones are tagged automatically, sorted by activity & ★):"),
        "sec_private": ("Private Ecosystem Core", "Closed-source & commercial modules powering the shop, bot, panel, and VPN servers:"),
        "sec_forks": ("Customized Forks", "Only forks with real modifications (sorted by activity & ★):"),
        "sec_archive": "### 📦 Archive & Deprecated",
        "archive_summary": "🗂️ Expand archived and unmaintained repositories",
        "sec_telemetry": "### 📊 Telemetry & Tech Stack",
        "th_project": "Project", "th_scope": "Category", "th_desc": "Description",
        "th_stack": "Stack", "th_updated": "Updated", "th_status": "Status", "th_note": "Note",
        "badge_active": "Active", "badge_fork": "Fork", "badge_archived": "Archived",
        "open_cta": "OPEN ↗",
        "stats_title": "PROFILE TELEMETRY",
        "langs_title": "TOP LANGUAGES",
        "m_stars": "Total Stars", "m_forks": "Total Forks",
        "m_repos": "Public Repositories", "m_followers": "Followers",
        "footer_top": "DonMatteo Eco System  •  Centralized GitHub Hub",
        "footer_sub": "AUTO-SYNCED FROM catalog.yml  •  POWERED BY GITHUB ACTIONS",
    },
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
    dx, dy = int(s * 0.866), int(s * 0.5)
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
    @keyframes pulseBeam {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 20% {{ opacity: 1; }} 80% {{ opacity: 1; }} 100% {{ transform: translateX(1200px); opacity: 0; }} }}
    .beam {{ animation: pulseBeam 4s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="divBase" x1="0" y1="7" x2="1200" y2="7" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['border']}" stop-opacity="0"/><stop offset="25%" stop-color="{t['border']}" stop-opacity="1"/>
      <stop offset="75%" stop-color="{t['border']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="divBeam" x1="0" y1="7" x2="220" y2="7" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="6" width="1200" height="2" fill="url(#divBase)"/>
  <rect class="beam" x="0" y="5.5" width="220" height="3" rx="1.5" fill="url(#divBeam)"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_hero_svg(hero_cfg: dict, counts: dict, t: dict, lang: str):
    out_path = f"assets/hero_{lang}.svg"
    os.makedirs("assets", exist_ok=True)
    title = html.escape(hero_cfg.get("title", "DonMatteo Eco System"))
    subtitle = html.escape(hero_cfg.get(f"subtitle_{lang}", ""))
    status = html.escape(hero_cfg.get(f"status_{lang}", "ОНЛАЙН" if lang == "ru" else "ONLINE"))

    if lang == "ru":
        counters_line = f"СВОИ: {counts['own']}  •  ПРИВАТНОЕ ЯДРО: {counts['private']}  •  ФОРКИ: {counts['forks']}  •  ЗВЁЗДЫ: {counts['stars']} ★"
    else:
        counters_line = f"OWN: {counts['own']}  •  PRIVATE CORE: {counts['private']}  •  FORKS: {counts['forks']}  •  STARS: {counts['stars']} ★"

    cubes = (
        voxel_cube(115, 110, 26, t, "float1") + voxel_cube(175, 190, 16, t, "float2") + voxel_cube(72, 205, 14, t, "float3")
        + voxel_cube(1085, 115, 26, t, "float2") + voxel_cube(1025, 195, 16, t, "float1") + voxel_cube(1128, 208, 14, t, "float3")
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="285" viewBox="0 0 1200 285" fill="none">
  <style>
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-11px); }} }}
    @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes scanMove {{ 0% {{ transform: translateX(-280px); opacity: 0; }} 15% {{ opacity: 0.95; }} 85% {{ opacity: 0.95; }} 100% {{ transform: translateX(1200px); opacity: 0; }} }}
    .float1 {{ animation: floatY 4.0s ease-in-out infinite; }}
    .float2 {{ animation: floatY 5.2s ease-in-out infinite 0.7s; }}
    .float3 {{ animation: floatY 3.6s ease-in-out infinite 1.2s; }}
    .pulse {{ animation: pulseDot 1.6s ease-in-out infinite; }}
    .scanner {{ animation: scanMove 4.2s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1200" y2="285" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg1']}"/><stop offset="50%" stop-color="{t['bg2']}"/><stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <radialGradient id="glowL" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(200 60) rotate(25) scale(460 220)">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.28"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1000 225) rotate(-25) scale(460 220)">
      <stop offset="0%" stop-color="{t['secondary']}" stop-opacity="0.30"/><stop offset="100%" stop-color="{t['secondary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="neonBar" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="280" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 0 0 0 36" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="0.65"/>
    </pattern>
    <clipPath id="heroClip"><rect width="1200" height="285" rx="20"/></clipPath>
  </defs>
  <g clip-path="url(#heroClip)">
    <rect width="1200" height="285" fill="url(#bg)"/>
    <rect width="1200" height="285" fill="url(#grid)"/>
    <rect width="1200" height="285" fill="url(#glowL)"/>
    <rect width="1200" height="285" fill="url(#glowR)"/>
    <rect class="scanner" x="0" y="0" width="280" height="3" fill="url(#scanGrad)"/>
    <rect class="scanner" x="0" y="282" width="280" height="3" fill="url(#scanGrad)"/>
    {cubes}
    <path d="M 22 46 L 22 22 L 46 22" stroke="{t['primary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 1154 22 L 1178 22 L 1178 46" stroke="{t['secondary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 22 239 L 22 263 L 46 263" stroke="{t['secondary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 1154 263 L 1178 263 L 1178 239" stroke="{t['accent']}" stroke-width="2" stroke-linecap="round"/>
    <rect x="475" y="34" width="250" height="30" rx="15" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <circle class="pulse" cx="498" cy="49" r="4.5" fill="#10b981"/>
    <text x="608" y="53.5" text-anchor="middle" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12" font-weight="700" letter-spacing="1.4">{status}</text>
    <text x="600" y="138" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="56" font-weight="900" letter-spacing="-1">{title}</text>
    <text x="600" y="178" text-anchor="middle" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="17" font-weight="500">{subtitle}</text>
    <rect x="270" y="208" width="660" height="34" rx="17" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <rect x="270" y="208" width="660" height="2" rx="1" fill="url(#neonBar)" fill-opacity="0.65"/>
    <text x="600" y="230" text-anchor="middle" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="13" font-weight="700" letter-spacing="0.8">{html.escape(counters_line)}</text>
  </g>
  <rect x="0.75" y="0.75" width="1198.5" height="283.5" rx="19.25" stroke="{t['border']}" stroke-width="1.5"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_bento_card(filename, tag, title, line1, line2, cta, accent_color, t):
    out_path = os.path.join("assets", filename)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="172" viewBox="0 0 560 172" fill="none">
  <style>
    @keyframes dotBlink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes cardScan {{ 0% {{ transform: translateX(-160px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(560px); opacity: 0; }} }}
    .dot {{ animation: dotBlink 2.0s ease-in-out infinite; }}
    .cscan {{ animation: cardScan 4.8s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="cg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(515 20) rotate(135) scale(260 170)">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="0.26"/><stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cs" x1="0" y1="0" x2="160" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="0"/><stop offset="50%" stop-color="{accent_color}" stop-opacity="1"/><stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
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
  <rect x="28" y="22" width="220" height="22" rx="11" fill="{accent_color}" fill-opacity="0.14" stroke="{accent_color}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="dot" cx="42" cy="33" r="3.5" fill="{accent_color}"/>
  <text x="142" y="36.5" text-anchor="middle" fill="{accent_color}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.6">{html.escape(tag)}</text>
  <text x="28" y="75" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="20" font-weight="800">{html.escape(title)}</text>
  <text x="28" y="103" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(line1)}</text>
  <text x="28" y="123" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(line2)}</text>
  <text x="28" y="151" fill="{accent_color}" font-family="Segoe UI, Consolas, sans-serif" font-size="12.5" font-weight="700">{html.escape(cta)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_private_card(idx: int, item: dict, t: dict, lang: str) -> str:
    filename = f"private_{idx}_{lang}.svg"
    out_path = os.path.join("assets", filename)
    palette = [t["primary"], t["secondary"], t["accent"], "#10b981"]
    col = palette[idx % len(palette)]
    delay = round((idx % 4) * 0.6, 1)

    name = html.escape(item.get("name", "Module"))
    scope = html.escape(item.get(f"scope_{lang}") or item.get("scope", ""))
    access = html.escape(item.get(f"access_{lang}") or item.get("access", "PRIVATE"))
    desc_raw = item.get(f"desc_{lang}") or item.get("desc", "")
    desc_lines = textwrap.wrap(desc_raw, width=54)[:2]
    l1 = html.escape(desc_lines[0]) if len(desc_lines) > 0 else ""
    l2 = html.escape(desc_lines[1]) if len(desc_lines) > 1 else ""
    cta = I18N[lang]["open_cta"]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="560" height="146" viewBox="0 0 560 146" fill="none">
  <style>
    @keyframes glowPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes pScan {{ 0% {{ transform: translateX(-140px); opacity: 0; }} 20% {{ opacity: 0.85; }} 80% {{ opacity: 0.85; }} 100% {{ transform: translateX(560px); opacity: 0; }} }}
    .pdot {{ animation: glowPulse 2.2s ease-in-out infinite {delay}s; }}
    .pscan {{ animation: pScan 5.2s linear infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="pg{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(520 15) rotate(135) scale(230 145)">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.22"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="psg{idx}" x1="0" y1="0" x2="140" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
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
  <rect x="394" y="18" width="144" height="22" rx="11" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="pdot" cx="406" cy="29" r="3" fill="{col}"/>
  <text x="470" y="32.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.5" font-weight="700">{access}</text>
  <text x="22" y="38" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800">{name}</text>
  <text x="22" y="60" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="600">{scope}</text>
  <text x="22" y="94" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{l1}</text>
  <text x="22" y="114" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{l2}</text>
  <text x="538" y="130" text-anchor="end" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700" opacity="0.85">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return filename


def generate_footer_svg(t: dict, lang: str):
    out_path = f"assets/footer_{lang}.svg"
    txt = I18N[lang]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="74" viewBox="0 0 1200 74" fill="none">
  <defs>
    <linearGradient id="fGrad" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="74" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="1198.5" height="72.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="350" y="0" width="500" height="2.5" rx="1.25" fill="url(#fGrad)"/>
  <text x="600" y="34" text-anchor="middle" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="700">{txt['footer_top']}</text>
  <text x="600" y="54" text-anchor="middle" fill="#64748b" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{txt['footer_sub']}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_stats_svg(profile, repos, t: dict, lang: str):
    out_path = f"assets/stats_{lang}.svg"
    txt = I18N[lang]
    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    total_forks = sum(r.get("forks_count", 0) for r in repos.values())
    public_repos = profile.get("public_repos", len(repos))
    followers = profile.get("followers", 0)

    metrics = [
        (txt["m_stars"], str(total_stars), "#facc15"),
        (txt["m_forks"], str(total_forks), t["primary"]),
        (txt["m_repos"], str(public_repos), "#10b981"),
        (txt["m_followers"], str(followers), t["accent"]),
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
  <defs><linearGradient id="topLineS" x1="0" y1="0" x2="450" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="{t['primary']}"/><stop offset="100%" stop-color="{t['secondary']}"/></linearGradient></defs>
  <rect width="450" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="448.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="24" y="0" width="130" height="3" rx="1.5" fill="url(#topLineS)"/>
  <text x="24" y="38" fill="{t['primary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="800">{txt['stats_title']}</text>
  <line x1="24" y1="52" x2="426" y2="52" stroke="{t['border']}" stroke-width="1"/>
  {"".join(rows)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_langs_svg(repos, t: dict, lang: str):
    out_path = f"assets/langs_{lang}.svg"
    txt = I18N[lang]
    counts = {}
    for r in repos.values():
        if r.get("fork") and r.get("stargazers_count", 0) == 0:
            continue
        lg = r.get("language")
        if lg:
            counts[lg] = counts.get(lg, 0) + 1
    if not counts:
        counts = {"Go": 3, "Python": 3, "Shell": 2, "TypeScript": 1}

    total = sum(counts.values())
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:6]

    bar_x, bar_w, cur_x = 24, 402, 24
    bar_segments = []
    for idx, (lg, cnt) in enumerate(top):
        seg_w = (bar_w - (cur_x - bar_x)) if idx == len(top) - 1 else round(bar_w * (cnt / total))
        bar_segments.append(f'<rect x="{cur_x}" y="64" width="{max(seg_w, 2)}" height="11" fill="{LANG_COLORS.get(lg, t["primary"])}"/>')
        cur_x += seg_w

    rows_svg = []
    for i, (lg, cnt) in enumerate(top):
        pct = round((cnt / total) * 100, 1)
        col = LANG_COLORS.get(lg, t["primary"])
        lx, ly = 24 + (i % 2) * 205, 106 + (i // 2) * 28
        rows_svg.append(
            f'<rect x="{lx}" y="{ly - 10}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="{lx + 16}" y="{ly}" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(lg)} <tspan fill="#94a3b8" font-family="Consolas, monospace">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="205" viewBox="0 0 450 205" fill="none">
  <style>@keyframes growBar {{ 0% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(1); }} }} .barAnim {{ transform-origin: 24px 64px; animation: growBar 1.2s ease-out forwards; }}</style>
  <defs>
    <linearGradient id="topLineL" x1="0" y1="0" x2="450" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/></linearGradient>
    <clipPath id="barClip"><rect x="{bar_x}" y="64" width="{bar_w}" height="11" rx="5.5"/></clipPath>
  </defs>
  <rect width="450" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="448.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="24" y="0" width="130" height="3" rx="1.5" fill="url(#topLineL)"/>
  <text x="24" y="38" fill="{t['secondary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="800">{txt['langs_title']}</text>
  <rect x="{bar_x}" y="64" width="{bar_w}" height="11" rx="5.5" fill="{t['border']}"/>
  <g clip-path="url(#barClip)"><g class="barAnim">{"".join(bar_segments)}</g></g>
  {"".join(rows_svg)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def sort_repo_items(items, repos):
    def sort_key(item):
        meta = repos.get(item["repo"].lower(), {})
        return (1 if meta.get("archived") else 0, -meta.get("stargazers_count", 0), -meta.get("forks_count", 0), item["repo"].lower())
    return sorted(items, key=sort_key)


def build_lang_switcher(lang: str) -> str:
    if lang == "ru":
        return (
            '<div align="right">\n'
            '  <img src="https://img.shields.io/badge/🇷🇺_Русский-Активен-0284c7?style=flat-square" alt="RU" />\n'
            '  <a href="./README.en.md"><img src="https://img.shields.io/badge/🇬🇧_English-Switch-1e293b?style=flat-square" alt="EN" /></a>\n'
            '</div>'
        )
    return (
        '<div align="right">\n'
        f'  <a href="https://github.com/{OWNER}"><img src="https://img.shields.io/badge/🇷🇺_Русский-Переключить-1e293b?style=flat-square" alt="RU" /></a>\n'
        '  <img src="https://img.shields.io/badge/🇬🇧_English-Active-0284c7?style=flat-square" alt="EN" />\n'
        '</div>'
    )


def build_top_buttons(links: dict, display: dict, t: dict, lang: str) -> str:
    items = [
        ("🌐", links.get(f"cabinet_label_{lang}", "Личный кабинет"), links.get("cabinet_url", "#"), t["badge_hex"]),
        ("🤖", links.get(f"bot_label_{lang}", "Telegram-Магазин"), links.get("bot_url", "#"), "0ea5e9"),
    ]
    if display.get("show_web_vpn", True):
        items.append(("🛡️", links.get(f"web_label_{lang}", "Веб-кабинет VPN"), links.get("web_url", "#"), "2563eb"))
    items.extend([
        ("👥", links.get(f"group_label_{lang}", "Группа Telegram"), links.get("group_url", "#"), t["badge_alt"]),
        ("📦", links.get(f"repos_label_{lang}", "Все репозитории"), links.get("repos_url", "#"), "7c3aed"),
    ])
    badges = [
        f"[![{label}](https://img.shields.io/badge/{emoji}_{encode_badge_part(label)}-{color}?style=for-the-badge)]({url})"
        for emoji, label, url, color in items
    ]
    return '<div align="center">\n\n' + "\n".join(badges) + "\n\n</div>"


def build_nav(display: dict, lang: str) -> str:
    txt = I18N[lang]
    nav_items = []
    for key, nav_key in [
        ("showcase_cards", "nav_cards"), ("own_projects", "nav_own"),
        ("shop_private", "nav_private"), ("forks", "nav_forks"),
        ("archive", "nav_archive"), ("telemetry", "nav_telemetry"),
    ]:
        if display.get(key, True):
            label, anchor = txt[nav_key]
            nav_items.append(f"[**`{label}`**]({anchor})")
    if not nav_items:
        return ""
    return '<br>\n\n<div align="center">\n\n' + " &nbsp;｜&nbsp;\n".join(nav_items) + "\n\n</div>"


def divider_block() -> str:
    return '<br>\n<div align="center"><img src="./assets/divider.svg" width="100%" alt="" /></div>\n'


def build_showcase_cards(links: dict, counts: dict, t: dict, lang: str) -> str:
    txt = I18N[lang]
    if lang == "ru":
        cards = [
            (f"card_shop_{lang}.svg", "МАГАЗИН И КАБИНЕТ", "Магазин, Telegram-бот и портал", "Автовыдача подписок, управление устройствами и тарифами", "в единой экосистеме DonMatteo.", "ОТКРЫТЬ ЛИЧНЫЙ КАБИНЕТ ↗", t["primary"]),
            (f"card_own_{lang}.svg", f"ПРИВАТНОЕ ЯДРО • {counts['private']}", "Закрытое ядро (Go / Python / Shell)", "Глубоко переработанный форк бота и кабинета Bedolaga,", "автоустановщики Remnawave-панели, нод и сканеры.", "СМОТРЕТЬ МОДУЛИ ↓", "#10b981"),
            (f"card_forks_{lang}.svg", f"ДОРАБОТАННЫЕ ФОРКИ • {counts['forks']}", "Форки (Remnawave и VPN)", "Только те форки, в которые вносились реальные правки —", "все нетронутые копии убраны с витрины.", "ОТКРЫТЬ ФОРКИ ↓", t["secondary"]),
            (f"card_archive_{lang}.svg", "СООБЩЕСТВО И АРХИВ", "Сообщество Telegram и Архив", "Архивные проекты аккуратно сгруппированы внизу страницы,", "а все свежие релизы и новости — в группе Telegram.", "ОТКРЫТЬ ГРУППУ TELEGRAM ↗", t["accent"]),
        ]
    else:
        cards = [
            (f"card_shop_{lang}.svg", "SHOP & PORTAL", "Shop, Telegram Bot & Portal", "Automated subscriptions, device management, and plans", "inside the unified DonMatteo ecosystem.", "OPEN CLIENT PORTAL ↗", t["primary"]),
            (f"card_own_{lang}.svg", f"PRIVATE CORE • {counts['private']}", "Private Core (Go / Python / Shell)", "Heavily reworked fork of Bedolaga bot & web cabinet,", "plus custom Remnawave panel, node & scanner tools.", "VIEW MODULES ↓", "#10b981"),
            (f"card_forks_{lang}.svg", f"EDITED FORKS • {counts['forks']}", "Customized Forks (Remnawave / VPN)", "Only forks with real modifications are shown —", "untouched copies are hidden from the showcase.", "VIEW FORKS ↓", t["secondary"]),
            (f"card_archive_{lang}.svg", "COMMUNITY & ARCHIVE", "Telegram Community & Archive", "Deprecated projects are neatly collapsed at the bottom,", "while all updates and releases live in Telegram.", "OPEN TELEGRAM GROUP ↗", t["accent"]),
        ]

    for c in cards:
        generate_bento_card(*c, t)

    cabinet_url = html.escape(links.get("cabinet_url", "#"))
    group_url = html.escape(links.get("group_url", "#"))
    _, anc_priv = txt["nav_private"]
    _, anc_fork = txt["nav_forks"]

    return f"""{divider_block()}
{txt['sec_cards']}

<div align="center">
  <a href="{cabinet_url}"><img src="./assets/card_shop_{lang}.svg" width="49%" alt="" /></a>
  <a href="{anc_priv}"><img src="./assets/card_own_{lang}.svg" width="49%" alt="" /></a>
  <br>
  <a href="{anc_fork}"><img src="./assets/card_forks_{lang}.svg" width="49%" alt="" /></a>
  <a href="{group_url}"><img src="./assets/card_archive_{lang}.svg" width="49%" alt="" /></a>
</div>"""


def build_repo_section(sec_key, emoji, items, repos, auto_archive_bucket, lang, is_fork=False, keep_archived=False):
    txt = I18N[lang]
    title, subtitle = txt[sec_key]
    rows = [
        f"| {txt['th_project']} | {txt['th_scope']} | {txt['th_desc']} | {txt['th_stack']} | ★ / 🍴 | {txt['th_updated']} | {txt['th_status']} |",
        "| :--- | :---: | :--- | :---: | :---: | :---: | :---: |",
    ]
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        meta = repos.get(slug.lower(), {})
        tags_str = " ".join(f"`{tg}`" for tg in item.get("tags", [])) or "`Eco System`"
        is_archived = bool(meta.get("archived"))

        if is_archived:
            auto_archive_bucket.append({
                "repo": slug,
                "scope_ru": " • ".join(item.get("tags", [])) or "Свой проект",
                "scope_en": " • ".join(item.get("tags", [])) or "Own Project",
                "note_ru": item.get("desc_ru") or item.get("desc") or meta.get("description") or "Архивирован на GitHub",
                "note_en": item.get("desc_en") or item.get("desc") or meta.get("description") or "Archived on GitHub",
            })
            if not keep_archived:
                continue

        desc = item.get(f"desc_{lang}") or item.get("desc") or meta.get("description") or "—"
        stack = item.get("stack") or meta.get("language") or "Shell"
        metrics = f"`★ {meta.get('stargazers_count', 0)}` `🍴 {meta.get('forks_count', 0)}`"
        commit_badge = f"![Commit](https://img.shields.io/github/last-commit/{OWNER}/{slug}?style=flat-square&label=&color=1e293b)"

        if is_archived:
            badge = f"![Archived](https://img.shields.io/badge/{encode_badge_part(txt['badge_archived'])}-475569?style=flat-square)"
        elif is_fork:
            badge = f"![Fork](https://img.shields.io/badge/{encode_badge_part(txt['badge_fork'])}-3b82f6?style=flat-square)"
        else:
            badge = f"![Active](https://img.shields.io/badge/{encode_badge_part(txt['badge_active'])}-059669?style=flat-square)"

        rows.append(f"| **[{slug}](https://github.com/{OWNER}/{slug})** | {tags_str} | {desc} | `{stack}` | {metrics} | {commit_badge} | {badge} |")

    return f"""{divider_block()}
### {emoji} {title}

> {subtitle}

{chr(10).join(rows)}"""


def build_shop_private_section(items, links: dict, t: dict, lang: str):
    txt = I18N[lang]
    title, subtitle = txt["sec_private"]
    default_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    cards_html = []
    for idx, item in enumerate(items):
        fname = generate_private_card(idx, item, t, lang)
        target_url = html.escape(item.get("url") or default_url)
        cards_html.append(f'  <a href="{target_url}"><img src="./assets/{fname}" width="49%" alt="{html.escape(item["name"])}" /></a>')
        if idx % 2 == 1 and idx != len(items) - 1:
            cards_html.append("  <br>")

    return f"""{divider_block()}
### ⚡ {title}

> {subtitle}

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_archive_section(items, repos, lang: str):
    txt = I18N[lang]
    rows = [
        f"| {txt['th_project']} | {txt['th_scope']} | {txt['th_note']} | ★ / 🍴 | {txt['th_status']} |",
        "| :--- | :---: | :--- | :---: | :---: |",
    ]
    seen = set()
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        if slug.lower() in seen:
            continue
        seen.add(slug.lower())
        meta = repos.get(slug.lower(), {})
        scope = item.get(f"scope_{lang}") or item.get("scope", "Legacy")
        note = item.get(f"note_{lang}") or item.get("note") or meta.get("description") or "—"
        metrics = f"`★ {meta.get('stargazers_count', 0)}` `🍴 {meta.get('forks_count', 0)}`"
        badge = f"![Archive](https://img.shields.io/badge/{encode_badge_part(txt['badge_archived'])}-475569?style=flat-square)"
        rows.append(f"| **[{slug}](https://github.com/{OWNER}/{slug})** | `{scope}` | {note} | {metrics} | {badge} |")

    return f"""{divider_block()}
{txt['sec_archive']}

<details>
<summary><b>{txt['archive_summary']}</b></summary>
<br>

{chr(10).join(rows)}

</details>"""


def build_telemetry_section(tech_stack: str, lang: str):
    txt = I18N[lang]
    return f"""{divider_block()}
{txt['sec_telemetry']}

<div align="center">

<img src="./assets/stats_{lang}.svg" width="49%" alt="Stats" />
<img src="./assets/langs_{lang}.svg" width="49%" alt="Languages" />

<br><br>

<img src="./assets/snake.svg" width="98%" alt="Contribution Snake" />

<br><br>

<img src="https://skillicons.dev/icons?i={tech_stack}&theme=dark" alt="Tech Stack" />

</div>"""


def render_page(cfg, profile, repos, counts, t, lang: str) -> str:
    display = cfg.get("display", {})
    links = cfg.get("links", {})
    tech_stack = cfg.get("tech_stack", "go,python,ts,js,bash,linux,docker,nginx,html,css,git,github")

    generate_hero_svg(cfg.get("hero", {}), counts, t, lang)
    generate_stats_svg(profile, repos, t, lang)
    generate_langs_svg(repos, t, lang)
    generate_footer_svg(t, lang)

    auto_archived = []
    parts = [
        build_lang_switcher(lang),
        f'\n<div align="center">\n  <img src="./assets/hero_{lang}.svg" width="100%" alt="DonMatteo Eco System" />\n</div>\n',
    ]

    if display.get("top_buttons", True):
        parts.append(build_top_buttons(links, display, t, lang))
    nav = build_nav(display, lang)
    if nav:
        parts.append(nav)
    if display.get("showcase_cards", True):
        parts.append(build_showcase_cards(links, counts, t, lang))
    if display.get("own_projects", True) and cfg.get("own_projects"):
        parts.append(build_repo_section("sec_own", "🚀", cfg["own_projects"], repos, auto_archived, lang, is_fork=False, keep_archived=True))
    if display.get("shop_private", True) and cfg.get("shop_private"):
        parts.append(build_shop_private_section(cfg["shop_private"], links, t, lang))
    if display.get("forks", True) and cfg.get("forks"):
        parts.append(build_repo_section("sec_forks", "🍴", cfg["forks"], repos, auto_archived, lang, is_fork=True, keep_archived=False))
    if display.get("archive", True):
        parts.append(build_archive_section(list(cfg.get("archive", [])) + auto_archived, repos, lang))
    if display.get("telemetry", True):
        parts.append(build_telemetry_section(tech_stack, lang))

    parts.append(f'\n<br>\n\n<div align="center">\n  <img src="./assets/footer_{lang}.svg" width="100%" alt="Footer" />\n</div>\n')
    return "\n\n".join(parts)


def main():
    with open("catalog.yml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    t = THEMES.get(cfg.get("theme", "cyber"), THEMES["cyber"])
    profile = fetch_user_profile()
    repos = fetch_repos()

    counts = {
        "own": len(cfg.get("own_projects", [])),
        "private": len(cfg.get("shop_private", [])),
        "forks": len(cfg.get("forks", [])),
        "stars": sum(r.get("stargazers_count", 0) for r in repos.values()),
    }

    generate_divider_svg(t, "assets/divider.svg")

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(render_page(cfg, profile, repos, counts, t, "ru"))

    with open("README.en.md", "w", encoding="utf-8") as f:
        f.write(render_page(cfg, profile, repos, counts, t, "en"))


if __name__ == "__main__":
    main()
