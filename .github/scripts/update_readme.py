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
}


def fetch_user_profile():
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    url = f"https://api.github.com/users/{OWNER}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def fetch_repos():
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    repos = {}
    page = 1
    while True:
        url = f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
        if not data:
            break
        for r in data:
            repos[r["name"].lower()] = r
        page += 1
    return repos


def encode_badge_part(text: str) -> str:
    return urllib.parse.quote(text.replace(" ", "_").replace("-", "--"), safe="_")


def build_top_buttons(links: dict) -> str:
    cabinet_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    cabinet_label = links.get("cabinet_label", "Личный кабинет")

    bot_url = links.get("bot_url", "https://t.me/DonMatteoEcoSystem_bot")
    bot_label = links.get("bot_label", "Telegram-Shop")

    web_url = links.get("web_url", "https://webcabinet.donmatteo.monster")
    web_label = links.get("web_label", "Веб-кабинет VPN")

    group_url = links.get("group_url", "https://t.me/reshala_prod")
    group_label = links.get("group_label", "Группа Telegram")

    repos_url = links.get("repos_url", f"https://github.com/{OWNER}?tab=repositories")
    repos_label = links.get("repos_label", "Все репозитории")

    lines = [
        '<div align="center">',
        "",
        f"[![{cabinet_label}](https://img.shields.io/badge/🌐_CABINET-{encode_badge_part(cabinet_label)}-0284c7?style=for-the-badge&labelColor=0f172a)]({cabinet_url})",
        f"[![{bot_label}](https://img.shields.io/badge/🤖_SHOP_BOT-{encode_badge_part(bot_label)}-0ea5e9?style=for-the-badge&labelColor=0f172a)]({bot_url})",
        f"[![{web_label}](https://img.shields.io/badge/🛡️_VPN_WEB-{encode_badge_part(web_label)}-2563eb?style=for-the-badge&labelColor=0f172a)]({web_url})",
        f"[![{group_label}](https://img.shields.io/badge/👥_GROUP-{encode_badge_part(group_label)}-4f46e5?style=for-the-badge&labelColor=0f172a)]({group_url})",
        f"[![{repos_label}](https://img.shields.io/badge/📦_REPOS-{encode_badge_part(repos_label)}-7c3aed?style=for-the-badge&labelColor=0f172a)]({repos_url})",
        "",
        "</div>",
    ]
    return "\n".join(lines)


def build_showcase_cards(links: dict) -> str:
    cabinet_url = links.get("cabinet_url", "https://reshala-app-portal.ru/")
    bot_url = links.get("bot_url", "https://t.me/DonMatteoEcoSystem_bot")
    web_url = links.get("web_url", "https://webcabinet.donmatteo.monster")
    group_url = links.get("group_url", "https://t.me/reshala_prod")

    return f"""---

### 🧩 Направления экосистемы

> Быстрый обзор экосистемы **DonMatteo Eco System** — от клиентского магазина и веб-кабинета VPN до собственных утилит и форков:

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🛒 Магазин, бот и личный кабинет</h3>
      <p>Продажа подписок, автоматизация через <b>Telegram-Shop</b>, личный кабинет и веб-интерфейс <b>VPN</b> для пользователей.</p>
      <p>
        <a href="{html.escape(cabinet_url)}"><img src="https://img.shields.io/badge/Личный_кабинет_↗-0284c7?style=flat-square" alt="Cabinet" /></a>
        <a href="{html.escape(bot_url)}"><img src="https://img.shields.io/badge/Бот_магазина_↗-0ea5e9?style=flat-square" alt="Bot" /></a>
        <a href="{html.escape(web_url)}"><img src="https://img.shields.io/badge/Веб_VPN_↗-2563eb?style=flat-square" alt="VPN Web" /></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>🚀 Свои проекты и VPN-инфраструктура</h3>
      <p>Авторские репозитории, конфигурации, скрипты проверки сети и диплинк-редиректы — отделены от сторонних форков.</p>
      <p>
        <a href="#-свои-проекты"><img src="https://img.shields.io/badge/К_своим_проектам_↓-059669?style=flat-square" alt="Own Projects" /></a>
        <a href="#-закрытые-проекты-магазина-и-бота"><img src="https://img.shields.io/badge/Закрытые_модули_↓-7c3aed?style=flat-square" alt="Private Shop" /></a>
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🍴 Форки (Remnawave и инструменты)</h3>
      <p>Адаптированные и используемые форки вынесены в отдельный раздел, чтобы не смешивать их с собственными репозиториями.</p>
      <p>
        <a href="#-форки"><img src="https://img.shields.io/badge/Открыть_список_форков_↓-4f46e5?style=flat-square" alt="Forks" /></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>📦 Архив без поддержки</h3>
      <p>Устаревшие и неподдерживаемые проекты собраны внизу страницы с пометкой статуса, чтобы пользователи не тратили время.</p>
      <p>
        <a href="#-архив-и-неподдерживаемые-проекты"><img src="https://img.shields.io/badge/Перейти_в_архив_↓-475569?style=flat-square" alt="Archive" /></a>
        <a href="{html.escape(group_url)}"><img src="https://img.shields.io/badge/Группа_в_Telegram_↗-3730a3?style=flat-square" alt="Group" /></a>
      </p>
    </td>
  </tr>
</table>"""


def format_tags(tags):
    if not tags:
        return "`Eco System`"
    return " • ".join(f"`{t}`" for t in tags)


def build_repo_section(title, emoji, subtitle, items, repos, auto_archive_bucket, is_fork=False):
    rows = [
        "| Проект | Направление | Описание | Стек | Обновлено | Тип / Статус |",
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

> Приватные и коммерческие модули, которые продаются или работают внутри магазина, бота и веб-кабинета (без битых ссылок `404`):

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

> Репозитории, которые **больше не обновляются и не поддерживаются**:

<details>
<summary><b>🗂️ Развернуть список архивных и неподдерживаемых репозиториев</b></summary>
<br>

{chr(10).join(rows)}

</details>"""


def build_telemetry_section():
    return """---

### 📊 Телеметрия и стек

<div align="center">

<img src="./assets/stats.svg" width="49%" alt="GitHub Stats" />
<img src="./assets/langs.svg" width="49%" alt="Top Languages" />

<br><br>

<img src="./assets/snake.svg" width="98%" alt="Contribution Snake" />

<br><br>

<img src="https://skillicons.dev/icons?i=linux,bash,python,docker,nginx,html,css,js,git,github&theme=dark" alt="Tech Stack" />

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
        ("Публичных репозиториев", str(public_repos), "#34d399"),
        ("Подписчиков", str(followers), "#a78bfa"),
    ]

    rows = []
    for i, (label, val, col) in enumerate(metrics):
        y = 74 + i * 30
        rows.append(
            f'<circle cx="32" cy="{y - 4}" r="5" fill="{col}"/>'
            f'<text x="46" y="{y}" fill="#cbd5e1" font-family="Segoe UI, Arial, sans-serif" font-size="14">{html.escape(label)}</text>'
            f'<text x="422" y="{y}" text-anchor="end" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700">{html.escape(val)}</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="195" viewBox="0 0 450 195">
  <rect width="450" height="195" rx="12" fill="#0d1117"/>
  <text x="24" y="34" fill="#38bdf8" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="700">Статистика DonMatteo Eco System</text>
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
            f'<rect x="{cur_x}" y="58" width="{max(seg_w, 2)}" height="10" rx="5" fill="{color}"/>'
        )
        cur_x += seg_w

    rows_svg = []
    for i, (lang, cnt) in enumerate(top):
        pct = round((cnt / total) * 100, 1)
        color = LANG_COLORS.get(lang, "#38bdf8")
        col = i % 2
        row = i // 2
        lx = 24 + col * 205
        ly = 96 + row * 28
        safe_lang = html.escape(lang)
        rows_svg.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#e2e8f0" font-family="Segoe UI, Arial, sans-serif" font-size="13">{safe_lang} <tspan fill="#94a3b8">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="450" height="195" viewBox="0 0 450 195">
  <rect width="450" height="195" rx="12" fill="#0d1117"/>
  <text x="24" y="34" fill="#38bdf8" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="700">Наиболее используемые языки</text>
  <rect x="{bar_x}" y="58" width="{bar_w}" height="10" rx="5" fill="#1e293b"/>
  {"".join(bar_segments)}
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

    profile = fetch_user_profile()
    repos = fetch_repos()
    generate_stats_svg(profile, repos, "assets/stats.svg")
    generate_langs_svg(repos, "assets/langs.svg")

    auto_archived = []

    top_btn_html = build_top_buttons(links) if display.get("top_buttons", True) else ""
    showcase_html = build_showcase_cards(links) if display.get("showcase_cards", True) else ""
    own_html = (
        build_repo_section(
            "Свои проекты",
            "🚀",
            "Собственные репозитории и разработки с указанием направления (Магазин / Бот, VPN, Remnawave, Инфраструктура):",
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
    telemetry_html = build_telemetry_section() if display.get("telemetry", True) else ""

    readme = replace_block(readme, "TOP_BUTTONS", top_btn_html)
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
