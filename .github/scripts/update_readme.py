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
PRIVATE_TOKEN = os.getenv("PRIVATE_STATS_TOKEN", "")

THEMES = {
    "cyber": {
        "dark": {
            "primary": "#38bdf8", "secondary": "#818cf8", "accent": "#c084fc",
            "bg1": "#060913", "bg2": "#0f172a", "card_bg": "#0b1120", "sub_bg": "#0f172a",
            "border": "#1e293b", "text_main": "#f8fafc", "text_body": "#cbd5e1",
            "text_sub": "#94a3b8", "text_muted": "#64748b", "green": "#10b981", "red": "#ef4444",
            "cube_top": "#38bdf8", "cube_left": "#0284c7", "cube_right": "#1e3a8a",
            "grid_op": "0.65", "glow_op": "0.26",
        },
        "light": {
            "primary": "#0284c7", "secondary": "#4f46e5", "accent": "#9333ea",
            "bg1": "#f8fafc", "bg2": "#eef2ff", "card_bg": "#ffffff", "sub_bg": "#f1f5f9",
            "border": "#cbd5e1", "text_main": "#0f172a", "text_body": "#334155",
            "text_sub": "#475569", "text_muted": "#64748b", "green": "#059669", "red": "#dc2626",
            "cube_top": "#38bdf8", "cube_left": "#0284c7", "cube_right": "#1d4ed8",
            "grid_op": "0.45", "glow_op": "0.14",
        },
    },
    "emerald": {
        "dark": {
            "primary": "#34d399", "secondary": "#10b981", "accent": "#a3e635",
            "bg1": "#050d0a", "bg2": "#0b1f17", "card_bg": "#081510", "sub_bg": "#0d241b",
            "border": "#143326", "text_main": "#f8fafc", "text_body": "#cbd5e1",
            "text_sub": "#94a3b8", "text_muted": "#64748b", "green": "#10b981", "red": "#ef4444",
            "cube_top": "#4ade80", "cube_left": "#16a34a", "cube_right": "#14532d",
            "grid_op": "0.65", "glow_op": "0.26",
        },
        "light": {
            "primary": "#059669", "secondary": "#047857", "accent": "#65a30d",
            "bg1": "#f0fdf4", "bg2": "#ecfdf5", "card_bg": "#ffffff", "sub_bg": "#f0fdf4",
            "border": "#bbf7d0", "text_main": "#064e3b", "text_body": "#1e3a2f",
            "text_sub": "#3f6255", "text_muted": "#64748b", "green": "#059669", "red": "#dc2626",
            "cube_top": "#34d399", "cube_left": "#059669", "cube_right": "#065f46",
            "grid_op": "0.45", "glow_op": "0.14",
        },
    },
    "crimson": {
        "dark": {
            "primary": "#fb7185", "secondary": "#f97316", "accent": "#facc15",
            "bg1": "#11070a", "bg2": "#240d14", "card_bg": "#160a0e", "sub_bg": "#241017",
            "border": "#3b1722", "text_main": "#f8fafc", "text_body": "#cbd5e1",
            "text_sub": "#94a3b8", "text_muted": "#64748b", "green": "#10b981", "red": "#ef4444",
            "cube_top": "#fb7185", "cube_left": "#e11d48", "cube_right": "#881337",
            "grid_op": "0.65", "glow_op": "0.26",
        },
        "light": {
            "primary": "#e11d48", "secondary": "#ea580c", "accent": "#d97706",
            "bg1": "#fff1f2", "bg2": "#fff7ed", "card_bg": "#ffffff", "sub_bg": "#fff1f2",
            "border": "#fecdd3", "text_main": "#4c0519", "text_body": "#4a1d28",
            "text_sub": "#6b3744", "text_muted": "#64748b", "green": "#059669", "red": "#dc2626",
            "cube_top": "#fb7185", "cube_left": "#e11d48", "cube_right": "#9f1239",
            "grid_op": "0.45", "glow_op": "0.14",
        },
    },
}

LANG_COLORS = {
    "Python": "#3572A5", "Shell": "#22c55e", "Bash": "#22c55e", "HTML": "#e34c26", "HTML5": "#e34c26",
    "CSS": "#6366f1", "CSS3": "#6366f1", "JavaScript": "#eab308", "TypeScript": "#3178c6",
    "Go": "#00ADD8", "Dockerfile": "#2496ed", "Docker": "#2496ed", "Nginx": "#009639",
    "Linux": "#f59e0b", "PostgreSQL": "#336791", "Redis": "#dc382d", "Git": "#f05032",
    "GitHub": "#8b5cf6", "Remnawave": "#38bdf8", "Xray": "#a855f7",
}

TECH_ALIASES = {
    "go": "Go", "python": "Python", "py": "Python", "ts": "TypeScript", "typescript": "TypeScript",
    "js": "JavaScript", "javascript": "JavaScript", "bash": "Bash", "shell": "Shell",
    "linux": "Linux", "docker": "Docker", "nginx": "Nginx", "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL", "redis": "Redis", "html": "HTML5", "css": "CSS3",
    "git": "Git", "github": "GitHub", "remnawave": "Remnawave", "xray": "Xray",
}

I18N = {
    "ru": {
        "nav_cards": ("🧩 Направления", "#-направления-экосистемы"),
        "nav_arch": ("🔗 Архитектура", "#-архитектура-экосистемы"),
        "nav_own": ("🚀 Проекты", "#-свои-публичные-проекты"),
        "nav_private": ("⚡ Ядро", "#-приватное-ядро-экосистемы"),
        "nav_faq": ("❓ FAQ", "#-быстрый-старт-и-faq"),
        "nav_forks": ("🍴 Форки", "#-доработанные-форки"),
        "nav_archive": ("📦 Архив", "#-архив-и-неподдерживаемые-проекты"),
        "nav_term": ("💻 Лог", "#-лента-активности"),
        "nav_telemetry": ("📊 Статистика", "#-статистика-и-стек"),
        "sec_cards": "### 🧩 Направления экосистемы",
        "sec_arch": "### 🔗 Архитектура экосистемы",
        "sec_own": ("Свои публичные проекты", "Авторские открытые репозитории (архивные помечаются автоматически, сортировка по активности и ★):"),
        "sec_private": ("Приватное ядро экосистемы", "Закрытые и коммерческие модули, работающие внутри магазина, бота, панели и серверов:"),
        "sec_faq": "### ❓ Быстрый старт и FAQ",
        "sec_forks": ("Доработанные форки", "Только те форки, в которые вносились изменения (сортировка по активности и ★):"),
        "sec_archive": "### 📦 Архив и неподдерживаемые проекты",
        "archive_summary": "🗂️ Развернуть список архивных и неподдерживаемых репозиториев",
        "sec_term": "### 💻 Лента активности",
        "sec_telemetry": "### 📊 Статистика и стек",
        "badge_active": "АКТИВЕН", "badge_fork": "ФОРК", "badge_archived": "АРХИВ",
        "open_cta": "ОТКРЫТЬ ↗",
        "stats_title": "СТАТИСТИКА ПРОФИЛЯ",
        "langs_title": "ОСНОВНЫЕ ЯЗЫКИ",
        "langs_core_sub": "публичные + приватное ядро",
        "langs_pub_sub": "по публичным репозиториям",
        "stack_title": "ТЕХНОЛОГИЧЕСКИЙ СТЕК ЭКОСИСТЕМЫ",
        "m_stars": "Всего звёзд (Stars)", "m_forks": "Всего форков (Forks)",
        "m_repos": "Публичных репозиториев", "m_followers": "Подписчиков",
        "footer_top": "DonMatteo Eco System  •  Центральный портал GitHub",
        "footer_sub": "АВТООБНОВЛЕНИЕ ИЗ catalog.yml  •  GITHUB ACTIONS",
    },
    "en": {
        "nav_cards": ("🧩 Ecosystem", "#-ecosystem-overview"),
        "nav_arch": ("🔗 Architecture", "#-ecosystem-architecture"),
        "nav_own": ("🚀 Projects", "#-own-public-projects"),
        "nav_private": ("⚡ Core", "#-private-ecosystem-core"),
        "nav_faq": ("❓ FAQ", "#-quick-start--faq"),
        "nav_forks": ("🍴 Forks", "#-customized-forks"),
        "nav_archive": ("📦 Archive", "#-archive--deprecated"),
        "nav_term": ("💻 Log", "#-activity-log"),
        "nav_telemetry": ("📊 Telemetry", "#-telemetry--tech-stack"),
        "sec_cards": "### 🧩 Ecosystem Overview",
        "sec_arch": "### 🔗 Ecosystem Architecture",
        "sec_own": ("Own Public Projects", "Original public repositories (archived ones are tagged automatically, sorted by activity & ★):"),
        "sec_private": ("Private Ecosystem Core", "Closed-source & commercial modules powering the shop, bot, panel, and VPN servers:"),
        "sec_faq": "### ❓ Quick Start & FAQ",
        "sec_forks": ("Customized Forks", "Only forks with real modifications (sorted by activity & ★):"),
        "sec_archive": "### 📦 Archive & Deprecated",
        "archive_summary": "🗂️ Expand archived and unmaintained repositories",
        "sec_term": "### 💻 Activity Log",
        "sec_telemetry": "### 📊 Telemetry & Tech Stack",
        "badge_active": "ACTIVE", "badge_fork": "FORK", "badge_archived": "ARCHIVED",
        "open_cta": "OPEN ↗",
        "stats_title": "PROFILE TELEMETRY",
        "langs_title": "TOP LANGUAGES",
        "langs_core_sub": "public + private core",
        "langs_pub_sub": "public repositories",
        "stack_title": "ECOSYSTEM TECH STACK",
        "m_stars": "Total Stars", "m_forks": "Total Forks",
        "m_repos": "Public Repositories", "m_followers": "Followers",
        "footer_top": "DonMatteo Eco System  •  Centralized GitHub Hub",
        "footer_sub": "AUTO-SYNCED FROM catalog.yml  •  POWERED BY GITHUB ACTIONS",
    },
}


def picture_tag(base_name: str, width: str, alt: str = "", align: str = "") -> str:
    al = f' align="{align}"' if align else ""
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: light)" srcset="./assets/{base_name}_light.svg" />'
        f'<source media="(prefers-color-scheme: dark)" srcset="./assets/{base_name}_dark.svg" />'
        f'<img src="./assets/{base_name}_dark.svg" width="{width}"{al} alt="{html.escape(alt)}" />'
        f'</picture>'
    )


def api_get(url: str, token_override: str = ""):
    tok = token_override or TOKEN
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DonMatteo-HUD-Portal"}
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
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


def resolve_private_display_name(raw_name: str, shop_private: list) -> str:
    raw_low = (raw_name or "").lower()
    if not raw_low:
        return "DonMatteo Private Core"
    best_name, best_score = None, 0
    for item in shop_private or []:
        disp = item.get("name") or ""
        if not disp:
            continue
        score = 0
        for kw in item.get("match") or []:
            kw_low = str(kw).strip().lower()
            if not kw_low:
                continue
            if kw_low == raw_low:
                return disp
            if kw_low in raw_low:
                score += len(kw_low) * 2
        if score == 0:
            for w in disp.lower().replace("+", " ").replace("(", " ").replace(")", " ").split():
                if len(w) >= 4 and w not in ("donmatteo", "forks", "remnawave") and w in raw_low:
                    score += len(w)
        if score > best_score:
            best_score = score
            best_name = disp
    return best_name or "DonMatteo Private Core"


def fetch_activity_log(repos: dict, cfg: dict, limit: int = 5):
    shop_private = cfg.get("shop_private") or []
    manual_entries = []
    for m in cfg.get("manual_log") or []:
        manual_entries.append({
            "ts": "9999-99-99T00:00:00Z",
            "date": str(m.get("date", "--.--")),
            "repo": str(m.get("repo", "DonMatteo Private Core")),
            "msg_ru": str(m.get("msg_ru") or m.get("msg") or "обновление модуля"),
            "msg_en": str(m.get("msg_en") or m.get("msg") or "module updated"),
        })

    auto_entries = []
    print(f"[activity] PRIVATE_STATS_TOKEN set: {bool(PRIVATE_TOKEN)}")

    # 1. Приватные события и свежие пуши (названия берутся только из shop_private)
    if PRIVATE_TOKEN:
        try:
            events = api_get(f"https://api.github.com/users/{OWNER}/events?per_page=30", token_override=PRIVATE_TOKEN)
            priv_ev_cnt = 0
            for ev in events:
                if ev.get("public", True):
                    continue
                priv_ev_cnt += 1
                iso_ts = ev.get("created_at") or ""
                dt = iso_ts[:10]
                date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
                raw_name = (ev.get("repo", {}).get("name", "")).split("/")[-1]
                disp_name = resolve_private_display_name(raw_name, shop_private)
                etype = ev.get("type", "")
                if etype == "PushEvent":
                    cnt = len((ev.get("payload") or {}).get("commits") or []) or 1
                    auto_entries.append({
                        "ts": iso_ts, "date": date_fmt, "repo": disp_name,
                        "msg_ru": f"обновлён модуль ({cnt} комм.)",
                        "msg_en": f"module updated ({cnt} commits)",
                    })
                elif etype == "ReleaseEvent":
                    auto_entries.append({
                        "ts": iso_ts, "date": date_fmt, "repo": disp_name,
                        "msg_ru": "выпущен новый релиз",
                        "msg_en": "published new release",
                    })
            print(f"[activity] private events fetched: {priv_ev_cnt}")
        except Exception as e:
            print(f"[activity] private events error: {type(e).__name__} {getattr(e, 'code', '')}")

        try:
            priv_repos = api_get(
                "https://api.github.com/user/repos?visibility=private&sort=pushed&per_page=30",
                token_override=PRIVATE_TOKEN,
            )
            print(f"[activity] private repos fetched: {len(priv_repos)}")
            for r in priv_repos:
                iso_ts = r.get("pushed_at") or ""
                if not iso_ts:
                    continue
                dt = iso_ts[:10]
                date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
                disp_name = resolve_private_display_name(r.get("name", ""), shop_private)
                auto_entries.append({
                    "ts": iso_ts, "date": date_fmt, "repo": disp_name,
                    "msg_ru": "обновление кодовой базы",
                    "msg_en": "codebase updated",
                })
        except Exception as e:
            print(f"[activity] private repos error: {type(e).__name__} {getattr(e, 'code', '')}")

    # 2. Публичные события (исключая сам DonMatteoVPN)
    try:
        events = api_get(f"https://api.github.com/users/{OWNER}/events/public?per_page=30")
        for ev in events:
            repo_full = ev.get("repo", {}).get("name", "")
            repo_name = repo_full.split("/")[-1] if repo_full else OWNER
            if repo_name.lower() == OWNER.lower():
                continue
            iso_ts = ev.get("created_at") or ""
            dt = iso_ts[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            etype = ev.get("type", "")
            payload = ev.get("payload", {})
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
            auto_entries.append({"ts": iso_ts, "date": date_fmt, "repo": repo_name, "msg_ru": msg, "msg_en": msg})
    except Exception:
        pass

    # Сортируем по дате (сначала свежие) и убираем дубли за один день по тому же модулю
    auto_entries.sort(key=lambda x: x["ts"], reverse=True)
    result = list(manual_entries)
    seen = {(e["date"], e["repo"].lower()) for e in result}
    for e in auto_entries:
        key = (e["date"], e["repo"].lower())
        if key in seen:
            continue
        seen.add(key)
        result.append(e)
        if len(result) >= limit:
            break

    # Фолбэк по публичным репам, если строк меньше limit
    if len(result) < limit:
        seen_repos = {e["repo"].lower() for e in result}
        for r in sorted(repos.values(), key=lambda x: x.get("pushed_at") or "", reverse=True):
            name = r["name"]
            if name.lower() == OWNER.lower() or name.lower() in seen_repos:
                continue
            dt = (r.get("pushed_at") or "")[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            lg = r.get("language") or "repo"
            result.append({
                "date": date_fmt, "repo": name,
                "msg_ru": f"синхронизировано ({lg}) • ★ {r.get('stargazers_count', 0)}",
                "msg_en": f"synced ({lg}) • ★ {r.get('stargazers_count', 0)}",
            })
            seen_repos.add(name.lower())
            if len(result) >= limit:
                break
    return result[:limit]


def check_services_and_history(checks_cfg: list, hist_path: str = "assets/uptime.json"):
    history = {}
    if os.path.exists(hist_path):
        try:
            with open(hist_path, "r", encoding="utf-8") as f:
                history = json.load(f) or {}
        except Exception:
            history = {}

    results = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for idx, item in enumerate(checks_cfg[:2]):
        url = item.get("url", "")
        sid = item.get("id") or f"svc_{idx}"
        ok, ms = False, 0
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
                ok, ms = False, 0

        bars = history.get(sid, [])
        if not isinstance(bars, list):
            bars = []
        bars.append({"ok": ok, "ms": ms, "ts": now_iso})
        bars = bars[-24:]
        history[sid] = bars

        ok_cnt = sum(1 for b in bars if b.get("ok"))
        uptime_pct = round((ok_cnt / len(bars)) * 100, 1) if bars else 100.0

        results.append({
            "id": sid,
            "name_ru": item.get("name_ru", "Сервис"),
            "name_en": item.get("name_en", "Service"),
            "ok": ok,
            "ms": ms,
            "uptime": uptime_pct,
            "bars": bars,
        })

    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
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


def generate_divider_svg(t: dict, mode: str):
    out_path = f"assets/divider_{mode}.svg"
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


def generate_lang_bar_svg(t: dict, lang: str, mode: str):
    out_path = f"assets/lang_{lang}_{mode}.svg"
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
    <radialGradient id="lg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(700 10) rotate(160) scale(340 120)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ls" x1="0" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="barClip"><rect width="760" height="58" rx="14"/></clipPath>
    <clipPath id="flagClip"><rect x="22" y="16" width="38" height="26" rx="4"/></clipPath>
  </defs>
  <g clip-path="url(#barClip)">
    <rect width="760" height="58" fill="{t['card_bg']}"/>
    <rect width="760" height="58" fill="url(#lg)"/>
    <rect class="lscan" x="0" y="0" width="180" height="2.5" fill="url(#ls)"/>
  </g>
  <rect x="0.75" y="0.75" width="758.5" height="56.5" rx="13.25" stroke="{col}" stroke-opacity="0.45" stroke-width="1.5"/>
  <rect x="0" y="12" width="4" height="34" rx="2" fill="{col}"/>
  <g clip-path="url(#flagClip)">{flag_svg}</g>
  <rect x="22.5" y="16.5" width="37" height="25" rx="3.5" stroke="{t['border']}" stroke-width="1"/>
  <text x="76" y="35" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800" letter-spacing="0.4">{title}</text>
  <text x="266" y="34.5" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{hint}</text>
  <rect x="530" y="14" width="210" height="30" rx="15" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.55" stroke-width="1.2"/>
  <circle class="lpulse" cx="547" cy="29" r="3.5" fill="{col}"/>
  <text x="642" y="33" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700" letter-spacing="0.4">{btn}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_hero_svg(hero_cfg: dict, counts: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/hero_{lang}_{mode}.svg"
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
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(750 205) rotate(-25) scale(360 190)">
      <stop offset="0%" stop-color="{t['secondary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['secondary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="neonBar" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="{t['grid_op']}"/>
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
    <circle class="pulse" cx="352" cy="42" r="4.5" fill="{t['green']}"/>
    <text x="458" y="46.5" text-anchor="middle" fill="{t['text_body']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12" font-weight="700" letter-spacing="1.2">{status}</text>
    <text x="450" y="122" text-anchor="middle" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="48" font-weight="900" letter-spacing="-0.8">{title}</text>
    <text x="450" y="158" text-anchor="middle" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16" font-weight="500">{subtitle}</text>
    <rect x="170" y="186" width="560" height="34" rx="17" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <rect x="170" y="186" width="560" height="2" rx="1" fill="url(#neonBar)" fill-opacity="0.7"/>
    <text x="450" y="208" text-anchor="middle" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="13.5" font-weight="700" letter-spacing="0.6">{html.escape(counters_line)}</text>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="253.5" rx="17.25" stroke="{t['border']}" stroke-width="1.5"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_announcement_svg(ann_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/news_{lang}_{mode}.svg"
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
      <stop offset="0%" stop-color="{col}" stop-opacity="0.16"/>
      <stop offset="50%" stop-color="{t['card_bg']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0.14"/>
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
  <rect x="16" y="14" width="106" height="26" rx="13" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>
  <circle class="np" cx="30" cy="27" r="3.5" fill="{col}"/>
  <text x="74" y="31" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="800" letter-spacing="0.7">{badge}</text>
  <text x="138" y="32" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="600">{text}</text>
  <text x="880" y="31.5" text-anchor="end" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="700">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_live_status_svg(results: list, t: dict, lang: str, mode: str):
    out_path = f"assets/status_{lang}_{mode}.svg"
    now_msk = datetime.now(timezone(timedelta(hours=3)))
    if lang == "ru":
        stamp = f"Проверено: {now_msk.strftime('%d.%m %H:%M')} МСК  •  24 замера"
        label_hdr = "ЖИВОЙ МОНИТОРИНГ И АПТАЙМ"
    else:
        stamp = f"Checked: {now_msk.strftime('%b %d, %H:%M')} UTC+3  •  24 checks"
        label_hdr = "LIVE UPTIME MONITOR"

    panels = []
    n = max(1, min(len(results), 2))
    panel_w = 860 if n == 1 else 422
    xs = [20] if n == 1 else [20, 458]

    for idx, r in enumerate(results[:2]):
        x = xs[idx]
        col = t["green"] if r["ok"] else t["red"]
        ping_txt = (f"{r['ms']} мс" if lang == "ru" else f"{r['ms']} ms") if r["ok"] else ("Офлайн" if lang == "ru" else "Offline")
        right_txt = f"{ping_txt}  •  {r['uptime']}%"
        nm = html.escape(r[f"name_{lang}"])

        bars_data = r.get("bars", [])
        total_slots = 24
        pad_slots = max(0, total_slots - len(bars_data))
        inner_w = panel_w - 28
        step = inner_w / total_slots
        bw = max(6, round(step - 4.5, 1))
        bar_svgs = []
        for s_idx in range(total_slots):
            bx = round(x + 14 + s_idx * step, 1)
            if s_idx < pad_slots:
                bcol, bop = t["border"], "0.55"
            else:
                entry = bars_data[s_idx - pad_slots]
                bcol, bop = (t["green"], "0.92") if entry.get("ok") else (t["red"], "0.95")
            bar_svgs.append(f'<rect x="{bx}" y="78" width="{bw}" height="20" rx="3" fill="{bcol}" fill-opacity="{bop}"/>')

        panels.append(
            f'<rect x="{x}" y="46" width="{panel_w}" height="62" rx="11" fill="{t["sub_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<circle class="sp" cx="{x + 16}" cy="63" r="4" fill="{col}"/>'
            f'<text x="{x + 28}" y="67.5" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13" font-weight="700">{nm}</text>'
            f'<text x="{x + panel_w - 14}" y="67.5" text-anchor="end" fill="{col}" font-family="Consolas, monospace" font-size="12" font-weight="700">{html.escape(right_txt)}</text>'
            + "".join(bar_svgs)
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="122" viewBox="0 0 900 122" fill="none">
  <style>
    @keyframes spPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .sp {{ animation: spPulse 2s ease-in-out infinite; }}
  </style>
  <rect width="900" height="122" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="898.5" height="120.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="14" width="3.5" height="24" rx="1.75" fill="{t['green']}"/>
  <text x="20" y="29" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="800" letter-spacing="0.8">{label_hdr}</text>
  <text x="880" y="29" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{html.escape(stamp)}</text>
  {"".join(panels)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_top_button_svg(idx: int, icon_type: str, label: str, accent: str, t: dict, lang: str, mode: str) -> str:
    base = f"btn_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    icons = {
        "globe": f'<circle cx="24" cy="23" r="8" stroke="{accent}" stroke-width="1.8"/><ellipse cx="24" cy="23" rx="3.8" ry="8" stroke="{accent}" stroke-width="1.5"/><line x1="16" y1="23" x2="32" y2="23" stroke="{accent}" stroke-width="1.5"/>',
        "bot": f'<path d="M16 23 L32 16 L28.5 30 L23.5 26 L20.5 28.5 L21 24.5 L28 19 L19.5 23.8 Z" fill="{accent}"/>',
        "shield": f'<path d="M24 14 L32 17.5 V23.5 C32 28 28.5 31 24 32.5 C19.5 31 16 28 16 23.5 V17.5 Z" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.18"/>',
        "group": f'<circle cx="21.5" cy="20" r="3" stroke="{accent}" stroke-width="1.7"/><circle cx="28" cy="21" r="2.3" stroke="{accent}" stroke-width="1.5"/><path d="M16 29.5 C16.5 26.2 19 25 21.5 25 C24 25 26.5 26.2 27 29.5" stroke="{accent}" stroke-width="1.7" stroke-linecap="round"/><path d="M26.5 25.5 C28.5 25.5 30.5 26.5 31.2 29.5" stroke="{accent}" stroke-width="1.5" stroke-linecap="round"/>',
        "repo": f'<rect x="16.5" y="16" width="15" height="14" rx="2.5" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.14"/><line x1="16.5" y1="21" x2="31.5" y2="21" stroke="{accent}" stroke-width="1.5"/>',
    }
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="210" height="46" viewBox="0 0 210 46" fill="none">
  <defs>
    <radialGradient id="bgb" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(26 23) scale(140 50)">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="210" height="46" rx="12" fill="{t['card_bg']}"/>
  <rect width="210" height="46" rx="12" fill="url(#bgb)"/>
  <rect x="0.75" y="0.75" width="208.5" height="44.5" rx="11.25" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>
  <rect x="20" y="0" width="54" height="2.2" rx="1.1" fill="{accent}"/>
  {icons.get(icon_type, icons['globe'])}
  <text x="44" y="28" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5" font-weight="700">{html.escape(label)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_architecture_svg(arch_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/arch_{lang}_{mode}.svg"
    raw_nodes = (arch_cfg or {}).get("nodes") or []
    palette_cycle = [t["primary"], t["green"], t["secondary"], t["accent"]]

    if raw_nodes:
        nodes = []
        for i, n in enumerate(raw_nodes[:4]):
            c_key = str(n.get("color") or "").strip()
            col = t.get(c_key, c_key) if c_key else palette_cycle[i % 4]
            nodes.append((
                str(n.get(f"tag_{lang}") or n.get("tag") or f"0{i + 1}"),
                str(n.get(f"title_{lang}") or n.get("title") or "Module"),
                str(n.get(f"sub1_{lang}") or n.get("sub1") or ""),
                str(n.get(f"sub2_{lang}") or n.get("sub2") or ""),
                col,
            ))
        foot = str((arch_cfg or {}).get(f"footer_{lang}") or (arch_cfg or {}).get("footer") or "")
    else:
        nodes = [
            ("01 • КЛИЕНТЫ", "Пользователи", "iOS • Android • ПК", "Подписка в 1 клик", t["primary"]),
            ("02 • ВИТРИНА", "Бот и Кабинет", "Bedolaga Fork (TS/Py)", "Оплаты • Тарифы", t["green"]),
            ("03 • ЯДРО", "Панель Remnawave", "Go + Shell Deploy", "API • Лимиты • Учёт", t["secondary"]),
            ("04 • СЕТЬ", "VPN-Ноды", "VLESS • Reality • XHTTP", "RU / EU / US кластер", t["accent"]),
        ]
        foot = "ПОЛНЫЙ ЦИКЛ АВТОМАТИЗАЦИИ ЭКОСИСТЕМЫ DONMATTEO" if lang == "ru" else "END-TO-END DONMATTEO ECOSYSTEM AUTOMATION"

    count = max(1, len(nodes))
    gap = 36
    bw = (852 - (count - 1) * gap) // count
    boxes = []
    connectors = ""

    for i, (tag, title, sub1, sub2, col) in enumerate(nodes):
        x = 24 + i * (bw + gap)
        boxes.append(
            f'<rect x="{x}" y="34" width="{bw}" height="130" rx="14" fill="{t["card_bg"]}" stroke="{col}" stroke-opacity="0.55" stroke-width="1.5"/>'
            f'<rect x="{x + 18}" y="34" width="60" height="2.8" rx="1.4" fill="{col}"/>'
            f'<text x="{x + 14}" y="58" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800" letter-spacing="0.6">{html.escape(tag)}</text>'
            f'<text x="{x + 14}" y="86" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16" font-weight="800">{html.escape(title)}</text>'
            f'<text x="{x + 14}" y="114" fill="{t["text_sub"]}" font-family="Consolas, monospace" font-size="11.5">{html.escape(sub1)}</text>'
            f'<text x="{x + 14}" y="136" fill="{t["text_body"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="11.5">{html.escape(sub2)}</text>'
            f'<circle class="ap{i}" cx="{x + bw - 18}" cy="54" r="3.5" fill="{col}"/>'
        )
        if i < count - 1:
            cx = x + bw
            connectors += (
                f'<line x1="{cx}" y1="99" x2="{cx + gap}" y2="99" stroke="{t["border"]}" stroke-width="2.5"/>'
                f'<line class="flow" x1="{cx}" y1="99" x2="{cx + gap}" y2="99" stroke="{t["primary"]}" stroke-width="2.5" stroke-dasharray="6 6"/>'
                f'<polygon points="{cx + gap},99 {cx + gap - 8},94 {cx + gap - 8},104" fill="{t["primary"]}"/>'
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
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['border']}" stroke-width="0.7" stroke-opacity="{t['grid_op']}"/>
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
  <text x="450" y="191" text-anchor="middle" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700" letter-spacing="0.8">{html.escape(foot)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_terminal_svg(entries: list, t: dict, lang: str, mode: str):
    out_path = f"assets/terminal_{lang}_{mode}.svg"
    cmd = "tail -n 5 /var/log/donmatteo_activity.log"
    title = "donmatteo@ecosystem: ~/activity"
    rows = []
    for idx, ev in enumerate(entries[:5]):
        y = 84 + idx * 24
        raw_msg = ev.get(f"msg_{lang}", "")
        max_len = max(24, 96 - len(ev["repo"]))
        clean_msg = raw_msg if len(raw_msg) <= max_len else raw_msg[:max_len - 3] + "..."
        rows.append(
            f'<text x="22" y="{y}" font-family="Consolas, JetBrains Mono, monospace" font-size="12.5">'
            f'<tspan fill="{t["text_muted"]}">[{html.escape(ev["date"])}]</tspan> '
            f'<tspan fill="{t["primary"]}" font-weight="700">{html.escape(ev["repo"])}</tspan> '
            f'<tspan fill="{t["text_muted"]}">→</tspan> '
            f'<tspan fill="{t["text_body"]}">{html.escape(clean_msg)}</tspan></text>'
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
  <text x="450" y="21.5" text-anchor="middle" fill="{t['text_sub']}" font-family="Consolas, monospace" font-size="12">{title}</text>
  <text x="22" y="58" font-family="Consolas, monospace" font-size="12.5">
    <tspan fill="{t['green']}" font-weight="700">root@donmatteo</tspan><tspan fill="{t['text_muted']}">:</tspan><tspan fill="{t['secondary']}">~</tspan><tspan fill="{t['text_main']}">$ {cmd}</tspan>
  </text>
  {"".join(rows)}
  <text x="22" y="{last_y}" font-family="Consolas, monospace" font-size="12.5" fill="{t['green']}">root@donmatteo:~$ <tspan class="cur" fill="{t['primary']}">█</tspan></text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_bento_card(base_name, tag, title, line1, line2, cta, accent_color, t, mode: str):
    out_path = f"assets/{base_name}_{mode}.svg"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="168" viewBox="0 0 440 168" fill="none">
  <style>
    @keyframes dotBlink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes cardScan {{ 0% {{ transform: translateX(-140px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .dot {{ animation: dotBlink 2.0s ease-in-out infinite; }}
    .cscan {{ animation: cardScan 4.8s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="cg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(405 18) rotate(135) scale(220 155)">
      <stop offset="0%" stop-color="{accent_color}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{accent_color}" stop-opacity="0"/>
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
  <text x="22" y="71" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800">{html.escape(title)}</text>
  <text x="22" y="98" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(line1)}</text>
  <text x="22" y="117" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(line2)}</text>
  <text x="22" y="147" fill="{accent_color}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="700">{html.escape(cta)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_repo_card(prefix: str, idx: int, slug: str, meta: dict, item: dict, t: dict, lang: str, mode: str, is_fork=False, is_archived=False) -> str:
    base = f"{prefix}_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    txt = I18N[lang]

    if is_archived:
        col, status_txt = t["text_muted"], txt["badge_archived"]
    elif is_fork:
        col, status_txt = t["secondary"], txt["badge_fork"]
    else:
        col, status_txt = t["green"], txt["badge_active"]

    tags = item.get("tags", [])
    stack = item.get("stack") or meta.get("language") or "Shell"
    scope_override = item.get(f"scope_{lang}") or item.get("scope")
    meta_str = scope_override if scope_override else (stack + (f" • {' • '.join(tags)}" if tags else ""))
    if len(meta_str) > 36:
        meta_str = meta_str[:33] + "..."

    desc_raw = item.get(f"desc_{lang}") or item.get(f"note_{lang}") or item.get("desc") or item.get("note") or meta.get("description") or "—"
    desc_lines = textwrap.wrap(desc_raw, width=48)[:2]
    l1 = html.escape(desc_lines[0]) if len(desc_lines) > 0 else ""
    l2 = html.escape(desc_lines[1]) if len(desc_lines) > 1 else ""

    stars = meta.get("stargazers_count", 0)
    forks = meta.get("forks_count", 0)
    upd = format_date(meta.get("pushed_at", ""), lang)
    metrics_str = f"★ {stars}   •   🍴 {forks}   •   {upd}"
    lang_dot = LANG_COLORS.get(stack.split("/")[0].strip(), col)
    delay = round((idx % 4) * 0.5, 1)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="162" viewBox="0 0 440 162" fill="none">
  <style>
    @keyframes rPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes rScan {{ 0% {{ transform: translateX(-120px); opacity: 0; }} 20% {{ opacity: 0.85; }} 80% {{ opacity: 0.85; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .rdot {{ animation: rPulse 2.2s ease-in-out infinite {delay}s; }}
    .rscan {{ animation: rScan 5.4s linear infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="rg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(410 15) rotate(135) scale(200 140)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rsg" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="rClip"><rect width="440" height="162" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#rClip)">
    <rect width="440" height="162" fill="{t['card_bg']}"/>
    <rect width="440" height="162" fill="url(#rg)"/>
    <rect class="rscan" x="0" y="0" width="120" height="2" fill="url(#rsg)"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="160.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="24" width="3.5" height="114" rx="1.75" fill="{col}"/>
  <circle cx="24" cy="27" r="4" fill="{lang_dot}"/>
  <text x="36" y="31" fill="{t['text_sub']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{html.escape(meta_str)}</text>
  <rect x="326" y="16" width="96" height="21" rx="10.5" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="rdot" cx="338" cy="26.5" r="3" fill="{col}"/>
  <text x="379" y="30" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.5" font-weight="800">{html.escape(status_txt)}</text>
  <text x="20" y="62" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18" font-weight="800">{html.escape(slug)}</text>
  <text x="20" y="91" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{l1}</text>
  <text x="20" y="110" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{l2}</text>
  <text x="20" y="144" fill="{t['text_muted']}" font-family="Consolas, monospace" font-size="11.5" font-weight="700">{html.escape(metrics_str)}</text>
  <text x="420" y="144" text-anchor="end" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{txt['open_cta']}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_private_card(idx: int, item: dict, t: dict, lang: str, mode: str) -> str:
    base = f"private_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    palette = [t["primary"], t["secondary"], t["accent"], t["green"]]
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
    <radialGradient id="pg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(410 15) rotate(135) scale(200 140)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="psg" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="pClip"><rect width="440" height="162" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#pClip)">
    <rect width="440" height="162" fill="{t['card_bg']}"/>
    <rect width="440" height="162" fill="url(#pg)"/>
    <rect class="pscan" x="0" y="0" width="120" height="2" fill="url(#psg)"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="160.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="24" width="3.5" height="114" rx="1.75" fill="{col}"/>
  <text x="20" y="31" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{scope}</text>
  <rect x="292" y="16" width="130" height="21" rx="10.5" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="pdot" cx="304" cy="26.5" r="3" fill="{col}"/>
  <text x="362" y="30" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.5" font-weight="700">{access}</text>
  <text x="20" y="62" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18" font-weight="800">{name}</text>
  <text x="20" y="92" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{l1}</text>
  <text x="20" y="111" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{l2}</text>
  <text x="420" y="144" text-anchor="end" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_tech_stack_svg(tech_cfg, t: dict, lang: str, mode: str):
    out_path = f"assets/stack_{lang}_{mode}.svg"
    if isinstance(tech_cfg, str):
        raw_items = [x.strip() for x in tech_cfg.split(",") if x.strip()]
    elif isinstance(tech_cfg, list):
        raw_items = [str(x).strip() for x in tech_cfg if str(x).strip()]
    else:
        raw_items = ["Go", "Python", "TypeScript", "Docker", "Nginx", "Remnawave"]

    items = [TECH_ALIASES.get(x.lower(), x) for x in raw_items]
    cols = 6
    rows = (len(items) + cols - 1) // cols
    h = 58 + rows * 44 + 14

    pills = []
    for i, name in enumerate(items):
        r, c = divmod(i, cols)
        px = 22 + c * 144
        py = 56 + r * 44
        dot_col = LANG_COLORS.get(name, t["primary"])
        pills.append(
            f'<rect x="{px}" y="{py}" width="134" height="34" rx="10" fill="{t["sub_bg"]}" stroke="{dot_col}" stroke-opacity="0.4" stroke-width="1.2"/>'
            f'<circle cx="{px + 16}" cy="{py + 17}" r="4" fill="{dot_col}"/>'
            f'<text x="{px + 28}" y="{py + 21.5}" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12.5" font-weight="700">{html.escape(name)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" fill="none">
  <defs>
    <linearGradient id="stTop" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
  </defs>
  <rect width="900" height="{h}" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="898.5" height="{h - 1.5}" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="22" y="0" width="180" height="3" rx="1.5" fill="url(#stTop)"/>
  <text x="22" y="34" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="13" font-weight="800" letter-spacing="0.8">{I18N[lang]['stack_title']}</text>
  {"".join(pills)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_stats_svg(profile, repos, t: dict, lang: str, mode: str):
    out_path = f"assets/stats_{lang}_{mode}.svg"
    txt = I18N[lang]
    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    total_forks = sum(r.get("forks_count", 0) for r in repos.values())
    public_repos = profile.get("public_repos", len(repos))
    followers = profile.get("followers", 0)
    metrics = [
        (txt["m_stars"], str(total_stars), "#eab308"),
        (txt["m_forks"], str(total_forks), t["primary"]),
        (txt["m_repos"], str(public_repos), t["green"]),
        (txt["m_followers"], str(followers), t["accent"]),
    ]
    rows = []
    for i, (label, val, col) in enumerate(metrics):
        y = 82 + i * 30
        rows.append(
            f'<rect x="22" y="{y - 11}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="40" y="{y}" fill="{t["text_body"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(label)}</text>'
            f'<text x="418" y="{y}" text-anchor="end" fill="{t["text_main"]}" font-family="Consolas, monospace" font-size="14.5" font-weight="700">{html.escape(val)}</text>'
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


def generate_langs_svg(repos, core_langs: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/langs_{lang}_{mode}.svg"
    txt = I18N[lang]
    use_core = bool(core_langs and isinstance(core_langs, dict))
    if use_core:
        counts = {str(k): float(v) for k, v in core_langs.items() if float(v) > 0}
        sub_label = txt["langs_core_sub"]
    else:
        counts = {}
        for r in repos.values():
            if r.get("fork") and r.get("stargazers_count", 0) == 0:
                continue
            lg = r.get("language")
            if lg:
                counts[lg] = counts.get(lg, 0) + 1
        if not counts:
            counts = {"Go": 3, "Python": 3, "Shell": 2, "TypeScript": 1}
        sub_label = txt["langs_pub_sub"]

    total = sum(counts.values())
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:6]
    bar_x, bar_w, cur_x = 22, 396, 22
    bar_segments = []
    for idx, (lg, cnt) in enumerate(top):
        seg_w = (bar_w - (cur_x - bar_x)) if idx == len(top) - 1 else round(bar_w * (cnt / total))
        bar_segments.append(f'<rect x="{cur_x}" y="68" width="{max(seg_w, 2)}" height="11" fill="{LANG_COLORS.get(lg, t["primary"])}"/>')
        cur_x += seg_w

    rows_svg = []
    for i, (lg, cnt) in enumerate(top):
        pct = round((cnt / total) * 100, 1)
        col = LANG_COLORS.get(lg, t["primary"])
        lx, ly = 22 + (i % 2) * 200, 110 + (i // 2) * 28
        rows_svg.append(
            f'<rect x="{lx}" y="{ly - 10}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="{lx + 16}" y="{ly}" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(lg)} <tspan fill="{t["text_sub"]}" font-family="Consolas, monospace">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="205" viewBox="0 0 440 205" fill="none">
  <style>@keyframes growBar {{ 0% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(1); }} }} .barAnim {{ transform-origin: 22px 68px; animation: growBar 1.2s ease-out forwards; }}</style>
  <defs>
    <linearGradient id="topLineL" x1="0" y1="0" x2="440" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/></linearGradient>
    <clipPath id="barClip"><rect x="{bar_x}" y="68" width="{bar_w}" height="11" rx="5.5"/></clipPath>
  </defs>
  <rect width="440" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="438.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="22" y="0" width="130" height="3" rx="1.5" fill="url(#topLineL)"/>
  <text x="22" y="38" fill="{t['secondary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="800">{txt['langs_title']}</text>
  <text x="418" y="37" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5">{html.escape(sub_label)}</text>
  <rect x="{bar_x}" y="68" width="{bar_w}" height="11" rx="5.5" fill="{t['border']}"/>
  <g clip-path="url(#barClip)"><g class="barAnim">{"".join(bar_segments)}</g></g>
  {"".join(rows_svg)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_footer_svg(t: dict, lang: str, mode: str):
    out_path = f"assets/footer_{lang}_{mode}.svg"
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
  <text x="450" y="33" text-anchor="middle" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="700">{txt['footer_top']}</text>
  <text x="450" y="53" text-anchor="middle" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{txt['footer_sub']}</text>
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


def resolve_repo_url(slug: str, links: dict) -> str:
    if slug.lower() == OWNER.lower():
        return links.get("cabinet_url", "https://reshala-app-portal.ru/")
    return f"https://github.com/{OWNER}/{slug}"


def build_top_buttons(links: dict, display: dict, theme_pair: dict, lang: str) -> str:
    items = [
        ("globe", links.get(f"cabinet_label_{lang}", "Личный кабинет"), links.get("cabinet_url", "#"), "primary"),
        ("bot", links.get(f"bot_label_{lang}", "Telegram-Магазин"), links.get("bot_url", "#"), "green"),
    ]
    if display.get("show_web_vpn", True):
        items.append(("shield", links.get(f"web_label_{lang}", "Веб-кабинет VPN"), links.get("web_url", "#"), "primary"))
    items.extend([
        ("group", links.get(f"group_label_{lang}", "Группа Telegram"), links.get("group_url", "#"), "secondary"),
        ("repo", links.get(f"repos_label_{lang}", "Все репозитории"), links.get("repos_url", "#"), "accent"),
    ])
    w = "195" if len(items) <= 4 else "160"
    html_btns = []
    for idx, (icon, label, url, col_key) in enumerate(items):
        for mode in ("dark", "light"):
            t = theme_pair[mode]
            base = generate_top_button_svg(idx, icon, label, t[col_key], t, lang, mode)
        html_btns.append(f'  <a href="{html.escape(url)}">{picture_tag(base, w, label)}</a>')
    return '<div align="center">\n' + "\n".join(html_btns) + "\n</div>"


def build_nav(display: dict, lang: str) -> str:
    txt = I18N[lang]
    nav_items = []
    for key, nav_key in [
        ("showcase_cards", "nav_cards"), ("architecture", "nav_arch"),
        ("own_projects", "nav_own"), ("shop_private", "nav_private"),
        ("faq", "nav_faq"), ("forks", "nav_forks"),
        ("archive", "nav_archive"), ("terminal_log", "nav_term"),
        ("telemetry", "nav_telemetry"),
    ]:
        if display.get(key, True):
            label, anchor = txt[nav_key]
            nav_items.append(f"[**`{label}`**]({anchor})")
    if not nav_items:
        return ""
    return '<div align="center">\n\n' + " &nbsp;•&nbsp; ".join(nav_items) + "\n\n</div>"


def divider_block(lang: str) -> str:
    _, top_anchor = I18N[lang]["nav_cards"]
    return f'<br>\n<div align="center"><a href="{top_anchor}">{picture_tag("divider", "100%")}</a></div>\n'


def build_showcase_cards(links: dict, counts: dict, theme_pair: dict, lang: str) -> str:
    txt = I18N[lang]
    for mode in ("dark", "light"):
        t = theme_pair[mode]
        if lang == "ru":
            cards = [
                (f"card_shop_{lang}", "МАГАЗИН И КАБИНЕТ", "Магазин, Telegram-бот и портал", "Автовыдача подписок, управление устройствами", "и тарифами в единой экосистеме DonMatteo.", "ОТКРЫТЬ ЛИЧНЫЙ КАБИНЕТ ↗", t["primary"]),
                (f"card_own_{lang}", f"ПРИВАТНОЕ ЯДРО • {counts['private']}", "Закрытое ядро (Go / Python / Shell)", "Глубоко переработанный форк бота и кабинета", "Bedolaga, автоустановщики Remnawave и нод.", "СМОТРЕТЬ МОДУЛИ ↓", t["green"]),
                (f"card_forks_{lang}", f"ДОРАБОТАННЫЕ ФОРКИ • {counts['forks']}", "Форки (Remnawave и VPN)", "Только те форки, в которые вносились правки —", "все нетронутые копии убраны с витрины.", "ОТКРЫТЬ ФОРКИ ↓", t["secondary"]),
                (f"card_archive_{lang}", "СООБЩЕСТВО И АРХИВ", "Сообщество Telegram и Архив", "Архивные проекты аккуратно сгруппированы,", "а свежие релизы и новости — в Telegram.", "ОТКРЫТЬ ГРУППУ TELEGRAM ↗", t["accent"]),
            ]
        else:
            cards = [
                (f"card_shop_{lang}", "SHOP & PORTAL", "Shop, Telegram Bot & Portal", "Automated subscriptions, device management,", "and plans inside the DonMatteo ecosystem.", "OPEN CLIENT PORTAL ↗", t["primary"]),
                (f"card_own_{lang}", f"PRIVATE CORE • {counts['private']}", "Private Core (Go / Python / Shell)", "Heavily reworked fork of Bedolaga bot & web,", "plus custom Remnawave panel & node installers.", "VIEW MODULES ↓", t["green"]),
                (f"card_forks_{lang}", f"EDITED FORKS • {counts['forks']}", "Customized Forks (Remnawave / VPN)", "Only forks with real modifications are shown —", "untouched copies are hidden from showcase.", "VIEW FORKS ↓", t["secondary"]),
                (f"card_archive_{lang}", "COMMUNITY & ARCHIVE", "Telegram Community & Archive", "Deprecated projects are neatly collapsed,", "while updates and releases live in Telegram.", "OPEN TELEGRAM GROUP ↗", t["accent"]),
            ]
        for c in cards:
            generate_bento_card(*c, t, mode)

    cabinet_url = html.escape(links.get("cabinet_url", "#"))
    group_url = html.escape(links.get("group_url", "#"))
    _, anc_priv = txt["nav_private"]
    _, anc_fork = txt["nav_forks"]

    return f"""{divider_block(lang)}
{txt['sec_cards']}

<div align="center">
  <a href="{cabinet_url}">{picture_tag(f"card_shop_{lang}", "405")}</a>
  <a href="{anc_priv}">{picture_tag(f"card_own_{lang}", "405")}</a>
  <a href="{anc_fork}">{picture_tag(f"card_forks_{lang}", "405")}</a>
  <a href="{group_url}">{picture_tag(f"card_archive_{lang}", "405")}</a>
</div>"""


def build_repo_cards_section(prefix, sec_key, emoji, items, repos, links, theme_pair, auto_archive_bucket, lang, is_fork=False, keep_archived=False):
    txt = I18N[lang]
    title, subtitle = txt[sec_key]
    cards_html = []
    idx = 0
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        meta = repos.get(slug.lower(), {})
        tags = item.get("tags", [])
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
        for mode in ("dark", "light"):
            base = generate_repo_card(prefix, idx, slug, meta, item, theme_pair[mode], lang, mode, is_fork=is_fork, is_archived=is_archived)
        cards_html.append(f'  <a href="{repo_url}">{picture_tag(base, "405", slug)}</a>')
        idx += 1

    if not cards_html:
        return ""

    return f"""{divider_block(lang)}
### {emoji} {title}

> {subtitle}

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_shop_private_section(items, links: dict, theme_pair: dict, lang: str):
    txt = I18N[lang]
    title, subtitle = txt["sec_private"]
    default_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    cards_html = []
    for idx, item in enumerate(items):
        for mode in ("dark", "light"):
            base = generate_private_card(idx, item, theme_pair[mode], lang, mode)
        target_url = html.escape(item.get("url") or default_url)
        cards_html.append(f'  <a href="{target_url}">{picture_tag(base, "405", item["name"])}</a>')

    return f"""{divider_block(lang)}
### ⚡ {title}

> {subtitle}

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_faq_section(faq_items: list, lang: str) -> str:
    if not faq_items:
        return ""
    blocks = []
    for item in faq_items:
        q = item.get(f"q_{lang}") or item.get("q")
        a = item.get(f"a_{lang}") or item.get("a")
        if q and a:
            blocks.append(f"<details>\n<summary><b>{q}</b></summary>\n\n> {a}\n\n</details>")
    if not blocks:
        return ""
    return f"""{divider_block(lang)}
{I18N[lang]['sec_faq']}

{chr(10).join(blocks)}"""


def build_archive_section(items, repos, links: dict, theme_pair: dict, lang: str):
    txt = I18N[lang]
    cards_html = []
    seen = set()
    idx = 0
    for item in sort_repo_items(items, repos):
        slug = item["repo"]
        if slug.lower() in seen:
            continue
        seen.add(slug.lower())
        meta = repos.get(slug.lower(), {})
        repo_url = html.escape(resolve_repo_url(slug, links))
        for mode in ("dark", "light"):
            base = generate_repo_card("archrepo", idx, slug, meta, item, theme_pair[mode], lang, mode, is_fork=False, is_archived=True)
        cards_html.append(f'  <a href="{repo_url}">{picture_tag(base, "405", slug)}</a>')
        idx += 1

    if not cards_html:
        return ""

    return f"""{divider_block(lang)}
{txt['sec_archive']}

<details>
<summary><b>{txt['archive_summary']}</b></summary>
<br>

<div align="center">
{chr(10).join(cards_html)}
</div>

</details>"""


def build_telemetry_section(lang: str):
    txt = I18N[lang]
    _, tel_anchor = txt["nav_telemetry"]
    return f"""{divider_block(lang)}
{txt['sec_telemetry']}

<div align="center">

<a href="{tel_anchor}">{picture_tag(f"stats_{lang}", "405", "Stats")}</a>
<a href="{tel_anchor}">{picture_tag(f"langs_{lang}", "405", "Languages")}</a>

<br><br>

<a href="{tel_anchor}">{picture_tag("snake", "100%", "Contribution Snake")}</a>

<br><br>

<a href="{tel_anchor}">{picture_tag(f"stack_{lang}", "100%", "Tech Stack")}</a>

</div>"""


def render_page(cfg, profile, repos, counts, status_res, log_entries, theme_pair, lang: str) -> str:
    txt = I18N[langПричина нашлась сразу — в файле `update_readme.py` оказались **две функции `def fetch_activity_log`** подряд: новая версия вставилась вверху, но старая осталась ниже после `fetch_repos()` и в Python полностью перезаписала новую (плюс в конце новой продублировался кусок фолбэка)[cite: 12]. Из-за этого скрипт запускал старый код без логов `[activity]`, без опроса `/user/repos` и без подмены имён из `shop_private`.

По остальным файлам всё проверил:
* **`sync-catalog.yml`:** настроен верно — `ref: main`, `concurrency`, змейка с `PRIVATE_STATS_TOKEN` и авторазрешение конфликтов уже на месте[cite: 13].
* **`catalog.yml`:** валидный YAML, `architecture`, `match` у приватных модулей и `manual_log: []` прописаны корректно[cite: 14].
* **`README.en.md`:** этот старый файл больше не используется (английская версия уже вшита прямо в `README.md`) — его можно просто удалить из репозитория, чтобы не мешался[cite: 15, 16].

---

### Исправленный `.github/scripts/update_readme.py`

Замените файл целиком — дубль функции и лишние строки полностью убраны:

```python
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
PRIVATE_TOKEN = os.getenv("PRIVATE_STATS_TOKEN", "")

THEMES = {
    "cyber": {
        "dark": {
            "primary": "#38bdf8", "secondary": "#818cf8", "accent": "#c084fc",
            "bg1": "#060913", "bg2": "#0f172a", "card_bg": "#0b1120", "sub_bg": "#0f172a",
            "border": "#1e293b", "text_main": "#f8fafc", "text_body": "#cbd5e1",
            "text_sub": "#94a3b8", "text_muted": "#64748b", "green": "#10b981", "red": "#ef4444",
            "cube_top": "#38bdf8", "cube_left": "#0284c7", "cube_right": "#1e3a8a",
            "grid_op": "0.65", "glow_op": "0.26",
        },
        "light": {
            "primary": "#0284c7", "secondary": "#4f46e5", "accent": "#9333ea",
            "bg1": "#f8fafc", "bg2": "#eef2ff", "card_bg": "#ffffff", "sub_bg": "#f1f5f9",
            "border": "#cbd5e1", "text_main": "#0f172a", "text_body": "#334155",
            "text_sub": "#475569", "text_muted": "#64748b", "green": "#059669", "red": "#dc2626",
            "cube_top": "#38bdf8", "cube_left": "#0284c7", "cube_right": "#1d4ed8",
            "grid_op": "0.45", "glow_op": "0.14",
        },
    },
    "emerald": {
        "dark": {
            "primary": "#34d399", "secondary": "#10b981", "accent": "#a3e635",
            "bg1": "#050d0a", "bg2": "#0b1f17", "card_bg": "#081510", "sub_bg": "#0d241b",
            "border": "#143326", "text_main": "#f8fafc", "text_body": "#cbd5e1",
            "text_sub": "#94a3b8", "text_muted": "#64748b", "green": "#10b981", "red": "#ef4444",
            "cube_top": "#4ade80", "cube_left": "#16a34a", "cube_right": "#14532d",
            "grid_op": "0.65", "glow_op": "0.26",
        },
        "light": {
            "primary": "#059669", "secondary": "#047857", "accent": "#65a30d",
            "bg1": "#f0fdf4", "bg2": "#ecfdf5", "card_bg": "#ffffff", "sub_bg": "#f0fdf4",
            "border": "#bbf7d0", "text_main": "#064e3b", "text_body": "#1e3a2f",
            "text_sub": "#3f6255", "text_muted": "#64748b", "green": "#059669", "red": "#dc2626",
            "cube_top": "#34d399", "cube_left": "#059669", "cube_right": "#065f46",
            "grid_op": "0.45", "glow_op": "0.14",
        },
    },
    "crimson": {
        "dark": {
            "primary": "#fb7185", "secondary": "#f97316", "accent": "#facc15",
            "bg1": "#11070a", "bg2": "#240d14", "card_bg": "#160a0e", "sub_bg": "#241017",
            "border": "#3b1722", "text_main": "#f8fafc", "text_body": "#cbd5e1",
            "text_sub": "#94a3b8", "text_muted": "#64748b", "green": "#10b981", "red": "#ef4444",
            "cube_top": "#fb7185", "cube_left": "#e11d48", "cube_right": "#881337",
            "grid_op": "0.65", "glow_op": "0.26",
        },
        "light": {
            "primary": "#e11d48", "secondary": "#ea580c", "accent": "#d97706",
            "bg1": "#fff1f2", "bg2": "#fff7ed", "card_bg": "#ffffff", "sub_bg": "#fff1f2",
            "border": "#fecdd3", "text_main": "#4c0519", "text_body": "#4a1d28",
            "text_sub": "#6b3744", "text_muted": "#64748b", "green": "#059669", "red": "#dc2626",
            "cube_top": "#fb7185", "cube_left": "#e11d48", "cube_right": "#9f1239",
            "grid_op": "0.45", "glow_op": "0.14",
        },
    },
}

LANG_COLORS = {
    "Python": "#3572A5", "Shell": "#22c55e", "Bash": "#22c55e", "HTML": "#e34c26", "HTML5": "#e34c26",
    "CSS": "#6366f1", "CSS3": "#6366f1", "JavaScript": "#eab308", "TypeScript": "#3178c6",
    "Go": "#00ADD8", "Dockerfile": "#2496ed", "Docker": "#2496ed", "Nginx": "#009639",
    "Linux": "#f59e0b", "PostgreSQL": "#336791", "Redis": "#dc382d", "Git": "#f05032",
    "GitHub": "#8b5cf6", "Remnawave": "#38bdf8", "Xray": "#a855f7",
}

TECH_ALIASES = {
    "go": "Go", "python": "Python", "py": "Python", "ts": "TypeScript", "typescript": "TypeScript",
    "js": "JavaScript", "javascript": "JavaScript", "bash": "Bash", "shell": "Shell",
    "linux": "Linux", "docker": "Docker", "nginx": "Nginx", "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL", "redis": "Redis", "html": "HTML5", "css": "CSS3",
    "git": "Git", "github": "GitHub", "remnawave": "Remnawave", "xray": "Xray",
}

I18N = {
    "ru": {
        "nav_cards": ("🧩 Направления", "#-направления-экосистемы"),
        "nav_arch": ("🔗 Архитектура", "#-архитектура-экосистемы"),
        "nav_own": ("🚀 Проекты", "#-свои-публичные-проекты"),
        "nav_private": ("⚡ Ядро", "#-приватное-ядро-экосистемы"),
        "nav_faq": ("❓ FAQ", "#-быстрый-старт-и-faq"),
        "nav_forks": ("🍴 Форки", "#-доработанные-форки"),
        "nav_archive": ("📦 Архив", "#-архив-и-неподдерживаемые-проекты"),
        "nav_term": ("💻 Лог", "#-лента-активности"),
        "nav_telemetry": ("📊 Статистика", "#-статистика-и-стек"),
        "sec_cards": "### 🧩 Направления экосистемы",
        "sec_arch": "### 🔗 Архитектура экосистемы",
        "sec_own": ("Свои публичные проекты", "Авторские открытые репозитории (архивные помечаются автоматически, сортировка по активности и ★):"),
        "sec_private": ("Приватное ядро экосистемы", "Закрытые и коммерческие модули, работающие внутри магазина, бота, панели и серверов:"),
        "sec_faq": "### ❓ Быстрый старт и FAQ",
        "sec_forks": ("Доработанные форки", "Только те форки, в которые вносились изменения (сортировка по активности и ★):"),
        "sec_archive": "### 📦 Архив и неподдерживаемые проекты",
        "archive_summary": "🗂️ Развернуть список архивных и неподдерживаемых репозиториев",
        "sec_term": "### 💻 Лента активности",
        "sec_telemetry": "### 📊 Статистика и стек",
        "badge_active": "АКТИВЕН", "badge_fork": "ФОРК", "badge_archived": "АРХИВ",
        "open_cta": "ОТКРЫТЬ ↗",
        "stats_title": "СТАТИСТИКА ПРОФИЛЯ",
        "langs_title": "ОСНОВНЫЕ ЯЗЫКИ",
        "langs_core_sub": "публичные + приватное ядро",
        "langs_pub_sub": "по публичным репозиториям",
        "stack_title": "ТЕХНОЛОГИЧЕСКИЙ СТЕК ЭКОСИСТЕМЫ",
        "m_stars": "Всего звёзд (Stars)", "m_forks": "Всего форков (Forks)",
        "m_repos": "Публичных репозиториев", "m_followers": "Подписчиков",
        "footer_top": "DonMatteo Eco System  •  Центральный портал GitHub",
        "footer_sub": "АВТООБНОВЛЕНИЕ ИЗ catalog.yml  •  GITHUB ACTIONS",
    },
    "en": {
        "nav_cards": ("🧩 Ecosystem", "#-ecosystem-overview"),
        "nav_arch": ("🔗 Architecture", "#-ecosystem-architecture"),
        "nav_own": ("🚀 Projects", "#-own-public-projects"),
        "nav_private": ("⚡ Core", "#-private-ecosystem-core"),
        "nav_faq": ("❓ FAQ", "#-quick-start--faq"),
        "nav_forks": ("🍴 Forks", "#-customized-forks"),
        "nav_archive": ("📦 Archive", "#-archive--deprecated"),
        "nav_term": ("💻 Log", "#-activity-log"),
        "nav_telemetry": ("📊 Telemetry", "#-telemetry--tech-stack"),
        "sec_cards": "### 🧩 Ecosystem Overview",
        "sec_arch": "### 🔗 Ecosystem Architecture",
        "sec_own": ("Own Public Projects", "Original public repositories (archived ones are tagged automatically, sorted by activity & ★):"),
        "sec_private": ("Private Ecosystem Core", "Closed-source & commercial modules powering the shop, bot, panel, and VPN servers:"),
        "sec_faq": "### ❓ Quick Start & FAQ",
        "sec_forks": ("Customized Forks", "Only forks with real modifications (sorted by activity & ★):"),
        "sec_archive": "### 📦 Archive & Deprecated",
        "archive_summary": "🗂️ Expand archived and unmaintained repositories",
        "sec_term": "### 💻 Activity Log",
        "sec_telemetry": "### 📊 Telemetry & Tech Stack",
        "badge_active": "ACTIVE", "badge_fork": "FORK", "badge_archived": "ARCHIVED",
        "open_cta": "OPEN ↗",
        "stats_title": "PROFILE TELEMETRY",
        "langs_title": "TOP LANGUAGES",
        "langs_core_sub": "public + private core",
        "langs_pub_sub": "public repositories",
        "stack_title": "ECOSYSTEM TECH STACK",
        "m_stars": "Total Stars", "m_forks": "Total Forks",
        "m_repos": "Public Repositories", "m_followers": "Followers",
        "footer_top": "DonMatteo Eco System  •  Centralized GitHub Hub",
        "footer_sub": "AUTO-SYNCED FROM catalog.yml  •  POWERED BY GITHUB ACTIONS",
    },
}


def picture_tag(base_name: str, width: str, alt: str = "", align: str = "") -> str:
    al = f' align="{align}"' if align else ""
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: light)" srcset="./assets/{base_name}_light.svg" />'
        f'<source media="(prefers-color-scheme: dark)" srcset="./assets/{base_name}_dark.svg" />'
        f'<img src="./assets/{base_name}_dark.svg" width="{width}"{al} alt="{html.escape(alt)}" />'
        f'</picture>'
    )


def api_get(url: str, token_override: str = ""):
    tok = token_override or TOKEN
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DonMatteo-HUD-Portal"}
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def fetch_user_profile():
    return api_get(f"[https://api.github.com/users/](https://api.github.com/users/){OWNER}")


def fetch_repos():
    repos = {}
    page = 1
    while True:
        data = api_get(f"[https://api.github.com/users/](https://api.github.com/users/){OWNER}/repos?per_page=100&page={page}")
        if not data:
            break
        for r in data:
            repos[r["name"].lower()] = r
        page += 1
    return repos


def resolve_private_display_name(raw_name: str, shop_private: list) -> str:
    raw_low = (raw_name or "").lower()
    if not raw_low:
        return "DonMatteo Private Core"
    best_name, best_score = None, 0
    for item in shop_private or []:
        disp = item.get("name") or ""
        if not disp:
            continue
        score = 0
        for kw in item.get("match") or []:
            kw_low = str(kw).strip().lower()
            if not kw_low:
                continue
            if kw_low == raw_low:
                return disp
            if kw_low in raw_low:
                score += len(kw_low) * 2
        if score == 0:
            for w in disp.lower().replace("+", " ").replace("(", " ").replace(")", " ").split():
                if len(w) >= 4 and w not in ("donmatteo", "forks", "remnawave") and w in raw_low:
                    score += len(w)
        if score > best_score:
            best_score = score
            best_name = disp
    return best_name or "DonMatteo Private Core"


def fetch_activity_log(repos: dict, cfg: dict, limit: int = 5):
    shop_private = cfg.get("shop_private") or []
    manual_entries = []
    for m in cfg.get("manual_log") or []:
        manual_entries.append({
            "ts": "9999-99-99T00:00:00Z",
            "date": str(m.get("date", "--.--")),
            "repo": str(m.get("repo", "DonMatteo Private Core")),
            "msg_ru": str(m.get("msg_ru") or m.get("msg") or "обновление модуля"),
            "msg_en": str(m.get("msg_en") or m.get("msg") or "module updated"),
        })

    auto_entries = []
    print(f"[activity] PRIVATE_STATS_TOKEN set: {bool(PRIVATE_TOKEN)}")

    # 1. Приватные события и свежие пуши (названия подменяются на имена из shop_private)
    if PRIVATE_TOKEN:
        try:
            events = api_get(f"[https://api.github.com/users/](https://api.github.com/users/){OWNER}/events?per_page=30", token_override=PRIVATE_TOKEN)
            priv_ev_cnt = 0
            for ev in events:
                if ev.get("public", True):
                    continue
                priv_ev_cnt += 1
                iso_ts = ev.get("created_at") or ""
                dt = iso_ts[:10]
                date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
                raw_name = (ev.get("repo", {}).get("name", "")).split("/")[-1]
                disp_name = resolve_private_display_name(raw_name, shop_private)
                etype = ev.get("type", "")
                if etype == "PushEvent":
                    cnt = len((ev.get("payload") or {}).get("commits") or []) or 1
                    auto_entries.append({
                        "ts": iso_ts, "date": date_fmt, "repo": disp_name,
                        "msg_ru": f"обновлён модуль ({cnt} комм.)",
                        "msg_en": f"module updated ({cnt} commits)",
                    })
                elif etype == "ReleaseEvent":
                    auto_entries.append({
                        "ts": iso_ts, "date": date_fmt, "repo": disp_name,
                        "msg_ru": "выпущен новый релиз",
                        "msg_en": "published new release",
                    })
            print(f"[activity] private events fetched: {priv_ev_cnt}")
        except Exception as e:
            print(f"[activity] private events error: {type(e).__name__} {getattr(e, 'code', '')}")

        try:
            priv_repos = api_get(
                "[https://api.github.com/user/repos?visibility=private&sort=pushed&per_page=30](https://api.github.com/user/repos?visibility=private&sort=pushed&per_page=30)",
                token_override=PRIVATE_TOKEN,
            )
            print(f"[activity] private repos fetched: {len(priv_repos)}")
            for r in priv_repos:
                iso_ts = r.get("pushed_at") or ""
                if not iso_ts:
                    continue
                dt = iso_ts[:10]
                date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
                disp_name = resolve_private_display_name(r.get("name", ""), shop_private)
                auto_entries.append({
                    "ts": iso_ts, "date": date_fmt, "repo": disp_name,
                    "msg_ru": "обновление кодовой базы",
                    "msg_en": "codebase updated",
                })
        except Exception as e:
            print(f"[activity] private repos error: {type(e).__name__} {getattr(e, 'code', '')}")

    # 2. Публичные события (исключая сам DonMatteoVPN)
    try:
        events = api_get(f"[https://api.github.com/users/](https://api.github.com/users/){OWNER}/events/public?per_page=30")
        for ev in events:
            repo_full = ev.get("repo", {}).get("name", "")
            repo_name = repo_full.split("/")[-1] if repo_full else OWNER
            if repo_name.lower() == OWNER.lower():
                continue
            iso_ts = ev.get("created_at") or ""
            dt = iso_ts[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            etype = ev.get("type", "")
            payload = ev.get("payload", {})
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
            auto_entries.append({"ts": iso_ts, "date": date_fmt, "repo": repo_name, "msg_ru": msg, "msg_en": msg})
    except Exception:
        pass

    # Сортируем по дате (сначала свежие) и убираем дубли за один день по тому же модулю
    auto_entries.sort(key=lambda x: x["ts"], reverse=True)
    result = list(manual_entries)
    seen = {(e["date"], e["repo"].lower()) for e in result}
    for e in auto_entries:
        key = (e["date"], e["repo"].lower())
        if key in seen:
            continue
        seen.add(key)
        result.append(e)
        if len(result) >= limit:
            break

    # Фолбэк по публичным репам, если строк меньше limit
    if len(result) < limit:
        seen_repos = {e["repo"].lower() for e in result}
        for r in sorted(repos.values(), key=lambda x: x.get("pushed_at") or "", reverse=True):
            name = r["name"]
            if name.lower() == OWNER.lower() or name.lower() in seen_repos:
                continue
            dt = (r.get("pushed_at") or "")[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            lg = r.get("language") or "repo"
            result.append({
                "date": date_fmt, "repo": name,
                "msg_ru": f"синхронизировано ({lg}) • ★ {r.get('stargazers_count', 0)}",
                "msg_en": f"synced ({lg}) • ★ {r.get('stargazers_count', 0)}",
            })
            seen_repos.add(name.lower())
            if len(result) >= limit:
                break
    return result[:limit]


def check_services_and_history(checks_cfg: list, hist_path: str = "assets/uptime.json"):
    history = {}
    if os.path.exists(hist_path):
        try:
            with open(hist_path, "r", encoding="utf-8") as f:
                history = json.load(f) or {}
        except Exception:
            history = {}

    results = []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for idx, item in enumerate(checks_cfg[:2]):
        url = item.get("url", "")
        sid = item.get("id") or f"svc_{idx}"
        ok, ms = False, 0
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
                ok, ms = False, 0

        bars = history.get(sid, [])
        if not isinstance(bars, list):
            bars = []
        bars.append({"ok": ok, "ms": ms, "ts": now_iso})
        bars = bars[-24:]
        history[sid] = bars

        ok_cnt = sum(1 for b in bars if b.get("ok"))
        uptime_pct = round((ok_cnt / len(bars)) * 100, 1) if bars else 100.0

        results.append({
            "id": sid,
            "name_ru": item.get("name_ru", "Сервис"),
            "name_en": item.get("name_en", "Service"),
            "ok": ok,
            "ms": ms,
            "uptime": uptime_pct,
            "bars": bars,
        })

    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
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


def generate_divider_svg(t: dict, mode: str):
    out_path = f"assets/divider_{mode}.svg"
    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="900" height="12" viewBox="0 0 900 12" fill="none">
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


def generate_lang_bar_svg(t: dict, lang: str, mode: str):
    out_path = f"assets/lang_{lang}_{mode}.svg"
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

    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="760" height="58" viewBox="0 0 760 58" fill="none">
  <style>
    @keyframes lPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes lScan {{ 0% {{ transform: translateX(-180px); opacity: 0; }} 20% {{ opacity: 0.95; }} 80% {{ opacity: 0.95; }} 100% {{ transform: translateX(760px); opacity: 0; }} }}
    .lpulse {{ animation: lPulse 2.0s ease-in-out infinite; }}
    .lscan {{ animation: lScan 4.5s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="lg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(700 10) rotate(160) scale(340 120)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ls" x1="0" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="barClip"><rect width="760" height="58" rx="14"/></clipPath>
    <clipPath id="flagClip"><rect x="22" y="16" width="38" height="26" rx="4"/></clipPath>
  </defs>
  <g clip-path="url(#barClip)">
    <rect width="760" height="58" fill="{t['card_bg']}"/>
    <rect width="760" height="58" fill="url(#lg)"/>
    <rect class="lscan" x="0" y="0" width="180" height="2.5" fill="url(#ls)"/>
  </g>
  <rect x="0.75" y="0.75" width="758.5" height="56.5" rx="13.25" stroke="{col}" stroke-opacity="0.45" stroke-width="1.5"/>
  <rect x="0" y="12" width="4" height="34" rx="2" fill="{col}"/>
  <g clip-path="url(#flagClip)">{flag_svg}</g>
  <rect x="22.5" y="16.5" width="37" height="25" rx="3.5" stroke="{t['border']}" stroke-width="1"/>
  <text x="76" y="35" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18.5" font-weight="800" letter-spacing="0.4">{title}</text>
  <text x="266" y="34.5" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{hint}</text>
  <rect x="530" y="14" width="210" height="30" rx="15" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.55" stroke-width="1.2"/>
  <circle class="lpulse" cx="547" cy="29" r="3.5" fill="{col}"/>
  <text x="642" y="33" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700" letter-spacing="0.4">{btn}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_hero_svg(hero_cfg: dict, counts: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/hero_{lang}_{mode}.svg"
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

    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="900" height="255" viewBox="0 0 900 255" fill="none">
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
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(750 205) rotate(-25) scale(360 190)">
      <stop offset="0%" stop-color="{t['secondary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['secondary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="neonBar" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="50%" stop-color="{t['secondary']}"/><stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <linearGradient id="scanGrad" x1="0" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-opacity="{t['grid_op']}"/>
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
    <circle class="pulse" cx="352" cy="42" r="4.5" fill="{t['green']}"/>
    <text x="458" y="46.5" text-anchor="middle" fill="{t['text_body']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12" font-weight="700" letter-spacing="1.2">{status}</text>
    <text x="450" y="122" text-anchor="middle" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="48" font-weight="900" letter-spacing="-0.8">{title}</text>
    <text x="450" y="158" text-anchor="middle" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16" font-weight="500">{subtitle}</text>
    <rect x="170" y="186" width="560" height="34" rx="17" fill="{t['card_bg']}" fill-opacity="0.92" stroke="{t['border']}" stroke-width="1.2"/>
    <rect x="170" y="186" width="560" height="2" rx="1" fill="url(#neonBar)" fill-opacity="0.7"/>
    <text x="450" y="208" text-anchor="middle" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="13.5" font-weight="700" letter-spacing="0.6">{html.escape(counters_line)}</text>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="253.5" rx="17.25" stroke="{t['border']}" stroke-width="1.5"/>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_announcement_svg(ann_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/news_{lang}_{mode}.svg"
    badge = html.escape(ann_cfg.get(f"badge_{lang}", "НОВОСТИ" if lang == "ru" else "UPDATE"))
    text = ann_cfg.get(f"text_{lang}", "")
    if len(text) > 76:
        text = text[:73] + "..."
    text = html.escape(text)
    cta = html.escape(ann_cfg.get(f"cta_{lang}", "ПОДРОБНЕЕ ↗" if lang == "ru" else "DETAILS ↗"))
    col = t["accent"]

    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="900" height="54" viewBox="0 0 900 54" fill="none">
  <style>
    @keyframes nPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes nScan {{ 0% {{ transform: translateX(-180px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    .np {{ animation: nPulse 1.8s ease-in-out infinite; }}
    .ns {{ animation: nScan 5s linear infinite; }}
  </style>
  <defs>
    <linearGradient id="ng" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0.16"/>
      <stop offset="50%" stop-color="{t['card_bg']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['primary']}" stop-opacity="0.14"/>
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
  <rect x="16" y="14" width="106" height="26" rx="13" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>
  <circle class="np" cx="30" cy="27" r="3.5" fill="{col}"/>
  <text x="74" y="31" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="800" letter-spacing="0.7">{badge}</text>
  <text x="138" y="32" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="600">{text}</text>
  <text x="880" y="31.5" text-anchor="end" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="700">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_live_status_svg(results: list, t: dict, lang: str, mode: str):
    out_path = f"assets/status_{lang}_{mode}.svg"
    now_msk = datetime.now(timezone(timedelta(hours=3)))
    if lang == "ru":
        stamp = f"Проверено: {now_msk.strftime('%d.%m %H:%M')} МСК  •  24 замера"
        label_hdr = "ЖИВОЙ МОНИТОРИНГ И АПТАЙМ"
    else:
        stamp = f"Checked: {now_msk.strftime('%b %d, %H:%M')} UTC+3  •  24 checks"
        label_hdr = "LIVE UPTIME MONITOR"

    panels = []
    n = max(1, min(len(results), 2))
    panel_w = 860 if n == 1 else 422
    xs = [20] if n == 1 else [20, 458]

    for idx, r in enumerate(results[:2]):
        x = xs[idx]
        col = t["green"] if r["ok"] else t["red"]
        ping_txt = (f"{r['ms']} мс" if lang == "ru" else f"{r['ms']} ms") if r["ok"] else ("Офлайн" if lang == "ru" else "Offline")
        right_txt = f"{ping_txt}  •  {r['uptime']}%"
        nm = html.escape(r[f"name_{lang}"])

        bars_data = r.get("bars", [])
        total_slots = 24
        pad_slots = max(0, total_slots - len(bars_data))
        inner_w = panel_w - 28
        step = inner_w / total_slots
        bw = max(6, round(step - 4.5, 1))
        bar_svgs = []
        for s_idx in range(total_slots):
            bx = round(x + 14 + s_idx * step, 1)
            if s_idx < pad_slots:
                bcol, bop = t["border"], "0.55"
            else:
                entry = bars_data[s_idx - pad_slots]
                bcol, bop = (t["green"], "0.92") if entry.get("ok") else (t["red"], "0.95")
            bar_svgs.append(f'<rect x="{bx}" y="78" width="{bw}" height="20" rx="3" fill="{bcol}" fill-opacity="{bop}"/>')

        panels.append(
            f'<rect x="{x}" y="46" width="{panel_w}" height="62" rx="11" fill="{t["sub_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>'
            f'<circle class="sp" cx="{x + 16}" cy="63" r="4" fill="{col}"/>'
            f'<text x="{x + 28}" y="67.5" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13" font-weight="700">{nm}</text>'
            f'<text x="{x + panel_w - 14}" y="67.5" text-anchor="end" fill="{col}" font-family="Consolas, monospace" font-size="12" font-weight="700">{html.escape(right_txt)}</text>'
            + "".join(bar_svgs)
        )

    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="900" height="122" viewBox="0 0 900 122" fill="none">
  <style>
    @keyframes spPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .sp {{ animation: spPulse 2s ease-in-out infinite; }}
  </style>
  <rect width="900" height="122" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="898.5" height="120.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="14" width="3.5" height="24" rx="1.75" fill="{t['green']}"/>
  <text x="20" y="29" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="12" font-weight="800" letter-spacing="0.8">{label_hdr}</text>
  <text x="880" y="29" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{html.escape(stamp)}</text>
  {"".join(panels)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_top_button_svg(idx: int, icon_type: str, label: str, accent: str, t: dict, lang: str, mode: str) -> str:
    base = f"btn_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    icons = {
        "globe": f'<circle cx="24" cy="23" r="8" stroke="{accent}" stroke-width="1.8"/><ellipse cx="24" cy="23" rx="3.8" ry="8" stroke="{accent}" stroke-width="1.5"/><line x1="16" y1="23" x2="32" y2="23" stroke="{accent}" stroke-width="1.5"/>',
        "bot": f'<path d="M16 23 L32 16 L28.5 30 L23.5 26 L20.5 28.5 L21 24.5 L28 19 L19.5 23.8 Z" fill="{accent}"/>',
        "shield": f'<path d="M24 14 L32 17.5 V23.5 C32 28 28.5 31 24 32.5 C19.5 31 16 28 16 23.5 V17.5 Z" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.18"/>',
        "group": f'<circle cx="21.5" cy="20" r="3" stroke="{accent}" stroke-width="1.7"/><circle cx="28" cy="21" r="2.3" stroke="{accent}" stroke-width="1.5"/><path d="M16 29.5 C16.5 26.2 19 25 21.5 25 C24 25 26.5 26.2 27 29.5" stroke="{accent}" stroke-width="1.7" stroke-linecap="round"/><path d="M26.5 25.5 C28.5 25.5 30.5 26.5 31.2 29.5" stroke="{accent}" stroke-width="1.5" stroke-linecap="round"/>',
        "repo": f'<rect x="16.5" y="16" width="15" height="14" rx="2.5" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.14"/><line x1="16.5" y1="21" x2="31.5" y2="21" stroke="{accent}" stroke-width="1.5"/>',
    }
    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="210" height="46" viewBox="0 0 210 46" fill="none">
  <defs>
    <radialGradient id="bgb" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(26 23) scale(140 50)">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="210" height="46" rx="12" fill="{t['card_bg']}"/>
  <rect width="210" height="46" rx="12" fill="url(#bgb)"/>
  <rect x="0.75" y="0.75" width="208.5" height="44.5" rx="11.25" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>
  <rect x="20" y="0" width="54" height="2.2" rx="1.1" fill="{accent}"/>
  {icons.get(icon_type, icons['globe'])}
  <text x="44" y="28" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5" font-weight="700">{html.escape(label)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_architecture_svg(arch_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/arch_{lang}_{mode}.svg"
    raw_nodes = (arch_cfg or {}).get("nodes") or []
    palette_cycle = [t["primary"], t["green"], t["secondary"], t["accent"]]

    if raw_nodes:
        nodes = []
        for i, n in enumerate(raw_nodes[:4]):
            c_key = str(n.get("color") or "").strip()
            col = t.get(c_key, c_key) if c_key else palette_cycle[i % 4]
            nodes.append((
                str(n.get(f"tag_{lang}") or n.get("tag") or f"0{i + 1}"),
                str(n.get(f"title_{lang}") or n.get("title") or "Module"),
                str(n.get(f"sub1_{lang}") or n.get("sub1") or ""),
                str(n.get(f"sub2_{lang}") or n.get("sub2") or ""),
                col,
            ))
        foot = str((arch_cfg or {}).get(f"footer_{lang}") or (arch_cfg or {}).get("footer") or "")
    else:
        nodes = [
            ("01 • КЛИЕНТЫ", "Пользователи", "iOS • Android • ПК", "Подписка в 1 клик", t["primary"]),
            ("02 • ВИТРИНА", "Бот и Кабинет", "Bedolaga Fork (TS/Py)", "Оплаты • Тарифы", t["green"]),
            ("03 • ЯДРО", "Панель Remnawave", "Go + Shell Deploy", "API • Лимиты • Учёт", t["secondary"]),
            ("04 • СЕТЬ", "VPN-Ноды", "VLESS • Reality • XHTTP", "RU / EU / US кластер", t["accent"]),
        ]
        foot = "ПОЛНЫЙ ЦИКЛ АВТОМАТИЗАЦИИ ЭКОСИСТЕМЫ DONMATTEO" if lang == "ru" else "END-TO-END DONMATTEO ECOSYSTEM AUTOMATION"

    count = max(1, len(nodes))
    gap = 36
    bw = (852 - (count - 1) * gap) // count
    boxes = []
    connectors = ""

    for i, (tag, title, sub1, sub2, col) in enumerate(nodes):
        x = 24 + i * (bw + gap)
        boxes.append(
            f'<rect x="{x}" y="34" width="{bw}" height="130" rx="14" fill="{t["card_bg"]}" stroke="{col}" stroke-opacity="0.55" stroke-width="1.5"/>'
            f'<rect x="{x + 18}" y="34" width="60" height="2.8" rx="1.4" fill="{col}"/>'
            f'<text x="{x + 14}" y="58" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800" letter-spacing="0.6">{html.escape(tag)}</text>'
            f'<text x="{x + 14}" y="86" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16" font-weight="800">{html.escape(title)}</text>'
            f'<text x="{x + 14}" y="114" fill="{t["text_sub"]}" font-family="Consolas, monospace" font-size="11.5">{html.escape(sub1)}</text>'
            f'<text x="{x + 14}" y="136" fill="{t["text_body"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="11.5">{html.escape(sub2)}</text>'
            f'<circle class="ap{i}" cx="{x + bw - 18}" cy="54" r="3.5" fill="{col}"/>'
        )
        if i < count - 1:
            cx = x + bw
            connectors += (
                f'<line x1="{cx}" y1="99" x2="{cx + gap}" y2="99" stroke="{t["border"]}" stroke-width="2.5"/>'
                f'<line class="flow" x1="{cx}" y1="99" x2="{cx + gap}" y2="99" stroke="{t["primary"]}" stroke-width="2.5" stroke-dasharray="6 6"/>'
                f'<polygon points="{cx + gap},99 {cx + gap - 8},94 {cx + gap - 8},104" fill="{t["primary"]}"/>'
            )

    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="900" height="212" viewBox="0 0 900 212" fill="none">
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
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['border']}" stroke-width="0.7" stroke-opacity="{t['grid_op']}"/>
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
  <text x="450" y="191" text-anchor="middle" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700" letter-spacing="0.8">{html.escape(foot)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_terminal_svg(entries: list, t: dict, lang: str, mode: str):
    out_path = f"assets/terminal_{lang}_{mode}.svg"
    cmd = "tail -n 5 /var/log/donmatteo_activity.log"
    title = "donmatteo@ecosystem: ~/activity"
    rows = []
    for idx, ev in enumerate(entries[:5]):
        y = 84 + idx * 24
        raw_msg = ev.get(f"msg_{lang}", "")
        max_len = max(24, 96 - len(ev["repo"]))
        clean_msg = raw_msg if len(raw_msg) <= max_len else raw_msg[:max_len - 3] + "..."
        rows.append(
            f'<text x="22" y="{y}" font-family="Consolas, JetBrains Mono, monospace" font-size="12.5">'
            f'<tspan fill="{t["text_muted"]}">[{html.escape(ev["date"])}]</tspan> '
            f'<tspan fill="{t["primary"]}" font-weight="700">{html.escape(ev["repo"])}</tspan> '
            f'<tspan fill="{t["text_muted"]}">→</tspan> '
            f'<tspan fill="{t["text_body"]}">{html.escape(clean_msg)}</tspan></text>'
        )

    last_y = 84 + len(entries[:5]) * 24 + 4
    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="900" height="222" viewBox="0 0 900 222" fill="none">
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
  <text x="450" y="21.5" text-anchor="middle" fill="{t['text_sub']}" font-family="Consolas, monospace" font-size="12">{title}</text>
  <text x="22" y="58" font-family="Consolas, monospace" font-size="12.5">
    <tspan fill="{t['green']}" font-weight="700">root@donmatteo</tspan><tspan fill="{t['text_muted']}">:</tspan><tspan fill="{t['secondary']}">~</tspan><tspan fill="{t['text_main']}">$ {cmd}</tspan>
  </text>
  {"".join(rows)}
  <text x="22" y="{last_y}" font-family="Consolas, monospace" font-size="12.5" fill="{t['green']}">root@donmatteo:~$ <tspan class="cur" fill="{t['primary']}">█</tspan></text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_bento_card(base_name, tag, title, line1, line2, cta, accent_color, t, mode: str):
    out_path = f"assets/{base_name}_{mode}.svg"
    svg = f'''<svg xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)" width="440" height="168" viewBox="0 0 440 168" fill="none">
  <style>
    @keyframes dotBlink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes cardScan {{ 0% {{ transform: translateX(-140px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
