import os
import re
import urllib.request
import json
import yaml

OWNER = os.getenv("GITHUB_REPOSITORY_OWNER", "DonMatteoVPN")
TOKEN = os.getenv("GITHUB_TOKEN", "")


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

    repos = fetch_repos()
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
