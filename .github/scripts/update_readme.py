import os
import re
import html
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
    pattern = rf"(<!-- AUTO-CATALOG:{tag}:START -->)(.*?)(<!-- AUTO-CATALOG:{tag}:END -->)"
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
        cfg = yaml.safe_load(f)
    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()

    profile = fetch_user_profile()
    repos = fetch_repos()
    generate_stats_svg(profile, repos, "assets/stats.svg")
    generate_langs_svg(repos, "assets/langs.svg")

    auto_archived = []
    readme = replace_block(readme, "SHOP", build_table(cfg.get("shop", []), repos, [], auto_archived))
    readme = replace_block(readme, "VPN", build_table(cfg.get("vpn", []), repos, [], auto_archived))
    readme = replace_block(readme, "REMNAWAVE", build_table(cfg.get("remnawave", []), repos, [], auto_archived))
    readme = replace_block(readme, "PRIVATE", build_private_table(cfg.get("private_vault", [])))

    archive_items = list(cfg.get("archive", [])) + auto_archived
    readme = replace_block(readme, "ARCHIVE", build_archive_table(archive_items, repos))

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)


if __name__ == "__main__":
    main()
