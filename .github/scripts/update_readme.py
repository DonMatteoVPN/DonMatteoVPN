import os
import glob
import html
import json
import time
import textwrap
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta
import yaml

OWNER = os.getenv("GITHUB_REPOSITORY_OWNER", "DonMatteoVPN")
TOKEN = os.getenv("GITHUB_TOKEN", "")

THEMES = {
    "cyber": {
        "primary": "#38bdf8", "secondary": "#818cf8", "accent": "#c084fc",
        "bg1": "#060913", "bg2": "#0f172a", "card_bg": "#0b1120", "border": "#1e293b",
        "cube_top": "#38bdf8", "cube_left": "#0284c7", "cube_right": "#1e3a8a",
    },
    "emerald": {
        "primary": "#34d399", "secondary": "#10b981", "accent": "#a3e635",
        "bg1": "#050d0a", "bg2": "#0b1f17", "card_bg": "#081510", "border": "#143326",
        "cube_top": "#4ade80", "cube_left": "#16a34a", "cube_right": "#14532d",
    },
    "crimson": {
        "primary": "#fb7185", "secondary": "#f97316", "accent": "#facc15",
        "bg1": "#11070a", "bg2": "#240d14", "card_bg": "#160a0e", "border": "#3b1722",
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
        "nav_arch": ("🔗 Архитектура", "#-архитектура-экосистемы"),
        "nav_own": ("🚀 Свои проекты", "#-свои-публичные-проекты"),
        "nav_private": ("⚡ Ядро", "#-приватное-ядро-экосистемы"),
        "nav_forks": ("🍴 Форки", "#-доработанные-форки"),
        "nav_archive": ("📦 Архив", "#-архив-и-неподдерживаемые-проекты"),
        "nav_term": ("💻 Лог", "#-лента-активности"),
        "nav_telemetry": ("📊 Статистика", "#-статистика-и-стек"),
        "sec_cards": "### 🧩 Направления экосистемы",
        "sec_arch": "### 🔗 Архитектура экосистемы",
        "sec_own": ("Свои публичные проекты", "Авторские открытые репозитории (архивные помечаются автоматически, сортировка по активности и ★):"),
        "sec_private": ("Приватное ядро экосистемы", "Закрытые и коммерческие модули, работающие внутри магазина, бота, панели и серверов:"),
        "sec_forks": ("Доработанные форки", "Только те форки, в которые вносились изменения (сортировка по активности и ★):"),
        "sec_archive": "### 📦 Архив и неподдерживаемые проекты",
        "archive_summary": "🗂️ Развернуть список архивных и неподдерживаемых репозиториев",
        "sec_term": "### 💻 Лента активности",
        "sec_telemetry": "### 📊 Статистика и стек",
        "th_project": "Проект и стек", "th_desc": "Описание",
        "th_metrics": "Рейтинг и дата", "th_status": "Статус", "th_note": "Примечание",
        "badge_active": "АКТИВЕН", "badge_fork": "ФОРК", "badge_archived": "АРХИВ",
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
        "nav_arch": ("🔗 Architecture", "#-ecosystem-architecture"),
        "nav_own": ("🚀 Own Projects", "#-own-public-projects"),
        "nav_private": ("⚡ Core", "#-private-ecosystem-core"),
        "nav_forks": ("🍴 Forks", "#-customized-forks"),
        "nav_archive": ("📦 Archive", "#-archive--deprecated"),
        "nav_term": ("💻 Log", "#-activity-log"),
        "nav_telemetry": ("📊 Telemetry", "#-telemetry--tech-stack"),
        "sec_cards": "### 🧩 Ecosystem Overview",
        "sec_arch": "### 🔗 Ecosystem Architecture",
        "sec_own": ("Own Public Projects", "Original public repositories (archived ones are tagged automatically, sorted by activity & ★):"),
        "sec_private": ("Private Ecosystem Core", "Closed-source & commercial modules powering the shop, bot, panel, and VPN servers:"),
        "sec_forks": ("Customized Forks", "Only forks with real modifications (sorted by activity & ★):"),
        "sec_archive": "### 📦 Archive & Deprecated",
        "archive_summary": "🗂️ Expand archived and unmaintained repositories",
        "sec_term": "### 💻 Activity Log",
        "sec_telemetry": "### 📊 Telemetry & Tech Stack",
        "th_project": "Project & Stack", "th_desc": "Description",
        "th_metrics": "Metrics & Date", "th_status": "Status", "th_note": "Note",
        "badge_active": "ACTIVE", "badge_fork": "FORK", "badge_archived": "ARCHIVED",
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
    with urllib.request.urlopen(req, timeout=15) as resp:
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


def fetch_activity_log(repos: dict, limit: int = 5):
    entries = []
    try:
        events = api_get(f"https://api.github.com/users/{OWNER}/events/public?per_page=30")
        for ev in events:
            repo_full = ev.get("repo", {}).get("name", "")
            repo_name = repo_full.split("/")[-1] if repo_full else OWNER
            if repo_name.lower() == OWNER.lower():
                continue
            dt = (ev.get("created_at") or "")[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            etype = ev.get("type", "")
            payload = ev.get("payload", {})
            msg = ""
            if etype == "PushEvent":
                commits = payload.get("commits") or []
                msg = commits[-1].get("message", "").splitlines()[0] if commits else "pushed new commits"
            elif etype == "ReleaseEvent":
                tag = payload.get("release", {}).get("tag_name", "")
                msg = f"released {tag}".strip()
            elif etype == "CreateEvent":
                msg = f"created {payload.get('ref_type', 'branch')} {payload.get('ref') or ''}".strip()
            elif etype == "ForkEvent":
                msg = "forked repository"
            else:
                continue
            entries.append((date_fmt, repo_name, msg))
            if len(entries) >= limit:
                break
    except Exception:
        pass

    if len(entries) < limit:
        seen = {e[1].lower() for e in entries}
        sorted_repos = sorted(
            repos.values(),
            key=lambda r: r.get("pushed_at") or "",
            reverse=True,
        )
        for r in sorted_repos:
            name = r["name"]
            if name.lower() == OWNER.lower() or name.lower() in seen:
                continue
            dt = (r.get("pushed_at") or "")[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            lang = r.get("language") or "repo"
            entries.append((date_fmt, name, f"synced ({lang}) • ★ {r.get('stargazers_count', 0)}"))
            seen.add(name.lower())
            if len(entries) >= limit:
                break
    return entries


def check_services(checks_cfg: list):
    results = []
    for item in checks_cfg[:3]:
        url = item.get("url", "")
        ok = False
        ms = 0
        t0 = time.perf_counter()
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0 DonMatteoStatus/1.0"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                ok = resp.status < 400
                ms = int((time.perf_counter() - t0) * 1000)
        except urllib.error.HTTPError as e:
            ms = int((time.perf_counter() - t0) * 1000)
            ok = e.code < 400 or e.code in (401, 403, 405)
        except Exception:
            try:
                t1 = time.perf_counter()
                req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0 DonMatteoStatus/1.0"})
                with urllib.request.urlopen(req, timeout=6) as resp:
                    ok = resp.status < 400
                    ms = int((time.perf_counter() - t1) * 1000)
            except urllib.error.HTTPError as e:
                ms = int((time.perf_counter() - t1) * 1000)
                ok = e.code < 400 or e.code in (401, 403)
            except Exception:
                ok = False
                ms = 0
        results.append({
            "name_ru": item.get("name_ru", "Сервис"),
            "name_en": item.get("name_en", "Service"),
            "ok": ok,
            "ms": ms,
        })
    return results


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
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="12" viewBox="0 0 900 12" fill="none">
  <style>
    @keyframes pulseBeam {{ 0% {{ transform: translateX(-180px); opacity: 0; }} 20% {{ opacity: 1; }} 80% {{ opacity: 1; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    .beam {{ animation: pulseBeam 4s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="divBase" x1="0" y1="6" x2="900" y2="6" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['border']}" stop-opacity="0"/><stop offset="20%" stop-color="{t['border']}" stop-opacity="1"/>
      <stop offset="80%" stop-color="{t['border']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="divBeam" x1="0" y1="6" x2="180" y2="6" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="5" width="900" height="2" fill="url(#divBase)"/>
  <rect class="beam" x="0" y="4.5" width="180" height="3" rx="1.5" fill="url(#divBeam)"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_lang_bar_svg(t: dict, lang: str):
    out_path = f"assets/lang_{lang}.svg"
    if lang == "ru":
        col = t["primary"]
        title, hint, btn = "РУССКАЯ ВЕРСИЯ", "•  Основной профиль", "СВЕРНУТЬ / ОТКРЫТЬ ▾"
        flag_svg = '''
      <rect x="22" y="16" width="38" height="8.7" fill="#ffffff"/>
      <rect x="22" y="24.7" width="38" height="8.7" fill="#1d4ed8"/>
      <rect x="22" y="33.3" width="38" height="8.7" fill="#dc2626"/>'''
    else:
        col = t["secondary"]
        title, hint, btn = "ENGLISH VERSION", "•  Full English profile", "CLICK TO EXPAND ▾"
        flag_svg = '''
      <rect x="22" y="16" width="38" height="26" fill="#012169"/>
      <path d="M22 16 L60 42 M60 16 L22 42" stroke="#ffffff" stroke-width="5.2"/>
      <path d="M22 16 L60 42 M60 16 L22 42" stroke="#c8102e" stroke-width="2.2"/>
      <path d="M41 16 V42 M22 29 H60" stroke="#ffffff" stroke-width="7.5"/>
      <path d="M41 16 V42 M22 29 H60" stroke="#c8102e" stroke-width="4.2"/>'''

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="58" viewBox="0 0 760 58" fill="none">
  <style>
    @keyframes lPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes lScan {{ 0% {{ transform: translateX(-180px); opacity: 0; }} 20% {{ opacity: 0.95; }} 80% {{ opacity: 0.95; }} 100% {{ transform: translateX(760px); opacity: 0; }} }}
    .lpulse {{ animation: lPulse 2.0s ease-in-out infinite; }}
    .lscan {{ animation: lScan 4.5s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="lg_{lang}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(700 10) rotate(160) scale(340 120)">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.26"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ls_{lang}" x1="0" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="barClip_{lang}"><rect width="760" height="58" rx="14"/></clipPath>
    <clipPath id="flagClip_{lang}"><rect x="22" y="16" width="38" height="26" rx="4"/></clipPath>
  </defs>
  <g clip-path="url(#barClip_{lang})">
    <rect width="760" height="58" fill="{t['card_bg']}"/>
    <rect width="760" height="58" fill="url(#lg_{lang})"/>
    <rect class="lscan" x="0" y="0" width="180" height="2.5" fill="url(#ls_{lang})"/>
  </g>
  <rect x="0.75" y="0.75" width="758.5" height="56.5" rx="13.25" stroke="{col}" stroke-opacity="0.45" stroke-width="1.5"/>
  <rect x="0" y="12" width="4" height="34" rx="2" fill="{col}"/>
  <g clip-path="url(#flagClip_{lang})">{flag_svg}</g>
  <rect x="22.5" y="16.5" width="37" height="25" rx="3.5" stroke="#ffffff" stroke-opacity="0.3" stroke-width="1"/>
  <text x="76" y="35" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800" letter-spacing="0.4">{title}</text>
  <text x="266" y="34.5" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{hint}</text>
  <rect x="530" y="14" width="210" height="30" rx="15" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.55" stroke-width="1.2"/>
  <circle class="lpulse" cx="547" cy="29" r="3.5" fill="{col}"/>
  <text x="642" y="33" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700" letter-spacing="0.4">{btn}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_hero_svg(hero_cfg: dict, counts: dict, t: dict, lang: str):
    out_path = f"assets/hero_{lang}.svg"
    title = html.escape(hero_cfg.get("title", "DonMatteo Eco System"))
    subtitle = html.escape(hero_cfg.get(f"subtitle_{lang}", ""))
    status = html.escape(hero_cfg.get(f"status_{lang}", "ОНЛАЙН" if lang == "ru" else "ONLINE"))
    if lang == "ru":
        counters_line = f"СВОИ: {counts['own']}  •  ЯДРО: {counts['private']}  •  ФОРКИ: {counts['forks']}  •  ЗВЁЗДЫ: {counts['stars']} ★"
    else:
        counters_line = f"OWN: {counts['own']}  •  CORE: {counts['private']}  •  FORKS: {counts['forks']}  •  STARS: {counts['stars']} ★"

    cubes = (
        voxel_cube(72, 95, 22, t, "float1") + voxel_cube(118, 172, 14, t, "float2") + voxel_cube(46, 188, 12, t, "float3")
        + voxel_cube(828, 98, 22, t, "float2") + voxel_cube(782, 175, 14, t, "float1") + voxel_cube(854, 190, 12, t, "float3")
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="255" viewBox="0 0 900 255" fill="none">
  <style>
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-9px); }} }}
    @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes scanMove {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 15% {{ opacity: 0.95; }} 85% {{ opacity: 0.95; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    .float1 {{ animation: floatY 4.0s ease-in-out infinite; }}
    .float2 {{ animation: floatY 5.2s ease-in-out infinite 0.7s; }}
    .float3 {{ animation: floatY 3.6s ease-in-out infinite 1.2s; }}
    .pulse {{ animation: pulseDot 1.6s ease-in-out infinite; }}
    .scanner {{ animation: scanMove 4.2s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="900" y2="255" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg1']}"/><stop offset="50%" stop-color="{t['bg2']}"/><stop offset="100%" stop-color="{t['bg1']}"/>
    </linearGradient>
    <radialGradient id="glowL" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(150 50) rotate(25) scale(360 190)">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0.28"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(750 205) rotate(-25) scale(360 190)">
      <stop offset="0%" stop-color="{t['secondary']}" stop-opacity="0.30"/><stop offset="100%" stop-color="{t['secondary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="neonBar" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="0.65"/>
    </pattern>
    <clipPath id="heroClip"><rect width="900" height="255" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#heroClip)">
    <rect width="900" height="255" fill="url(#bg)"/>
    <rect width="900" height="255" fill="url(#grid)"/>
    <rect width="900" height="255" fill="url(#glowL)"/>
    <rect width="900" height="255" fill="url(#glowR)"/>
    <rect class="scanner" x="0" y="0" width="220" height="3" fill="url(#scanGrad)"/>
    <rect class="scanner" x="0" y="252" width="220" height="3" fill="url(#scanGrad)"/>
    {cubes}
    <path d="M 18 40 L 18 18 L 40 18" stroke="{t['primary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 860 18 L 882 18 L 882 40" stroke="{t['secondary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 18 215 L 18 237 L 40 237" stroke="{t['secondary']}" stroke-width="2" stroke-linecap="round"/>
    <path d="M 860 237 L 882 237 L 882 215" stroke="{t['accent']}" stroke-width="2" stroke-linecap="round"/>
    <rect x="330" y="28" width="240" height="28" rx="14" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <circle class="pulse" cx="352" cy="42" r="4.5" fill="#10b981"/>
    <text x="458" y="46.5" text-anchor="middle" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12" font-weight="700" letter-spacing="1.2">{status}</text>
    <text x="450" y="122" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="48" font-weight="900" letter-spacing="-0.8">{title}</text>
    <text x="450" y="158" text-anchor="middle" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16" font-weight="500">{subtitle}</text>
    <rect x="170" y="186" width="560" height="34" rx="17" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <rect x="170" y="186" width="560" height="2" rx="1" fill="url(#neonBar)" fill-opacity="0.65"/>
    <text x="450" y="208" text-anchor="middle" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="13.5" font-weight="700" letter-spacing="0.6">{html.escape(counters_line)}</text>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="253.5" rx="17.25" stroke="{t['border']}" stroke-width="1.5"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_announcement_svg(ann_cfg: dict, t: dict, lang: str):
    out_path = f"assets/news_{lang}.svg"
    badge = html.escape(ann_cfg.get(f"badge_{lang}", "НОВОСТИ" if lang == "ru" else "UPDATE"))
    text = ann_cfg.get(f"text_{lang}", "")
    if len(text) > 76:
        text = text[:73] + "..."
    text = html.escape(text)
    cta = html.escape(ann_cfg.get(f"cta_{lang}", "ПОДРОБНЕЕ ↗" if lang == "ru" else "DETAILS ↗"))
    col = t["accent"]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="54" viewBox="0 0 900 54" fill="none">
  <style>
    @keyframes nPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes nScan {{ 0% {{ transform: translateX(-180px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    .np {{ animation: nPulse 1.8s ease-in-out infinite; }}
    .ns {{ animation: nScan 5s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="ng" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.18"/>
      <stop offset="50%" stop-color="{t['card_bg']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0.15"/>
    </linearGradient>
    <linearGradient id="nsg" x1="0" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="nClip"><rect width="900" height="54" rx="13"/></clipPath>
  </defs>
  <g clip-path="url(#nClip)">
    <rect width="900" height="54" fill="{t['card_bg']}"/>
    <rect width="900" height="54" fill="url(#ng)"/>
    <rect class="ns" x="0" y="0" width="180" height="2" fill="url(#nsg)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="52.5" rx="12.25" stroke="{col}" stroke-opacity="0.45" stroke-width="1.5"/>
  <rect x="16" y="14" width="106" height="26" rx="13" fill="{col}" fill-opacity="0.18" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>
  <circle class="np" cx="30" cy="27" r="3.5" fill="{col}"/>
  <text x="74" y="31" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="800" letter-spacing="0.7">{badge}</text>
  <text x="138" y="32" fill="#f1f5f9" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="600">{text}</text>
  <text x="880" y="31.5" text-anchor="end" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="700">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_live_status_svg(results: list, t: dict, lang: str):
    out_path = f"assets/status_{lang}.svg"
    now_msk = datetime.now(timezone(timedelta(hours=3)))
    if lang == "ru":
        stamp = f"Проверено: {now_msk.strftime('%d.%m %H:%M')} МСК"
        label_hdr = "СТАТУС СЕРВИСОВ"
    else:
        stamp = f"Checked: {now_msk.strftime('%b %d, %H:%M')} UTC+3"
        label_hdr = "LIVE SERVICE STATUS"

    pills = []
    start_x = 205
    step_x = 225
    for idx, r in enumerate(results[:2]):
        x = start_x + idx * step_x
        col = "#10b981" if r["ok"] else "#ef4444"
        st_txt = (f"{r['ms']} мс" if lang == "ru" else f"{r['ms']} ms") if r["ok"] else ("Офлайн" if lang == "ru" else "Offline")
        nm = html.escape(r[f"name_{lang}"])
        pills.append(
            f'<rect x="{x}" y="11" width="210" height="28" rx="14" fill="{col}" fill-opacity="0.10" stroke="{col}" stroke-opacity="0.4" stroke-width="1"/>'
            f'<circle class="sp" cx="{x + 16}" cy="25" r="4" fill="{col}"/>'
            f'<text x="{x + 28}" y="29.5" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12.5" font-weight="700">{nm}</text>'
            f'<text x="{x + 196}" y="29.5" text-anchor="end" fill="{col}" font-family="Consolas, monospace" font-size="12" font-weight="700">{html.escape(st_txt)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="50" viewBox="0 0 900 50" fill="none">
  <style>
    @keyframes spPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .sp {{ animation: spPulse 2s ease-in-out infinite; }}
  </style>
  <rect width="900" height="50" rx="12" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="898.5" height="48.5" rx="11.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="11" width="3.5" height="28" rx="1.75" fill="#10b981"/>
  <text x="18" y="29.5" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="800" letter-spacing="0.8">{label_hdr}</text>
  {"".join(pills)}
  <text x="882" y="29.5" text-anchor="end" fill="#64748b" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{html.escape(stamp)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_top_button_svg(idx: int, icon_type: str, label: str, accent: str, t: dict, lang: str) -> str:
    fname = f"btn_{idx}_{lang}.svg"
    out_path = os.path.join("assets", fname)
    icons = {
        "globe": f'<circle cx="24" cy="23" r="8" stroke="{accent}" stroke-width="1.8"/><ellipse cx="24" cy="23" rx="3.8" ry="8" stroke="{accent}" stroke-width="1.5"/><line x1="16" y1="23" x2="32" y2="23" stroke="{accent}" stroke-width="1.5"/>',
        "bot": f'<path d="M16 23 L32 16 L28.5 30 L23.5 26 L20.5 28.5 L21 24.5 L28 19 L19.5 23.8 Z" fill="{accent}"/>',
        "shield": f'<path d="M24 14 L32 17.5 V23.5 C32 28 28.5 31 24 32.5 C19.5 31 16 28 16 23.5 V17.5 Z" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.18"/>',
        "group": f'<circle cx="21.5" cy="20" r="3" stroke="{accent}" stroke-width="1.7"/><circle cx="28" cy="21" r="2.3" stroke="{accent}" stroke-width="1.5"/><path d="M16 29.5 C16.5 26.2 19 25 21.5 25 C24 25 26.5 26.2 27 29.5" stroke="{accent}" stroke-width="1.7" stroke-linecap="round"/><path d="M26.5 25.5 C28.5 25.5 30.5 26.5 31.2 29.5" stroke="{accent}" stroke-width="1.5" stroke-linecap="round"/>',
        "repo": f'<rect x="16.5" y="16" width="15" height="14" rx="2.5" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.14"/><line x1="16.5" y1="21" x2="31.5" y2="21" stroke="{accent}" stroke-width="1.5"/>',
    }
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="210" height="46" viewBox="0 0 210 46" fill="none">
  <defs>
    <radialGradient id="bgb_{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(26 23) scale(140 50)">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.24"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="210" height="46" rx="12" fill="{t['card_bg']}"/>
  <rect width="210" height="46" rx="12" fill="url(#bgb_{idx})"/>
  <rect x="0.75" y="0.75" width="208.5" height="44.5" rx="11.25" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>
  <rect x="20" y="0" width="54" height="2.2" rx="1.1" fill="{accent}"/>
  {icons.get(icon_type, icons['globe'])}
  <text x="44" y="28" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5" font-weight="700">{html.escape(label)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return fname


def generate_status_badges(t: dict, lang: str):
    txt = I18N[lang]
    specs = [
        ("active", txt["badge_active"], "#10b981"),
        ("fork", txt["badge_fork"], t["primary"]),
        ("archived", txt["badge_archived"], "#64748b"),
    ]
    for key, label, col in specs:
        out_path = f"assets/badge_{key}_{lang}.svg"
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="90" height="24" viewBox="0 0 90 24" fill="none">
  <rect width="90" height="24" rx="12" fill="{col}" fill-opacity="0.16"/>
  <rect x="0.75" y="0.75" width="88.5" height="22.5" rx="11.25" stroke="{col}" stroke-opacity="0.55" stroke-width="1.2"/>
  <circle cx="14" cy="12" r="3" fill="{col}"/>
  <text x="51" y="15.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10" font-weight="800" letter-spacing="0.5">{html.escape(label)}</text>
</svg>'''
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)


def generate_architecture_svg(t: dict, lang: str):
    out_path = f"assets/arch_{lang}.svg"
    if lang == "ru":
        nodes = [
            ("01 • КЛИЕНТЫ", "Пользователи", "iOS • Android • ПК", "Подписка в 1 клик", t["primary"]),
            ("02 • ВИТРИНА", "Бот и Кабинет", "Bedolaga Fork (TS/Py)", "Оплаты • Тарифы", "#10b981"),
            ("03 • ЯДРО", "Панель Remnawave", "Go + Shell Deploy", "API • Лимиты • Учёт", t["secondary"]),
            ("04 • СЕТЬ", "VPN-Ноды", "VLESS • Reality • XHTTP", "RU / EU / US кластер", t["accent"]),
        ]
        foot = "ПОЛНЫЙ ЦИКЛ АВТОМАТИЗАЦИИ: ОТ ОПЛАТЫ В TELEGRAM ДО ВЫДАЧИ ДОСТУПА НА VPN-НОДАХ"
    else:
        nodes = [
            ("01 • CLIENTS", "End Users", "iOS • Android • PC", "1-Click Import", t["primary"]),
            ("02 • FRONTEND", "Bot & Web Portal", "Bedolaga Fork (TS/Py)", "Billing • Plans", "#10b981"),
            ("03 • CORE", "Remnawave Panel", "Go + Shell Deploy", "API • Quotas • Sync", t["secondary"]),
            ("04 • NETWORK", "VPN Nodes", "VLESS • Reality • XHTTP", "RU / EU / US Cluster", t["accent"]),
        ]
        foot = "END-TO-END AUTOMATION: FROM TELEGRAM CHECKOUT TO LIVE VPN NODE PROVISIONING"

    boxes = []
    xs = [24, 246, 468, 690]
    for i, (tag, title, sub1, sub2, col) in enumerate(nodes):
        x = xs[i]
        boxes.append(
            f'<rect x="{x}" y="34" width="186" height="130" rx="14" fill="{t["card_bg"]}" stroke="{col}" stroke-opacity="0.55" stroke-width="1.5"/>'
            f'<rect x="{x + 18}" y="34" width="60" height="2.8" rx="1.4" fill="{col}"/>'
            f'<text x="{x + 14}" y="58" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800" letter-spacing="0.6">{html.escape(tag)}</text>'
            f'<text x="{x + 14}" y="86" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16" font-weight="800">{html.escape(title)}</text>'
            f'<text x="{x + 14}" y="114" fill="#94a3b8" font-family="Consolas, monospace" font-size="11.5">{html.escape(sub1)}</text>'
            f'<text x="{x + 14}" y="136" fill="#cbd5e1" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="11.5">{html.escape(sub2)}</text>'
            f'<circle class="ap{i}" cx="{x + 168}" cy="54" r="3.5" fill="{col}"/>'
        )

    connectors = ""
    for i, cx in enumerate([210, 432, 654]):
        connectors += (
            f'<line x1="{cx}" y1="99" x2="{cx + 36}" y2="99" stroke="{t["border"]}" stroke-width="2.5"/>'
            f'<line class="flow" x1="{cx}" y1="99" x2="{cx + 36}" y2="99" stroke="{t["primary"]}" stroke-width="2.5" stroke-dasharray="6 6"/>'
            f'<polygon points="{cx + 36},99 {cx + 28},94 {cx + 28},104" fill="{t["primary"]}"/>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="212" viewBox="0 0 900 212" fill="none">
  <style>
    @keyframes dashFlow {{ to {{ stroke-dashoffset: -24; }} }}
    @keyframes aPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    .flow {{ animation: dashFlow 1.1s linear infinite; }}
    .ap0 {{ animation: aPulse 2.0s ease-in-out infinite; }}
    .ap1 {{ animation: aPulse 2.0s ease-in-out infinite 0.5s; }}
    .ap2 {{ animation: aPulse 2.0s ease-in-out infinite 1.0s; }}
    .ap3 {{ animation: aPulse 2.0s ease-in-out infinite 1.5s; }}
  </style>
  <defs>
    <pattern id="archGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['border']}" stroke-width="0.7" stroke-opacity="0.55"/>
    </pattern>
    <clipPath id="aClip"><rect width="900" height="212" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#aClip)">
    <rect width="900" height="212" fill="{t['bg1']}"/>
    <rect width="900" height="212" fill="url(#archGrid)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="210.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  {connectors}
  {"".join(boxes)}
  <text x="450" y="191" text-anchor="middle" fill="#64748b" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700" letter-spacing="0.8">{html.escape(foot)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_terminal_svg(entries: list, t: dict, lang: str):
    out_path = f"assets/terminal_{lang}.svg"
    cmd = "tail -n 5 /var/log/donmatteo_activity.log"
    title = "donmatteo@ecosystem: ~/activity"
    rows = []
    for idx, (dt, repo, msg) in enumerate(entries[:5]):
        y = 84 + idx * 24
        clean_msg = msg if len(msg) <= 58 else msg[:55] + "..."
        rows.append(
            f'<text x="22" y="{y}" font-family="Consolas, JetBrains Mono, monospace" font-size="12.5">'
            f'<tspan fill="#64748b">[{html.escape(dt)}]</tspan> '
            f'<tspan fill="{t["primary"]}" font-weight="700">{html.escape(repo)}</tspan> '
            f'<tspan fill="#475569">→</tspan> '
            f'<tspan fill="#cbd5e1">{html.escape(clean_msg)}</tspan></text>'
        )

    last_y = 84 + len(entries[:5]) * 24 + 4
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="222" viewBox="0 0 900 222" fill="none">
  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .cur {{ animation: blink 1s step-end infinite; }}
  </style>
  <rect width="900" height="222" rx="14" fill="{t['bg1']}"/>
  <rect x="0.75" y="0.75" width="898.5" height="220.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <path d="M1 14 C1 6.8 6.8 1 14 1 H886 C893.2 1 899 6.8 899 14 V34 H1 Z" fill="{t['card_bg']}"/>
  <line x1="1" y1="34" x2="899" y2="34" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="22" cy="17.5" r="5" fill="#ef4444"/>
  <circle cx="38" cy="17.5" r="5" fill="#f59e0b"/>
  <circle cx="54" cy="17.5" r="5" fill="#10b981"/>
  <text x="450" y="21.5" text-anchor="middle" fill="#94a3b8" font-family="Consolas, monospace" font-size="12">{title}</text>
  <text x="22" y="58" font-family="Consolas, monospace" font-size="12.5">
    <tspan fill="#10b981" font-weight="700">root@donmatteo</tspan><tspan fill="#64748b">:</tspan><tspan fill="{t['secondary']}">~</tspan><tspan fill="#e2e8f0">$ {cmd}</tspan>
  </text>
  {"".join(rows)}
  <text x="22" y="{last_y}" font-family="Consolas, monospace" font-size="12.5" fill="#10b981">root@donmatteo:~$ <tspan class="cur" fill="{t['primary']}">█</tspan></text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_bento_card(filename, tag, title, line1, line2, cta, accent_color, t):
    out_path = os.path.join("assets", filename)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="168" viewBox="0 0 440 168" fill="none">
  <style>
    @keyframes dotBlink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes cardScan {{ 0% {{ transform: translateX(-140px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .dot {{ animation: dotBlink 2.0s ease-in-out infinite; }}
    .cscan {{ animation: cardScan 4.8s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="cg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(405 18) rotate(135) scale(220 155)">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="0.26"/><stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cs" x1="0" y1="0" x2="140" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="0"/><stop offset="50%" stop-color="{accent_color}" stop-opacity="1"/><stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="bClip"><rect width="440" height="168" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#bClip)">
    <rect width="440" height="168" fill="{t['card_bg']}"/>
    <rect width="440" height="168" fill="url(#cg)"/>
    <rect class="cscan" x="0" y="0" width="140" height="2.5" fill="url(#cs)"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="166.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <path d="M 14 25 L 14 14 L 25 14" stroke="{accent_color}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
  <path d="M 415 154 L 426 154 L 426 143" stroke="{accent_color}" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
  <rect x="22" y="20" width="215" height="22" rx="11" fill="{accent_color}" fill-opacity="0.14" stroke="{accent_color}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="dot" cx="35" cy="31" r="3.5" fill="{accent_color}"/>
  <text x="134" y="34.5" text-anchor="middle" fill="{accent_color}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.5">{html.escape(tag)}</text>
  <text x="22" y="71" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800">{html.escape(title)}</text>
  <text x="22" y="98" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(line1)}</text>
  <text x="22" y="117" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(line2)}</text>
  <text x="22" y="147" fill="{accent_color}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="700">{html.escape(cta)}</text>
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
    desc_lines = textwrap.wrap(desc_raw, width=48)[:2]
    l1 = html.escape(desc_lines[0]) if len(desc_lines) > 0 else ""
    l2 = html.escape(desc_lines[1]) if len(desc_lines) > 1 else ""
    cta = I18N[lang]["open_cta"]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="162" viewBox="0 0 440 162" fill="none">
  <style>
    @keyframes glowPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes pScan {{ 0% {{ transform: translateX(-120px); opacity: 0; }} 20% {{ opacity: 0.85; }} 80% {{ opacity: 0.85; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .pdot {{ animation: glowPulse 2.2s ease-in-out infinite {delay}s; }}
    .pscan {{ animation: pScan 5.2s linear infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="pg{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(410 15) rotate(135) scale(200 140)">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.22"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="psg{idx}" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="pClip{idx}"><rect width="440" height="162" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#pClip{idx})">
    <rect width="440" height="162" fill="{t['card_bg']}"/>
    <rect width="440" height="162" fill="url(#pg{idx})"/>
    <rect class="pscan" x="0" y="0" width="120" height="2" fill="url(#psg{idx})"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="160.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="24" width="3.5" height="114" rx="1.75" fill="{col}"/>
  <text x="20" y="31" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{scope}</text>
  <rect x="292" y="16" width="130" height="21" rx="10.5" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="pdot" cx="304" cy="26.5" r="3" fill="{col}"/>
  <text x="362" y="30" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.5" font-weight="700">{access}</text>
  <text x="20" y="62" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18" font-weight="800">{name}</text>
  <text x="20" y="92" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{l1}</text>
  <text x="20" y="111" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{l2}</text>
  <text x="420" y="144" text-anchor="end" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700" opacity="0.9">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return filename


def generate_footer_svg(t: dict, lang: str):
    out_path = f"assets/footer_{lang}.svg"
    txt = I18N[lang]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="72" viewBox="0 0 900 72" fill="none">
  <defs>
    <linearGradient id="fGrad" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
  </defs>
  <rect width="900" height="72" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="898.5" height="70.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="250" y="0" width="400" height="2.5" rx="1.25" fill="url(#fGrad)"/>
  <text x="450" y="33" text-anchor="middle" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="700">{txt['footer_top']}</text>
  <text x="450" y="53" text-anchor="middle" fill="#64748b" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{txt['footer_sub']}</text>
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
            f'<rect x="22" y="{y - 11}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="40" y="{y}" fill="#cbd5e1" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(label)}</text>'
            f'<text x="418" y="{y}" text-anchor="end" fill="#f8fafc" font-family="Consolas, monospace" font-size="14.5" font-weight="700">{html.escape(val)}</text>'
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="205" viewBox="0 0 440 205" fill="none">
  <defs><linearGradient id="topLineS" x1="0" y1="0" x2="440" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="{t['primary']}"/><stop offset="100%" stop-color="{t['secondary']}"/></linearGradient></defs>
  <rect width="440" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="438.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="22" y="0" width="130" height="3" rx="1.5" fill="url(#topLineS)"/>
  <text x="22" y="38" fill="{t['primary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="800">{txt['stats_title']}</text>
  <line x1="22" y1="52" x2="418" y2="52" stroke="{t['border']}" stroke-width="1"/>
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
    bar_x, bar_w, cur_x = 22, 396, 22
    bar_segments = []
    for idx, (lg, cnt) in enumerate(top):
        seg_w = (bar_w - (cur_x - bar_x)) if idx == len(top) - 1 else round(bar_w * (cnt / total))
        bar_segments.append(f'<rect x="{cur_x}" y="64" width="{max(seg_w, 2)}" height="11" fill="{LANG_COLORS.get(lg, t["primary"])}"/>')
        cur_x += seg_w

    rows_svg = []
    for i, (lg, cnt) in enumerate(top):
        pct = round((cnt / total) * 100, 1)
        col = LANG_COLORS.get(lg, t["primary"])
        lx, ly = 22 + (i % 2) * 200, 106 + (i // 2) * 28
        rows_svg.append(
            f'<rect x="{lx}" y="{ly - 10}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="{lx + 16}" y="{ly}" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(lg)} <tspan fill="#94a3b8" font-family="Consolas, monospace">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="205" viewBox="0 0 440 205" fill="none">
  <style>@keyframes growBar {{ 0% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(1); }} }} .barAnim {{ transform-origin: 22px 64px; animation: growBar 1.2s ease-out forwards; }}</style>
  <defs>
    <linearGradient id="topLineL" x1="0" y1="0" x2="440" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/></linearGradient>
    <clipPath id="barClip"><rect x="{bar_x}" y="64" width="{bar_w}" height="11" rx="5.5"/></clipPath>
  </defs>
  <rect width="440" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="438.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="22" y="0" width="130" height="3" rx="1.5" fill="url(#topLineL)"/>
  <text x="22" y="38" fill="{t['secondary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="800">{txt['langs_title']}</text>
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


def format_date(iso_str: str, lang: str) -> str:
    if not iso_str or len(iso_str) < 10:
        return "—"
    y, m, d = iso_str[:4], iso_str[5:7], iso_str[8:10]
    return f"{d}.{m}.{y}" if lang == "ru" else f"{y}-{m}-{d}"


def build_top_buttons(links: dict, display: dict, t: dict, lang: str) -> str:
    items = [
        ("globe", links.get(f"cabinet_label_{lang}", "Личный кабинет"), links.get("cabinet_url", "#"), t["primary"]),
        ("bot", links.get(f"bot_label_{lang}", "Telegram-Магазин"), links.get("bot_url", "#"), "#10b981"),
    ]
    if display.get("show_web_vpn", True):
        items.append(("shield", links.get(f"web_label_{lang}", "Веб-кабинет VPN"), links.get("web_url", "#"), "#38bdf8"))
    items.extend([
        ("group", links.get(f"group_label_{lang}", "Группа Telegram"), links.get("group_url", "#"), t["secondary"]),
        ("repo", links.get(f"repos_label_{lang}", "Все репозитории"), links.get("repos_url", "#"), t["accent"]),
    ])
    w = "195" if len(items) <= 4 else "160"
    html_btns = []
    for idx, (icon, label, url, col) in enumerate(items):
        fname = generate_top_button_svg(idx, icon, label, col, t, lang)
        html_btns.append(f'  <a href="{html.escape(url)}"><img src="./assets/{fname}" width="{w}" alt="{html.escape(label)}" /></a>')
    return '<div align="center">\n' + "\n".join(html_btns) + "\n</div>"


def build_nav(display: dict, lang: str) -> str:
    txt = I18N[lang]
    nav_items = []
    for key, nav_key in [
        ("showcase_cards", "nav_cards"), ("architecture", "nav_arch"),
        ("own_projects", "nav_own"), ("shop_private", "nav_private"),
        ("forks", "nav_forks"), ("archive", "nav_archive"),
        ("terminal_log", "nav_term"), ("telemetry", "nav_telemetry"),
    ]:
        if display.get(key, True):
            label, anchor = txt[nav_key]
            nav_items.append(f"[**`{label}`**]({anchor})")
    if not nav_items:
        return ""
    return '<div align="center">\n\n' + " &nbsp;•&nbsp; ".join(nav_items) + "\n\n</div>"


def divider_block(lang: str) -> str:
    _, top_anchor = I18N[lang]["nav_cards"]
    return f'<br>\n<div align="center"><a href="{top_anchor}"><img src="./assets/divider.svg" width="100%" alt="" /></a></div>\n'


def build_showcase_cards(links: dict, counts: dict, t: dict, lang: str) -> str:
    txt = I18N[lang]
    if lang == "ru":
        cards = [
            (f"card_shop_{lang}.svg", "МАГАЗИН И КАБИНЕТ", "Магазин, Telegram-бот и портал", "Автовыдача подписок, управление устройствами", "и тарифами в единой экосистеме DonMatteo.", "ОТКРЫТЬ ЛИЧНЫЙ КАБИНЕТ ↗", t["primary"]),
            (f"card_own_{lang}.svg", f"ПРИВАТНОЕ ЯДРО • {counts['private']}", "Закрытое ядро (Go / Python / Shell)", "Глубоко переработанный форк бота и кабинета", "Bedolaga, автоустановщики Remnawave и нод.", "СМОТРЕТЬ МОДУЛИ ↓", "#10b981"),
            (f"card_forks_{lang}.svg", f"ДОРАБОТАННЫЕ ФОРКИ • {counts['forks']}", "Форки (Remnawave и VPN)", "Только те форки, в которые вносились правки —", "все нетронутые копии убраны с витрины.", "ОТКРЫТЬ ФОРКИ ↓", t["secondary"]),
            (f"card_archive_{lang}.svg", "СООБЩЕСТВО И АРХИВ", "Сообщество Telegram и Архив", "Архивные проекты аккуратно сгруппированы,", "а свежие релизы и новости — в Telegram.", "ОТКРЫТЬ ГРУППУ TELEGRAM ↗", t["accent"]),
        ]
    else:
        cards = [
            (f"card_shop_{lang}.svg", "SHOP & PORTAL", "Shop, Telegram Bot & Portal", "Automated subscriptions, device management,", "and plans inside the DonMatteo ecosystem.", "OPEN CLIENT PORTAL ↗", t["primary"]),
            (f"card_own_{lang}.svg", f"PRIVATE CORE • {counts['private']}", "Private Core (Go / Python / Shell)", "Heavily reworked fork of Bedolaga bot & web,", "plus custom Remnawave panel & node installers.", "VIEW MODULES ↓", "#10b981"),
            (f"card_forks_{lang}.svg", f"EDITED FORKS • {counts['forks']}", "Customized Forks (Remnawave / VPN)", "Only forks with real modifications are shown —", "untouched copies are hidden from showcase.", "VIEW FORKS ↓", t["secondary"]),
            (f"card_archive_{lang}.svg", "COMMUNITY & ARCHIVE", "Telegram Community & Archive", "Deprecated projects are neatly collapsed,", "while updates and releases live in Telegram.", "OPEN TELEGRAM GROUP ↗", t["accent"]),
        ]
    for c in cards:
        generate_bento_card(*c, t)

    cabinet_url = html.escape(links.get("cabinet_url", "#"))
    group_url = html.escape(links.get("group_url", "#"))
    _, anc_priv = txt["nav_private"]
    _, anc_fork = txt["nav_forks"]

    return f"""{divider_block(lang)}
{txt['sec_cards']}

<div align="center">
  <a href="{cabinet_url}"><img src="./assets/card_shop_{lang}.svg" width="405" alt="" /></a>
  <a href="{anc_priv}"><img src="./assets/card_own_{lang}.svg" width="405" alt="" /></a>
  <a href="{anc_fork}"><img src="./assets/card_forks_{lang}.svg" width="405" alt="" /></a>
  <a href="{group_url}"><img src="./assets/card_archive_{lang}.svg" width="405" alt="" /></a>
</div>"""


def resolve_repo_url(slug: str, links: dict) -> str:
    if slug.lower() == OWNER.lower():
        return links.get("cabinet_url", "https://reshala-app-portal.ru/")
    return f"https://github.com/{OWNER}/{slug}"


def build_repo_section(sec_key, emoji, items, repos, links, auto_archive_bucket, lang, is_fork=False, keep_archived=False):
    txt = I18N[lang]
    title, subtitle = txt[sec_key]
    rows = [
        f"| {txt['th_project']} | {txt['th_desc']} | {txt['th_metrics']} | {txt['th_status']} |",
        "| :--- | :--- | :---: | :---: |",
    ]
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        meta = repos.get(slug.lower(), {})
        tags = item.get("tags", [])
        stack = item.get("stack") or meta.get("language") or "Shell"
        meta_line = f"`{stack}`" + (f" • {' • '.join(tags)}" if tags else "")
        is_archived = bool(meta.get("archived"))

        if is_archived:
            auto_archive_bucket.append({
                "repo": slug,
                "scope_ru": " • ".join(tags) or "Свой проект",
                "scope_en": " • ".join(tags) or "Own Project",
                "note_ru": item.get("desc_ru") or item.get("desc") or meta.get("description") or "Архивирован на GitHub",
                "note_en": item.get("desc_en") or item.get("desc") or meta.get("description") or "Archived on GitHub",
            })
            if not keep_archived:
                continue

        repo_url = html.escape(resolve_repo_url(slug, links))
        desc = item.get(f"desc_{lang}") or item.get("desc") or meta.get("description") or "—"
        metrics = f"`★ {meta.get('stargazers_count', 0)}` `🍴 {meta.get('forks_count', 0)}`"
        upd = format_date(meta.get("pushed_at", ""), lang)
        b_key = "archived" if is_archived else ("fork" if is_fork else "active")
        badge = f'<a href="{repo_url}"><img src="./assets/badge_{b_key}_{lang}.svg" width="88" alt="{b_key}" /></a>'

        proj_cell = f"**[{slug}]({repo_url})**<br><sub>{meta_line}</sub>"
        metrics_cell = f"{metrics}<br><sub>`{upd}`</sub>"
        rows.append(f"| {proj_cell} | {desc} | {metrics_cell} | {badge} |")

    return f"""{divider_block(lang)}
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
        cards_html.append(f'  <a href="{target_url}"><img src="./assets/{fname}" width="405" alt="{html.escape(item["name"])}" /></a>')

    return f"""{divider_block(lang)}
### ⚡ {title}

> {subtitle}

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_archive_section(items, repos, links: dict, lang: str):
    txt = I18N[lang]
    rows = [
        f"| {txt['th_project']} | {txt['th_note']} | {txt['th_metrics']} | {txt['th_status']} |",
        "| :--- | :--- | :---: | :---: |",
    ]
    seen = set()
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        if slug.lower() in seen:
            continue
        seen.add(slug.lower())
        meta = repos.get(slug.lower(), {})
        repo_url = html.escape(resolve_repo_url(slug, links))
        scope = item.get(f"scope_{lang}") or item.get("scope", "Legacy")
        note = item.get(f"note_{lang}") or item.get("note") or meta.get("description") or "—"
        metrics = f"`★ {meta.get('stargazers_count', 0)}` `🍴 {meta.get('forks_count', 0)}`"
        badge = f'<a href="{repo_url}"><img src="./assets/badge_archived_{lang}.svg" width="88" alt="archive" /></a>'
        proj_cell = f"**[{slug}]({repo_url})**<br><sub>{scope}</sub>"
        rows.append(f"| {proj_cell} | {note} | {metrics} | {badge} |")

    return f"""{divider_block(lang)}
{txt['sec_archive']}

<details>
<summary><b>{txt['archive_summary']}</b></summary>
<br>

{chr(10).join(rows)}

</details>"""


def build_telemetry_section(tech_stack: str, lang: str):
    txt = I18N[lang]
    _, tel_anchor = txt["nav_telemetry"]
    return f"""{divider_block(lang)}
{txt['sec_telemetry']}

<div align="center">

<a href="{tel_anchor}"><img src="./assets/stats_{lang}.svg" width="405" alt="Stats" /></a>
<a href="{tel_anchor}"><img src="./assets/langs_{lang}.svg" width="405" alt="Languages" /></a>

<br><br>

<a href="{tel_anchor}"><img src="./assets/snake.svg" width="100%" alt="Contribution Snake" /></a>

<br><br>

<a href="{tel_anchor}"><img src="https://skillicons.dev/icons?i={tech_stack}&theme=dark" alt="Tech Stack" /></a>

</div>"""


def render_page(cfg, profile, repos, counts, status_res, log_entries, t, lang: str) -> str:
    txt = I18N[lang]
    display = cfg.get("display", {})
    links = cfg.get("links", {})
    ann_cfg = cfg.get("announcement", {})
    cabinet_url = html.escape(links.get("cabinet_url", "https://reshala-app-portal.ru/"))
    repos_url = html.escape(links.get("repos_url", f"https://github.com/{OWNER}?tab=repositories"))
    tech_stack = cfg.get("tech_stack", "go,python,ts,js,bash,linux,docker,nginx,html,css,git,github")

    generate_hero_svg(cfg.get("hero", {}), counts, t, lang)
    generate_status_badges(t, lang)
    generate_stats_svg(profile, repos, t, lang)
    generate_langs_svg(repos, t, lang)
    generate_footer_svg(t, lang)

    auto_archived = []
    parts = [
        f'<div align="center">\n  <a href="{cabinet_url}"><img src="./assets/hero_{lang}.svg" width="100%" alt="DonMatteo Eco System" /></a>\n</div>',
    ]

    if ann_cfg.get("enabled", False):
        generate_announcement_svg(ann_cfg, t, lang)
        ann_url = html.escape(ann_cfg.get("url") or cabinet_url)
        parts.append(f'<div align="center">\n  <a href="{ann_url}"><img src="./assets/news_{lang}.svg" width="100%" alt="Announcement" /></a>\n</div>')

    if display.get("live_status", True) and status_res:
        generate_live_status_svg(status_res, t, lang)
        parts.append(f'<div align="center">\n  <a href="{cabinet_url}"><img src="./assets/status_{lang}.svg" width="100%" alt="Service Status" /></a>\n</div>')

    if display.get("top_buttons", True):
        parts.append(build_top_buttons(links, display, t, lang))

    nav = build_nav(display, lang)
    if nav:
        parts.append(nav)

    if display.get("showcase_cards", True):
        parts.append(build_showcase_cards(links, counts, t, lang))

    if display.get("architecture", True):
        generate_architecture_svg(t, lang)
        parts.append(
            f"{divider_block(lang)}\n{txt['sec_arch']}\n\n"
            f'<div align="center">\n  <a href="{cabinet_url}"><img src="./assets/arch_{lang}.svg" width="100%" alt="Architecture" /></a>\n</div>'
        )

    if display.get("own_projects", True) and cfg.get("own_projects"):
        parts.append(build_repo_section("sec_own", "🚀", cfg["own_projects"], repos, links, auto_archived, lang, is_fork=False, keep_archived=True))

    if display.get("shop_private", True) and cfg.get("shop_private"):
        parts.append(build_shop_private_section(cfg["shop_private"], links, t, lang))

    if display.get("forks", True) and cfg.get("forks"):
        parts.append(build_repo_section("sec_forks", "🍴", cfg["forks"], repos, links, auto_archived, lang, is_fork=True, keep_archived=False))

    if display.get("archive", True):
        parts.append(build_archive_section(list(cfg.get("archive", [])) + auto_archived, repos, links, lang))

    if display.get("terminal_log", True) and log_entries:
        generate_terminal_svg(log_entries, t, lang)
        parts.append(
            f"{divider_block(lang)}\n{txt['sec_term']}\n\n"
            f'<div align="center">\n  <a href="{repos_url}"><img src="./assets/terminal_{lang}.svg" width="100%" alt="Activity Log" /></a>\n</div>'
        )

    if display.get("telemetry", True):
        parts.append(build_telemetry_section(tech_stack, lang))

    parts.append(f'<br>\n\n<div align="center">\n  <a href="{cabinet_url}"><img src="./assets/footer_{lang}.svg" width="100%" alt="Footer" /></a>\n</div>\n')
    return "\n\n".join(parts)


def main():
    os.makedirs("assets", exist_ok=True)
    for old_svg in glob.glob("assets/*.svg"):
        if os.path.basename(old_svg) != "snake.svg":
            os.remove(old_svg)

    with open("catalog.yml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    t = THEMES.get(cfg.get("theme", "cyber"), THEMES["cyber"])
    profile = fetch_user_profile()
    repos = fetch_repos()
    status_res = check_services(cfg.get("status_checks", [])) if cfg.get("display", {}).get("live_status", True) else []
    log_entries = fetch_activity_log(repos, limit=5) if cfg.get("display", {}).get("terminal_log", True) else []

    counts = {
        "own": len(cfg.get("own_projects", [])),
        "private": len(cfg.get("shop_private", [])),
        "forks": len(cfg.get("forks", [])),
        "stars": sum(r.get("stargazers_count", 0) for r in repos.values()),
    }

    generate_divider_svg(t, "assets/divider.svg")
    generate_lang_bar_svg(t, "ru")
    generate_lang_bar_svg(t, "en")

    ru_content = render_page(cfg, profile, repos, counts, status_res, log_entries, t, "ru")
    en_content = render_page(cfg, profile, repos, counts, status_res, log_entries, t, "en")

    full_readme = f"""<details open>
<summary><picture><source srcset="./assets/lang_ru.svg" /><img src="./assets/lang_ru.svg" width="94%" align="absmiddle" alt="Русская версия" /></picture></summary>
<br>

{ru_content}

</details>

<br>

<details>
<summary><picture><source srcset="./assets/lang_en.svg" /><img src="./assets/lang_en.svg" width="94%" align="absmiddle" alt="English version" /></picture></summary>
<br>

{en_content}

</details>"""

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(full_readme)


if __name__ == "__main__":
    main()
