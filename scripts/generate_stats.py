from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
import json
import os

USERNAME = "Minqi824"
ORGANIZATION_REPOSITORIES = (
    "Hello-SimpleAI/chatgpt-comparison-detection",
    "SUFE-AILAB/TSCOMP",
    "SUFE-AILAB/WSADBench",
)


def fetch_json(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Minqi824-profile-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def fetch_personal_repositories():
    repositories = []
    page = 1
    while True:
        batch = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos"
            f"?per_page=100&type=owner&page={page}"
        )
        repositories.extend(batch)
        if len(batch) < 100:
            return repositories
        page += 1


def render_card(personal_stars, organization_stars, repository_count):
    total_stars = personal_stars + organization_stars
    updated = datetime.now(timezone.utc).date().isoformat()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" role="img" aria-labelledby="title desc">
  <title id="title">Minqi Jiang's GitHub Stars</title>
  <desc id="desc">Total Stars Earned: {total_stars}, Personal repositories: {personal_stars}, Organization projects: {organization_stars}</desc>
  <defs>
    <linearGradient id="background" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#161b22"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#f0b429"/>
      <stop offset="100%" stop-color="#ffd866"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="493" height="193" rx="14" fill="url(#background)" stroke="#30363d"/>
  <rect x="1" y="1" width="493" height="4" rx="2" fill="url(#accent)"/>
  <text x="25" y="38" fill="#f0f6fc" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="19" font-weight="600">Minqi Jiang's GitHub Stars</text>
  <path transform="translate(423 22) scale(1.65)" fill="url(#accent)" d="M12 .6l3.7 7.5 8.3 1.2-6 5.8 1.4 8.2-7.4-3.9-7.4 3.9L6 15.1 0 9.3l8.3-1.2z"/>
  <text x="25" y="75" fill="#8b949e" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="14">Total Stars Earned</text>
  <text x="25" y="126" fill="url(#accent)" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="43" font-weight="700">{total_stars:,}</text>
  <rect x="236" y="61" width="224" height="38" rx="8" fill="#21262d"/>
  <text x="251" y="85" fill="#c9d1d9" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="13">Personal repositories</text>
  <text x="445" y="85" fill="#f0f6fc" text-anchor="end" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="14" font-weight="600">{personal_stars:,}</text>
  <rect x="236" y="108" width="224" height="38" rx="8" fill="#21262d"/>
  <text x="251" y="132" fill="#c9d1d9" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="13">Organization projects</text>
  <text x="445" y="132" fill="#f0f6fc" text-anchor="end" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="14" font-weight="600">{organization_stars:,}</text>
  <text x="25" y="169" fill="#8b949e" font-family="Segoe UI, Ubuntu, Arial, sans-serif" font-size="12">{repository_count} public projects · forks excluded · updated {updated}</text>
</svg>
'''


def main():
    personal_repositories = fetch_personal_repositories()
    own_repositories = [repo for repo in personal_repositories if not repo["fork"]]
    personal_stars = sum(repo["stargazers_count"] for repo in own_repositories)
    organization_repositories = [
        fetch_json(f"https://api.github.com/repos/{repo}")
        for repo in ORGANIZATION_REPOSITORIES
    ]
    organization_stars = sum(repo["stargazers_count"] for repo in organization_repositories)
    repository_count = len(own_repositories) + len(organization_repositories)

    output = Path("profile/stats.svg")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        render_card(personal_stars, organization_stars, repository_count),
        encoding="utf-8",
    )

    print(f"Personal repositories: {personal_stars}")
    for repo in organization_repositories:
        print(f"{repo['full_name']}: {repo['stargazers_count']}")
    print(f"Organization projects: {organization_stars}")
    print(f"Total: {personal_stars + organization_stars}")


if __name__ == "__main__":
    main()
