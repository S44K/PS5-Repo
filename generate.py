import json
import os
import urllib.request

REPOSITORIES = [
    {
        "repo": "APOTHEKKER/GrandTheftMenu",
        "category": "Game Mods",
        "extensions": [".elf"]
    },
    {
        "repo": "ItsJokerZz/nexHEN",
        "category": "Homebrew Enablers",
        "extensions": ["-ps5.elf"]
    }
]

catalogue = {
    "name": "Soul's PS5 Repository",
    "payloads": []
}

for project in REPOSITORIES:
    repo = project["repo"]
    api = f"https://api.github.com/repos/{repo}/releases/latest"

    request = urllib.request.Request(
        api,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Soul-Repo-Generator",
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"
        }
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        release = json.load(response)

    matched = 0

    for asset in release["assets"]:
        filename = asset["name"]

        if not filename.lower().endswith(
            tuple(project["extensions"])
        ):
            continue

        entry = {
            "name": os.path.splitext(filename)[0],
            "filename": filename,
            "url": asset["browser_download_url"],
            "source": f"https://github.com/{repo}/releases",
            "source_direct": asset["browser_download_url"],
            "description": f"{repo.split('/')[1]} — {filename}",
            "last_update": release["published_at"][:10],
            "version": release["tag_name"].removeprefix("v"),
            "category": project["category"],
            "author": repo.split("/")[0],
            "release_notes": (release.get("body") or "")[:2000]
        }

        digest = asset.get("digest") or ""

        if digest.startswith("sha256:"):
            entry["checksum"] = digest.removeprefix("sha256:")

        catalogue["payloads"].append(entry)
        matched += 1

        print(f"Added {filename}")

    if not matched:
        raise RuntimeError(f"No matching release files in {repo}")

with open("repo.json", "w", encoding="utf-8") as file:
    json.dump(catalogue, file, indent=2, ensure_ascii=False)
