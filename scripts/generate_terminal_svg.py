#!/usr/bin/env python3
"""Generate dark and light terminal-style GitHub profile SVG cards."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GITHUB_USERNAME", "Trenttzzz")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = Path(os.environ.get("OUT_DIR", "dist"))

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests(first: 1) { totalCount }
    issues(first: 1) { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0d1117",
        "header_bg": "#161b22",
        "border": "#30363d",
        "divider": "#21262d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "key": "#79c0ff",
        "accent": "#3fb950",
        "bar_bg": "#21262d",
        "dot_red": "#ff5f56",
        "dot_yellow": "#ffbd2e",
        "dot_green": "#27c93f",
    },
    "light": {
        "bg": "#ffffff",
        "header_bg": "#f6f8fa",
        "border": "#d0d7de",
        "divider": "#eaeef2",
        "text": "#1f2328",
        "muted": "#656d76",
        "key": "#0969da",
        "accent": "#1a7f37",
        "bar_bg": "#eaeef2",
        "dot_red": "#ff5f56",
        "dot_yellow": "#ffbd2e",
        "dot_green": "#27c93f",
    },
}

DEFAULT_LANG_COLOR = "#8b949e"
EXCLUDED_LANGUAGES = {"Jupyter Notebook"}


def fetch_graphql(username: str, token: str) -> dict[str, Any]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8"),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "trenttzzz-profile-terminal-svg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    user = payload["data"]["user"]
    if not user:
        raise RuntimeError(f"GitHub user not found: {username}")

    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    lang_bytes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name in EXCLUDED_LANGUAGES:
                continue
            color = edge["node"].get("color") or DEFAULT_LANG_COLOR
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
            lang_colors[name] = color

    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    total_bytes = sum(lang_bytes.values()) or 1
    languages = [
        {
            "name": name,
            "pct": (size / total_bytes) * 100.0,
            "color": lang_colors.get(name, DEFAULT_LANG_COLOR),
        }
        for name, size in top_langs[:5]
    ]

    contrib = user["contributionsCollection"]
    return {
        "repos": user["repositories"]["totalCount"],
        "stars": stars,
        "commits_1y": contrib["totalCommitContributions"],
        "contribs_1y": contrib["contributionCalendar"]["totalContributions"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "languages": languages,
    }


def fetch_rest_fallback(username: str) -> dict[str, Any]:
    headers = {"User-Agent": "trenttzzz-profile-terminal-svg"}
    with urllib.request.urlopen(
        urllib.request.Request(f"https://api.github.com/users/{username}", headers=headers),
        timeout=20,
    ) as resp:
        user = json.loads(resp.read().decode("utf-8"))

    with urllib.request.urlopen(
        urllib.request.Request(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
            headers=headers,
        ),
        timeout=20,
    ) as resp:
        repos = json.loads(resp.read().decode("utf-8"))

    owned = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in owned)
    lang_counts: dict[str, int] = {}
    for r in owned:
        lang = r.get("language")
        if lang and lang not in EXCLUDED_LANGUAGES:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    total = sum(lang_counts.values()) or 1
    fallback_colors = {
        "Python": "#3572A5",
        "C++": "#f34b7d",
        "CUDA": "#3A4E3A",
        "C": "#555555",
        "TypeScript": "#3178c6",
        "JavaScript": "#f1e05a",
        "Jupyter Notebook": "#DA5B0B",
        "Astro": "#ff5a03",
        "Shell": "#89e051",
    }
    languages = [
        {
            "name": name,
            "pct": (count / total) * 100.0,
            "color": fallback_colors.get(name, DEFAULT_LANG_COLOR),
        }
        for name, count in sorted(lang_counts.items(), key=lambda kv: kv[1], reverse=True)[:5]
    ]
    return {
        "repos": len(owned),
        "stars": stars,
        "commits_1y": None,
        "contribs_1y": None,
        "prs": None,
        "issues": None,
        "followers": user.get("followers", 0),
        "languages": languages,
    }


def fmt_int(value: int | None) -> str:
    return "n/a" if value is None else f"{value:,}"


def render_svg(stats: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    left_rows = [
        ("user", "Azza Farichi Tjahjono"),
        ("org", "ITS · Surabaya, ID"),
        ("focus", "ML Systems & Small LMs"),
        ("stack", "C++ · CUDA · Python · PyTorch"),
        ("next", "Apple Silicon GPU Kernels"),
        ("web", "farichi.dev"),
    ]

    prs_issues = (
        f"{fmt_int(stats['prs'])} / {fmt_int(stats['issues'])}"
        if stats["prs"] is not None
        else "n/a"
    )
    right_rows = [
        ("repos", f"{fmt_int(stats['repos'])} public"),
        ("stars", fmt_int(stats["stars"])),
        ("commits (1y)", fmt_int(stats["commits_1y"])),
        ("contribs (1y)", fmt_int(stats["contribs_1y"])),
        ("prs / issues", prs_issues),
        ("followers", fmt_int(stats["followers"])),
    ]

    row_lines: list[str] = []
    start_y = 92
    step_y = 21
    for i, (k, v) in enumerate(left_rows):
        y = start_y + i * step_y
        row_lines.append(
            f'  <text x="24" y="{y}" class="key">{html.escape(k)}</text>'
            f'<text x="112" y="{y}" class="val">{html.escape(v)}</text>'
        )
    for i, (k, v) in enumerate(right_rows):
        y = start_y + i * step_y
        row_lines.append(
            f'  <text x="460" y="{y}" class="key">{html.escape(k)}</text>'
            f'<text x="582" y="{y}" class="val">{html.escape(v)}</text>'
        )

    # Segmented language bar + legend
    bar_x = 24.0
    bar_w = 792.0
    bar_y = 248
    langs = stats["languages"]
    total_top_pct = sum(l["pct"] for l in langs) or 100.0

    bar_segments: list[str] = []
    legend_items: list[str] = []
    cursor_x = bar_x
    legend_x = 24.0

    for idx, lang in enumerate(langs):
        seg_w = (lang["pct"] / total_top_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cursor_x)
        color = html.escape(lang["color"])
        bar_segments.append(
            f'    <rect x="{cursor_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="8" fill="{color}" />'
        )
        cursor_x += seg_w

        label = f"{lang['name']} {lang['pct']:.1f}%"
        item_w = 13 + len(label) * 7.2 + 18
        if legend_x + item_w <= 820:
            legend_items.append(
                f'  <circle cx="{legend_x + 4:.1f}" cy="272" r="4" fill="{color}" />'
                f'<text x="{legend_x + 13:.1f}" y="276" class="legend">{html.escape(label)}</text>'
            )
            legend_x += item_w

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="296" viewBox="0 0 840 296" role="img" aria-label="Trenttzzz GitHub Terminal Stats">
  <defs>
    <clipPath id="bar-clip-{theme_name}">
      <rect x="24" y="{bar_y}" width="792" height="8" rx="4" />
    </clipPath>
    <clipPath id="win-clip-{theme_name}">
      <rect x="1" y="1" width="838" height="294" rx="12" />
    </clipPath>
  </defs>
  <style>
    text {{
      font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 13px;
    }}
    .title {{ fill: {t['muted']}; font-size: 12px; }}
    .prompt {{ fill: {t['accent']}; font-weight: 700; }}
    .cmd {{ fill: {t['text']}; font-weight: 600; }}
    .key {{ fill: {t['key']}; font-weight: 600; }}
    .val {{ fill: {t['text']}; }}
    .muted {{ fill: {t['muted']}; font-size: 11.5px; }}
    .legend {{ fill: {t['text']}; font-size: 11.5px; }}
  </style>

  <g clip-path="url(#win-clip-{theme_name})">
    <rect x="1" y="1" width="838" height="294" fill="{t['bg']}" />
    <rect x="1" y="1" width="838" height="36" fill="{t['header_bg']}" />
    <line x1="1" y1="37" x2="839" y2="37" stroke="{t['divider']}" stroke-width="1" />

    <circle cx="22" cy="19" r="5.5" fill="{t['dot_red']}" opacity="0.85" />
    <circle cx="40" cy="19" r="5.5" fill="{t['dot_yellow']}" opacity="0.85" />
    <circle cx="58" cy="19" r="5.5" fill="{t['dot_green']}" opacity="0.85" />
    <text x="420" y="23" text-anchor="middle" class="title">{html.escape(USERNAME.lower())}@its — zsh</text>

    <text x="24" y="64" class="prompt">❯</text>
    <text x="40" y="64" class="cmd">fastfetch --github</text>

    <line x1="436" y1="78" x2="436" y2="206" stroke="{t['divider']}" stroke-width="1" />

{chr(10).join(row_lines)}

    <line x1="24" y1="220" x2="816" y2="220" stroke="{t['divider']}" stroke-width="1" />
    <text x="24" y="239" class="muted">top languages (public repos)</text>
    <text x="816" y="239" text-anchor="end" class="muted">updated {updated}</text>

    <rect x="24" y="{bar_y}" width="792" height="8" rx="4" fill="{t['bar_bg']}" />
    <g clip-path="url(#bar-clip-{theme_name})">
{chr(10).join(bar_segments)}
    </g>

{chr(10).join(legend_items)}
  </g>

  <rect x="1" y="1" width="838" height="294" rx="12" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def main() -> int:
    if TOKEN:
        stats = fetch_graphql(USERNAME, TOKEN)
    else:
        stats = fetch_rest_fallback(USERNAME)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for theme_name in ("dark", "light"):
        svg = render_svg(stats, theme_name)
        (OUT_DIR / f"terminal-{theme_name}.svg").write_text(svg, encoding="utf-8")
    print(f"Generated terminal-dark.svg and terminal-light.svg in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.HTTPError as exc:
        print(f"GitHub API HTTP error {exc.code}: {exc.read().decode('utf-8', 'ignore')}", file=sys.stderr)
        raise SystemExit(1)
