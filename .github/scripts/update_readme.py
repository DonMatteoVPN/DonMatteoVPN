import os
import re
import html
import urllib.parse
import urllib.request
import json
import yaml

OWNER = os.getenv("GITHUB_REPOSITORY_OWNER", "DonMatteoVPN")
TOKEN = os.getenv("GITHUB_TOKEN", "")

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
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DonMatteo-Portal-Sync"}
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


def generate_hero_svg(hero_cfg: dict, counts: dict, out_path="assets/hero.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    title = html.escape(hero_cfg.get("title", "DonMatteo Eco System"))
    subtitle = html.escape(
        hero_cfg.get("subtitle", "Магазин & Бот  •  VPN-инфраструктура  •  Remnawave  •  Private & Forks")
    )
    status = html.escape(hero_cfg.get("status", "ECOSYSTEM ONLINE"))
    counters_line = (
        f"{counts['own']} авторских  •  {counts['private']} закрытых модулей  •  "
        f"{counts['forks']} форка  •  {counts['stars']} ★"
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" fill="none">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1200" y2="260" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="50%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#0b1120"/>
    </linearGradient>
    <radialGradient id="glowLeft" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(220 40) rotate(35) scale(480 240)">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowRight" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(980 220) rotate(-25) scale(460 220)">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#6366f1" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBar" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#6366f1"/>
      <stop offset="100%" stop-color="#8b5cf6"/>
    </linearGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1e293b" stroke-width="0.7" stroke-opacity="0.5"/>
    </pattern>
  </defs>

  <rect width="1200" height="260" rx="18" fill="url(#bg)"/>
  <rect width="1200" height="260" rx="18" fill="url(#grid)"/>
  <rect width="1200" height="260" rx="18" fill="url(#glowLeft)"/>
  <rect width="1200" height="260" rx="18" fill="url(#glowRight)"/>
  <rect x="0.75" y="0.75" width="1198.5" height="258.5" rx="17.25" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="300" y="0" width="600" height="3" rx="1.5" fill="url(#accentBar)"/>

  <!-- Status Pill -->
  <rect x="495" y="34" width="210" height="28" rx="14" fill="#0f172a" stroke="#1e293b" stroke-width="1"/>
  <circle cx="515" cy="48" r="4.5" fill="#10b981"/>
  <text x="608" y="52.5" text-anchor="middle" fill="#cbd5e1" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="11.5" font-weight="600" letter-spacing="1.4">{status}</text>

  <!-- Main Title -->
  <text x="600" y="132" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="52" font-weight="800" letter-spacing="-0.8">{title}</text>

  <!-- Subtitle -->
  <text x="600" y="172" text-anchor="middle" fill="#94a3b8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="17" font-weight="500">{subtitle}</text>

  <!-- Live Counters Pill -->
  <rect x="380" y="198" width="440" height="30" rx="15" fill="#0b1120" fill-opacity="0.8" stroke="#1e293b" stroke-width="1"/>
  <text x="600" y="217.5" text-anchor="middle" fill="#38bdf8" font-family="Consolas, JetBrains Mono, monospace" font-size="12.5" font-weight="600">{html.escape(counters_line)}</text>
</svg>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def build_top_buttons(links: dict) -> str:
    items = [
        ("🌐_CABINET", links.get("cabinet_label", "Личный кабинет"), links.get("cabinet_url", "#"), "0284c7"),
        ("🤖_SHOP_BOT", links.get("bot_label", "Telegram-Shop"), links.get("bot_url", "#"), "0ea5e9"),
        ("🛡️_VPN_WEB", links.get("web_label", "Веб-кабинет VPN"), links.get("web_url", "#"), "2563eb"),
        ("👥_GROUP", links.get("group_label", "Группа Telegram"), links.get("group_url", "#"), "4f46e5"),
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
        nav_items.append("[**`🚀 Свои проекты`**](#-свои-проекты)")
    if display.get("shop_private", True):
        nav_items.append("[**`🛒 Магазин и модули`**](#-закрытые-проекты-магазина-и-бота)")
    if display.get("forks", True):
        nav_items.append("[**`🍴 Форки`**](#-форки)")
    if display.get("archive", True):
        nav_items.append("[**`📦 Архив`**](#-архив-и-неподдерживаемые-проекты)")
    if display.get("telemetry", True):
        nav_items.append("[**`📊 Телеметрия`**](#-телеметрия-и-стек)")

    if not nav_items:
        return ""
    return '<br>\n\n<div align="center">\n\n' + " &nbsp;｜&nbsp;\n".join(nav_items) + "\n\n</div>"


def build_showcase_cards(links: dict) -> str:
    cabinet_url = html.escape(links.get("cabinet_url", "#"))
    bot_url = html.escape(links.get("bot_url", "#"))
    web_url = html.escape(links.get("web_url", "#"))
    group_url = html.escape(links.get("group_url", "#"))

    return f"""---

### 🧩 Направления экосистемы

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>🛒 Магазин, бот и личный кабинет</h4>
      <p>Продажа подписок, автоматизация через <b>Telegram-Shop</b>, личный кабинет и веб-интерфейс <b>VPN</b> для клиентов.</p>
      <p>
        <a href="{cabinet_url}"><img src="https://img.shields.io/badge/Личный_кабинет_↗-0284c7?style=flat-square" alt="Cabinet" /></a>
        <a href="{bot_url}"><img src="https://img.shields.io/badge/Telegram--Shop_↗-0ea5e9?style=flat-square" alt="Bot" /></a>
        <a href="{web_url}"><img src="https://img.shields.io/badge/Веб_VPN_↗-2563eb?style=flat-square" alt="VPN Web" /></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h4>🚀 Свои проекты и VPN-инфраструктура</h4>
      <p>Авторские утилиты, конфигурации маршрутизации, скрипты проверки сети и диплинк-редиректы — без примеси сторонних форков.</p>
      <p>
        <a href="#-свои-проекты"><img src="https://img.shields.io/badge/Свои_проекты_↓-059669?style=flat-square" alt="Own" /></a>
        <a href="#-закрытые-проекты-магазина-и-бота"><img src="https://img.shields.io/badge/Закрытые_модули_↓-7c3aed?style=flat-square" alt="Private" /></a>
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>🍴 Форки (Remnawave и инструменты)</h4>
      <p>Адаптированные форки ботов и скриптов автоматизации вынесены в отдельный блок для прозрачности.</p>
      <p>
        <a href="#-форки"><img src="https://img.shields.io/badge/Открыть_форки_↓-4f46e5?style=flat-square" alt="Forks" /></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h4>📦 Архив и сообщество</h4>
      <p>Устаревшие проекты аккуратно скрыты в архиве, а все новости и обсуждения — в группе Telegram.</p>
      <p>
        <a href="#-архив-и-неподдерживаемые-проекты"><img src="https://img.shields.io/badge/Архив_↓-475569?style=flat-square" alt="Archive" /></a>
        <a href="{group_url}"><img src="https://img.shields.io/badge/Группа_Telegram_↗-3730a3?style=flat-square" alt="Group" /></a>
      </p>
    </td>
  </tr>
</table>"""


def format_tags(tags):
    if not tags:
        return "`Eco System`"
    return " ".join(f"`{t}`" for t in tags)


def build_repo_section(title, emoji, subtitle, items, repos, auto_archive_bucket, is_fork=False):
    rows = [
        "| Проект | Направление | Описание | Стек | Обновлено | Статус |",
        "| :--- | :---: | :--- | :---: | :---: | :---: |",
    ]
    for item in items:
        slug = item["repo"]
        meta = repos.get(slug.lower(), {})
        tags_str = format_tags(item.get("tags"))

        if meta.get("archived"):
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
        commit_badge = f"![Commit](https://img.shields.io/github/last-commit/{OWNER}/{slug}?style=flat-square&label=&color=1e293b)"
        badge = (
            "![Fork](https://img.shields.io/badge/Fork-3b82f6?style=flat-square)"
            if is_fork
            else "![Active](https://img.shields.io/badge/Active-059669?style=flat-square)"
        )
        rows.append(
            f"| **[{slug}](https://github.com/{OWNER}/{slug})** | {tags_str} | {desc} | `{lang}` | {commit_badge} | {badge} |"
        )

    return f"""---

### {emoji} {title}

> {subtitle}

{chr(10).join(rows)}"""


def build_shop_private_section(items):
    rows = [
        "| Модуль / Проект | Назначение | Описание | Доступ |",
        "| :--- | :---: | :--- | :---: |",
    ]
    for item in items:
        scope = f"`{item.get('scope', 'Магазин / Бот')}`"
        rows.append(
            f"| **{item['name']}** | {scope} | {item['desc']} | ![Commercial](https://img.shields.io/badge/Shop_/_Private-7c3aed?style=flat-square) |"
        )

    return f"""---

### 🛒 Закрытые проекты магазина и бота

> Приватные и коммерческие модули, работающие внутри магазина, бота и веб-кабинета (без битых ссылок `404`):

{chr(10).join(rows)}"""


def build_archive_section(items, repos):
    rows = [
        "| Проект | Направление | Примечание | Статус |",
        "| :--- | :---: | :--- | :---: |",
    ]
    seen = set()
    for item in items:
        slug = item["repo"]
        if slug.lower() in seen:
            continue
        seen.add(slug.lower())
        meta = repos.get(slug.lower(), {})
        scope = item.get("scope", "Legacy")
        note = item.get("note") or meta.get("description") or "Поддержка прекращена"
        rows.append(
            f"| **[{slug}](https://github.com/{OWNER}/{slug})** | `{scope}` | {note} | ![Archive](https://img.shields.io/badge/Archive-475569?style=flat-square) |"
        )

    return f"""---

### 📦 Архив и неподдерживаемые проекты

<details>
<summary><b>🗂️ Развернуть список архивных и неподдерживаемых репозиториев</b></summary>
<br>

{chr(10).join(rows)}

</details>"""


def build_telemetry_section(tech_stack: str):
    return f"""---

### 📊 Телеметрия и стек

<div align="center">

<img src="./assets/stats.svg" width="49%" alt="GitHub Stats" />
<img src="./assets/langs.svg" width="49%" alt="Top Languages" />

<br><br>

<img src="./assets/snake.svg" width="98%" alt="Contribution Snake" />

<br><br>

<img src="https://skillicons.dev/icons?i={tech_stack}&theme=dark" alt="Tech Stack" />

</div>"""


def generate_stats_svg(profile, repos, out_path="assets/stats.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    total_forks = sum(r.get("forks_count", 0) for r in repos.values())
    public_repos = profile.get("public_repos", len(repos))
    followers = profile.get("followers", 0)

    metrics = [
        ("Всего звёзд (Stars)", str(total_stars), "#facc15"),
        ("Всего форков (Forks)", str(total_forks), "#38bdf8"),
        ("Публичных репозиториев", str(public_repos), "#10b981"),
        ("Подписчиков", str(followers), "#a78bfa"),
    ]

    rows = []
    for i, (label, val, col) in enumerate(metrics):
        y = 78 + i * 30
        rows.append(
            f'<circle cx="30" cy="{y - 4.5}" r="4.5" fill="{col}"/>'
            f'<text x="46" y="{y}" fill="#cbd5e1" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13.5">{html.escape(label)}</text>'
            f'<text x="424" y="{y}" text-anchor="end" fill="#f8fafc" font-family="Consolas, monospace" font-size="14" font-weight="700">{html.escape(val)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="200" viewBox="0 0 450 200" fill="none">
  <defs>
    <linearGradient id="topLine" x1="0" y1="0" x2="450" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#6366f1"/>
    </linearGradient>
  </defs>
  <rect width="450" height="200" rx="14" fill="#0d1117"/>
  <rect x="0.75" y="0.75" width="448.5" height="198.5" rx="13.25" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="24" y="0" width="120" height="2.5" rx="1.25" fill="url(#topLine)"/>
  <text x="24" y="36" fill="#38bdf8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="700">Статистика DonMatteo Eco System</text>
  <line x1="24" y1="50" x2="426" y2="50" stroke="#1e293b" stroke-width="1"/>
  {"".join(rows)}
</svg>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def generate_langs_svg(repos, out_path="assets/langs.svg"):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    counts = {}
    for r in repos.values():
        if r.get("fork") and r.get("stargazers_count", 0) == 0:
            continue
        lang = r.get("language")
        if lang:
            counts[lang] = counts.get(lang, 0) + 1

    if not counts:
        counts = {"Shell": 3, "Python": 2, "HTML": 1}

    total = sum(counts.values())
    top = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:6]

    bar_x = 24
    bar_w = 402
    bar_segments = []
    cur_x = bar_x
    for idx, (lang, cnt) in enumerate(top):
        seg_w = (bar_w - (cur_x - bar_x)) if idx == len(top) - 1 else round(bar_w * (cnt / total))
        color = LANG_COLORS.get(lang, "#38bdf8")
        bar_segments.append(
            f'<rect x="{cur_x}" y="62" width="{max(seg_w, 2)}" height="10" fill="{color}"/>'
        )
        cur_x += seg_w

    rows_svg = []
    for i, (lang, cnt) in enumerate(top):
        pct = round((cnt / total) * 100, 1)
        color = LANG_COLORS.get(lang, "#38bdf8")
        col = i % 2
        row = i // 2
        lx = 24 + col * 205
        ly = 102 + row * 28
        safe_lang = html.escape(lang)
        rows_svg.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4.5}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#e2e8f0" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="13">{safe_lang} <tspan fill="#94a3b8" font-family="Consolas, monospace">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="200" viewBox="0 0 450 200" fill="none">
  <defs>
    <linearGradient id="topLineL" x1="0" y1="0" x2="450" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#6366f1"/>
      <stop offset="100%" stop-color="#8b5cf6"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="62" width="{bar_w}" height="10" rx="5"/>
    </clipPath>
  </defs>
  <rect width="450" height="200" rx="14" fill="#0d1117"/>
  <rect x="0.75" y="0.75" width="448.5" height="198.5" rx="13.25" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="24" y="0" width="120" height="2.5" rx="1.25" fill="url(#topLineL)"/>
  <text x="24" y="36" fill="#38bdf8" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="15" font-weight="700">Наиболее используемые языки</text>
  <rect x="{bar_x}" y="62" width="{bar_w}" height="10" rx="5" fill="#1e293b"/>
  <g clip-path="url(#barClip)">{"".join(bar_segments)}</g>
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

    display = cfg.get("display", {})
    links = cfg.get("links", {})
    hero_cfg = cfg.get("hero", {})
    tech_stack = cfg.get("tech_stack", "linux,bash,python,docker,nginx,html,css,js,git,github")

    profile = fetch_user_profile()
    repos = fetch_repos()

    total_stars = sum(r.get("stargazers_count", 0) for r in repos.values())
    counts = {
        "own": len(cfg.get("own_projects", [])),
        "private": len(cfg.get("shop_private", [])),
        "forks": len(cfg.get("forks", [])),
        "stars": total_stars,
    }

    generate_hero_svg(hero_cfg, counts, "assets/hero.svg")
    generate_stats_svg(profile, repos, "assets/stats.svg")
    generate_langs_svg(repos, "assets/langs.svg")

    auto_archived = []

    top_btn_html = build_top_buttons(links) if display.get("top_buttons", True) else ""
    nav_html = build_nav(display)
    showcase_html = build_showcase_cards(links) if display.get("showcase_cards", True) else ""
    own_html = (
        build_repo_section(
            "Свои проекты",
            "🚀",
            "Собственные репозитории и разработки с указанием направления (**Магазин / Бот**, **VPN**, **Remnawave**, **Инфраструктура**):",
            cfg.get("own_projects", []),
            repos,
            auto_archived,
            is_fork=False,
        )
        if display.get("own_projects", True)
        else ""
    )
    private_html = (
        build_shop_private_section(cfg.get("shop_private", []))
        if display.get("shop_private", True)
        else ""
    )
    forks_html = (
        build_repo_section(
            "Форки",
            "🍴",
            "Форкнутые репозитории (инструменты и боты вокруг Remnawave и VPN), вынесенные отдельно от авторских проектов:",
            cfg.get("forks", []),
            repos,
            auto_archived,
            is_fork=True,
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
