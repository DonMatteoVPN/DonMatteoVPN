import os
import sys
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
TG_ALERT_TOKEN = os.getenv("TG_ALERT_TOKEN", "")
TG_ALERT_CHAT_ID = os.getenv("TG_ALERT_CHAT_ID", "")
CACHE_PATH = "assets/cache.json"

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
    "CSS": "#6366f1", "CSS3": "#6366f1", "SCSS": "#c6538c", "JavaScript": "#eab308", "TypeScript": "#3178c6",
    "Go": "#00ADD8", "Dockerfile": "#2496ed", "Docker": "#2496ed", "Nginx": "#009639",
    "Linux": "#f59e0b", "PostgreSQL": "#336791", "PLpgSQL": "#336791", "SQL": "#336791",
    "Redis": "#dc382d", "Git": "#f05032", "GitHub": "#8b5cf6", "Remnawave": "#38bdf8",
    "Xray": "#a855f7", "Vue": "#41b883", "Rust": "#dea584", "C": "#555555", "C++": "#f34b7d",
    "PHP": "#4F5D95", "Lua": "#000080", "Makefile": "#427819", "PowerShell": "#012456",
    "Batchfile": "#C1F12E", "Jinja": "#a52a22", "YAML": "#cb171e",
}

SHORT_LANG = {
    "TypeScript": "TS", "JavaScript": "JS", "Dockerfile": "Docker",
    "PowerShell": "PS1", "Batchfile": "Batch", "PLpgSQL": "SQL",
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
        "nav_cards": ("🧩 Направления", "#sec-cards-ru"),
        "nav_arch": ("🔗 Архитектура", "#sec-arch-ru"),
        "nav_own": ("🚀 Проекты", "#sec-own-ru"),
        "nav_private": ("⚡ Ядро", "#sec-private-ru"),
        "nav_roadmap": ("🗺️ Планы", "#roadmap-ru"),
        "nav_faq": ("❓ FAQ", "#-быстрый-старт-и-faq"),
        "nav_forks": ("🍴 Форки", "#sec-forks-ru"),
        "nav_archive": ("📦 Архив", "#sec-archive-ru"),
        "nav_term": ("💻 Лог", "#sec-term-ru"),
        "nav_telemetry": ("📊 Статистика", "#sec-telemetry-ru"),
        "sec_cards": "### 🧩 Направления экосистемы",
        "sec_arch": "### 🔗 Архитектура экосистемы",
        "sec_own": ("Свои публичные проекты", "Авторские открытые репозитории (архивные автоматически переносятся в Архив, сортировка по ★):"),
        "sec_private": ("Приватное ядро экосистемы", "Автоустановщики серверов под продакшен и закрытые модули экосистемы DonMatteo:"),
        "sec_roadmap": ("Дорожная карта и планы", "Ближайшие обновления экосистемы DonMatteo — развитие нод и централизация управления:"),
        "sec_faq": "### ❓ Быстрый старт и FAQ",
        "sec_forks": ("Доработанные форки", "Только те форки, в которые вносились изменения (сортировка по активности и ★):"),
        "sec_archive": "### 📦 Архив и неподдерживаемые проекты",
        "archive_summary": "🗂️ Развернуть список архивных и неподдерживаемых репозиториев",
        "sec_term": "### 💻 Лента активности",
        "sec_telemetry": "### 📊 Статистика и стек",
        "badge_active": "АКТИВЕН", "badge_fork": "ФОРК", "badge_archived": "АРХИВ",
        "open_cta": "ОТКРЫТЬ ↗",
        "roadmap_cta": "ПОДРОБНЕЕ ↗",
        "fresh_badge": "FRESH",
        "stats_title": "СТАТИСТИКА ПРОФИЛЯ",
        "langs_title": "ОСНОВНЫЕ ЯЗЫКИ",
        "langs_auto_priv": "публичные + приватные (авто)",
        "langs_auto_pub": "по публичным репам (авто)",
        "langs_manual": "основной стек",
        "stack_title": "ТЕХНОЛОГИЧЕСКИЙ СТЕК ЭКОСИСТЕМЫ",
        "m_contribs": "Контрибуций за год",
        "m_streak": "Текущая серия (Streak)",
        "m_stars": "Всего звёзд (Stars)",
        "m_forks": "Всего форков (Forks)",
        "m_repos_mix": "Репозиториев (публ. + ядро)",
        "m_repos": "Публичных репозиториев",
        "m_followers": "Подписчиков",
        "footer_top": "DonMatteo Eco System  •  Официальный портал",
        "footer_sub": "VPN-ИНФРАСТРУКТУРА  •  АВТОУСТАНОВЩИКИ  •  DONMATTEO-SHOP",
    },
    "en": {
        "nav_cards": ("🧩 Ecosystem", "#sec-cards-en"),
        "nav_arch": ("🔗 Architecture", "#sec-arch-en"),
        "nav_own": ("🚀 Projects", "#sec-own-en"),
        "nav_private": ("⚡ Core", "#sec-private-en"),
        "nav_roadmap": ("🗺️ Roadmap", "#roadmap-en"),
        "nav_faq": ("❓ FAQ", "#-quick-start--faq"),
        "nav_forks": ("🍴 Forks", "#sec-forks-en"),
        "nav_archive": ("📦 Archive", "#sec-archive-en"),
        "nav_term": ("💻 Log", "#sec-term-en"),
        "nav_telemetry": ("📊 Telemetry", "#sec-telemetry-en"),
        "sec_cards": "### 🧩 Ecosystem Overview",
        "sec_arch": "### 🔗 Ecosystem Architecture",
        "sec_own": ("Own Public Projects", "Original public repositories (archived ones move to Archive automatically, sorted by ★):"),
        "sec_private": ("Private Ecosystem Core", "Production server auto-installers and closed-source DonMatteo ecosystem modules:"),
        "sec_roadmap": ("Roadmap & Upcoming Plans", "Upcoming DonMatteo ecosystem upgrades — smarter VPN nodes and centralized 1-click control:"),
        "sec_faq": "### ❓ Quick Start & FAQ",
        "sec_forks": ("Customized Forks", "Only forks with real modifications (sorted by activity & ★):"),
        "sec_archive": "### 📦 Archive & Deprecated",
        "archive_summary": "🗂️ Expand archived and unmaintained repositories",
        "sec_term": "### 💻 Activity Log",
        "sec_telemetry": "### 📊 Telemetry & Tech Stack",
        "badge_active": "ACTIVE", "badge_fork": "FORK", "badge_archived": "ARCHIVED",
        "open_cta": "OPEN ↗",
        "roadmap_cta": "DETAILS ↗",
        "fresh_badge": "FRESH",
        "stats_title": "PROFILE TELEMETRY",
        "langs_title": "TOP LANGUAGES",
        "langs_auto_priv": "public + private (auto)",
        "langs_auto_pub": "public repos (auto)",
        "langs_manual": "core stack",
        "stack_title": "ECOSYSTEM TECH STACK",
        "m_contribs": "Yearly Contributions",
        "m_streak": "Current Streak",
        "m_stars": "Total Stars",
        "m_forks": "Total Forks",
        "m_repos_mix": "Repos (Public + Private)",
        "m_repos": "Public Repositories",
        "m_followers": "Followers",
        "footer_top": "DonMatteo Eco System  •  Official Hub",
        "footer_sub": "VPN INFRASTRUCTURE  •  AUTO-INSTALLERS  •  DONMATTEO-SHOP",
    },
}


def get_actions_run_url() -> str:
    server = (os.getenv("GITHUB_SERVER_URL") or "https://github.com").rstrip("/")
    repo = os.getenv("GITHUB_REPOSITORY") or ""
    run_id = os.getenv("GITHUB_RUN_ID") or ""
    if repo and run_id:
        return f"{server}/{repo}/actions/runs/{run_id}"
    return f"{server}/{repo}/actions" if repo else ""


def build_gh_alert_card(badge_line: str, reason: str, details: list, run_url: str = "") -> str:
    repo_full = os.getenv("GITHUB_REPOSITORY") or f"{OWNER}/{OWNER}"
    ref_name = os.getenv("GITHUB_REF_NAME") or "main"
    run_num = os.getenv("GITHUB_RUN_NUMBER") or ""
    now_msk = datetime.now(timezone(timedelta(hours=3))).strftime("%d.%m.%Y %H:%M МСК")

    run_part = f" • запуск <code>#{html.escape(run_num)}</code>" if run_num else ""
    bullets = "\n".join(f"• {d}" for d in details)
    link_line = (
        f'\n🔗 <a href="{html.escape(run_url)}">Открыть запуск #{html.escape(run_num or "Actions")} в GitHub</a>'
        if run_url else ""
    )

    return (
        f"🐙 <b>GITHUB • DONMATTEO ECO SYSTEM</b>\n"
        f"<code>{html.escape(repo_full)}</code> • ветка <code>{html.escape(ref_name)}</code>{run_part}\n"
        f"━━━━━━━━━━━━━━━\n"
        f"{badge_line}\n"
        f"<b>Причина:</b> {reason}\n\n"
        f"{bullets}\n"
        f"• <b>Время:</b> <code>{now_msk}</code>"
        f"{link_line}"
    )


def send_tg_alert(message_html: str):
    if not TG_ALERT_TOKEN or not TG_ALERT_CHAT_ID:
        return
    try:
        payload = json.dumps({
            "chat_id": TG_ALERT_CHAT_ID,
            "text": message_html,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{TG_ALERT_TOKEN}/sendMessage",
            data=payload,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp.read()
        print("[alert] Telegram notification sent")
    except Exception as e:
        print(f"[alert] Telegram send failed: {type(e).__name__}")


def load_cache() -> dict:
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {}


def save_cache(cache: dict):
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[cache] save failed: {type(e).__name__}")


def load_catalog_safe(path: str = "catalog.yml") -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if not isinstance(data, dict):
            raise yaml.YAMLError("Корневой объект файла должен быть словарём")
        return data
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        loc = f"строка {mark.line + 1}, столбец {mark.column + 1}" if mark else "неизвестное место"
        detail = getattr(e, "problem", None) or str(e)
        print(f"[error] Invalid catalog.yml ({loc}): {detail}")
        msg = build_gh_alert_card(
            badge_line="⚠️ <b>Сбой парсинга конфигурации (<code>catalog.yml</code>)</b>",
            reason="Нарушен синтаксис YAML при редактировании файла.",
            details=[
                f"<b>Позиция:</b> <code>{html.escape(loc)}</code>",
                f"<b>Ошибка:</b> <code>{html.escape(str(detail)[:280])}</code>",
                "<b>Последствия:</b> Сборка остановлена до исправления файла; <code>README.md</code>, SVG и история аптайма не тронуты.",
            ],
            run_url=get_actions_run_url(),
        )
        send_tg_alert(msg)
        sys.exit(1)


def picture_tag(base_name: str, width: str, alt: str = "", align: str = "") -> str:
    al = f' align="{align}"' if align else ""
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: light)" srcset="./assets/{base_name}_light.svg" />'
        f'<source media="(prefers-color-scheme: dark)" srcset="./assets/{base_name}_dark.svg" />'
        f'<img src="./assets/{base_name}_dark.svg" width="{width}"{al} alt="{html.escape(alt)}" />'
        f'</picture>'
    )


def wrap_card_desc(text: str):
    clean = " ".join((text or "—").split())
    lines = textwrap.wrap(clean, width=44)
    if len(lines) <= 2:
        return lines, 13, 20, 92
    lines = textwrap.wrap(clean, width=50)
    if len(lines) > 3:
        last = lines[2]
        if len(last) > 47:
            last = last[:46].rstrip(" ,;:-") + "…"
        else:
            last = last.rstrip(" .,;:-") + "…"
        lines = lines[:2] + [last]
    return lines, 12, 17, 88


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


def fetch_private_repos():
    if not PRIVATE_TOKEN:
        return [], None
    result = []
    page = 1
    try:
        while True:
            data = api_get(
                f"https://api.github.com/user/repos?visibility=private&sort=pushed&per_page=100&page={page}",
                token_override=PRIVATE_TOKEN,
            )
            if not data:
                break
            result.extend(data)
            if len(data) < 100:
                break
            page += 1
        return result, None
    except urllib.error.HTTPError as e:
        print(f"[private] fetch_private_repos HTTP error: {e.code}")
        return [], e.code
    except Exception as e:
        print(f"[private] fetch_private_repos error: {type(e).__name__}")
        return [], "network"


def fetch_contribution_stats():
    tok = PRIVATE_TOKEN or TOKEN
    if not tok:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    try:
        payload = json.dumps({"query": query, "variables": {"login": OWNER}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {tok}",
                "Content-Type": "application/json",
                "User-Agent": "DonMatteo-HUD-Portal",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
        cal = (((data.get("data") or {}).get("user") or {}).get("contributionsCollection") or {}).get("contributionCalendar")
        if not cal:
            return None
        total = int(cal.get("totalContributions", 0))
        days = []
        for w in cal.get("weeks") or []:
            for d in w.get("contributionDays") or []:
                days.append((d.get("date", ""), int(d.get("contributionCount", 0))))
        days.sort(key=lambda x: x[0])

        streak = 0
        if days:
            idx = len(days) - 1
            if days[idx][1] == 0 and idx > 0:
                idx -= 1
            while idx >= 0 and days[idx][1] > 0:
                streak += 1
                idx -= 1

        print(f"[stats] GraphQL contributions: total_year={total}, streak={streak}")
        return {"total_year": total, "streak": streak}
    except Exception as e:
        print(f"[stats] GraphQL error: {type(e).__name__} {getattr(e, 'code', '')}")
        return None


def fetch_language_bytes(repos: dict, priv_repos: list) -> dict:
    totals = {}
    seen = set()
    targets = []

    for r in priv_repos:
        full = (r.get("full_name") or "").lower()
        if full and full not in seen:
            seen.add(full)
            targets.append((r, PRIVATE_TOKEN))

    for r in repos.values():
        full = (r.get("full_name") or "").lower()
        if not full or full in seen:
            continue
        if (r.get("name") or "").lower() == OWNER.lower():
            continue
        if r.get("fork") and r.get("stargazers_count", 0) == 0:
            continue
        seen.add(full)
        targets.append((r, PRIVATE_TOKEN or TOKEN))

    for r, tok in targets:
        lang_url = r.get("languages_url")
        fetched = False
        if lang_url:
            try:
                data = api_get(lang_url, token_override=tok)
                if isinstance(data, dict) and data:
                    for lg, b in data.items():
                        totals[lg] = totals.get(lg, 0) + int(b)
                    fetched = True
            except Exception:
                pass
        if not fetched:
            lg = r.get("language")
            if lg:
                totals[lg] = totals.get(lg, 0) + max(1024, int(r.get("size") or 10) * 1024)

    top_preview = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:6]
    print(f"[langs] auto bytes across {len(targets)} repos (priv={len(priv_repos)}): {top_preview}")
    return totals


def apply_auto_discover(cfg: dict, repos: dict) -> list:
    own = list(cfg.get("own_projects") or [])
    disc = cfg.get("discovery") or {}
    if not disc.get("auto_discover", False):
        return own

    known = {OWNER.lower()}
    for section in ("own_projects", "forks", "archive"):
        for item in cfg.get(section) or []:
            if item.get("repo"):
                known.add(str(item["repo"]).lower())
    for ig in disc.get("ignore_repos") or []:
        known.add(str(ig).strip().lower())

    discovered = []
    for r in sorted(repos.values(), key=lambda x: x.get("pushed_at") or "", reverse=True):
        name = r.get("name") or ""
        if not name or name.lower() in known:
            continue
        if r.get("fork") or r.get("archived") or r.get("private"):
            continue
        topics = [str(tp) for tp in (r.get("topics") or [])[:2]]
        raw_desc = (r.get("description") or "").strip()
        discovered.append({
            "repo": name,
            "tags": topics,
            "desc_ru": raw_desc or "Открытый проект экосистемы DonMatteo",
            "desc_en": raw_desc or "Public project of the DonMatteo ecosystem",
        })
        known.add(name.lower())

    if discovered:
        print(f"[discover] auto-added public repos: {[d['repo'] for d in discovered]}")
    return own + discovered


def resolve_private_entry(raw_name: str, shop_private: list):
    raw_low = (raw_name or "").lower()
    if not raw_low:
        return None
    best_item, best_score = None, 0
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
                return item
            if kw_low in raw_low:
                score += len(kw_low) * 2
        if score == 0:
            for w in disp.lower().replace("+", " ").replace("(", " ").replace(")", " ").split():
                if len(w) >= 4 and w not in ("donmatteo", "forks", "remnawave") and w in raw_low:
                    score += len(w)
        if score > best_score:
            best_score = score
            best_item = item
    return best_item


def classify_private_update(commit_msgs: list, disp_name: str, entry: dict):
    blob = " ".join(commit_msgs).lower()
    rules = [
        (("fix", "bug", "hotfix", "исправ", "фикс", "ошибк", "patch"), "исправления и повышение стабильности", "bugfixes & stability improvements"),
        (("feat", "add", "implement", "добав", "нов", "функц", "фич"), "новые функции и доработка ядра", "new features & core enhancements"),
        (("perf", "opt", "speed", "cache", "оптим", "ускор"), "оптимизация производительности", "performance & speed optimization"),
        (("sec", "auth", "ssl", "tls", "token", "безопас", "шифр"), "усиление безопасности и доступа", "security & access hardening"),
        (("ui", "ux", "css", "style", "front", "дизайн", "интерфейс", "кнопк"), "улучшение интерфейса и UX", "UI/UX design refinements"),
        (("docker", "nginx", "deploy", "install", "server", "ci", "установ", "сервер", "деплой", "конфиг"), "апдейт автодеплоя и серверных конфигов", "auto-deploy & server config update"),
        (("refactor", "clean", "rewrite", "рефакт", "перепис", "перераб"), "рефакторинг архитектуры модуля", "module architecture refactoring"),
    ]
    for keywords, ru_txt, en_txt in rules:
        if any(k in blob for k in keywords):
            return ru_txt, en_txt

    if entry and (entry.get("log_ru") or entry.get("log_en")):
        return (
            entry.get("log_ru") or "развитие и актуализация модуля",
            entry.get("log_en") or "module enhancements & sync",
        )

    dn = disp_name.lower()
    if "panel" in dn:
        return "апдейт автоустановщика панели Remnawave", "Remnawave panel installer update"
    if "node" in dn:
        return "обновление деплоя и тюнинга VPN-нод", "VPN node deployment & tuning update"
    if "cabinet" in dn:
        return "развитие внутреннего форка бота и кабинета", "internal bot & web cabinet upgrades"
    if "bot" in dn:
        return "апдейт автоустановщика бота и кабинета", "bot & cabinet auto-installer update"
    if "skaner" in dn or "myremnawave" in dn:
        return "обновление скриптов и сетевого сканера", "automation scripts & scanner update"
    return "развитие приватного модуля экосистемы", "private ecosystem module enhancements"


def inspect_private_repo_activity(r: dict, disp_name: str, entry: dict):
    full_name = r.get("full_name") or ""
    iso_ts = r.get("pushed_at") or r.get("updated_at") or ""
    commit_msgs = []
    recent_commits = 0
    release_tag = ""

    if full_name and PRIVATE_TOKEN:
        try:
            commits = api_get(
                f"https://api.github.com/repos/{full_name}/commits?per_page=8",
                token_override=PRIVATE_TOKEN,
            )
            if isinstance(commits, list) and commits:
                first_date_str = ((commits[0].get("commit") or {}).get("committer") or {}).get("date") or iso_ts
                if first_date_str:
                    iso_ts = first_date_str
                    ref_dt = datetime.fromisoformat(first_date_str.replace("Z", "+00:00"))
                    for c in commits:
                        c_info = c.get("commit") or {}
                        c_date_str = (c_info.get("committer") or {}).get("date") or ""
                        if c_date_str:
                            c_dt = datetime.fromisoformat(c_date_str.replace("Z", "+00:00"))
                            if (ref_dt - c_dt).total_seconds() <= 48 * 3600:
                                recent_commits += 1
                                commit_msgs.append((c_info.get("message") or "").splitlines()[0])
        except Exception:
            pass

        try:
            rel = api_get(f"https://api.github.com/repos/{full_name}/releases/latest", token_override=PRIVATE_TOKEN)
            rel_tag = rel.get("tag_name") or ""
            if rel_tag:
                release_tag = rel_tag
        except Exception:
            pass

    msg_ru, msg_en = classify_private_update(commit_msgs, disp_name, entry)
    if release_tag:
        badge_ru = badge_en = release_tag[:11]
    elif recent_commits > 0:
        badge_ru = f"+{recent_commits} комм."
        badge_en = f"+{recent_commits} comm."
    else:
        badge_ru = "ЯДРО"
        badge_en = "CORE"

    return {
        "iso_ts": iso_ts,
        "msg_ru": msg_ru,
        "msg_en": msg_en,
        "badge_ru": badge_ru,
        "badge_en": badge_en,
        "release_tag": release_tag,
        "lang": r.get("language") or "Core",
    }


def collect_private_telemetry(priv_repos: list, cfg: dict):
    shop_private = cfg.get("shop_private") or []
    card_meta = {}
    priv_log_entries = []
    now_utc = datetime.now(timezone.utc)

    for r in priv_repos[:10]:
        entry = resolve_private_entry(r.get("name", ""), shop_private)
        disp_name = entry["name"] if entry else "DonMatteo Private Core"
        info = inspect_private_repo_activity(r, disp_name, entry)
        iso_ts = info["iso_ts"]
        if not iso_ts:
            continue
        dt_part = iso_ts[:10]
        date_fmt = f"{dt_part[8:10]}.{dt_part[5:7]}" if len(dt_part) == 10 else "--.--"
        is_fresh = False
        try:
            push_dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
            is_fresh = (now_utc - push_dt).total_seconds() <= 7 * 86400
        except Exception:
            pass

        if entry:
            key = entry["name"].lower()
            prev = card_meta.get(key)
            if not prev or iso_ts > prev["iso_ts"]:
                card_meta[key] = {
                    "iso_ts": iso_ts,
                    "date_short": date_fmt,
                    "release_tag": info["release_tag"],
                    "is_fresh": is_fresh,
                }

        priv_log_entries.append({
            "ts": iso_ts, "date": date_fmt, "repo": disp_name, "lang": info["lang"],
            "is_private": True, "msg_ru": info["msg_ru"], "msg_en": info["msg_en"],
            "badge_ru": info["badge_ru"], "badge_en": info["badge_en"],
        })

    return card_meta, priv_log_entries


def fetch_activity_log(repos: dict, priv_log_entries: list, cfg: dict, limit: int = 5):
    manual_entries = []
    for m in cfg.get("manual_log") or []:
        manual_entries.append({
            "ts": "9999-99-99T00:00:00Z",
            "date": str(m.get("date", "--.--")),
            "repo": str(m.get("repo", "DonMatteo Private Core")),
            "lang": str(m.get("lang") or "Core"),
            "is_private": True,
            "msg_ru": str(m.get("msg_ru") or m.get("msg") or "обновление модуля"),
            "msg_en": str(m.get("msg_en") or m.get("msg") or "module updated"),
            "badge_ru": str(m.get("badge_ru") or "РЕЛИЗ"),
            "badge_en": str(m.get("badge_en") or "RELEASE"),
        })

    auto_entries = list(priv_log_entries)
    ignore_set = {OWNER.lower()}
    for ig in (cfg.get("discovery") or {}).get("ignore_repos") or []:
        ignore_set.add(str(ig).strip().lower())

    try:
        events = api_get(f"https://api.github.com/users/{OWNER}/events/public?per_page=30")
        for ev in events:
            repo_full = ev.get("repo", {}).get("name", "")
            repo_name = repo_full.split("/")[-1] if repo_full else OWNER
            if repo_name.lower() in ignore_set:
                continue
            iso_ts = ev.get("created_at") or ""
            dt = iso_ts[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            etype = ev.get("type", "")
            payload = ev.get("payload", {})
            lg = (repos.get(repo_name.lower()) or {}).get("language") or "Code"
            if etype == "PushEvent":
                commits = payload.get("commits") or []
                cnt = len(commits) or 1
                msg = commits[-1].get("message", "").splitlines()[0] if commits else "обновление репозитория"
                b_ru, b_en = f"+{cnt} комм.", f"+{cnt} comm."
            elif etype == "ReleaseEvent":
                tag = payload.get("release", {}).get("tag_name", "release")
                msg = f"выпущен релиз {tag}"
                b_ru = b_en = tag[:11]
            elif etype == "CreateEvent":
                ref_type = payload.get("ref_type", "repository")
                if ref_type == "repository":
                    msg_ru, msg_en = "публикация нового репозитория", "new repository published"
                else:
                    msg_ru = msg_en = f"created {ref_type} {payload.get('ref') or ''}".strip()
                b_ru, b_en = "NEW", "NEW"
            elif etype == "PublicEvent":
                msg_ru, msg_en = "репозиторий открыт в публичный доступ", "repository made public"
                b_ru, b_en = "PUBLIC", "PUBLIC"
            else:
                continue
            if etype in ("PushEvent", "ReleaseEvent"):
                msg_ru = msg_en = msg
            auto_entries.append({
                "ts": iso_ts, "date": date_fmt, "repo": repo_name, "lang": lg,
                "is_private": False, "msg_ru": msg_ru, "msg_en": msg_en,
                "badge_ru": b_ru, "badge_en": b_en,
            })
    except Exception:
        pass

    # Подмешиваем свежие публичные репозитории напрямую по дате pushed_at (на случай перевода из private в public)
    for r in repos.values():
        name = r.get("name") or ""
        if not name or name.lower() in ignore_set or r.get("fork") or r.get("archived"):
            continue
        iso_ts = r.get("pushed_at") or r.get("created_at") or ""
        if not iso_ts:
            continue
        dt = iso_ts[:10]
        date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
        lg = r.get("language") or "Code"
        stars = r.get("stargazers_count", 0)
        auto_entries.append({
            "ts": iso_ts, "date": date_fmt, "repo": name, "lang": lg,
            "is_private": False,
            "msg_ru": "публикация и обновление репозитория",
            "msg_en": "public repository published & updated",
            "badge_ru": f"★ {stars}" if stars > 0 else "PUBLIC",
            "badge_en": f"★ {stars}" if stars > 0 else "PUBLIC",
        })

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

    print(f"[activity] terminal rows: {[(e['date'], e['repo'], e['badge_ru']) for e in result[:limit]]}")
    return result[:limit]

    if len(result) < limit:
        seen_repos = {e["repo"].lower() for e in result}
        for r in sorted(repos.values(), key=lambda x: x.get("pushed_at") or "", reverse=True):
            name = r["name"]
            if name.lower() == OWNER.lower() or name.lower() in seen_repos:
                continue
            dt = (r.get("pushed_at") or "")[:10]
            date_fmt = f"{dt[8:10]}.{dt[5:7]}" if len(dt) == 10 else "--.--"
            lg = r.get("language") or "Code"
            stars = r.get("stargazers_count", 0)
            result.append({
                "date": date_fmt, "repo": name, "lang": lg, "is_private": False,
                "msg_ru": "синхронизация публичного репозитория",
                "msg_en": "public repository synced",
                "badge_ru": f"★ {stars}", "badge_en": f"★ {stars}",
            })
            seen_repos.add(name.lower())
            if len(result) >= limit:
                break

    print(f"[activity] terminal rows: {[(e['date'], e['repo'], e['badge_ru']) for e in result[:limit]]}")
    return result[:limit]


def probe_url(url: str):
    for attempt in range(2):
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
        if ok:
            return True, ms
        if attempt == 0:
            time.sleep(2)
    return False, 0


def check_services_and_history(checks_cfg: list, hist_path: str = "assets/uptime.json"):
    history = {}
    if os.path.exists(hist_path):
        try:
            with open(hist_path, "r", encoding="utf-8") as f:
                history = json.load(f) or {}
        except Exception:
            history = {}

    results = []
    now_utc = datetime.now(timezone.utc)
    now_iso = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    for idx, item in enumerate(checks_cfg[:4]):
        url = item.get("url", "")
        sid = item.get("id") or f"svc_{idx}"
        name_ru = item.get("name_ru", "Сервис")
        ok, ms = probe_url(url)

        bars = history.get(sid, [])
        if not isinstance(bars, list):
            bars = []
        prev_ok = bars[-1].get("ok", True) if bars else True

        bars.append({"ok": ok, "ms": ms, "ts": now_iso})
        bars = bars[-24:]
        history[sid] = bars

        ok_cnt = sum(1 for b in bars if b.get("ok"))
        uptime_pct = round((ok_cnt / len(bars)) * 100, 1) if bars else 100.0

        if prev_ok and not ok:
            msg = build_gh_alert_card(
                badge_line="🔴 <b>Мониторинг: сервис недоступен</b>",
                reason="Не получен успешный ответ после основной и повторной проверки хоста.",
                details=[
                    f"<b>Сервис:</b> <b>{html.escape(name_ru)}</b>",
                    f"<b>URL:</b> {html.escape(url)}",
                    f"<b>Аптайм (24 замера):</b> <code>{uptime_pct}%</code>",
                ],
                run_url=get_actions_run_url(),
            )
            send_tg_alert(msg)
        elif not prev_ok and ok:
            msg = build_gh_alert_card(
                badge_line="🟢 <b>Мониторинг: сервис восстановлен</b>",
                reason="Хост снова отвечает штатно после предыдущего сбоя.",
                details=[
                    f"<b>Сервис:</b> <b>{html.escape(name_ru)}</b>",
                    f"<b>URL:</b> {html.escape(url)}",
                    f"<b>Отклик:</b> <code>{ms} мс</code> • <b>Аптайм:</b> <code>{uptime_pct}%</code>",
                ],
                run_url=get_actions_run_url(),
            )
            send_tg_alert(msg)

        results.append({
            "id": sid,
            "name_ru": name_ru,
            "name_en": item.get("name_en", "Service"),
            "url": url,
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


def generate_section_header_svg(key: str, icon_type: str, kicker: str, title: str, badge_txt: str, col: str, grad_end: str, t: dict, lang: str, mode: str, dashed: bool = False) -> str:
    base = f"sechdr_{key}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    icons = {
        "layers": f'<polygon points="34,20 43,25 34,30 25,25" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.18"/><polyline points="25,29.5 34,34.5 43,29.5" stroke="{col}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><polyline points="25,34 34,39 43,34" stroke="{col}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.7"/>',
        "network": f'<circle cx="28" cy="24" r="3" stroke="{col}" stroke-width="1.6"/><circle cx="40" cy="24" r="3" stroke="{col}" stroke-width="1.6"/><circle cx="34" cy="35.5" r="3" stroke="{col}" stroke-width="1.6"/><line x1="31" y1="24" x2="37" y2="24" stroke="{col}" stroke-width="1.4"/><line x1="29.5" y1="26.8" x2="32.5" y2="32.8" stroke="{col}" stroke-width="1.4"/><line x1="38.5" y1="26.8" x2="35.5" y2="32.8" stroke="{col}" stroke-width="1.4"/>',
        "rocket": f'<path d="M34 19 C38 22 40 27 40 31.5 L34 29 L28 31.5 C28 27 30 22 34 19 Z" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.18"/><circle cx="34" cy="25.5" r="2" fill="{col}"/><path d="M30.5 33.5 L34 38 L37.5 33.5" stroke="{col}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
        "lock": f'<rect x="27" y="27.5" width="14" height="10" rx="2.5" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.18"/><path d="M30 27.5 V24 C30 21.8 31.8 20 34 20 C36.2 20 38 21.8 38 24 V27.5" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/><circle cx="34" cy="32.5" r="1.5" fill="{col}"/>',
        "roadmap": f'<circle cx="27" cy="34" r="2.6" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.2"/><circle cx="41" cy="23" r="2.6" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.2"/><path d="M29.5 34 H35 C37 34 38 32.5 38 30.5 V26.5 C38 24.5 39 23 41 23" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>',
        "fork": f'<circle cx="29" cy="23" r="2.6" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.2"/><circle cx="39" cy="23" r="2.6" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.2"/><circle cx="34" cy="35.5" r="2.6" stroke="{col}" stroke-width="1.6" fill="{col}" fill-opacity="0.2"/><path d="M29 25.6 V28.5 C29 30.8 34 30.5 34 33 M39 25.6 V28.5 C39 30.8 34 30.5 34 33" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>',
        "archive": f'<rect x="25.5" y="21" width="17" height="4.5" rx="1.5" stroke="{col}" stroke-width="1.5" fill="{col}" fill-opacity="0.14"/><path d="M27 25.5 V35.5 C27 36.6 27.9 37.5 29 37.5 H39 C40.1 37.5 41 36.6 41 35.5 V25.5" stroke="{col}" stroke-width="1.5"/><line x1="31.5" y1="30" x2="36.5" y2="30" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
        "terminal": f'<rect x="25.5" y="21" width="17" height="15.5" rx="2.5" stroke="{col}" stroke-width="1.5" fill="{col}" fill-opacity="0.14"/><polyline points="29,26 32.5,28.8 29,31.6" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><line x1="34.5" y1="31.6" x2="39" y2="31.6" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
        "chart": f'<rect x="26.5" y="30" width="3.5" height="7" rx="1" fill="{col}" opacity="0.7"/><rect x="32.2" y="25.5" width="3.5" height="11.5" rx="1" fill="{col}" opacity="0.88"/><rect x="38" y="21" width="3.5" height="16" rx="1" fill="{col}"/>',
    }
    border_attr = ' stroke-dasharray="6 4"' if dashed else ""
    border_op = "0.55" if dashed else "0.42"
    glow_op = "0.06" if dashed else t["glow_op"]
    badge_w = max(108, min(176, len(badge_txt) * 7 + 34))
    badge_x = 882 - badge_w
    badge_svg = ""
    if badge_txt:
        dot_svg = "" if dashed else f'<circle cx="{badge_x + 14}" cy="29" r="3" fill="{col}"/>'
        btx = badge_x + badge_w / 2 + (0 if dashed else 5)
        badge_svg = (
            f'<rect x="{badge_x}" y="17" width="{badge_w}" height="24" rx="12" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.45" stroke-width="1"{border_attr}/>'
            f'{dot_svg}'
            f'<text x="{btx}" y="32.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800" letter-spacing="0.5">{html.escape(badge_txt)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="58" viewBox="0 0 900 58" fill="none">
  <defs>
    <linearGradient id="shBg_{key}" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="{glow_op}"/><stop offset="45%" stop-color="{t['card_bg']}" stop-opacity="0.96"/><stop offset="100%" stop-color="{grad_end}" stop-opacity="0.06"/>
    </linearGradient>
    <linearGradient id="shTop_{key}" x1="0" y1="0" x2="360" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}"/><stop offset="100%" stop-color="{grad_end}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="shClip_{key}"><rect width="900" height="58" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#shClip_{key})">
    <rect width="900" height="58" fill="{t['card_bg']}"/>
    <rect width="900" height="58" fill="url(#shBg_{key})"/>
    <rect x="0" y="0" width="360" height="2.5" fill="url(#shTop_{key})"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="56.5" rx="13.25" stroke="{col}" stroke-opacity="{border_op}" stroke-width="1.3"{border_attr}/>
  <rect x="16" y="11" width="36" height="36" rx="10" fill="{col}" fill-opacity="0.13" stroke="{col}" stroke-opacity="0.4" stroke-width="1.1"/>
  {icons.get(icon_type, icons['rocket'])}
  <text x="64" y="23.5" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.8" font-weight="800" letter-spacing="1.1">{html.escape(kicker)}</text>
  <text x="64" y="43.5" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="17" font-weight="800">{html.escape(title)}</text>
  {badge_svg}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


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


def resolve_announcement(ann_cfg: dict, log_entries: list) -> dict:
    res = dict(ann_cfg or {})
    mode = str(res.get("mode", "manual")).lower()

    if mode == "manual":
        exp_raw = str(res.get("expires") or "").strip()
        if exp_raw:
            try:
                exp_date = datetime.strptime(exp_raw, "%Y-%m-%d").date()
                today_msk = datetime.now(timezone(timedelta(hours=3))).date()
                if today_msk > exp_date:
                    print(f"[announcement] manual banner expired ({exp_raw}), switching to auto")
                    mode = "auto"
            except ValueError:
                print(f"[announcement] invalid expires format: {exp_raw}")

    if mode != "auto" or not log_entries:
        return res

    excludes = [str(x).strip().lower() for x in (res.get("exclude") or []) if str(x).strip()]
    candidates = [
        e for e in log_entries
        if not any(ex in (e.get("repo") or "").lower() for ex in excludes)
    ] or list(log_entries)

    top = candidates[0]
    date_str = top.get("date") or ""
    b_raw = str(top.get("badge_ru") or "").strip()
    is_release = bool(b_raw) and any(ch.isdigit() for ch in b_raw) and not b_raw.startswith(("+", "★"))
    same_day = [e for e in candidates if e.get("date") == date_str]

    if is_release:
        res["badge_ru"] = b_raw[:10]
        res["badge_en"] = b_raw[:10]
        res["text_ru"] = f"{top['repo']}: {top['msg_ru']} ({date_str})"
        res["text_en"] = f"{top['repo']}: {top['msg_en']} ({date_str})"
    elif len(same_day) >= 2:
        short_names = []
        for e in same_day[:3]:
            nm = e["repo"].split(" (")[0].strip()
            if nm not in short_names:
                short_names.append(nm)
        names_str = ", ".join(short_names)
        res["badge_ru"] = f"UPD {date_str}" if date_str else "АПДЕЙТ"
        res["badge_en"] = f"UPD {date_str}" if date_str else "UPDATE"
        res["text_ru"] = f"Обновлены {names_str}: {top['msg_ru']}"
        res["text_en"] = f"Updated {names_str}: {top['msg_en']}"
    else:
        res["badge_ru"] = f"UPD {date_str}" if date_str else "АПДЕЙТ"
        res["badge_en"] = f"UPD {date_str}" if date_str else "UPDATE"
        res["text_ru"] = f"{top['repo']} — {top['msg_ru']}"
        res["text_en"] = f"{top['repo']} — {top['msg_en']}"

    return res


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


def generate_live_status_card_svg(idx: int, r: dict, t: dict, lang: str, mode: str, compact: bool = False) -> str:
    base = f"status_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    now_msk = datetime.now(timezone(timedelta(hours=3)))
    if lang == "ru":
        stamp = f"{now_msk.strftime('%d.%m %H:%M')} МСК"
        sub_lbl = "24 ЗАМЕРА" if compact else "ЖИВОЙ АПТАЙМ • 24 ЗАМЕРА"
        ping_txt = f"{r['ms']} мс" if r["ok"] else "Офлайн"
        state_txt = f"ОНЛАЙН • {r['ms']} мс" if r["ok"] else "ОФЛАЙН"
    else:
        stamp = f"{now_msk.strftime('%b %d, %H:%M')} UTC+3"
        sub_lbl = "24 CHECKS" if compact else "LIVE UPTIME • 24 CHECKS"
        ping_txt = f"{r['ms']} ms" if r["ok"] else "Offline"
        state_txt = f"ONLINE • {r['ms']} ms" if r["ok"] else "OFFLINE"

    col = t["green"] if r["ok"] else t["red"]
    nm = html.escape(r[f"name_{lang}"])
    bars_data = r.get("bars", [])
    total_slots = 24
    pad_slots = max(0, total_slots - len(bars_data))

    if compact:
        w = 294
        pad_x = 16
        inner_w = w - pad_x * 2
        bw = 7.2
        step = (inner_w - bw) / (total_slots - 1)
        bar_svgs = []
        for s_idx in range(total_slots):
            bx = round(pad_x + s_idx * step, 1)
            if s_idx < pad_slots:
                bcol, bop = t["border"], "0.55"
            else:
                entry = bars_data[s_idx - pad_slots]
                bcol, bop = (t["green"], "0.92") if entry.get("ok") else (t["red"], "0.95")
            bar_svgs.append(f'<rect x="{bx}" y="54" width="{bw}" height="25" rx="2.4" fill="{bcol}" fill-opacity="{bop}"/>')

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="114" viewBox="0 0 {w} 114" fill="none">
  <style>
    @keyframes spPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .sp {{ animation: spPulse 2s ease-in-out infinite; }}
  </style>
  <rect width="{w}" height="114" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="112.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="16" width="3.5" height="82" rx="1.75" fill="{col}"/>
  <circle class="sp" cx="19" cy="22" r="4.2" fill="{col}"/>
  <text x="31" y="27" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5" font-weight="800">{nm}</text>
  <text x="{pad_x}" y="44.5" fill="{col}" font-family="Consolas, monospace" font-size="11.5" font-weight="700">{html.escape(state_txt)}</text>
  <text x="{w - pad_x}" y="44.5" text-anchor="end" fill="{col}" font-family="Consolas, monospace" font-size="12" font-weight="800">{r['uptime']}%</text>
  {"".join(bar_svgs)}
  <text x="{pad_x}" y="98" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10" font-weight="700" letter-spacing="0.4">{sub_lbl}</text>
  <text x="{w - pad_x}" y="98" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10">{html.escape(stamp)}</text>
</svg>'''
    else:
        right_txt = f"{ping_txt}  •  {r['uptime']}%"
        inner_w = 400
        step = inner_w / total_slots
        bw = round(step - 4.8, 1)
        bar_svgs = []
        for s_idx in range(total_slots):
            bx = round(20 + s_idx * step, 1)
            if s_idx < pad_slots:
                bcol, bop = t["border"], "0.55"
            else:
                entry = bars_data[s_idx - pad_slots]
                bcol, bop = (t["green"], "0.92") if entry.get("ok") else (t["red"], "0.95")
            bar_svgs.append(f'<rect x="{bx}" y="48" width="{bw}" height="28" rx="3.5" fill="{bcol}" fill-opacity="{bop}"/>')

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="114" viewBox="0 0 440 114" fill="none">
  <style>
    @keyframes spPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .sp {{ animation: spPulse 2s ease-in-out infinite; }}
  </style>
  <rect width="440" height="114" rx="14" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="438.5" height="112.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="0" y="18" width="3.5" height="78" rx="1.75" fill="{col}"/>
  <circle class="sp" cx="22" cy="26" r="4.5" fill="{col}"/>
  <text x="35" y="31" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14" font-weight="800">{nm}</text>
  <text x="420" y="30.5" text-anchor="end" fill="{col}" font-family="Consolas, monospace" font-size="12.5" font-weight="700">{html.escape(right_txt)}</text>
  {"".join(bar_svgs)}
  <text x="20" y="96" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.5">{sub_lbl}</text>
  <text x="420" y="96" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5">{html.escape(stamp)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_top_button_svg(idx: int, icon_type: str, label: str, accent: str, t: dict, lang: str, mode: str, svg_w: int = 210) -> str:
    base = f"btn_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    icons = {
        "globe": f'<circle cx="24" cy="23" r="8" stroke="{accent}" stroke-width="1.8"/><ellipse cx="24" cy="23" rx="3.8" ry="8" stroke="{accent}" stroke-width="1.5"/><line x1="16" y1="23" x2="32" y2="23" stroke="{accent}" stroke-width="1.5"/>',
        "bot": f'<path d="M16 23 L32 16 L28.5 30 L23.5 26 L20.5 28.5 L21 24.5 L28 19 L19.5 23.8 Z" fill="{accent}"/>',
        "shield": f'<path d="M24 14 L32 17.5 V23.5 C32 28 28.5 31 24 32.5 C19.5 31 16 28 16 23.5 V17.5 Z" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.18"/>',
        "blacklist": f'<path d="M24 13.8 L32 17.3 V23.5 C32 28 28.5 31 24 32.5 C19.5 31 16 28 16 23.5 V17.3 Z" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.16"/><circle cx="24" cy="23.2" r="3.5" stroke="{accent}" stroke-width="1.5"/><line x1="21.7" y1="25.5" x2="26.3" y2="20.9" stroke="{accent}" stroke-width="1.5" stroke-linecap="round"/>',
        "group": f'<circle cx="21.5" cy="20" r="3" stroke="{accent}" stroke-width="1.7"/><circle cx="28" cy="21" r="2.3" stroke="{accent}" stroke-width="1.5"/><path d="M16 29.5 C16.5 26.2 19 25 21.5 25 C24 25 26.5 26.2 27 29.5" stroke="{accent}" stroke-width="1.7" stroke-linecap="round"/><path d="M26.5 25.5 C28.5 25.5 30.5 26.5 31.2 29.5" stroke="{accent}" stroke-width="1.5" stroke-linecap="round"/>',
        "repo": f'<rect x="16.5" y="16" width="15" height="14" rx="2.5" stroke="{accent}" stroke-width="1.8" fill="{accent}" fill-opacity="0.14"/><line x1="16.5" y1="21" x2="31.5" y2="21" stroke="{accent}" stroke-width="1.5"/>',
    }
    tx = 41 if svg_w < 200 else 44
    fsize = "13" if svg_w < 200 else "13.5"
    bar_w = 48 if svg_w < 200 else 54
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="46" viewBox="0 0 {svg_w} 46" fill="none">
  <defs>
    <radialGradient id="bgb" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(26 23) scale(140 50)">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="{svg_w}" height="46" rx="12" fill="{t['card_bg']}"/>
  <rect width="{svg_w}" height="46" rx="12" fill="url(#bgb)"/>
  <rect x="0.75" y="0.75" width="{svg_w - 1.5}" height="44.5" rx="11.25" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>
  <rect x="20" y="0" width="{bar_w}" height="2.2" rx="1.1" fill="{accent}"/>
  {icons.get(icon_type, icons['globe'])}
  <text x="{tx}" y="27.5" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="{fsize}" font-weight="700">{html.escape(label)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_architecture_svg(arch_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/arch_{lang}_{mode}.svg"
    cfg = arch_cfg or {}
    palette_cycle = [t["green"], t["primary"], t["secondary"], t["accent"]]

    deploy_raw = cfg.get("deploy_nodes") or []
    flow_raw = cfg.get("flow_nodes") or cfg.get("nodes") or []

    if not deploy_raw:
        if lang == "ru":
            deploy_raw = [
                {"tag_ru": "АВТОНОМНО • donmatteo-bot", "title_ru": "Бот и Веб-кабинет", "color": "green",
                 "lines_ru": ["• Оригинал или свой форк (.env)", "• Автомиграция PostgreSQL 18", "• Psiphon для ИИ + UFW/nftables", "• SSL: CertWarden / Certbot / свой"]},
                {"tag_ru": "АВТОНОМНО • donmatteo-panel", "title_ru": "Панель и SSL-центр", "color": "primary",
                 "lines_ru": ["• Remnawave + SSO TinyAuth", "• Sub-страница и TG Mini-App", "• Центр SSL CertWarden (опция)", "• Certbot / ручной SSL + nftables"]},
                {"tag_ru": "АВТОНОМНО • donmatteo-node", "title_ru": "Кластер VPN-нод", "color": "secondary",
                 "lines_ru": ["• Xray (cdnfix) + CDN + Real IP", "• selfsteal + медиа-заглушка CDN", "• L3-L7 nftables + Self-Heal", "• Psiphon / WARP + доп. страны"]},
            ]
        else:
            deploy_raw = [
                {"tag_en": "STANDALONE • donmatteo-bot", "title_en": "Bot & Web Cabinet", "color": "green",
                 "lines_en": ["• Original or any fork via .env", "• Auto PostgreSQL 18 + Rollback", "• Psiphon for AI + UFW/nftables", "• SSL: CertWarden / Certbot / own"]},
                {"tag_en": "STANDALONE • donmatteo-panel", "title_en": "Panel & SSL Center", "color": "primary",
                 "lines_en": ["• Remnawave + TinyAuth SSO", "• Sub Page & Telegram Mini-App", "• CertWarden SSL Hub (optional)", "• Certbot / Manual SSL + nftables"]},
                {"tag_en": "STANDALONE • donmatteo-node", "title_en": "VPN Node Fleet", "color": "secondary",
                 "lines_en": ["• Xray (cdnfix) + CDN + Real IP", "• selfsteal + CDN stealth media", "• L3-L7 nftables + Self-Heal", "• Psiphon / WARP + Extra Geo"]},
            ]

    if not flow_raw:
        if lang == "ru":
            flow_raw = [
                {"tag_ru": "01 • ПОДПИСКА", "title_ru": "Клиент и Бот", "sub1_ru": "Оплата в боте / кабинете", "sub2_ru": "Импорт в 1 клик (Happ/Xray)", "color": "primary"},
                {"tag_ru": "02 • ТРАНСПОРТ", "title_ru": "Вход в сеть", "sub1_ru": "Reality • Hysteria2 • XHTTP", "sub2_ru": "CDN-туннели + реальный IP", "color": "green"},
                {"tag_ru": "03 • ЗАЩИТА НОДЫ", "title_ru": "Маскировка", "sub1_ru": "nftables + сайт selfsteal", "sub2_ru": "Медиа-заглушка CDN • cdnfix", "color": "secondary"},
                {"tag_ru": "04 • ВЫХОД", "title_ru": "Маршрутизация", "sub1_ru": "Прямой выход с IP ноды", "sub2_ru": "Psiphon (AI/страны) • WARP", "color": "accent"},
            ]
        else:
            flow_raw = [
                {"tag_en": "01 • SUBSCRIPTION", "title_en": "Client & Bot", "sub1_en": "Checkout in Bot / Portal", "sub2_en": "1-Click Import (Happ/Xray)", "color": "primary"},
                {"tag_en": "02 • TRANSPORT", "title_en": "Network Entry", "sub1_en": "Reality • Hysteria2 • XHTTP", "sub2_en": "CDN Tunnels + Real Client IP", "color": "green"},
                {"tag_en": "03 • HARDENING", "title_en": "Node Shield", "sub1_en": "nftables + selfsteal stub", "sub2_en": "CDN Stealth Media • cdnfix", "color": "secondary"},
                {"tag_en": "04 • EGRESS", "title_en": "Smart Routing", "sub1_en": "Direct Node IP Egress", "sub2_en": "Psiphon (AI/Geo) • WARP", "color": "accent"},
            ]

    stage1_lbl = str(cfg.get(f"stage1_{lang}") or ("УРОВЕНЬ 1 • НЕЗАВИСИМЫЕ GO-АГЕНТЫ (ВМЕСТЕ ИЛИ ПО ОТДЕЛЬНОСТИ)" if lang == "ru" else "LAYER 1 • STANDALONE GO AGENTS (TOGETHER OR INDEPENDENTLY)"))
    stage1_badge = str(cfg.get(f"stage1_badge_{lang}") or "SSL: CERTWARDEN / CERTBOT / OWN")
    mesh_lbl = str(cfg.get(f"mesh_{lang}") or ("МОДУЛЬНОСТЬ: каждый агент автономен  •  Опционально: CertWarden SSL от панели или Certbot / свои SSL" if lang == "ru" else "MODULARITY: every agent runs standalone  •  Optional: Panel CertWarden SSL or Certbot / own SSL"))
    stage2_lbl = str(cfg.get(f"stage2_{lang}") or ("УРОВЕНЬ 2 • КАК ПОДКЛЮЧАЕТСЯ КЛИЕНТ И ИДЁТ ТРАФИК" if lang == "ru" else "LAYER 2 • CLIENT CONNECTION & TRAFFIC FLOW"))
    foot = str(cfg.get(f"footer_{lang}") or cfg.get("footer") or ("ЭКСПЛУАТАЦИЯ: ФОНОВЫЕ ОБНОВЛЕНИЯ (--UPDATE / --JOB)  •  NA-STATUS / NA-TOP  •  SELF-HEAL" if lang == "ru" else "OPS: BACKGROUND UPDATES (--UPDATE / --JOB)  •  NA-STATUS / NA-TOP  •  SELF-HEAL"))

    deploy_boxes = []
    d_count = min(3, len(deploy_raw))
    d_gap = 35
    d_bw = (856 - (d_count - 1) * d_gap) // d_count
    for i, n in enumerate(deploy_raw[:3]):
        x = 22 + i * (d_bw + d_gap)
        c_key = str(n.get("color") or "").strip()
        col = t.get(c_key, c_key) if c_key else palette_cycle[i % 4]
        tag = str(n.get(f"tag_{lang}") or n.get("tag") or f"0{i + 1}")
        title = str(n.get(f"title_{lang}") or n.get("title") or "Server")
        lines = n.get(f"lines_{lang}") or n.get("lines") or []
        lines_svg = "".join(
            f'<text x="{x + 14}" y="{112 + li * 19}" fill="{t["text_body"] if li == 0 else t["text_sub"]}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5">{html.escape(str(ln)[:35])}</text>'
            for li, ln in enumerate(lines[:4])
        )
        is_hub = (i == 1 and d_count == 3)
        stroke_op = "0.75" if is_hub else "0.52"
        deploy_boxes.append(
            f'<rect x="{x}" y="42" width="{d_bw}" height="154" rx="14" fill="{t["card_bg"]}" stroke="{col}" stroke-opacity="{stroke_op}" stroke-width="1.5"/>'
            f'<rect x="{x + 18}" y="42" width="76" height="3" rx="1.5" fill="{col}"/>'
            f'<text x="{x + 14}" y="64" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800" letter-spacing="0.5">{html.escape(tag)}</text>'
            f'<circle class="ap{i}" cx="{x + d_bw - 16}" cy="60" r="3.5" fill="{col}"/>'
            f'<text x="{x + 14}" y="88" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15.5" font-weight="800">{html.escape(title)}</text>'
            f'<line x1="{x + 14}" y1="96" x2="{x + d_bw - 14}" y2="96" stroke="{t["border"]}" stroke-width="1"/>'
            + lines_svg
        )

    deploy_conns = ""
    if d_count == 3:
        g1 = 22 + d_bw
        deploy_conns += (
            f'<line x1="{g1}" y1="108" x2="{g1 + d_gap}" y2="108" stroke="{t["border"]}" stroke-width="2"/>'
            f'<line class="flow" x1="{g1}" y1="108" x2="{g1 + d_gap}" y2="108" stroke="{t["green"]}" stroke-width="2" stroke-dasharray="5 5"/>'
            f'<polygon points="{g1 + d_gap},108 {g1 + d_gap - 7},104 {g1 + d_gap - 7},112" fill="{t["green"]}"/>'
            f'<line x1="{g1}" y1="128" x2="{g1 + d_gap}" y2="128" stroke="{t["border"]}" stroke-width="2"/>'
            f'<line class="flowRev" x1="{g1}" y1="128" x2="{g1 + d_gap}" y2="128" stroke="{t["primary"]}" stroke-width="2" stroke-dasharray="5 5"/>'
            f'<polygon points="{g1},128 {g1 + 7},124 {g1 + 7},132" fill="{t["primary"]}"/>'
        )
        g2 = 22 + 2 * d_bw + d_gap
        deploy_conns += (
            f'<line x1="{g2}" y1="108" x2="{g2 + d_gap}" y2="108" stroke="{t["border"]}" stroke-width="2"/>'
            f'<line class="flow" x1="{g2}" y1="108" x2="{g2 + d_gap}" y2="108" stroke="{t["primary"]}" stroke-width="2" stroke-dasharray="5 5"/>'
            f'<polygon points="{g2 + d_gap},108 {g2 + d_gap - 7},104 {g2 + d_gap - 7},112" fill="{t["primary"]}"/>'
            f'<line x1="{g2}" y1="128" x2="{g2 + d_gap}" y2="128" stroke="{t["border"]}" stroke-width="2"/>'
            f'<line class="flow" x1="{g2}" y1="128" x2="{g2 + d_gap}" y2="128" stroke="{t["secondary"]}" stroke-width="2" stroke-dasharray="5 5"/>'
            f'<polygon points="{g2 + d_gap},128 {g2 + d_gap - 7},124 {g2 + d_gap - 7},132" fill="{t["secondary"]}"/>'
        )

    f_count = max(1, min(4, len(flow_raw)))
    f_gap = 24
    f_bw = (856 - (f_count - 1) * f_gap) // f_count
    flow_boxes = []
    flow_conns = ""
    f_palette = [t["primary"], t["green"], t["secondary"], t["accent"]]

    for i, n in enumerate(flow_raw[:4]):
        x = 22 + i * (f_bw + f_gap)
        c_key = str(n.get("color") or "").strip()
        col = t.get(c_key, c_key) if c_key else f_palette[i % 4]
        tag = str(n.get(f"tag_{lang}") or n.get("tag") or f"0{i + 1}")
        title = str(n.get(f"title_{lang}") or n.get("title") or "Step")
        sub1 = str(n.get(f"sub1_{lang}") or n.get("sub1") or "")
        sub2 = str(n.get(f"sub2_{lang}") or n.get("sub2") or "")
        flow_boxes.append(
            f'<rect x="{x}" y="272" width="{f_bw}" height="114" rx="13" fill="{t["card_bg"]}" stroke="{col}" stroke-opacity="0.52" stroke-width="1.4"/>'
            f'<rect x="{x + 14}" y="272" width="52" height="2.6" rx="1.3" fill="{col}"/>'
            f'<text x="{x + 12}" y="293" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10" font-weight="800" letter-spacing="0.5">{html.escape(tag)}</text>'
            f'<circle class="ap{i}" cx="{x + f_bw - 14}" cy="289" r="3" fill="{col}"/>'
            f'<text x="{x + 12}" y="317" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="14.5" font-weight="800">{html.escape(title)}</text>'
            f'<text x="{x + 12}" y="344" fill="{t["text_sub"]}" font-family="Consolas, monospace" font-size="10.8">{html.escape(sub1[:28])}</text>'
            f'<text x="{x + 12}" y="365" fill="{t["text_body"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="11">{html.escape(sub2[:28])}</text>'
        )
        if i < f_count - 1:
            cx = x + f_bw
            flow_conns += (
                f'<line x1="{cx}" y1="329" x2="{cx + f_gap}" y2="329" stroke="{t["border"]}" stroke-width="2.2"/>'
                f'<line class="flow" x1="{cx}" y1="329" x2="{cx + f_gap}" y2="329" stroke="{t["primary"]}" stroke-width="2.2" stroke-dasharray="5 5"/>'
                f'<polygon points="{cx + f_gap},329 {cx + f_gap - 7},324.5 {cx + f_gap - 7},333.5" fill="{t["primary"]}"/>'
            )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="426" viewBox="0 0 900 426" fill="none">
  <style>
    @keyframes dashFlow {{ to {{ stroke-dashoffset: -20; }} }}
    @keyframes dashFlowRev {{ to {{ stroke-dashoffset: 20; }} }}
    @keyframes aPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes aScan {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    .flow {{ animation: dashFlow 1.0s linear infinite; }}
    .flowRev {{ animation: dashFlowRev 1.0s linear infinite; }}
    .ascan {{ animation: aScan 5.2s linear infinite; }}
    .ap0 {{ animation: aPulse 2.0s ease-in-out infinite; }}
    .ap1 {{ animation: aPulse 2.0s ease-in-out infinite 0.5s; }}
    .ap2 {{ animation: aPulse 2.0s ease-in-out infinite 1.0s; }}
    .ap3 {{ animation: aPulse 2.0s ease-in-out infinite 1.5s; }}
  </style>
  <defs>
    <pattern id="archGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['border']}" stroke-width="0.7" stroke-opacity="{t['grid_op']}"/>
    </pattern>
    <radialGradient id="aGlow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(450 90) scale(420 180)">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="aScanG" x1="0" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="aClip"><rect width="900" height="426" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#aClip)">
    <rect width="900" height="426" fill="{t['bg1']}"/>
    <rect width="900" height="426" fill="url(#archGrid)"/>
    <rect width="900" height="426" fill="url(#aGlow)"/>
    <rect class="ascan" x="0" y="0" width="220" height="2.5" fill="url(#aScanG)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="424.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <text x="22" y="27" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="800" letter-spacing="0.7">{html.escape(stage1_lbl)}</text>
  <text x="878" y="27" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.5">{html.escape(stage1_badge)}</text>
  {deploy_conns}
  {"".join(deploy_boxes)}
  <rect x="22" y="208" width="856" height="28" rx="14" fill="{t['sub_bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="450" y="226" text-anchor="middle" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700" letter-spacing="0.4">{html.escape(mesh_lbl)}</text>
  <text x="22" y="259" fill="{t['green']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="800" letter-spacing="0.7">{html.escape(stage2_lbl)}</text>
  {flow_conns}
  {"".join(flow_boxes)}
  <text x="450" y="409" text-anchor="middle" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.7">{html.escape(foot)}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_terminal_svg(entries: list, t: dict, lang: str, mode: str):
    out_path = f"assets/terminal_{lang}_{mode}.svg"
    cmd = "tail -n 5 /var/log/donmatteo_activity.log"
    title = "donmatteo@ecosystem: ~/activity"
    live_lbl = "LIVE SYNC" if lang == "en" else "ОНЛАЙН-ЛОГ"
    foot_right = "PRIVATE CORE + PUBLIC TELEMETRY" if lang == "en" else "ПРИВАТНОЕ ЯДРО + ПУБЛИЧНЫЕ РЕПЫ"
    row_bg = t["sub_bg"] if mode == "dark" else t["card_bg"]

    rows = []
    for idx, ev in enumerate(entries[:5]):
        ry = 76 + idx * 40
        is_priv = bool(ev.get("is_private", True))
        accent = t["primary"] if is_priv else t["green"]
        lg_raw = ev.get("lang") or "Core"
        lg_col = LANG_COLORS.get(lg_raw, accent)
        lg_short = SHORT_LANG.get(lg_raw, lg_raw)[:8]

        repo_name = ev.get("repo", "Module")
        if len(repo_name) > 32:
            repo_name = repo_name[:30] + "…"

        raw_msg = ev.get(f"msg_{lang}", "")
        clean_msg = raw_msg if len(raw_msg) <= 45 else raw_msg[:42] + "…"
        badge_txt = ev.get(f"badge_{lang}") or ("ЯДРО" if lang == "ru" else "CORE")

        rows.append(
            f'<rect x="18" y="{ry}" width="864" height="34" rx="9" fill="{row_bg}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="18" y="{ry + 7}" width="3.5" height="20" rx="1.75" fill="{accent}"/>'
            f'<text x="32" y="{ry + 21.5}" fill="{t["text_muted"]}" font-family="Consolas, monospace" font-size="11.5" font-weight="700">{html.escape(ev["date"])}</text>'
            f'<rect x="78" y="{ry + 7}" width="76" height="20" rx="6" fill="{lg_col}" fill-opacity="0.14" stroke="{lg_col}" stroke-opacity="0.45" stroke-width="1"/>'
            f'<circle cx="88" cy="{ry + 17}" r="3" fill="{lg_col}"/>'
            f'<text x="96" y="{ry + 20.8}" fill="{lg_col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800">{html.escape(lg_short)}</text>'
            f'<text x="166" y="{ry + 21.5}" fill="{t["text_main"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12.5" font-weight="700">{html.escape(repo_name)}</text>'
            f'<text x="418" y="{ry + 21.5}" fill="{accent}" font-family="Consolas, monospace" font-size="13" font-weight="700">→</text>'
            f'<text x="436" y="{ry + 21.5}" fill="{t["text_body"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12.5">{html.escape(clean_msg)}</text>'
            f'<rect x="780" y="{ry + 6}" width="92" height="22" rx="11" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>'
            f'<text x="826" y="{ry + 20.5}" text-anchor="middle" fill="{accent}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800">{html.escape(badge_txt)}</text>'
        )

    h = 76 + len(entries[:5]) * 40 + 34
    prompt_y = h - 13

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" fill="none">
  <style>
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes tPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes tScan {{ 0% {{ transform: translateX(-200px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    .cur {{ animation: blink 1s step-end infinite; }}
    .tp {{ animation: tPulse 2s ease-in-out infinite; }}
    .ts {{ animation: tScan 5s linear infinite; }}
  </style>
  <defs>
    <radialGradient id="tGlow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(840 16) rotate(145) scale(360 180)">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="tScanG" x1="0" y1="0" x2="200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="tClip"><rect width="900" height="{h}" rx="15"/></clipPath>
  </defs>
  <g clip-path="url(#tClip)">
    <rect width="900" height="{h}" fill="{t['bg1']}"/>
    <rect width="900" height="{h}" fill="url(#tGlow)"/>
    <path d="M0 15 C0 6.7 6.7 0 15 0 H885 C893.3 0 900 6.7 900 15 V38 H0 Z" fill="{t['card_bg']}"/>
    <rect class="ts" x="0" y="0" width="200" height="2.5" fill="url(#tScanG)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="{h - 1.5}" rx="14.25" stroke="{t['border']}" stroke-width="1.5"/>
  <line x1="1" y1="38" x2="899" y2="38" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="22" cy="19" r="5" fill="#ef4444"/>
  <circle cx="38" cy="19" r="5" fill="#f59e0b"/>
  <circle cx="54" cy="19" r="5" fill="#10b981"/>
  <text x="450" y="23" text-anchor="middle" fill="{t['text_sub']}" font-family="Consolas, monospace" font-size="12" font-weight="600">{title}</text>
  <rect x="766" y="8" width="116" height="22" rx="11" fill="{t['green']}" fill-opacity="0.14" stroke="{t['green']}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="tp" cx="779" cy="19" r="3.5" fill="{t['green']}"/>
  <text x="830" y="22.5" text-anchor="middle" fill="{t['green']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10" font-weight="800" letter-spacing="0.5">{live_lbl}</text>
  <text x="20" y="61" font-family="Consolas, monospace" font-size="12.5">
    <tspan fill="{t['green']}" font-weight="700">root@donmatteo</tspan><tspan fill="{t['text_muted']}">:</tspan><tspan fill="{t['secondary']}">~</tspan><tspan fill="{t['text_main']}">$ {cmd}</tspan>
  </text>
  {"".join(rows)}
  <text x="20" y="{prompt_y}" font-family="Consolas, monospace" font-size="12" fill="{t['green']}">root@donmatteo:~$ <tspan class="cur" fill="{t['primary']}">█</tspan></text>
  <text x="880" y="{prompt_y}" text-anchor="end" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.6">{foot_right}</text>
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

    tags = item.get("tags") or []
    stack = item.get("stack") or meta.get("language") or "Shell"
    scope_override = item.get(f"scope_{lang}") or item.get("scope")
    if scope_override:
        meta_str = scope_override
    elif tags:
        meta_str = f"{stack} • {' • '.join(tags)}"
    else:
        fallback_tag = ("Форк" if is_fork else "Проект") if lang == "ru" else ("Fork" if is_fork else "Project")
        meta_str = f"{stack} • {fallback_tag}"
    if len(meta_str) > 36:
        meta_str = meta_str[:33] + "…"

    desc_raw = item.get(f"desc_{lang}") or item.get(f"note_{lang}") or item.get("desc") or item.get("note") or meta.get("description") or "—"
    stars = meta.get("stargazers_count", 0)
    forks = meta.get("forks_count", 0)
    upd = format_date(meta.get("pushed_at", ""), lang)
    cta_raw = item.get(f"cta_{lang}") or item.get("cta") or (("АРХИВ ↗" if lang == "ru" else "ARCHIVE ↗") if is_archived else txt["open_cta"])
    cta_txt = html.escape(cta_raw)
    metrics_str = f"★ {stars}   •   🍴 {forks}   •   {upd}"
    delay = round((idx % 4) * 0.5, 1)

    if is_archived:
        col = t["text_muted"]
        status_txt = "АРХИВ • READ-ONLY" if lang == "ru" else "ARCHIVED"
        badge_w = 126 if lang == "ru" else 88
        badge_x = 422 - badge_w
        clean = " ".join((desc_raw or "—").split())
        alines = textwrap.wrap(clean, width=48)
        if len(alines) > 2:
            alines = [alines[0], alines[1][:45].rstrip(" ,;:-") + "…"]
        desc_svg = "".join(
            f'<text x="20" y="{86 + i * 17}" fill="{t["text_muted"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="12">{html.escape(ln)}</text>'
            for i, ln in enumerate(alines)
        )
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="148" viewBox="0 0 440 148" fill="none">
  <defs>
    <pattern id="ah_{idx}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="10" stroke="{col}" stroke-width="3" stroke-opacity="0.28"/>
    </pattern>
    <clipPath id="aClip_{idx}"><rect width="440" height="148" rx="13"/></clipPath>
  </defs>
  <g clip-path="url(#aClip_{idx})">
    <rect width="440" height="148" fill="{t['sub_bg'] if mode == 'dark' else t['card_bg']}"/>
    <rect width="440" height="7" fill="url(#ah_{idx})"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="146.5" rx="12.25" stroke="{col}" stroke-opacity="0.52" stroke-width="1.3" stroke-dasharray="6 4"/>
  <rect x="20" y="18" width="22" height="22" rx="6" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.38" stroke-width="1"/>
  <rect x="25" y="23.5" width="12" height="3.2" rx="1" stroke="{col}" stroke-width="1.2"/>
  <path d="M26.2 26.8 V33.2 C26.2 33.9 26.8 34.5 27.5 34.5 H34.5 C35.2 34.5 35.8 33.9 35.8 33.2 V26.8" stroke="{col}" stroke-width="1.2"/>
  <line x1="29.5" y1="30" x2="32.5" y2="30" stroke="{col}" stroke-width="1.2" stroke-linecap="round"/>
  <text x="50" y="33" fill="{t['text_muted']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700">{html.escape(meta_str)}</text>
  <rect x="{badge_x}" y="18" width="{badge_w}" height="21" rx="10.5" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.4" stroke-width="1" stroke-dasharray="3 2"/>
  <text x="{badge_x + badge_w / 2}" y="31.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9" font-weight="800" letter-spacing="0.4">{html.escape(status_txt)}</text>
  <text x="20" y="63" fill="{t['text_body']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="16.5" font-weight="800">{html.escape(slug)}</text>
  {desc_svg}
  <line x1="20" y1="115" x2="420" y2="115" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 3" opacity="0.8"/>
  <text x="20" y="134" fill="{t['text_muted']}" font-family="Consolas, monospace" font-size="11" font-weight="700">{html.escape(metrics_str)}</text>
  <text x="420" y="134" text-anchor="end" fill="{t['text_sub']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="700">{cta_txt}</text>
</svg>'''
    elif is_fork:
        col = t["accent"]
        col2 = t["secondary"]
        status_txt = "ДОРАБОТАН" if lang == "ru" else "CUSTOM FORK"
        lang_dot = LANG_COLORS.get(stack.split("/")[0].strip(), col)
        lines, fsize, lstep, _ = wrap_card_desc(desc_raw)
        desc_svg = "".join(
            f'<text x="46" y="{88 + i * lstep}" fill="{t["text_sub"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="{fsize}">{html.escape(ln)}</text>'
            for i, ln in enumerate(lines)
        )
        pill_w = max(84, len(cta_raw) * 7 + 22)
        pill_x = 422 - pill_w
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="172" viewBox="0 0 440 172" fill="none">
  <style>
    @keyframes fPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .fdot {{ animation: fPulse 2.4s ease-in-out infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="fg_{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(22 86) scale(180 150)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="fClip_{idx}"><rect width="440" height="172" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#fClip_{idx})">
    <rect width="440" height="172" fill="{t['card_bg']}"/>
    <rect width="440" height="172" fill="url(#fg_{idx})"/>
    <rect x="0" y="0" width="36" height="172" fill="{col}" fill-opacity="0.06"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="170.5" rx="13.25" stroke="{col}" stroke-opacity="0.45" stroke-width="1.4"/>
  <line x1="18" y1="28" x2="18" y2="144" stroke="{col2}" stroke-width="2" stroke-opacity="0.75"/>
  <path d="M18 52 C18 68 30 68 30 82 V108" stroke="{col}" stroke-width="2" stroke-linecap="round"/>
  <circle cx="18" cy="28" r="4.2" fill="{t['card_bg']}" stroke="{col2}" stroke-width="2"/>
  <circle class="fdot" cx="30" cy="82" r="4.2" fill="{col}"/>
  <circle cx="18" cy="144" r="3.6" fill="{col2}"/>
  <circle cx="52" cy="26.5" r="4" fill="{lang_dot}"/>
  <text x="63" y="30.5" fill="{t['text_sub']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{html.escape(meta_str)}</text>
  <rect x="308" y="16" width="114" height="22" rx="11" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.5" stroke-width="1"/>
  <circle cx="321" cy="24" r="2" stroke="{col}" stroke-width="1.3"/><circle cx="327" cy="24" r="2" stroke="{col}" stroke-width="1.3"/><circle cx="324" cy="30.5" r="2" stroke="{col}" stroke-width="1.3"/>
  <path d="M321 26 V27.5 C321 28.5 324 28.5 324 28.5 M327 26 V27.5 C327 28.5 324 28.5 324 28.5" stroke="{col}" stroke-width="1.2"/>
  <text x="373" y="30.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.2" font-weight="800">{html.escape(status_txt)}</text>
  <text x="46" y="61" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18" font-weight="800">{html.escape(slug)}</text>
  {desc_svg}
  <line x1="46" y1="134" x2="422" y2="134" stroke="{t['border']}" stroke-width="1" opacity="0.8"/>
  <text x="46" y="155" fill="{t['text_muted']}" font-family="Consolas, monospace" font-size="11.5" font-weight="700">{html.escape(metrics_str)}</text>
  <rect x="{pill_x}" y="141" width="{pill_w}" height="22" rx="11" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.5" stroke-width="1"/>
  <text x="{pill_x + pill_w / 2}" y="155.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800">{cta_txt}</text>
</svg>'''
    else:
        col = t["green"]
        col2 = t["primary"]
        status_txt = txt["badge_active"]
        lang_dot = LANG_COLORS.get(stack.split("/")[0].strip(), col)
        sl = slug.lower()
        if "blacklist" in sl:
            icon_col = t["red"]
            proj_icon = (
                f'<path d="M34 50.5 L41 53.5 V58.8 C41 62.6 38 65.2 34 66.5 C30 65.2 27 62.6 27 58.8 V53.5 Z" stroke="{icon_col}" stroke-width="1.6" fill="{icon_col}" fill-opacity="0.16"/>'
                f'<circle cx="34" cy="58.6" r="2.8" stroke="{icon_col}" stroke-width="1.3"/><line x1="32.1" y1="60.5" x2="35.9" y2="56.7" stroke="{icon_col}" stroke-width="1.3" stroke-linecap="round"/>'
            )
        elif "bridge" in sl or "flow" in sl:
            icon_col = col2
            proj_icon = (
                f'<circle cx="29" cy="58.5" r="2.8" stroke="{icon_col}" stroke-width="1.5" fill="{icon_col}" fill-opacity="0.2"/>'
                f'<circle cx="39" cy="58.5" r="2.8" stroke="{col}" stroke-width="1.5" fill="{col}" fill-opacity="0.2"/>'
                f'<path d="M31.8 56.8 C33.2 54.5 34.8 54.5 36.2 56.8 M31.8 60.2 C33.2 62.5 34.8 62.5 36.2 60.2" stroke="{icon_col}" stroke-width="1.4" stroke-linecap="round"/>'
            )
        elif sl == OWNER.lower():
            icon_col = col2
            proj_icon = (
                f'<circle cx="34" cy="58.5" r="7" stroke="{icon_col}" stroke-width="1.6"/>'
                f'<ellipse cx="34" cy="58.5" rx="3.2" ry="7" stroke="{icon_col}" stroke-width="1.3"/>'
                f'<line x1="27" y1="58.5" x2="41" y2="58.5" stroke="{icon_col}" stroke-width="1.3"/>'
            )
        else:
            icon_col = col
            proj_icon = (
                f'<polyline points="30.5,55 27,58.5 30.5,62" stroke="{icon_col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<polyline points="37.5,55 41,58.5 37.5,62" stroke="{icon_col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<line x1="35.2" y1="53.5" x2="32.8" y2="63.5" stroke="{col2}" stroke-width="1.4" stroke-linecap="round"/>'
            )

        lines, fsize, lstep, _ = wrap_card_desc(desc_raw)
        y_desc = 96 if len(lines) <= 2 else 91
        desc_svg = "".join(
            f'<text x="20" y="{y_desc + i * lstep}" fill="{t["text_sub"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="{fsize}">{html.escape(ln)}</text>'
            for i, ln in enumerate(lines)
        )
        pill_w = max(92, len(cta_raw) * 7 + 24)
        pill_x = 420 - pill_w
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="182" viewBox="0 0 440 182" fill="none">
  <style>
    @keyframes rPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes rScan {{ 0% {{ transform: translateX(-120px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .rdot {{ animation: rPulse 2.2s ease-in-out infinite {delay}s; }}
    .rscan {{ animation: rScan 5.4s linear infinite {delay}s; }}
  </style>
  <defs>
    <linearGradient id="ogTop_{idx}" x1="0" y1="0" x2="440" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}"/><stop offset="65%" stop-color="{col2}"/><stop offset="100%" stop-color="{col2}" stop-opacity="0.25"/>
    </linearGradient>
    <radialGradient id="rg_{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(410 18) rotate(135) scale(210 140)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rsg_{idx}" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col2}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="oDots_{idx}" width="12" height="12" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{col}" fill-opacity="0.18"/>
    </pattern>
    <clipPath id="rClip_{idx}"><rect width="440" height="182" rx="15"/></clipPath>
  </defs>
  <g clip-path="url(#rClip_{idx})">
    <rect width="440" height="182" fill="{t['card_bg']}"/>
    <rect width="440" height="182" fill="url(#rg_{idx})"/>
    <rect x="280" y="0" width="160" height="76" fill="url(#oDots_{idx})"/>
    <rect x="0" y="0" width="440" height="3.5" fill="url(#ogTop_{idx})"/>
    <rect class="rscan" x="0" y="0" width="120" height="3.5" fill="url(#rsg_{idx})"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="180.5" rx="14.25" stroke="{t['border']}" stroke-width="1.5"/>
  <path d="M 12 22 L 12 12 L 22 12" stroke="{col}" stroke-width="1.5" stroke-linecap="round" opacity="0.65"/>
  <path d="M 418 170 L 428 170 L 428 160" stroke="{col2}" stroke-width="1.5" stroke-linecap="round" opacity="0.65"/>
  <circle cx="24" cy="26.5" r="4" fill="{lang_dot}"/>
  <text x="35" y="30.5" fill="{t['text_sub']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{html.escape(meta_str)}</text>
  <rect x="326" y="16" width="96" height="21" rx="10.5" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.48" stroke-width="1"/>
  <circle class="rdot" cx="338" cy="26.5" r="3" fill="{col}"/>
  <text x="379" y="30" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.5" font-weight="800">{html.escape(status_txt)}</text>
  <rect x="20" y="44" width="28" height="28" rx="8" fill="{icon_col}" fill-opacity="0.13" stroke="{icon_col}" stroke-opacity="0.42" stroke-width="1.1"/>
  {proj_icon}
  <text x="58" y="64.5" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18" font-weight="800">{html.escape(slug)}</text>
  {desc_svg}
  <line x1="20" y1="140" x2="420" y2="140" stroke="{t['border']}" stroke-width="1" opacity="0.85"/>
  <text x="20" y="162" fill="{t['text_muted']}" font-family="Consolas, monospace" font-size="11.5" font-weight="700">{html.escape(metrics_str)}</text>
  <rect x="{pill_x}" y="148" width="{pill_w}" height="23" rx="11.5" fill="{col2}" fill-opacity="0.14" stroke="{col2}" stroke-opacity="0.52" stroke-width="1"/>
  <text x="{pill_x + pill_w / 2}" y="163" text-anchor="middle" fill="{col2}" font-family="Segoe UI, Consolas, sans-serif" font-size="10.5" font-weight="800">{cta_txt}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_private_card(idx: int, item: dict, live_meta: dict, t: dict, lang: str, mode: str) -> str:
    base = f"private_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    palette = [t["primary"], t["secondary"], t["accent"], t["green"]]
    col = palette[idx % len(palette)]
    delay = round((idx % 4) * 0.6, 1)

    name = html.escape(item.get("name", "Module"))
    scope = html.escape(item.get(f"scope_{lang}") or item.get("scope", ""))
    access = html.escape(item.get(f"access_{lang}") or item.get("access", "PRIVATE"))
    cta = html.escape(item.get(f"cta_{lang}") or item.get("cta") or I18N[lang]["open_cta"])

    desc_raw = item.get(f"desc_{lang}") or item.get("desc", "")
    lines, fsize, lstep, y0 = wrap_card_desc(desc_raw)
    desc_svg = "".join(
        f'<text x="20" y="{y0 + i * lstep}" fill="{t["text_sub"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="{fsize}">{html.escape(ln)}</text>'
        for i, ln in enumerate(lines)
    )

    live_svg = ""
    if live_meta:
        lx = 20
        if live_meta.get("is_fresh"):
            fb = I18N[lang]["fresh_badge"]
            live_svg += (
                f'<rect x="{lx}" y="144" width="62" height="20" rx="10" fill="{t["green"]}" fill-opacity="0.16" stroke="{t["green"]}" stroke-opacity="0.55" stroke-width="1"/>'
                f'<circle class="pdot" cx="{lx + 11}" cy="154" r="2.8" fill="{t["green"]}"/>'
                f'<text x="{lx + 37}" y="157.5" text-anchor="middle" fill="{t["green"]}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.2" font-weight="800">{fb}</text>'
            )
            lx += 70
        parts_txt = []
        if live_meta.get("release_tag"):
            parts_txt.append(live_meta["release_tag"][:10])
        if live_meta.get("date_short"):
            parts_txt.append(f"upd {live_meta['date_short']}")
        if parts_txt:
            live_svg += f'<text x="{lx}" y="158" fill="{t["text_muted"]}" font-family="Consolas, monospace" font-size="11.2" font-weight="700">{html.escape(" • ".join(parts_txt))}</text>'

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="180" viewBox="0 0 440 180" fill="none">
  <style>
    @keyframes glowPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes pScan {{ 0% {{ transform: translateX(-120px); opacity: 0; }} 20% {{ opacity: 0.85; }} 80% {{ opacity: 0.85; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .pdot {{ animation: glowPulse 2.2s ease-in-out infinite {delay}s; }}
    .pscan {{ animation: pScan 5.2s linear infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="pg_{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(410 15) rotate(135) scale(210 145)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="psg_{idx}" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="pHatch_{idx}" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
      <line x1="0" y1="0" x2="0" y2="10" stroke="{col}" stroke-width="1" stroke-opacity="0.14"/>
    </pattern>
    <clipPath id="pClip_{idx}"><rect width="440" height="180" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#pClip_{idx})">
    <rect width="440" height="180" fill="{t['card_bg']}"/>
    <rect width="440" height="180" fill="url(#pg_{idx})"/>
    <rect x="300" y="0" width="140" height="62" fill="url(#pHatch_{idx})"/>
    <rect class="pscan" x="0" y="0" width="120" height="2" fill="url(#psg_{idx})"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="178.5" rx="13.25" stroke="{col}" stroke-opacity="0.38" stroke-width="1.4"/>
  <rect x="0" y="18" width="4.5" height="108" rx="2.25" fill="{col}"/>
  <text x="20" y="30.5" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.2" font-weight="800">{scope}</text>
  <rect x="278" y="15" width="144" height="22" rx="11" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.48" stroke-width="1"/>
  <rect x="287.5" y="24.5" width="8.5" height="6.2" rx="1.4" stroke="{col}" stroke-width="1.2" fill="{col}" fill-opacity="0.2"/>
  <path d="M289.5 24.5 V22.4 C289.5 21.1 290.5 20.2 291.75 20.2 C293 20.2 294 21.1 294 22.4 V24.5" stroke="{col}" stroke-width="1.2"/>
  <text x="357" y="29.5" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.2" font-weight="800">{access}</text>
  <text x="20" y="61" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="18" font-weight="800">{name}</text>
  {desc_svg}
  <rect x="10" y="137" width="420" height="33" rx="9" fill="{t['sub_bg']}" stroke="{t['border']}" stroke-width="1"/>
  {live_svg}
  <text x="418" y="158" text-anchor="end" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.2" font-weight="800">{cta}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return base


def generate_roadmap_card(idx: int, item: dict, t: dict, lang: str, mode: str) -> str:
    base = f"roadmap_{idx}_{lang}"
    out_path = f"assets/{base}_{mode}.svg"
    palette = [t["primary"], t["green"], t["secondary"], t["accent"]]
    c_key = str(item.get("color") or "").strip()
    col = t.get(c_key, c_key) if c_key else palette[idx % len(palette)]
    delay = round((idx % 4) * 0.6, 1)

    title = html.escape(item.get(f"title_{lang}") or item.get("title") or "Milestone")
    scope = html.escape(item.get(f"scope_{lang}") or item.get("scope") or "ROADMAP")
    status = html.escape(item.get(f"status_{lang}") or item.get("status") or ("В ПЛАНАХ" if lang == "ru" else "PLANNED"))
    cta = html.escape(item.get(f"cta_{lang}") or item.get("cta") or I18N[lang]["roadmap_cta"])

    desc_raw = item.get(f"desc_{lang}") or item.get("desc") or ""
    lines, fsize, lstep, y0 = wrap_card_desc(desc_raw)
    desc_svg = "".join(
        f'<text x="20" y="{y0 + i * lstep}" fill="{t["text_sub"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="{fsize}">{html.escape(ln)}</text>'
        for i, ln in enumerate(lines)
    )

    progress = item.get("progress")
    bottom_left_svg = ""
    if isinstance(progress, (int, float)) and not isinstance(progress, bool) and 0 <= progress <= 100:
        pct = int(round(progress))
        bar_fill = (
            f'<rect x="20" y="149" width="{max(6, round(146 * (pct / 100)))}" height="8" rx="4" fill="{col}"/>'
            if pct > 0 else ""
        )
        bottom_left_svg = (
            f'<rect x="20" y="149" width="146" height="8" rx="4" fill="{t["border"]}"/>'
            f'{bar_fill}'
            f'<text x="174" y="157.5" fill="{col}" font-family="Consolas, monospace" font-size="11.5" font-weight="800">{pct}%</text>'
        )
    else:
        eta = item.get(f"eta_{lang}") or item.get("eta") or ""
        if eta:
            bottom_left_svg = (
                f'<polygon points="24,149 28,153 24,157 20,153" fill="{col}" opacity="0.9"/>'
                f'<text x="35" y="157.5" fill="{t["text_muted"]}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="700">{html.escape(str(eta))}</text>'
            )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="178" viewBox="0 0 440 178" fill="none">
  <style>
    @keyframes rmPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes rmScan {{ 0% {{ transform: translateX(-120px); opacity: 0; }} 20% {{ opacity: 0.85; }} 80% {{ opacity: 0.85; }} 100% {{ transform: translateX(440px); opacity: 0; }} }}
    .rmdot {{ animation: rmPulse 2.0s ease-in-out infinite {delay}s; }}
    .rmscan {{ animation: rmScan 5.0s linear infinite {delay}s; }}
  </style>
  <defs>
    <radialGradient id="rmg_{idx}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(410 15) rotate(135) scale(210 145)">
      <stop offset="0%" stop-color="{col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rmsg_{idx}" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{col}" stop-opacity="0"/><stop offset="50%" stop-color="{col}" stop-opacity="1"/><stop offset="100%" stop-color="{col}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="rmGrid_{idx}" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="{col}" stroke-width="0.7" stroke-opacity="0.16"/>
    </pattern>
    <clipPath id="rmClip_{idx}"><rect width="440" height="178" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#rmClip_{idx})">
    <rect width="440" height="178" fill="{t['card_bg']}"/>
    <rect width="440" height="178" fill="url(#rmg_{idx})"/>
    <rect x="270" y="0" width="170" height="72" fill="url(#rmGrid_{idx})"/>
    <rect class="rmscan" x="0" y="0" width="120" height="2" fill="url(#rmsg_{idx})"/>
  </g>
  <rect x="0.75" y="0.75" width="438.5" height="176.5" rx="13.25" stroke="{t['border']}" stroke-width="1.5"/>
  <polygon points="24,22 28.5,26.5 24,31 19.5,26.5" fill="{col}"/>
  <text x="36" y="30.5" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11" font-weight="800">{scope}</text>
  <rect x="292" y="16" width="130" height="21" rx="10.5" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>
  <circle class="rmdot" cx="304" cy="26.5" r="3" fill="{col}"/>
  <text x="362" y="30" text-anchor="middle" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="9.5" font-weight="800">{status}</text>
  <text x="20" y="61" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="17.5" font-weight="800">{title}</text>
  {desc_svg}
  <rect x="10" y="137" width="420" height="31" rx="9" fill="{t['sub_bg']}" stroke="{t['border']}" stroke-width="1"/>
  {bottom_left_svg}
  <text x="418" y="157.5" text-anchor="end" fill="{col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.2" font-weight="800">{cta}</text>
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


def generate_stats_svg(profile, repos, priv_count: int, contrib_stats: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/stats_{lang}_{mode}.svg"
    txt = I18N[lang]
    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    total_forks = sum(r.get("forks_count", 0) for r in repos.values())
    public_repos = profile.get("public_repos", len(repos))
    followers = profile.get("followers", 0)

    if contrib_stats:
        streak_str = f"{contrib_stats['streak']} дн." if lang == "ru" else f"{contrib_stats['streak']} d"
        repo_lbl = txt["m_repos_mix"] if priv_count > 0 else txt["m_repos"]
        repo_val = f"{public_repos} + {priv_count}" if priv_count > 0 else str(public_repos)
        metrics = [
            (txt["m_contribs"], str(contrib_stats["total_year"]), t["green"]),
            (txt["m_streak"], streak_str, t["accent"]),
            (txt["m_stars"], str(total_stars), "#eab308"),
            (txt["m_forks"], str(total_forks), t["primary"]),
            (repo_lbl, repo_val, t["secondary"]),
        ]
        y_start, y_step = 76, 26
    else:
        metrics = [
            (txt["m_stars"], str(total_stars), "#eab308"),
            (txt["m_forks"], str(total_forks), t["primary"]),
            (txt["m_repos_mix"] if priv_count > 0 else txt["m_repos"], f"{public_repos} + {priv_count}" if priv_count > 0 else str(public_repos), t["green"]),
            (txt["m_followers"], str(followers), t["accent"]),
        ]
        y_start, y_step = 82, 30

    rows = []
    for i, (label, val, col) in enumerate(metrics):
        y = y_start + i * y_step
        rows.append(
            f'<rect x="22" y="{y - 10}" width="8" height="8" rx="2" fill="{col}"/>'
            f'<text x="40" y="{y}" fill="{t["text_body"]}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{html.escape(label)}</text>'
            f'<text x="418" y="{y}" text-anchor="end" fill="{t["text_main"]}" font-family="Consolas, monospace" font-size="14" font-weight="700">{html.escape(val)}</text>'
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="205" viewBox="0 0 440 205" fill="none">
  <defs><linearGradient id="topLineS" x1="0" y1="0" x2="440" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="{t['primary']}"/><stop offset="100%" stop-color="{t['secondary']}"/></linearGradient></defs>
  <rect width="440" height="205" rx="16" fill="{t['card_bg']}"/>
  <rect x="0.75" y="0.75" width="438.5" height="203.5" rx="15.25" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="22" y="0" width="130" height="3" rx="1.5" fill="url(#topLineS)"/>
  <text x="22" y="36" fill="{t['primary']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="800">{txt['stats_title']}</text>
  <line x1="22" y1="49" x2="418" y2="49" stroke="{t['border']}" stroke-width="1"/>
  {"".join(rows)}
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_langs_svg(auto_langs: dict, has_private: bool, core_langs_cfg, t: dict, lang: str, mode: str):
    out_path = f"assets/langs_{lang}_{mode}.svg"
    txt = I18N[lang]

    if isinstance(core_langs_cfg, dict) and core_langs_cfg:
        counts = {str(k): float(v) for k, v in core_langs_cfg.items() if float(v) > 0}
        sub_label = txt["langs_manual"]
    else:
        counts = {str(k): float(v) for k, v in (auto_langs or {}).items() if float(v) > 0}
        sub_label = txt["langs_auto_priv"] if has_private else txt["langs_auto_pub"]

    if not counts:
        counts = {"Go": 3, "Python": 3, "Shell": 2, "TypeScript": 1}

    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:6]
    total = sum(v for _, v in top)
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


def generate_cta_svg(cta_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/cta_{lang}_{mode}.svg"
    badge = html.escape(cta_cfg.get(f"badge_{lang}", "DONMATTEO-SHOP • ЛИЦЕНЗИИ И ПОДДЕРЖКА" if lang == "ru" else "DONMATTEO-SHOP • LICENSES & SUPPORT"))
    title = html.escape(cta_cfg.get(f"title_{lang}", "Независимые автоустановщики под продакшен" if lang == "ru" else "Standalone Production Auto-Installers"))
    btn = html.escape(cta_cfg.get(f"btn_{lang}", "ОТКРЫТЬ SHOP ↗" if lang == "ru" else "OPEN SHOP ↗"))
    points = cta_cfg.get(f"points_{lang}") or (
        ["Panel • Nodes • Bot ставятся раздельно", "CertWarden, Certbot или свои SSL", "Поддержка в Shop (сайт и бот)"]
        if lang == "ru"
        else ["Panel • Nodes • Bot run independently", "CertWarden, Certbot, or own SSL", "Support in Shop (Web & Bot)"]
    )
    pts_line = "   •   ".join(str(p) for p in points[:3])

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="138" viewBox="0 0 900 138" fill="none">
  <style>
    @keyframes ctaScan {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    @keyframes ctaDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .cscan {{ animation: ctaScan 4.6s linear infinite; }}
    .cdot {{ animation: ctaDot 2s ease-in-out infinite; }}
  </style>
  <defs>
    <radialGradient id="ctaGlow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(810 69) scale(360 150)">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{t['primary']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ctaBtn" x1="654" y1="43" x2="870" y2="95" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}"/><stop offset="100%" stop-color="{t['secondary']}"/>
    </linearGradient>
    <linearGradient id="ctaLine" x1="0" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['primary']}" stop-opacity="0"/><stop offset="50%" stop-color="{t['primary']}" stop-opacity="1"/><stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="ctaClip"><rect width="900" height="138" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#ctaClip)">
    <rect width="900" height="138" fill="{t['card_bg']}"/>
    <rect width="900" height="138" fill="url(#ctaGlow)"/>
    <rect class="cscan" x="0" y="0" width="220" height="2.5" fill="url(#ctaLine)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="136.5" rx="15.25" stroke="{t['primary']}" stroke-opacity="0.45" stroke-width="1.5"/>
  <rect x="0" y="22" width="4" height="94" rx="2" fill="{t['primary']}"/>
  <circle class="cdot" cx="28" cy="34" r="3.5" fill="{t['green']}"/>
  <text x="40" y="38" fill="{t['primary']}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="800" letter-spacing="0.8">{badge}</text>
  <text x="26" y="75" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="22" font-weight="900">{title}</text>
  <text x="26" y="108" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13" font-weight="600">{html.escape(pts_line)}</text>
  <rect x="656" y="43" width="216" height="52" rx="14" fill="url(#ctaBtn)"/>
  <text x="764" y="74.5" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Consolas, sans-serif" font-size="14" font-weight="800" letter-spacing="0.6">{btn}</text>
</svg>'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_blacklist_banner_svg(banner_cfg: dict, t: dict, lang: str, mode: str):
    out_path = f"assets/blacklist_banner_{lang}_{mode}.svg"
    badge = html.escape(banner_cfg.get(f"badge_{lang}", "VPN BLACKLIST • АНТИФРОД СООБЩЕСТВА" if lang == "ru" else "VPN BLACKLIST • COMMUNITY ANTI-FRAUD"))
    title = html.escape(banner_cfg.get(f"title_{lang}", "DonMatteo VPN Blacklist — Портал ЧС" if lang == "ru" else "DonMatteo VPN Blacklist — Live Portal"))
    btn = html.escape(banner_cfg.get(f"btn_{lang}", "ОТКРЫТЬ САЙТ ↗" if lang == "ru" else "OPEN PORTAL ↗"))
    points = banner_cfg.get(f"points_{lang}") or (
        ["Поиск по TG ID, @username и Email", "Голосование и апелляции", "Фиды для ботов и Chrome-радар"]
        if lang == "ru"
        else ["TG ID, @username & Email lookup", "Community voting & appeals", "Bot feeds & Chrome Radar"]
    )
    pts_line = "   •   ".join(str(p) for p in points[:3])
    accent_col = t["red"]
    grad_end = t["accent"]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="138" viewBox="0 0 900 138" fill="none">
  <style>
    @keyframes blScan {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateX(900px); opacity: 0; }} }}
    @keyframes blDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .bscan {{ animation: blScan 4.8s linear infinite; }}
    .bdot {{ animation: blDot 2s ease-in-out infinite; }}
  </style>
  <defs>
    <radialGradient id="blGlow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(810 69) scale(360 150)">
      <stop offset="0%" stop-color="{accent_col}" stop-opacity="{t['glow_op']}"/><stop offset="100%" stop-color="{accent_col}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="blBtn" x1="654" y1="43" x2="870" y2="95" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent_col}"/><stop offset="100%" stop-color="{grad_end}"/>
    </linearGradient>
    <linearGradient id="blLine" x1="0" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{accent_col}" stop-opacity="0"/><stop offset="50%" stop-color="{accent_col}" stop-opacity="1"/><stop offset="100%" stop-color="{grad_end}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="blClip"><rect width="900" height="138" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#blClip)">
    <rect width="900" height="138" fill="{t['card_bg']}"/>
    <rect width="900" height="138" fill="url(#blGlow)"/>
    <rect class="bscan" x="0" y="0" width="220" height="2.5" fill="url(#blLine)"/>
  </g>
  <rect x="0.75" y="0.75" width="898.5" height="136.5" rx="15.25" stroke="{accent_col}" stroke-opacity="0.45" stroke-width="1.5"/>
  <rect x="0" y="22" width="4" height="94" rx="2" fill="{accent_col}"/>
  <circle class="bdot" cx="28" cy="34" r="3.5" fill="{t['green']}"/>
  <text x="40" y="38" fill="{accent_col}" font-family="Segoe UI, Consolas, sans-serif" font-size="11.5" font-weight="800" letter-spacing="0.8">{badge}</text>
  <text x="26" y="75" fill="{t['text_main']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="22" font-weight="900">{title}</text>
  <text x="26" y="108" fill="{t['text_sub']}" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13" font-weight="600">{html.escape(pts_line)}</text>
  <rect x="656" y="43" width="216" height="52" rx="14" fill="url(#blBtn)"/>
  <text x="764" y="74.5" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Consolas, sans-serif" font-size="14" font-weight="800" letter-spacing="0.6">{btn}</text>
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
        ("globe", links.get(f"cabinet_label_{lang}", "DonMatteo-Shop"), links.get("cabinet_url", "#"), "primary"),
        ("bot", links.get(f"bot_label_{lang}", "Telegram-Магазин"), links.get("bot_url", "#"), "green"),
    ]
    if display.get("show_blacklist", True) and links.get("blacklist_url"):
        items.append(("blacklist", links.get(f"blacklist_label_{lang}", "VPN Blacklist"), links.get("blacklist_url", "#"), "red"))
    if display.get("show_web_vpn", True):
        items.append(("shield", links.get(f"web_label_{lang}", "Веб-кабинет VPN"), links.get("web_url", "#"), "primary"))
    items.extend([
        ("group", links.get(f"group_label_{lang}", "Группа Telegram"), links.get("group_url", "#"), "secondary"),
        ("repo", links.get(f"repos_label_{lang}", "Все репозитории"), links.get("repos_url", "#"), "accent"),
    ])
    svg_w = 188 if len(items) == 5 else 210
    w = "160" if len(items) == 5 else "195"
    html_btns = []
    for idx, (icon, label, url, col_key) in enumerate(items):
        for mode in ("dark", "light"):
            t = theme_pair[mode]
            base = generate_top_button_svg(idx, icon, label, t[col_key], t, lang, mode, svg_w=svg_w)
        html_btns.append(f'  <a href="{html.escape(url)}">{picture_tag(base, w, label)}</a>')
    return '<div align="center">\n' + "\n".join(html_btns) + "\n</div>"


def build_nav(display: dict, lang: str) -> str:
    txt = I18N[lang]
    nav_items = []
    for key, nav_key in [
        ("showcase_cards", "nav_cards"), ("architecture", "nav_arch"),
        ("own_projects", "nav_own"), ("shop_private", "nav_private"),
        ("roadmap", "nav_roadmap"), ("faq", "nav_faq"),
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
    return f'<br>\n<div align="center"><a href="{top_anchor}">{picture_tag("divider", "100%")}</a></div>\n'


def section_header_block(key: str, anchor_name: str, icon_type: str, kicker: str, title: str, badge_txt: str, col_key: str, grad_key: str, theme_pair: dict, lang: str, dashed: bool = False) -> str:
    for mode in ("dark", "light"):
        t = theme_pair[mode]
        col = t.get(col_key, col_key)
        grad_end = t.get(grad_key, grad_key)
        base = generate_section_header_svg(key, icon_type, kicker, title, badge_txt, col, grad_end, t, lang, mode, dashed=dashed)
    _, top_anchor = I18N[lang]["nav_cards"]
    return (
        f'<br>\n<a name="{anchor_name}"></a>\n'
        f'<div align="center"><a href="{top_anchor}">{picture_tag(base, "100%", title)}</a></div>'
    )


def build_showcase_cards(links: dict, counts: dict, theme_pair: dict, lang: str) -> str:
    txt = I18N[lang]
    for mode in ("dark", "light"):
        t = theme_pair[mode]
        if lang == "ru":
            cards = [
                (f"card_shop_{lang}", "МАГАЗИН И ПОДДЕРЖКА", "DonMatteo-Shop (сайт и бот)", "Автоустановщики, лицензии и техподдержка", "напрямую внутри сайта и Telegram-бота.", "ОТКРЫТЬ DONMATTEO-SHOP ↗", t["primary"]),
                (f"card_own_{lang}", f"ПРИВАТНОЕ ЯДРО • {counts['private']}", "Автоустановщики под продакшен", "Панель Remnawave, VPN-ноды и бот+кабинет", "Bedolaga (оригинал и любые форки в .env).", "СМОТРЕТЬ МОДУЛИ ↓", t["green"]),
                (f"card_forks_{lang}", f"ДОРАБОТАННЫЕ ФОРКИ • {counts['forks']}", "Форки (Remnawave и VPN)", "Только те форки, в которые вносились правки —", "все нетронутые копии убраны с витрины.", "ОТКРЫТЬ ФОРКИ ↓", t["secondary"]),
                (f"card_archive_{lang}", "НОВОСТИ И АРХИВ", "Сообщество Telegram и Архив", "Архивные проекты аккуратно сгруппированы,", "а свежие релизы и новости — в Telegram.", "ОТКРЫТЬ ГРУППУ TELEGRAM ↗", t["accent"]),
            ]
        else:
            cards = [
                (f"card_shop_{lang}", "SHOP & SUPPORT", "DonMatteo-Shop (Web & Bot)", "Auto-installers, licenses, and direct tech", "support inside both the website and bot.", "OPEN DONMATTEO-SHOP ↗", t["primary"]),
                (f"card_own_{lang}", f"PRIVATE CORE • {counts['private']}", "Production Auto-Installers", "Remnawave panel, VPN nodes, and Bedolaga", "bot+cabinet (original & any fork via .env).", "VIEW MODULES ↓", t["green"]),
                (f"card_forks_{lang}", f"EDITED FORKS • {counts['forks']}", "Customized Forks (Remnawave / VPN)", "Only forks with real modifications are shown —", "untouched copies are hidden from showcase.", "VIEW FORKS ↓", t["secondary"]),
                (f"card_archive_{lang}", "NEWS & ARCHIVE", "Telegram Community & Archive", "Deprecated projects are neatly collapsed,", "while updates and releases live in Telegram.", "OPEN TELEGRAM GROUP ↗", t["accent"]),
            ]
        for c in cards:
            generate_bento_card(*c, t, mode)

    cabinet_url = html.escape(links.get("cabinet_url", "#"))
    group_url = html.escape(links.get("group_url", "#"))
    _, anc_priv = txt["nav_private"]
    _, anc_fork = txt["nav_forks"]

    hdr = section_header_block(
        "cards", f"sec-cards-{lang}", "layers",
        "ECOSYSTEM • НАВИГАЦИЯ" if lang == "ru" else "ECOSYSTEM • OVERVIEW",
        "Направления экосистемы" if lang == "ru" else "Ecosystem Overview",
        "4 НАПРАВЛЕНИЯ" if lang == "ru" else "4 PILLARS",
        "primary", "secondary", theme_pair, lang,
    )
    return f"""{hdr}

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

        repo_url = html.escape(item.get(f"url_{lang}") or item.get("url") or resolve_repo_url(slug, links))
        for mode in ("dark", "light"):
            base = generate_repo_card(prefix, idx, slug, meta, item, theme_pair[mode], lang, mode, is_fork=is_fork, is_archived=is_archived)
        cards_html.append(f'  <a href="{repo_url}">{picture_tag(base, "405", slug)}</a>')
        idx += 1

    if not cards_html:
        return ""

    if is_fork:
        hdr = section_header_block(
            "forks", f"sec-forks-{lang}", "fork",
            "MODIFIED FORKS • ДОРАБОТКИ" if lang == "ru" else "MODIFIED FORKS • PATCHES",
            title,
            f"{len(cards_html)} ФОРК" if lang == "ru" and len(cards_html) == 1 else (f"{len(cards_html)} ФОРКОВ" if lang == "ru" else f"{len(cards_html)} FORKS"),
            "accent", "secondary", theme_pair, lang,
        )
    else:
        hdr = section_header_block(
            "own", f"sec-own-{lang}", "rocket",
            "OPEN SOURCE • АВТОРСКИЕ ПРОЕКТЫ" if lang == "ru" else "OPEN SOURCE • ORIGINAL REPOS",
            title,
            f"{len(cards_html)} ПРОЕКТА" if lang == "ru" and 2 <= len(cards_html) <= 4 else (f"{len(cards_html)} ПРОЕКТОВ" if lang == "ru" else f"{len(cards_html)} PROJECTS"),
            "green", "primary", theme_pair, lang,
        )

    return f"""{hdr}

> {subtitle}

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_shop_private_section(items, priv_card_meta: dict, links: dict, theme_pair: dict, lang: str):
    txt = I18N[lang]
    title, subtitle = txt["sec_private"]
    default_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    cards_html = []
    for idx, item in enumerate(items):
        lmeta = priv_card_meta.get((item.get("name") or "").lower())
        for mode in ("dark", "light"):
            base = generate_private_card(idx, item, lmeta, theme_pair[mode], lang, mode)
        target_url = html.escape(item.get(f"url_{lang}") or item.get("url") or default_url)
        cards_html.append(f'  <a href="{target_url}">{picture_tag(base, "405", item["name"])}</a>')

    hdr = section_header_block(
        "private", f"sec-private-{lang}", "lock",
        "PRIVATE CORE • ПРОДАКШЕН-АГЕНТЫ" if lang == "ru" else "PRIVATE CORE • PRODUCTION AGENTS",
        title,
        f"{len(cards_html)} МОДУЛЕЙ" if lang == "ru" else f"{len(cards_html)} MODULES",
        "primary", "secondary", theme_pair, lang,
    )
    return f"""{hdr}

> {subtitle}

<div align="center">
{chr(10).join(cards_html)}
</div>"""


def build_roadmap_section(items: list, links: dict, theme_pair: dict, lang: str) -> str:
    if not items:
        return ""
    txt = I18N[lang]
    title, subtitle = txt["sec_roadmap"]
    default_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    cards_html = []
    for idx, item in enumerate(items):
        for mode in ("dark", "light"):
            base = generate_roadmap_card(idx, item, theme_pair[mode], lang, mode)
        target_url = html.escape(item.get(f"url_{lang}") or item.get("url") or default_url)
        alt_txt = item.get(f"title_{lang}") or item.get("title") or "Roadmap"
        cards_html.append(f'  <a href="{target_url}">{picture_tag(base, "405", alt_txt)}</a>')

    hdr = section_header_block(
        "roadmap", f"roadmap-{lang}", "roadmap",
        "ROADMAP • ВЕКТОР РАЗВИТИЯ" if lang == "ru" else "ROADMAP • UPCOMING MILESTONES",
        title,
        f"{len(cards_html)} ПЛАНА" if lang == "ru" and 2 <= len(cards_html) <= 4 else (f"{len(cards_html)} ПЛАНОВ" if lang == "ru" else f"{len(cards_html)} ITEMS"),
        "secondary", "primary", theme_pair, lang,
    )
    return f"""{hdr}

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
        repo_url = html.escape(item.get(f"url_{lang}") or item.get("url") or resolve_repo_url(slug, links))
        for mode in ("dark", "light"):
            base = generate_repo_card("archrepo", idx, slug, meta, item, theme_pair[mode], lang, mode, is_fork=False, is_archived=True)
        cards_html.append(f'  <a href="{repo_url}">{picture_tag(base, "405", slug)}</a>')
        idx += 1

    if not cards_html:
        return ""

    hdr = section_header_block(
        "archive", f"sec-archive-{lang}", "archive",
        "COLD STORAGE • АРХИВ И LEGACY" if lang == "ru" else "COLD STORAGE • ARCHIVED & LEGACY",
        "Архив и неподдерживаемые проекты" if lang == "ru" else "Archive & Deprecated Projects",
        f"{len(cards_html)} В АРХИВЕ" if lang == "ru" else f"{len(cards_html)} ARCHIVED",
        "text_muted", "border", theme_pair, lang, dashed=True,
    )
    return f"""{hdr}

<details>
<summary><b>{txt['archive_summary']}</b></summary>
<br>

<div align="center">
{chr(10).join(cards_html)}
</div>

</details>"""


def build_telemetry_section(theme_pair: dict, lang: str):
    txt = I18N[lang]
    _, tel_anchor = txt["nav_telemetry"]
    hdr = section_header_block(
        "telemetry", f"sec-telemetry-{lang}", "chart",
        "TELEMETRY • СТАТИСТИКА И СТЕК" if lang == "ru" else "TELEMETRY • STATS & TECH STACK",
        "Статистика и стек" if lang == "ru" else "Telemetry & Tech Stack",
        "LIVE METRICS",
        "primary", "accent", theme_pair, lang,
    )
    return f"""{hdr}

<div align="center">

<a href="{tel_anchor}">{picture_tag(f"stats_{lang}", "405", "Stats")}</a>
<a href="{tel_anchor}">{picture_tag(f"langs_{lang}", "405", "Languages")}</a>

<br><br>

<a href="{tel_anchor}">{picture_tag("snake", "100%", "Contribution Snake")}</a>

<br><br>

<a href="{tel_anchor}">{picture_tag(f"stack_{lang}", "100%", "Tech Stack")}</a>

</div>"""


def render_page(cfg, own_items, profile, repos, priv_count, priv_card_meta, contrib_stats, auto_langs, counts, status_res, log_entries, theme_pair, lang: str) -> str:
    txt = I18N[lang]
    display = cfg.get("display", {})
    links = cfg.get("links", {})
    ann_cfg = cfg.get("announcement", {})
    cta_cfg = cfg.get("cta", {})
    cabinet_url = html.escape(links.get("cabinet_url", "https://reshala-app-portal.ru/"))
    repos_url = html.escape(links.get("repos_url", f"https://github.com/{OWNER}?tab=repositories"))
    tech_stack = cfg.get("tech_stack", ["Go", "Python", "TypeScript", "Docker", "Nginx", "Remnawave"])
    core_langs_cfg = cfg.get("core_languages")

    for mode in ("dark", "light"):
        t = theme_pair[mode]
        generate_hero_svg(cfg.get("hero", {}), counts, t, lang, mode)
        generate_stats_svg(profile, repos, priv_count, contrib_stats, t, lang, mode)
        generate_langs_svg(auto_langs, priv_count > 0, core_langs_cfg, t, lang, mode)
        generate_tech_stack_svg(tech_stack, t, lang, mode)
        generate_footer_svg(t, lang, mode)

    auto_archived = []
    parts = [
        f'<div align="center">\n  <a href="{cabinet_url}">{picture_tag(f"hero_{lang}", "100%", "DonMatteo Eco System")}</a>\n</div>',
    ]

    if ann_cfg.get("enabled", False):
        eff_ann = resolve_announcement(ann_cfg, log_entries)
        for mode in ("dark", "light"):
            generate_announcement_svg(eff_ann, theme_pair[mode], lang, mode)
        ann_url = html.escape(eff_ann.get("url") or cabinet_url)
        parts.append(f'<div align="center">\n  <a href="{ann_url}">{picture_tag(f"news_{lang}", "100%", "Announcement")}</a>\n</div>')

    if display.get("live_status", True) and status_res:
        is_three = len(status_res) == 3
        card_w = "268" if is_three else "405"
        status_cards = []
        for idx, sr in enumerate(status_res):
            for mode in ("dark", "light"):
                base = generate_live_status_card_svg(idx, sr, theme_pair[mode], lang, mode, compact=is_three)
            target = html.escape(sr.get("url") or cabinet_url)
            status_cards.append(f'  <a href="{target}">{picture_tag(base, card_w, sr[f"name_{lang}"])}</a>')
        parts.append('<div align="center">\n' + "\n".join(status_cards) + '\n</div>')

    if display.get("top_buttons", True):
        parts.append(build_top_buttons(links, display, theme_pair, lang))

    nav = build_nav(display, lang)
    if nav:
        parts.append(nav)

    if display.get("showcase_cards", True):
        parts.append(build_showcase_cards(links, counts, theme_pair, lang))

    if display.get("blacklist_banner", True) and cfg.get("blacklist_banner"):
        bl_cfg = cfg["blacklist_banner"]
        for mode in ("dark", "light"):
            generate_blacklist_banner_svg(bl_cfg, theme_pair[mode], lang, mode)
        bl_url = html.escape(bl_cfg.get(f"url_{lang}") or bl_cfg.get("url") or links.get("blacklist_url") or cabinet_url)
        parts.append(f'<div align="center">\n  <a href="{bl_url}">{picture_tag(f"blacklist_banner_{lang}", "100%", "DonMatteo VPN Blacklist")}</a>\n</div>')

    if display.get("architecture", True):
        for mode in ("dark", "light"):
            generate_architecture_svg(cfg.get("architecture", {}), theme_pair[mode], lang, mode)
        arch_hdr = section_header_block(
            "arch", f"sec-arch-{lang}", "network",
            "TOPOLOGY • СХЕМА ИНФРАСТРУКТУРЫ" if lang == "ru" else "TOPOLOGY • INFRASTRUCTURE MAP",
            "Архитектура экосистемы" if lang == "ru" else "Ecosystem Architecture",
            "2 УРОВНЯ" if lang == "ru" else "2 LAYERS",
            "primary", "green", theme_pair, lang,
        )
        parts.append(
            f"{arch_hdr}\n\n"
            f'<div align="center">\n  <a href="{cabinet_url}">{picture_tag(f"arch_{lang}", "100%", "Architecture")}</a>\n</div>'
        )

    if display.get("own_projects", True) and own_items:
        sec = build_repo_cards_section("own", "sec_own", "🚀", own_items, repos, links, theme_pair, auto_archived, lang, is_fork=False, keep_archived=False)
        if sec:
            parts.append(sec)

    if display.get("shop_private", True) and cfg.get("shop_private"):
        parts.append(build_shop_private_section(cfg["shop_private"], priv_card_meta, links, theme_pair, lang))

    if display.get("roadmap", True) and cfg.get("roadmap"):
        sec_rm = build_roadmap_section(cfg["roadmap"], links, theme_pair, lang)
        if sec_rm:
            parts.append(sec_rm)

    if display.get("faq", True) and cfg.get("faq"):
        sec_faq = build_faq_section(cfg["faq"], lang)
        if sec_faq:
            parts.append(sec_faq)

    if display.get("forks", True) and cfg.get("forks"):
        sec = build_repo_cards_section("fork", "sec_forks", "🍴", cfg["forks"], repos, links, theme_pair, auto_archived, lang, is_fork=True, keep_archived=False)
        if sec:
            parts.append(sec)

    if display.get("archive", True):
        sec_arch = build_archive_section(list(cfg.get("archive", [])) + auto_archived, repos, links, theme_pair, lang)
        if sec_arch:
            parts.append(sec_arch)

    if display.get("terminal_log", True) and log_entries:
        for mode in ("dark", "light"):
            generate_terminal_svg(log_entries, theme_pair[mode], lang, mode)
        term_hdr = section_header_block(
            "term", f"sec-term-{lang}", "terminal",
            "LIVE FEED • АКТИВНОСТЬ" if lang == "ru" else "LIVE FEED • ACTIVITY",
            "Лента активности" if lang == "ru" else "Activity Log",
            "AUTO SYNC",
            "green", "primary", theme_pair, lang,
        )
        parts.append(
            f"{term_hdr}\n\n"
            f'<div align="center">\n  <a href="{repos_url}">{picture_tag(f"terminal_{lang}", "100%", "Activity Log")}</a>\n</div>'
        )

    if display.get("telemetry", True):
        parts.append(build_telemetry_section(theme_pair, lang))

    if display.get("cta", True):
        for mode in ("dark", "light"):
            generate_cta_svg(cta_cfg, theme_pair[mode], lang, mode)
        cta_url = html.escape(cta_cfg.get("url") or cabinet_url)
        parts.append(f'<br>\n\n<div align="center">\n  <a href="{cta_url}">{picture_tag(f"cta_{lang}", "100%", "DonMatteo-Shop")}</a>\n</div>')

    parts.append(f'<div align="center">\n  <a href="{cabinet_url}">{picture_tag(f"footer_{lang}", "100%", "Footer")}</a>\n</div>\n')
    return "\n\n".join(parts)


def main():
    os.makedirs("assets", exist_ok=True)
    cfg = load_catalog_safe("catalog.yml")
    cache = load_cache()

    for old_svg in glob.glob("assets/*.svg"):
        if os.path.basename(old_svg) not in ("snake_dark.svg", "snake_light.svg"):
            os.remove(old_svg)

    theme_pair = THEMES.get(cfg.get("theme", "cyber"), THEMES["cyber"])
    profile = fetch_user_profile()
    repos = fetch_repos()
    own_items = apply_auto_discover(cfg, repos)

    priv_repos, priv_err = fetch_private_repos()
    if priv_err in (401, 403):
        last_alert = float(cache.get("last_token_alert_ts") or 0)
        if time.time() - last_alert >= 86400:
            msg = build_gh_alert_card(
                badge_line="🔑 <b>GitHub API: ошибка доступа к приватному ядру</b>",
                reason=f"Токен <code>PRIVATE_STATS_TOKEN</code> не прошёл авторизацию (<code>HTTP {priv_err}</code>).",
                details=[
                    "<b>Статус данных:</b> Используется кэш (<code>assets/cache.json</code>), профиль продолжает обновляться.",
                    "<b>Действие:</b> Проверьте срок действия токена и право <code>Metadata: Read-only</code> на приватные репозитории.",
                ],
                run_url=get_actions_run_url(),
            )
            send_tg_alert(msg)
            cache["last_token_alert_ts"] = int(time.time())

    if priv_repos:
        priv_count = len(priv_repos)
        priv_card_meta, priv_log_entries = collect_private_telemetry(priv_repos, cfg)
        auto_langs = fetch_language_bytes(repos, priv_repos)
        cache["priv_count"] = priv_count
        cache["priv_card_meta"] = priv_card_meta
        cache["priv_log_entries"] = priv_log_entries
        if auto_langs:
            cache["auto_langs"] = auto_langs
    elif PRIVATE_TOKEN and cache.get("priv_count"):
        print("[cache] using cached private telemetry & languages")
        priv_count = int(cache.get("priv_count", 0))
        priv_card_meta = cache.get("priv_card_meta") or {}
        priv_log_entries = cache.get("priv_log_entries") or []
        auto_langs = cache.get("auto_langs") or fetch_language_bytes(repos, [])
    else:
        priv_count = 0
        priv_card_meta, priv_log_entries = {}, []
        auto_langs = fetch_language_bytes(repos, [])

    contrib_stats = fetch_contribution_stats()
    if contrib_stats:
        cache["contrib_stats"] = contrib_stats
    elif cache.get("contrib_stats"):
        print("[cache] using cached GraphQL contribution stats")
        contrib_stats = cache.get("contrib_stats")

    save_cache(cache)

    status_res = check_services_and_history(cfg.get("status_checks", [])) if cfg.get("display", {}).get("live_status", True) else []
    need_log = cfg.get("display", {}).get("terminal_log", True) or (cfg.get("announcement") or {}).get("enabled", False)
    log_entries = fetch_activity_log(repos, priv_log_entries, cfg, limit=5) if need_log else []

    counts = {
        "own": len(own_items),
        "private": len(cfg.get("shop_private", [])),
        "forks": len(cfg.get("forks", [])),
        "stars": sum(r.get("stargazers_count", 0) for r in repos.values()),
    }

    for mode in ("dark", "light"):
        t = theme_pair[mode]
        generate_divider_svg(t, mode)
        generate_lang_bar_svg(t, "ru", mode)
        generate_lang_bar_svg(t, "en", mode)

    ru_content = render_page(cfg, own_items, profile, repos, priv_count, priv_card_meta, contrib_stats, auto_langs, counts, status_res, log_entries, theme_pair, "ru")
    en_content = render_page(cfg, own_items, profile, repos, priv_count, priv_card_meta, contrib_stats, auto_langs, counts, status_res, log_entries, theme_pair, "en")

    full_readme = f"""<details open>
<summary>{picture_tag("lang_ru", "94%", "Русская версия", align="absmiddle")}</summary>
<br>

{ru_content}

</details>

<br>

<details>
<summary>{picture_tag("lang_en", "94%", "English version", align="absmiddle")}</summary>
<br>

{en_content}

</details>"""

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(full_readme)


if __name__ == "__main__":
    main()
