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


def build_links_block(links: dict) -> str:
    cabinet_url = links.get("cabinet_url", "https://webcabinet.donmatteo.monster")
    cabinet_label = links.get("cabinet_label", "Личный кабинет")

    bot_url = links.get("bot_url", "https://t.me/ваш_бот")
    bot_label = links.get("bot_label", "Telegram-бот")

    telegram_url = links.get("telegram_url", "https://t.me/ваш_ник_или_канал")
    telegram_label = links.get("telegram_label", "Telegram")

    group_url = links.get("group_url", "https://t.me/ваш_чат_или_группа")
    group_label = links.get("group_label", "Группа Telegram")

    repos_url = links.get("repos_url", f"https://github.com/{OWNER}?tab=repositories")
    repos_label = links.get("repos_label", "Все репозитории")

    lines = [
        f'  <a href="{html.escape(cabinet_url)}">',
        '    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=15&duration=3200&pause=1000&color=38BDF8&center=true&vCenter=true&multiline=false&width=760&height=34&lines=SYSTEM+READY+%E2%80%A2+%D0%9C%D0%B0%D0%B3%D0%B0%D0%B7%D0%B8%D0%BD+%D0%BF%D0%BE%D0%B4%D0%BF%D0%B8%D1%81%D0%BE%D0%BA+%7C+VPN+%D0%B8+%D0%BE%D0%B1%D1%85%D0%BE%D0%B4+DPI+%7C+%D0%A3%D1%82%D0%B8%D0%BB%D0%B8%D1%82%D1%8B+Remnawave;AUTO-SYNC+%E2%80%A2+%D0%9A%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3+%D0%B8+%D1%82%D0%B5%D0%BB%D0%B5%D0%BC%D0%B5%D1%82%D1%80%D0%B8%D1%8F+%D0%BE%D0%B1%D0%BD%D0%BE%D0%B2%D0%BB%D1%8F%D1%8E%D1%82%D1%81%D1%8F+%D0%B0%D0%B2%D1%82%D0%BE%D0%BC%D0%B0%D1%82%D0%B8%D1%87%D0%B5%D1%81%D0%BA%D0%B8" alt="Live Status" />',
        "  </a>",
        "</div>",
        "",
        "<br>",
        "",
        "<!-- NAVBAR / CTA BUTTONS (БЕРУТСЯ ИЗ catalog.yml -> links) -->",
        '<div align="center">',
        "",
        f"[![{cabinet_label}](https://img.shields.io/badge/🌐_WEB_CABINET-{encode_badge_part(cabinet_label)}-0284c7?style=for-the-badge&labelColor=0f172a)]({cabinet_url})",
        f"[![{bot_label}](https://img.shields.io/badge/🤖_BOT-{encode_badge_part(bot_label)}-0ea5e9?style=for-the-badge&labelColor=0f172a)]({bot_url})",
        f"[![{telegram_label}](https://img.shields.io/badge/✈️_TELEGRAM-{encode_badge_part(telegram_label)}-2563eb?style=for-the-badge&labelColor=0f172a)]({telegram_url})",
        f"[![{group_label}](https://img.shields.io/badge/👥_GROUP-{encode_badge_part(group_label)}-4f46e5?style=for-the-badge&labelColor=0f172a)]({group_url})",
        f"[![{repos_label}](https://img.shields.io/badge/📦_GITHUB-{encode_badge_part(repos_label)}-7c3aed?style=for-the-badge&labelColor=0f172a)]({repos_url})",
    ]
    return "\n".join(lines)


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
    pattern = rf"(<!-- AUTO-{tag}:START -->)(.*?)(<!-- AUTO-{tag}:END -->)"
    return re.sub(pattern, rf"\1\n{content}\n\3", text, flags=re.S)


def build_table(items, repos, archived_repos, auto_archive_bucket):
    lines = [
        "| Проект | Описание | Стек | Обновлено | Статус |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]
    for item in items:
        if item.get("private"):
            name = item["name"]
            desc = item.get("desc", "")
            stack = item.get("stack", "Private")
            lines.append(
                f"| **{name}** | {desc} | `{stack}` | `Private` | ![Private](https://img.shields.io/badge/Private-7c3aed?style=flat-square) |"
            )
            continue

        slug = item["repo"]
        meta = repos.get(slug.lower(), {})
        if meta.get("archived"):
            auto_archive_bucket.append(
                {
                    "repo": slug,
                    "area": item.get("area", "Eco System"),
                    "note": item.get("desc") or meta.get("description") or "Архивирован на GitHub",
                }
            )
            continue

        desc = item.get("desc") or meta.get("description") or "—"
        lang = item.get("stack") or meta.get("language") or "Shell"
        commit_badge = f"![Commit](https://img.shields.io/github/last-commit/{OWNER}/{slug}?style=flat-square&label=&color=1e293b)"
        status_badge = "![Active](https://img.shields.io/badge/Active-059669?style=flat-square)"
        lines.append(
            f"| **[{slug}](https://github.com/{OWNER}/{slug})** | {desc} | `{lang}` | {commit_badge} | {status_badge} |"
        )
    return "\n".join(lines)


def build_private_table(items):
    lines = [
        "| Модуль | Назначение | Доступ |",
        "| :--- | :--- | :---: |",
    ]
    for item in items:
        lines.append(
            f"| **{item['name']}** | {item['desc']} | ![Private](https://img.shields.io/badge/Private-7c3aed?style=flat-square) |"
        )
    return "\n".join(lines)


def build_archive_table(items, repos):
    lines = [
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
        area = item.get("area", "Legacy")
        note = item.get("note") or meta.get("description") or "Поддержка прекращена"
        lines.append(
            f"| **[{slug}](https://github.com/{OWNER}/{slug})** | `{area}` | {note} | ![Archive](https://img.shields.io/badge/Archive-475569?style=flat-square) |"
        )
    return "\n".join(lines)


def main():
    with open("catalog.yml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()

    profile = fetch_user_profile()
    repos = fetch_repos()
    generate_stats_svg(profile, repos, "assets/stats.svg")
    generate_langs_svg(repos, "assets/langs.svg")

    auto_archived = []
    readme = replace_block(readme, "LINKS", build_links_block(cfg.get("links", {})))
    readme = replace_block(readme, "CATALOG:SHOP", build_table(cfg.get("shop", []), repos, [], auto_archived))
    readme = replace_block(readme, "CATALOG:VPN", build_table(cfg.get("vpn", []), repos, [], auto_archived))
    readme = replace_block(readme, "CATALOG:REMNAWAVE", build_table(cfg.get("remnawave", []), repos, [], auto_archived))
    readme = replace_block(readme, "CATALOG:PRIVATE", build_private_table(cfg.get("private_vault", [])))

    archive_items = list(cfg.get("archive", [])) + auto_archived
    readme = replace_block(readme, "CATALOG:ARCHIVE", build_archive_table(archive_items, repos))

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)


if __name__ == "__main__":
    main()
